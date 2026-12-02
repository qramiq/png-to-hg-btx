@echo off
setlocal
cd /d "%~dp0"

echo Installing/updating required packages...
py -m pip install --upgrade pillow pyinstaller
if errorlevel 1 (
  echo.
  echo Installation failed. Make sure Python 3.10+ is installed and the py launcher works.
  pause
  exit /b 1
)

echo Building PNG_to_HG_BTX.exe...
py -m PyInstaller --noconfirm --clean --onefile --windowed --name PNG_to_HG_BTX png_to_hg_btx.py
if errorlevel 1 (
  echo.
  echo Build failed.
  pause
  exit /b 1
)

echo.
echo Done. The executable is in:
dist\PNG_to_HG_BTX.exe
pause
