@echo off
setlocal

set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo [ERROR] Python virtual environment was not found.
  echo Run the installation steps in README.md first.
  pause
  exit /b 1
)

"%PYTHON%" "%~dp0serve_report.py" %*
if errorlevel 1 pause

endlocal
