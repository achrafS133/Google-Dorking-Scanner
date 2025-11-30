@echo off
setlocal enabledelayedexpansion

REM Determine script directory
set SCRIPT_DIR=%~dp0

REM Try to activate venv relative to repo root: C:\Users\MSI\.venv or project-root\.venv
set VENV1=%SCRIPT_DIR%..\..\.venv\Scripts\activate.bat
set VENV2=%SCRIPT_DIR%\.venv\Scripts\activate.bat

if exist "%VENV1%" (
  echo Activating virtual environment: %VENV1%
  call "%VENV1%"
) else if exist "%VENV2%" (
  echo Activating virtual environment: %VENV2%
  call "%VENV2%"
) else (
  echo No virtual environment found. Proceeding with system Python.
)

REM Install/update dependencies if requested
if "%1"=="--install" (
  echo Installing dependencies from requirements.txt...
  pip install -r "%SCRIPT_DIR%requirements.txt"
  shift
)

REM Forward remaining args to main.py
echo Running: python "%SCRIPT_DIR%main.py" %*
python "%SCRIPT_DIR%main.py" %*

pause
