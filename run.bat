@echo off
setlocal
set "DIR=%~dp0"
where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py -3 "%DIR%iso_tool.py" %*
) else (
    where python >nul 2>nul
    if %ERRORLEVEL%==0 (
        python "%DIR%iso_tool.py" %*
    ) else (
        echo Se necesita Python 3.8 o superior.
        exit /b 1
    )
)
endlocal
