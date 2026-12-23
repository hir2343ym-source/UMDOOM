@echo off
setlocal
cd /d "%~dp0"
title UMDOOM - ASH RELAY
py -3 -V >nul 2>&1
if errorlevel 1 goto python
py -3 -B -X utf8 runtime\console.py UMDOOM.umm
goto done
:python
python -V >nul 2>&1
if errorlevel 1 goto missing
python -B -X utf8 runtime\console.py UMDOOM.umm
:done
if errorlevel 1 pause
exit /b
:missing
echo Please install Python 3.10 or newer from https://www.python.org/downloads/
pause
