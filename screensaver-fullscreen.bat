@echo off
rem Terminal screensaver - full screen. Put this file next to screensaver.py.
rem Extra options are passed on, e.g.:  screensaver-fullscreen.bat --scene sea --stay
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

where wt >nul 2>nul
if %errorlevel%==0 (
    start "" wt --fullscreen -d "%~dp0." %PY% screensaver.py %*
    exit /b
)

rem No Windows Terminal: open a maximized console window (Alt+Enter = full screen)
start "Screensaver" /max %PY% screensaver.py %*
