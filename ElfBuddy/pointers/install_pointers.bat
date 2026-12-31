@echo off
rem ============================================================
rem  ElfBuddy - install the elf mouse pointers  (Windows 10 / 11)
rem  ElfBuddy - ตั้งเมาส์รูปน้องเอลฟ์
rem
rem  Copies the four cursor files to %LOCALAPPDATA%\ElfBuddy\pointers and
rem  points four cursor slots at them. It writes only
rem  HKCU\Control Panel\Cursors, which is your own account: no admin rights,
rem  no system files touched, and restore_pointers.bat puts it back.
rem ============================================================
setlocal
set "DST=%LOCALAPPDATA%\ElfBuddy\pointers"

if not exist "%DST%" mkdir "%DST%"
copy /y "%~dp0arrow.cur" "%DST%\" >nul
copy /y "%~dp0arrow.ani" "%DST%\" >nul
copy /y "%~dp0hand.cur"  "%DST%\" >nul
copy /y "%~dp0wait.ani"  "%DST%\" >nul

rem  Arrow = normal select      Hand = link select
rem  Wait  = busy               AppStart = working in background
reg add "HKCU\Control Panel\Cursors" /v Arrow    /t REG_EXPAND_SZ /d "%DST%\arrow.cur" /f
reg add "HKCU\Control Panel\Cursors" /v Hand     /t REG_EXPAND_SZ /d "%DST%\hand.cur"  /f
reg add "HKCU\Control Panel\Cursors" /v Wait     /t REG_EXPAND_SZ /d "%DST%\wait.ani"  /f
reg add "HKCU\Control Panel\Cursors" /v AppStart /t REG_EXPAND_SZ /d "%DST%\wait.ani"  /f
reg add "HKCU\Control Panel\Cursors" /v Scheme   /t REG_SZ        /d ""                /f

rem  ask the shell to re-read the cursor table
rundll32.exe user32.dll,UpdatePerUserSystemParameters 1, True

echo.
echo  Done / เสร็จแล้ว - if the pointer has not changed yet, sign out and back in
echo  (or run this file again). If a file is open in another program, close it first.
echo  Undo / ย้อนกลับ: run restore_pointers.bat in this same folder.
echo.
pause
