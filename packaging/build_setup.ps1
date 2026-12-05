#Requires -Version 7.3
[CmdletBinding()]
param(
    [ValidateSet('All', 'Application', 'Installer')]
    [string]$Phase = 'All',
    [string]$Output = (Join-Path $PSScriptRoot '../build/windows'),
    [string]$Python = 'python',
    [string]$MakeNsis = 'makensis.exe'
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true

if (-not $IsWindows) {
    throw 'Build the Windows installer on Windows.'
}

$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$outputDir = [IO.Path]::GetFullPath($Output, (Get-Location).Path)
$distDir = Join-Path $outputDir 'dist'
$appDir = Join-Path $distDir 'Sudoku'
$version = (Get-Content -LiteralPath (Join-Path $root 'VERSION') -Raw).Trim()
if ($version -notmatch '^\d+\.\d+\.\d+$') {
    throw 'VERSION must contain major.minor.patch.'
}
New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

if ($Phase -in 'All', 'Application') {
    $buildArgs = @(
        '--noconfirm', '--onedir', '--windowed', '--name', 'Sudoku', '--noupx'
        '--distpath', $distDir, '--workpath', (Join-Path $outputDir 'pyinstaller')
        '--specpath', $outputDir, (Join-Path $root 'app.py')
    )
    & $Python -m PyInstaller @buildArgs
    $pythonLicense = & $Python -c "from pathlib import Path; import sys; print(Path(sys.base_prefix) / 'LICENSE.txt')"
    Copy-Item -LiteralPath $pythonLicense -Destination (Join-Path $appDir 'Python-LICENSE.txt')
}

if ($Phase -in 'All', 'Installer') {
    if (-not (Test-Path -LiteralPath (Join-Path $appDir 'Sudoku.exe') -PathType Leaf)) {
        throw 'Build the Application phase before the Installer phase.'
    }

    $setupPath = Join-Path $outputDir "Sudoku-$version-setup.exe"
    $nsisArgs = @(
        '/V2', '/WX', '/INPUTCHARSET', 'UTF8', "/DAPP_VERSION=$version"
        "/DAPP_DIR=$appDir", "/DSETUP_PATH=$setupPath", (Join-Path $PSScriptRoot 'sudoku.nsi')
    )
    & $MakeNsis @nsisArgs
    Write-Host "Installer: $setupPath"
}
