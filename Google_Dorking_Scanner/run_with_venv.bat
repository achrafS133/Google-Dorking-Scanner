@echo off
REM Activate virtual environment and run the scanner

REM Check if the virtual environment exists
IF NOT EXIST "..\..venv\Scripts\activate.bat" (
    ECHO Virtual environment not found at "..\..venv\"
    ECHO Please create it first.
    pause
    exit /b
)

ECHO Activating virtual environment...
CALL "..\..venv\Scripts\activate.bat"

ECHO Starting Google Dorking Scanner Pro...
python main.py --gui
pause
