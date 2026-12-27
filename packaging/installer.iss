; Trình cài đặt Tamu-Handy (Inno Setup 6). Không gọi trực tiếp, dùng:  py packaging\build.py
;
; - Cài cho riêng người đang đăng nhập, không cần quyền admin. Cài đè để cập nhật, giữ nguyên thư mục Data.
; - Bộ cài không tự tải AI. Người dùng chọn thư mục, app tải vào đó ở lần mở đầu tiên (ai_files.py).
; - Gỡ cài đặt trả cài đặt của Handy về như cũ và hỏi có xoá AI đã tải không.
; - Cài im lặng: Setup.exe /SILENT [/DIR="D:\TamuHandy"] [/AIFOLDER="D:\AI"] [/LANG=en]
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#define AppExe "TamuHandy.exe"

[Setup]
AppId={{8B0E5C0E-6F0B-4C55-9D0B-3C1D3A7F5E21}
AppName=Tamu-Handy
AppVersion={#AppVersion}
AppVerName=Tamu-Handy {#AppVersion}
VersionInfoVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\Tamu-Handy
DisableDirPage=no
DisableProgramGroupPage=yes
DisableReadyPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\dist
OutputBaseFilename=Tamu-Handy-{#AppVersion}-Setup
SetupIconFile=..\tamu_handy.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName=Tamu-Handy
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
RestartApplications=no
LanguageDetectionMethod=none
ShowLanguageDialog=yes

[Languages]
Name: "vi"; MessagesFile: "Vietnamese.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
vi.TaskDesktop=Tạo shortcut trên Desktop
en.TaskDesktop=Create a desktop shortcut
vi.TaskAutostart=Tự mở Tamu-Handy khi bật máy
en.TaskAutostart=Start Tamu-Handy with Windows
vi.RunApp=Mở Tamu-Handy ngay
en.RunApp=Open Tamu-Handy now
vi.AITitle=AI dọn câu nói sai rồi sửa lại
en.AITitle=AI for slips of the tongue
vi.AINote=Phần này không bắt buộc. Lệnh nói và nút nổi vẫn dùng được khi không có AI.
en.AINote=This is optional. The floating button and voice commands work without it.
vi.AIAbout=Ví dụ bạn nói "họp thứ năm à không thứ sáu", AI sửa thành "họp thứ sáu". AI chạy ngay trên máy, nặng khoảng 2,8 GB và nên có card đồ hoạ còn trống khoảng 3 GB bộ nhớ.
en.AIAbout=For example, "meet on Thursday no wait Friday" becomes "meet on Friday". It runs on this computer, takes about 2.8 GB, and works best with a graphics card that has about 3 GB of free memory.
vi.AILater=Không tải lúc này (sau này tải trong mục Cài đặt… của app)
en.AILater=Not now (you can download it later in the app's Settings…)
vi.AINow=Tải AI vào thư mục tôi chọn, hoặc dùng AI tôi đã có
en.AINow=Download it to a folder I choose, or use one I already have
vi.FolderTitle=Chọn thư mục để AI
en.FolderTitle=Choose the AI folder
vi.FolderNote=Bạn muốn để AI ở đâu?
en.FolderNote=Where should the AI be kept?
vi.FolderAbout=App sẽ tải vào thư mục con "Tamu-Handy-AI" trong đó, ngay lần mở đầu tiên. Nếu thư mục đã có sẵn AI thì dùng luôn, không tải lại.
en.FolderAbout=The app downloads it to a "Tamu-Handy-AI" folder inside, the first time it opens. If the AI is already there, it is used as is.
vi.BadDrive=Không mở được ổ đĩa này. Bạn chọn thư mục khác nhé.
en.BadDrive=This drive cannot be opened. Please choose another folder.
vi.NoRoom=Ổ đĩa này không đủ chỗ: AI cần khoảng 3 GB trống. Bạn chọn ổ khác nhé.
en.NoRoom=Not enough space: the AI needs about 3 GB free. Please choose another drive.

[Tasks]
Name: "desktopicon"; Description: "{cm:TaskDesktop}"
Name: "autostart"; Description: "{cm:TaskAutostart}"; Flags: unchecked

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[UninstallDelete]
Type: filesandordirs; Name: "{app}\Data"

[Files]
Source: "..\build\pyi\TamuHandy\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE"; DestDir: "{app}"; DestName: "LICENSE.txt"; Flags: ignoreversion
Source: "..\THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\build\licenses\*"; DestDir: "{app}\licenses"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Tamu-Handy"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\Tamu-Handy"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Tamu-Handy"; ValueData: """{app}\{#AppExe}"""; Tasks: autostart

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:RunApp}"; Flags: nowait postinstall skipifsilent
; app tự cập nhật: cài im lặng xong thì mở lại app
Filename: "{app}\{#AppExe}"; Flags: nowait; Check: Relaunch

[Code]
const
  RunKey = 'Software\Microsoft\Windows\CurrentVersion\Run';
  AISize = 3000000000;

var
  AIPage: TInputOptionWizardPage;
  FolderPage: TInputDirWizardPage;

procedure InitializeWizard();
begin
  AIPage := CreateInputOptionPage(wpSelectDir, CustomMessage('AITitle'),
    CustomMessage('AINote'),
    CustomMessage('AIAbout'), True, False);
  AIPage.Add(CustomMessage('AILater'));
  AIPage.Add(CustomMessage('AINow'));
  AIPage.SelectedValueIndex := 0;
  FolderPage := CreateInputDirPage(AIPage.ID, CustomMessage('FolderTitle'), CustomMessage('FolderNote'),
    CustomMessage('FolderAbout'),
    False, '');
  FolderPage.Add('');
  FolderPage.Values[0] := ExpandConstant('{param:AIFOLDER}');
  if FolderPage.Values[0] <> '' then
    AIPage.SelectedValueIndex := 1;
end;

function ShouldSkipPage(PageID: Integer): Boolean;
var
  Updating: Boolean;
begin
  { cập nhật: giữ lựa chọn cũ, không hỏi lại }
  Updating := FileExists(AddBackslash(WizardDirValue) + 'Data\state.json');
  Result := ((PageID = AIPage.ID) and Updating) or
    ((PageID = FolderPage.ID) and (Updating or (AIPage.SelectedValueIndex = 0)));
end;

function HasAI(Folder: String): Boolean;
begin
  Result := FileExists(AddBackslash(Folder) + 'bin\llama-server.exe');
end;

function NextButtonClick(PageID: Integer): Boolean;
var
  Folder: String;
  Free, Total: Int64;
begin
  Result := True;
  if (PageID <> FolderPage.ID) or WizardSilent then
    Exit;
  Folder := FolderPage.Values[0];
  if HasAI(Folder) or HasAI(AddBackslash(Folder) + 'Tamu-Handy-AI') then
    Exit;
  if not GetSpaceOnDisk64(AddBackslash(ExtractFileDrive(Folder)), Free, Total) then
  begin
    MsgBox(CustomMessage('BadDrive'), mbError, MB_OK);
    Result := False;
  end
  else if Free < AISize then
  begin
    MsgBox(CustomMessage('NoRoom'), mbError, MB_OK);
    Result := False;
  end;
end;

function Relaunch(): Boolean;
begin
  Result := WizardSilent and (ExpandConstant('{param:RELAUNCH|0}') = '1');
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Code: Integer;
begin
  { cập nhật khi app đang chạy: bảo nó thoát đàng hoàng }
  if FileExists(ExpandConstant('{app}\{#AppExe}')) then
    Exec(ExpandConstant('{app}\{#AppExe}'), '--quit', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Result := '';
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  { cài lần đầu: để lại lựa chọn cho app đọc. Cập nhật thì giữ lựa chọn cũ }
  if (CurStep <> ssPostInstall) or FileExists(ExpandConstant('{app}\Data\state.json')) then
    Exit;
  ForceDirectories(ExpandConstant('{app}\Data'));
  SaveStringToFile(ExpandConstant('{app}\Data\language.txt'), Utf8Encode(ActiveLanguage), False);
  if (AIPage.SelectedValueIndex = 1) and (FolderPage.Values[0] <> '') then
    SaveStringToFile(ExpandConstant('{app}\Data\ai_folder.txt'), Utf8Encode(FolderPage.Values[0]), False);
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Code: Integer;
  Args, Value: String;
begin
  if CurUninstallStep = usUninstall then
  begin
    Args := '--uninstall';
    if UninstallSilent then
      Args := Args + ' --silent';
    Exec(ExpandConstant('{app}\{#AppExe}'), Args, '', SW_SHOW, ewWaitUntilTerminated, Code);
    { chỉ xoá mục tự mở nếu nó trỏ tới đúng bản đang gỡ }
    if RegQueryStringValue(HKCU, RunKey, 'Tamu-Handy', Value) and
       (CompareText(Value, '"' + ExpandConstant('{app}\{#AppExe}') + '"') = 0) then
      RegDeleteValue(HKCU, RunKey, 'Tamu-Handy');
  end;
end;
