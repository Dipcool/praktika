# Практика 4. Установщик для Windows

Установщик судоку Windows x64 включает Python и Tkinter. При обычной установке создаёт ярлык в меню «Пуск», запись в списке приложений текущего пользователя и Uninstall.exe. Права администратора для установки не нужны.

Для сборки нужны PowerShell 7.3 или новее, Python x64 с Tkinter и NSIS. Из папки проекта:

~~~powershell
python -m pip install -r packaging/requirements.txt
pwsh -File packaging/build_setup.ps1
~~~

Если makensis.exe отсутствует в PATH, передай путь параметром -MakeNsis. PyInstaller собирает приложение, NSIS создаёт Sudoku-1.0.0-setup.exe в build/windows. Версия берётся из файла VERSION.

Для проверки запусти установщик, открой игру из каталога установки и удали её через Uninstall.exe или через настройки Windows.
