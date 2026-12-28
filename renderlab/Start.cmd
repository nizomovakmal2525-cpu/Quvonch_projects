@echo off
cd /d "%~dp0"
if not exist gravity.py goto missing
where gh >nul 2>&1 || goto missing
where ffmpeg >nul 2>&1 || goto missing
gh auth status >nul 2>&1 || gh auth login --web || goto missing
if not exist .venv\Scripts\python.exe py -3 -m venv .venv || goto missing
.venv\Scripts\python.exe -m pip install "cryptography>=43" || goto missing
.venv\Scripts\python.exe agent.py
pause
exit /b
:missing
echo ZIP faylni to'liq chiqaring. Python, GitHub CLI va FFmpeg kerak.
pause
