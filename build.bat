@echo off
echo Building Privacy Guardian executable...
cd /d "%~dp0"
python -m PyInstaller --noconfirm --windowed --name "PrivacyGuardian" ^

  --add-data "assets;assets" ^
  --hidden-import "PyQt6" ^
  --hidden-import "cryptography" ^
  --hidden-import "psutil" ^
  main.py
echo.
echo Build complete! Check the dist\ folder.
pause