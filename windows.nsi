Unicode True
Name "Shuye OCR"
OutFile "dist\Shuye-OCR-1.1.0-Windows-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\Shuye OCR"
RequestExecutionLevel user
SetCompressor /SOLID lzma
AutoCloseWindow true
Page instfiles
UninstPage uninstConfirm
UninstAutoCloseWindow true
Page instfiles
Section
  SetOutPath "$INSTDIR"
  File /r "build\payload\*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortCut "$DESKTOP\Shuye OCR.lnk" "$INSTDIR\python\pythonw.exe" '-I "$INSTDIR\desktop.py"'
  CreateShortCut "$SMPROGRAMS\Shuye OCR.lnk" "$INSTDIR\python\pythonw.exe" '-I "$INSTDIR\desktop.py"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ShuyeOCR" "DisplayName" "Shuye OCR"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ShuyeOCR" "DisplayVersion" "1.1.0"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ShuyeOCR" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  IfSilent skipLaunch
  Exec '"$INSTDIR\python\pythonw.exe" -I "$INSTDIR\desktop.py"'
  skipLaunch:
SectionEnd
Section "Uninstall"
  Delete "$DESKTOP\Shuye OCR.lnk"
  Delete "$SMPROGRAMS\Shuye OCR.lnk"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\ShuyeOCR"
  RMDir /r "$INSTDIR\python"
  !include "build\remove.nsh"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
SectionEnd
