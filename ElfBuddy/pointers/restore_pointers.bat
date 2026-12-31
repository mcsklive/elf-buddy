@echo off
rem ============================================================
rem  ElfBuddy - put the normal Windows pointers back
rem  ElfBuddy - คืนค่าเมาส์เป็นแบบเดิมของ Windows
rem
rem  Deletes only what install_pointers.bat added under
rem  HKCU\Control Panel\Cursors (Arrow, Hand, Wait, AppStart, Scheme).
rem  With those gone Windows falls back to its own cursors.
rem  Nothing else is changed and nothing is deleted from Windows.
rem ============================================================
setlocal
reg delete "HKCU\Control Panel\Cursors" /v Arrow    /f
reg delete "HKCU\Control Panel\Cursors" /v Hand     /f
reg delete "HKCU\Control Panel\Cursors" /v Wait     /f
reg delete "HKCU\Control Panel\Cursors" /v AppStart /f
reg delete "HKCU\Control Panel\Cursors" /v Scheme   /f
rundll32.exe user32.dll,UpdatePerUserSystemParameters 1, True

echo.
echo  Restored / คืนค่าแล้ว
echo  Sign out and back in if the pointer has not changed yet.
echo  Belt and braces: Settings - Bluetooth and devices - Mouse - Additional mouse
echo  settings - Pointers tab - scheme "Windows Default" - Apply.
echo.
echo  The elf cursor files are still in %LOCALAPPDATA%\ElfBuddy\pointers
echo  and you can delete that folder whenever you like.
echo.
pause
