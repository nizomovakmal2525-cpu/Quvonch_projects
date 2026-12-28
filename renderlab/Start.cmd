@echo off
setlocal EnableExtensions DisableDelayedExpansion
title Quvonch Render Studio
echo Quvonch Render Studio - 4.9.9.3 GPU Turbo Pro
echo [1/5] ZIP fayllari tekshirilmoqda...
pushd "%~dp0" || goto incomplete
for %%F in (agent.py pro.py gravity.py render.py shots.json media.pem) do if not exist "%%F" goto incomplete
set "QV_ROOT="
if exist D-drive.txt if /i not "%~d0"=="D:" goto wrong_drive
if /i not "%~d0"=="D:" goto standard
set "QV_ROOT=D:\QuvonchRender"
echo Ish papkasi - %QV_ROOT%
for %%F in (Temp Cache Cache\pip Cache\CUDA Cache\Optix Cache\Blender Cache\gh Blender\Config Blender\Scripts Blender\Data Renders) do (
  if not exist "%QV_ROOT%\%%F\" mkdir "%QV_ROOT%\%%F"
  if not exist "%QV_ROOT%\%%F\" goto disk_error
)
set "TEMP=%QV_ROOT%\Temp"
set "TMP=%TEMP%"
set "TMPDIR=%TEMP%"
set "PIP_CACHE_DIR=%QV_ROOT%\Cache\pip"
set "PIP_DISABLE_PIP_VERSION_CHECK=1"
set "PYTHONNOUSERSITE=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "CUDA_CACHE_PATH=%QV_ROOT%\Cache\CUDA"
set "OPTIX_CACHE_PATH=%QV_ROOT%\Cache\Optix"
set "GH_CACHE_DIR=%QV_ROOT%\Cache\gh"
set "V=%QV_ROOT%\venv"
goto dependencies
:standard
set "V=%LOCALAPPDATA%\QuvonchRender\venv"
:dependencies
echo [2/5] GitHub CLI tekshirilmoqda...
where gh.exe >nul 2>&1 || goto no_gh
gh auth status --hostname github.com >nul 2>&1
if not errorlevel 1 goto python
echo GitHub hisobiga brauzer orqali kiring.
gh auth login --hostname github.com --web
if errorlevel 1 goto login_failed
:python
echo [3/5] Python muhiti tekshirilmoqda...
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
if defined QV_ROOT goto local_ffmpeg
where ffmpeg.exe >nul 2>&1 && goto run
:local_ffmpeg
"%P%" -c "import imageio_ffmpeg;imageio_ffmpeg.get_ffmpeg_exe()" >nul 2>&1
if not errorlevel 1 goto run
echo FFmpeg topilmadi. Mahalliy nusxasi tayyorlanmoqda...
"%P%" -m pip install --only-binary=:all: imageio-ffmpeg
if errorlevel 1 goto pip_failed
:run
echo [5/5] Agent ishga tushmoqda. Ulangach bu oynani ochiq qoldiring.
"%P%" -u agent.py
if errorlevel 1 goto agent_failed
exit /b 0
:wrong_drive
echo XATO 08 - ZIP faylini D:\QuvonchRender\Agent papkasiga to'liq chiqaring.
echo Shu papka ichidan Start.cmd ni oching.
goto failed
:disk_error
echo XATO 09 - D:\QuvonchRender papkasini yaratib bo'lmadi. D diskni tekshiring.
goto failed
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
echo XATO 06 - Paket yuklanmadi. Diskdagi joy, internet va yuqoridagi xabarni tekshiring.
goto failed
:agent_failed
echo XATO 07 - Agent to'xtadi. Yuqoridagi xabarni tekshiring.
:failed
echo Xato raqamini yuboring. Ulanish kodini yubormang.
pause
exit /b 1
