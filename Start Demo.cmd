@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
if exist "runtime\python.exe" (
    "runtime\python.exe" launch.py %*
) else (
    python launch.py %*
)
if errorlevel 1 pause
