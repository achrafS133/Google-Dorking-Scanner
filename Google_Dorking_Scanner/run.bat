@echo off

REM Check if venv exists and suggest using it
IF EXIST "..\..venv\Scripts\activate.bat" (
    ECHO A virtual environment seems to exist.
    ECHO It is recommended to use run_with_venv.bat to ensure all dependencies are met.
)

echo Starting Google Dorking Scanner Pro...
python main.py --gui
pause
