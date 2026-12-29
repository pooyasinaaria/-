@echo off
setlocal
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe"
if exist "%PY%" (
  "%PY%" -X utf8 server.py %*
) else (
  py -3 -X utf8 server.py %*
)
if errorlevel 1 pause
