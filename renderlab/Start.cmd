@echo off
setlocal EnableExtensions DisableDelayedExpansion
title Quvonch Render Studio
echo Quvonch Render Studio - 4.9.9.1
echo [1/5] ZIP fayllari tekshirilmoqda...
pushd "%~dp0" || goto incomplete
for %%F in (agent.py gravity.py render.py shots.json media.pem) do if not exist "%%F" goto incomplete
echo [2/5] GitHub CLI tekshirilmoqda...
where gh.exe >nul 2>&1 || goto no_gh
gh auth status --hostname github.com >nul 2>&1
if not errorlevel 1 goto python
echo GitHub hisobiga brauzer orqali kiring.
gh auth login --hostname github.com --web
if errorlevel 1 goto login_failed
:python
echo [3/5] Python muhiti tekshirilmoqda...
set "V=%LOCALAPPDATA%\QuvonchRender\venv"
set "P=%V%\Scripts\python.exe"
"%P%" -c "import sys;sys.exit(sys.version_info < (3,11))" >nul 2>&1
if not errorlevel 1 goto packages
py -3 -c "import sys;sys.exit(sys.version_info < (3,11))" >nul 2>&1
if errorlevel 1 goto try_python
py -3 -m venv "%V%"
if errorlevel 1 goto no_venv
goto packages
:try_python
python -c "import sys;sys.exit(sys.version_info < (3,11))" >nul 2>&1
if errorlevel 1 goto no_python
python -m venv "%V%"
if errorlevel 1 goto no_venv
:packages
echo [4/5] Kutubxonalar tekshirilmoqda. Birinchi safar internet kerak.
"%P%" -c "import cryptography;from cryptography.hazmat.primitives.ciphers.aead import AESGCM" >nul 2>&1
if not errorlevel 1 goto ffmpeg
"%P%" -m pip install --only-binary=:all: "cryptography>=43"
if errorlevel 1 goto pip_failed
:ffmpeg
where ffmpeg.exe >nul 2>&1 && goto run
echo FFmpeg topilmadi. Mahalliy nusxasi tayyorlanmoqda...
"%P%" -m pip install --only-binary=:all: imageio-ffmpeg
if errorlevel 1 goto pip_failed
:run
echo [5/5] Agent ishga tushmoqda. Ulangach bu oynani ochiq qoldiring.
"%P%" -u agent.py
if errorlevel 1 goto agent_failed
exit /b 0
:incomplete
echo XATO 01 - ZIP ichidan ishga tushirmang. Barcha fayllarni bitta papkaga chiqaring.
goto failed
:no_gh
echo XATO 02 - GitHub CLI topilmadi. https://cli.github.com/ orqali o'rnating.
goto failed
:login_failed
echo XATO 03 - GitHub ruxsati olinmadi. Internetni tekshiring.
goto failed
:no_python
echo XATO 04 - Python 3.11 yoki yangirog'i kerak. https://www.python.org/downloads/
goto failed
:no_venv
echo XATO 05 - Python virtual muhitini yaratib bo'lmadi.
goto failed
:pip_failed
echo XATO 06 - Paket yuklanmadi. Internet va yuqoridagi xabarni tekshiring.
goto failed
:agent_failed
echo XATO 07 - Agent to'xtadi. Yuqoridagi xabarni tekshiring.
:failed
echo Xato raqamini yuboring. Ulanish kodini yubormang.
pause
exit /b 1
