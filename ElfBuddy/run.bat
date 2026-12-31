@echo off
rem ElfBuddy launcher -- the double-click entry point, the way CursorBuddy.exe is.
cd /d "%~dp0"
if exist ElfBuddy.exe (
    ElfBuddy.exe %*
    exit /b %errorlevel%
)
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 ElfBuddy.py %*
) else (
    python ElfBuddy.py %*
)
