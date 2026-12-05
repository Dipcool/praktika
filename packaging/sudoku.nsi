Unicode true
!include "MUI2.nsh"
!include "LogicLib.nsh"
!include "FileFunc.nsh"

!define UNINSTALL_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Epitaph76Sudoku"

Name "Судоку ${APP_VERSION}"
OutFile "${SETUP_PATH}"
InstallDir "$LOCALAPPDATA\Programs\Epitaph76Sudoku"
InstallDirRegKey HKCU "${UNINSTALL_KEY}" "InstallLocation"
RequestExecutionLevel user
SetCompressor /SOLID lzma

VIProductVersion "${APP_VERSION}.0"
VIAddVersionKey /LANG=1049 "ProductName" "Судоку"
VIAddVersionKey /LANG=1049 "FileDescription" "Программа установки судоку"
VIAddVersionKey /LANG=1049 "FileVersion" "${APP_VERSION}"
VIAddVersionKey /LANG=1049 "ProductVersion" "${APP_VERSION}"
VIAddVersionKey /LANG=1049 "LegalCopyright" "Учебный проект epitaph76"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Russian"

Var CiMode

Function .onInit
    ${GetParameters} $0
    ClearErrors
    ${GetOptions} $0 "/CI" $1
    ${IfNot} ${Errors}
        StrCpy $CiMode "1"
    ${EndIf}
FunctionEnd

Section "Судоку"
    SetShellVarContext current
    SetOutPath "$INSTDIR"
    ClearErrors
    File /r "${APP_DIR}\*"
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    ${If} ${Errors}
        SetErrorLevel 1
        Abort
    ${EndIf}

    ${If} $CiMode != "1"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayName" "Судоку"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayVersion" "${APP_VERSION}"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "Publisher" "epitaph76"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "InstallLocation" "$INSTDIR"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "DisplayIcon" "$INSTDIR\Sudoku.exe"
        WriteRegStr HKCU "${UNINSTALL_KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
        WriteRegDWORD HKCU "${UNINSTALL_KEY}" "NoModify" 1
        WriteRegDWORD HKCU "${UNINSTALL_KEY}" "NoRepair" 1
        CreateShortcut "$SMPROGRAMS\Sudoku.lnk" "$INSTDIR\Sudoku.exe"
        ${If} ${Errors}
            SetErrorLevel 1
            Abort
        ${EndIf}
    ${EndIf}
SectionEnd

Section "Uninstall"
    SetShellVarContext current
    Delete "$INSTDIR\Sudoku.exe"
    Delete "$INSTDIR\Python-LICENSE.txt"
    RMDir /r "$INSTDIR\_internal"
    Delete "$INSTDIR\Uninstall.exe"
    ReadRegStr $0 HKCU "${UNINSTALL_KEY}" "InstallLocation"
    ${If} $0 == $INSTDIR
        Delete "$SMPROGRAMS\Sudoku.lnk"
        DeleteRegKey HKCU "${UNINSTALL_KEY}"
    ${EndIf}
    RMDir "$INSTDIR"
SectionEnd
