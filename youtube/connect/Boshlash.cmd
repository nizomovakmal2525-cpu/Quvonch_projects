@echo off
setlocal
cd /d "%~dp0"
py -3 -I -c "import tkinter" 2>nul
if errorlevel 1 (
 echo Python 3 va tkinter kerak. https://www.python.org/downloads/windows/
 pause
 exit /b 1
)
if not exist "%ProgramFiles%\GitHub CLI\gh.exe" (
 echo GitHub CLI kerak. https://cli.github.com/
 pause
 exit /b 1
)
"%ProgramFiles%\GitHub CLI\gh.exe" auth status --hostname github.com >nul 2>&1
if errorlevel 1 (
 "%ProgramFiles%\GitHub CLI\gh.exe" auth login --hostname github.com --web --git-protocol https
 if errorlevel 1 goto fail
)
echo Google ruxsat oynasi tayyorlanmoqda...
set "VENV=%TEMP%\Quvonch-%RANDOM%-%RANDOM%"
py -3 -I -m venv "%VENV%" || goto fail
"%VENV%\Scripts\python.exe" -I -m pip --isolated install --quiet --disable-pip-version-check google-auth-oauthlib==1.2.2 || goto fail
"%VENV%\Scripts\python.exe" -I connect.py || goto fail
exit /b 0
:fail
echo Sozlash tugamadi. Internet va dasturlarni tekshiring.
pause
exit /b 1
