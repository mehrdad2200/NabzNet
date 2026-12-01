@echo off
rem Builds the NabzNet application folder with PyInstaller (one-dir, UAC admin manifest, app icon).
rem Output: dist\NabzNet\NabzNet.exe     Use build_installer.bat to also create the Setup installer.
rem Pass "nopause" as the first argument for CI / scripts.
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --onedir --windowed --name NabzNet --uac-admin ^
  --icon "nabznet\assets\nabznet.ico" ^
  --add-data "nabznet\assets;nabznet\assets" --add-data "nabznet\web\static;nabznet\web\static" ^
  --collect-submodules nabznet --collect-all pydivert --hidden-import pydivert run_nabznet.pyw
if errorlevel 1 exit /b 1
echo.
echo Output: dist\NabzNet\NabzNet.exe
if /i not "%~1"=="nopause" pause
