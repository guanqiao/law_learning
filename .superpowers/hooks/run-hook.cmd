@echo off
REM Run hook script for superpowers on Windows
setlocal

set HOOK_NAME=%1
set SCRIPT_DIR=%~dp0

if "%HOOK_NAME%"=="session-start" (
    call "%SCRIPT_DIR%session-start
) else (
    echo Unknown hook: %HOOK_NAME%
    exit /b 1
)

endlocal
