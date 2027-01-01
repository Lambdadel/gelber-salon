Unicode true
!include "MUI2.nsh"
Name "Der Gelbe Salon"
OutFile "dist/DerGelbeSalon-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Der Gelbe Salon"
RequestExecutionLevel user
SetCompressor /SOLID lzma
!define MUI_ICON "img/icon.ico"
!define MUI_UNICON "img/icon.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\Der Gelbe Salon.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Der Gelbe Salon jetzt starten"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "German"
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
SectionEnd
Section "Uninstall"
  RMDir /r "$INSTDIR"
  Delete "$DESKTOP\Der Gelbe Salon.lnk"
  RMDir /r "$SMPROGRAMS\Der Gelbe Salon"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DerGelbeSalon"
SectionEnd
