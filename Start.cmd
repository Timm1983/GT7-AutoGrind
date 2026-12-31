@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3 -m venv .venv
if not exist .venv\Scripts\python.exe goto error
.venv\Scripts\python.exe -c "import PIL.ImageGrab" 2>nul || .venv\Scripts\python.exe -m pip install "Pillow>=11,<14"
.venv\Scripts\python.exe gt7.py
pause
exit /b
:error
echo Bitte Python 3 mit py-Launcher installieren.
pause
