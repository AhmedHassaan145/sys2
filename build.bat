@echo off
echo ==============================================
echo    EL ASLY SYSTEM - Build Script
echo ==============================================

echo.
echo [1/4] Installing dependencies...
pip install -r requirements.txt

echo.
echo [2/4] Installing PyInstaller...
pip install pyinstaller

echo.
echo [3/4] Building executable...
pyinstaller --noconfirm ^
    --onedir ^
    --windowed ^
    --name "EL ASLY SYSTEM" ^
    --icon "logo.png" ^
    --add-data "logo.png;." ^
    --hidden-import "PyQt6.QtCore" ^
    --hidden-import "PyQt6.QtWidgets" ^
    --hidden-import "PyQt6.QtGui" ^
    main.py

echo.
echo [4/4] Setting up output folder...
if not exist "dist\EL ASLY SYSTEM\Backups" mkdir "dist\EL ASLY SYSTEM\Backups"
if not exist "dist\EL ASLY SYSTEM\exports" mkdir "dist\EL ASLY SYSTEM\exports"
if exist "logo.png" copy "logo.png" "dist\EL ASLY SYSTEM\logo.png"

echo.
echo ==============================================
echo    Build Complete!
echo    Output: dist\EL ASLY SYSTEM\EL ASLY SYSTEM.exe
echo ==============================================
pause
