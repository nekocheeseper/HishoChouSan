@echo off
cd /d "%~dp0"

:start
"%LOCALAPPDATA%\Programs\Python\Python313\python.exe" run.py
rem 42 = RESTART_CODE in _src/app/main.py
if %errorlevel%==42 goto start
pause
