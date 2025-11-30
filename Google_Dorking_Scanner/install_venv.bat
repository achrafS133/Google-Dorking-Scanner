@echo off
ECHO Activating virtual environment...
CALL "..\..\.venv\Scripts\activate.bat"
ECHO Installing dependencies...
pip install -r requirements.txt
ECHO Installation complete.
pause
