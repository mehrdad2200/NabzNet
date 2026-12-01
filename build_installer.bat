@echo off
rem Builds dist\NabzNet-Setup-<version>.exe (needs Python + Inno Setup 6: https://jrsoftware.org/isinfo.php)
call build_exe.bat nopause
if errorlevel 1 goto :fail
for /f %%v in ('python tools\get_version.py') do set VER=%%v
set ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe
if not exist "%ISCC%" set ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe
if not exist "%ISCC%" (
  echo Inno Setup 6 was not found. Install it from https://jrsoftware.org/isdl.php and run this file again.
  goto :fail
)
"%ISCC%" /DMyAppVersion=%VER% installer\nabznet.iss
if errorlevel 1 goto :fail
echo.
echo Installer: dist\NabzNet-Setup-%VER%.exe
pause
exit /b 0
:fail
echo Build failed.
pause
exit /b 1
