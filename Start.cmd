@echo off
setlocal
cd /d "%~dp0"
title GT7-AutoGrind
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" gt7.py
) else (
    py -3 gt7.py
)
pause
