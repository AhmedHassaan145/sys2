@echo off
echo Starting EL ASLY SYSTEM...
"C:\Users\basan\AppData\Local\Programs\Python\Python314\python.exe" main.py
if errorlevel 1 (
    echo.
    echo Error starting application. Make sure Python and dependencies are installed.
    echo Run: pip install -r requirements.txt
    pause
)
