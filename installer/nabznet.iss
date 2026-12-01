; ============================================================================
;  NabzNet installer (Inno Setup 6)          نصاب نبض‌نت
;  Built by .github/workflows/release.yml or build_installer.bat
;  Manual build:  ISCC.exe /DMyAppVersion=3.3.0 installer\nabznet.iss      (needs dist\NabzNet\ from PyInstaller --onedir)
;  Silent install:  NabzNet-Setup-3.3.0.exe /VERYSILENT /TASKS="autostart"
;  Silent uninstall: "C:\Program Files\NabzNet\unins000.exe" /VERYSILENT
; ============================================================================
#define MyAppName "NabzNet"
#define MyAppExe  "NabzNet.exe"
#define MyAppURL  "https://github.com/mehrdad2200/NabzNet"
#ifndef MyAppVersion
  #define MyAppVersion "3.3.0"
#endif

[Setup]
AppId={{1FBAF905-FC01-5228-AF7B-9142797870C6}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher=Mehrdad Azadegan
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
AppCopyright=Copyright (C) Mehrdad Azadegan - GPL-3.0-or-later
VersionInfoVersion={#MyAppVersion}.0
VersionInfoProductName={#MyAppName}
VersionInfoDescription={#MyAppName} Setup
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
MinVersion=10.0
OutputDir=..\dist
OutputBaseFilename=NabzNet-Setup-{#MyAppVersion}
SetupIconFile=..\nabznet\assets\nabznet.ico
UninstallDisplayIcon={app}\{#MyAppExe}
UninstallDisplayName={#MyAppName}
LicenseFile=..\LICENSE
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
CloseApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
TaskAutostart=Start NabzNet automatically when Windows starts (recommended)  |  اجرای خودکار نبض‌نت با روشن شدن ویندوز (پیشنهادی)
TaskGroup=Options  |  گزینه‌ها
StatusAutostart=Setting up automatic start...
AskCleanup=Remove the firewall rules NabzNet created and restore Windows Update (if you had blocked it)?%n%nChoose "No" to keep them (apps you blocked will stay blocked).%n%nقانون‌های فایروالی که نبض‌نت ساخته حذف شود و آپدیت ویندوز (اگر مسدود کرده بودید) به حالت عادی برگردد؟%n%nاگر «No» را بزنید برنامه‌های مسدودشده همچنان مسدود می‌مانند.
AskData=Also delete your NabzNet settings and usage statistics?%n%nآیا تنظیمات و آمار مصرف نبض‌نت هم پاک شود؟

[Tasks]
Name: "autostart"; Description: "{cm:TaskAutostart}"; GroupDescription: "{cm:TaskGroup}"
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:TaskGroup}"; Flags: unchecked

[Files]
Source: "..\dist\NabzNet\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"
Name: "{autoprograms}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExe}"; Tasks: desktopicon

[Run]
; create the same "start with Windows" scheduled task the app itself uses (runs elevated, no UAC prompt at logon)
Filename: "{app}\{#MyAppExe}"; Parameters: "--autostart on"; StatusMsg: "{cm:StatusAutostart}"; Flags: runhidden waituntilterminated; Tasks: autostart
Filename: "{app}\{#MyAppExe}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"

[Code]
procedure StopApp();
var
  rc: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM {#MyAppExe}', '', SW_HIDE, ewWaitUntilTerminated, rc);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  StopApp();          { upgrade in place: close the running tray app first }
  Result := '';
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  rc: Integer;
  exe: String;
begin
  if CurUninstallStep = usUninstall then
  begin
    StopApp();
    exe := ExpandConstant('{app}\{#MyAppExe}');
    Exec(exe, '--autostart off', '', SW_HIDE, ewWaitUntilTerminated, rc);
    if UninstallSilent or (MsgBox(ExpandConstant('{cm:AskCleanup}'), mbConfirmation, MB_YESNO) = IDYES) then
      Exec(exe, '--uninstall-cleanup', '', SW_HIDE, ewWaitUntilTerminated, rc);
  end;
  if CurUninstallStep = usPostUninstall then
  begin
    if not UninstallSilent then
      if MsgBox(ExpandConstant('{cm:AskData}'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
        DelTree(ExpandConstant('{userappdata}\NabzNet'), True, True, True);
  end;
end;
