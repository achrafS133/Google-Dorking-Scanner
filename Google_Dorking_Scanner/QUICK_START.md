# Quick Start Guide - Google Dorking Scanner

## ⚠️ Important: Directory Navigation

Your project files are located at:
```
C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner
```

**You must navigate to this directory first!**

## Option 1: Using PowerShell (Recommended)

```powershell
# Navigate to the correct directory
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"

# Activate virtual environment (if you have one)
& "..\..venv\Scripts\Activate.ps1"

# Run the application
python main.py
```

## Option 2: Using Command Prompt

```cmd
# Navigate to the correct directory
cd "C:\Users\MSI\Desktop\Google Dorking Scanner\Google_Dorking_Scanner"

# Activate virtual environment (if you have one)
..\..venv\Scripts\activate.bat

# Run the application
python main.py
```

## Option 3: Quick Launch with Batch File

Simply double-click: `run_with_venv.bat` in the project folder

## Running the Scanner

### GUI Mode (Default)
```bash
python main.py
```

### CLI Mode
```bash
python main.py --target example.com
```

### With Proxies
```bash
python main.py --target example.com --proxy-file proxies.txt
```

### Test Installation
```bash
python test_imports.py
```

## About Python Kernels/Interpreters

If you want to use a different Python interpreter:

### Check available Python versions:
```powershell
where.exe python
```

### Use specific Python version:
```powershell
# Use Python 3.12 specifically
py -3.12 main.py

# Or specify full path
C:\Users\MSI\AppData\Local\Programs\Python\Python312\python.exe main.py
```

### Create a new virtual environment:
```powershell
# Create new venv in current directory
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt

# Run application
python main.py
```

## Troubleshooting

### "can't open file" error
- Make sure you're in the correct directory: `Google_Dorking_Scanner\Google_Dorking_Scanner`
- Use `pwd` (PowerShell) or `cd` (cmd) to check your current directory

### Virtual environment not working
- You may need to allow script execution:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```

### Import errors
- Install dependencies: `pip install -r requirements.txt`
- Make sure you're using the correct Python version (3.8+)
