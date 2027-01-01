Unicode true
!include "MUI2.nsh"
Name "Der Gelbe Salon"
OutFile "dist/DerGelbeSalon-Setup.exe"
!define VERSION "1.0.2"
!define REGWEG "Software\Microsoft\Windows\CurrentVersion\Uninstall\DerGelbeSalon"
InstallDir "$LOCALAPPDATA\Programs\Der Gelbe Salon"
InstallDirRegKey HKCU "${REGWEG}" "InstallLocation"
RequestExecutionLevel user
SetCompressor /SOLID lzma
!define MUI_ICON "img/icon.ico"
!define MUI_UNICON "img/icon.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\Der Gelbe Salon.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Der Gelbe Salon jetzt starten"
!define MUI_FINISHPAGE_TEXT "Das Spiel ist installiert.$\r$\n$\r$\nZum Spielen nimmst du ab jetzt das Symbol „Der Gelbe Salon“ auf dem Desktop oder im Startmenü. Die Setup-Datei brauchst du nicht mehr."
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "German"
; Wer die Setup-Datei statt des Spielsymbols anklickt, soll nicht noch einmal installieren muessen.
Function .onInit
  IfSilent weiter
  IfFileExists "$INSTDIR\Der Gelbe Salon.exe" 0 weiter
  ReadRegStr $0 HKCU "${REGWEG}" "DisplayVersion"
  StrCmp $0 "${VERSION}" 0 weiter
  MessageBox MB_YESNOCANCEL|MB_ICONQUESTION "Der Gelbe Salon ist schon installiert.$\r$\n$\r$\nJa: jetzt spielen$\r$\nNein: noch einmal installieren (Spielstände bleiben erhalten)$\r$\n$\r$\nZum Spielen genügt künftig das Symbol „Der Gelbe Salon“ auf dem Desktop oder im Startmenü." IDYES spielen IDNO weiter
  Abort
 spielen:
  SetOutPath "$INSTDIR"
  Exec '"$INSTDIR\Der Gelbe Salon.exe"'
  Abort
 weiter:
FunctionEnd
Section "Spiel"
  SetOutPath "$INSTDIR"
  File /r "dist/win-unpacked/*.*"
  WriteUninstaller "$INSTDIR\Deinstallieren.exe"
  CreateShortcut "$DESKTOP\Der Gelbe Salon.lnk" "$INSTDIR\Der Gelbe Salon.exe"
  CreateDirectory "$SMPROGRAMS\Der Gelbe Salon"
  CreateShortcut "$SMPROGRAMS\Der Gelbe Salon\Der Gelbe Salon.lnk" "$INSTDIR\Der Gelbe Salon.exe"
  CreateShortcut "$SMPROGRAMS\Der Gelbe Salon\Deinstallieren.lnk" "$INSTDIR\Deinstallieren.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DerGelbeSalon" "DisplayName" "Der Gelbe Salon"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DerGelbeSalon" "UninstallString" '"$INSTDIR\Deinstallieren.exe"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DerGelbeSalon" "DisplayIcon" "$INSTDIR\Der Gelbe Salon.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DerGelbeSalon" "Publisher" "Maximilian Gödicke"
  WriteRegStr HKCU "${REGWEG}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${REGWEG}" "InstallLocation" "$INSTDIR"
SectionEnd
Section "Uninstall"
  RMDir /r "$INSTDIR"
  Delete "$DESKTOP\Der Gelbe Salon.lnk"
  RMDir /r "$SMPROGRAMS\Der Gelbe Salon"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DerGelbeSalon"
SectionEnd
