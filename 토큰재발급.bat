@echo off
chcp 65001 > nul
title PIONA KIS Token Refresh

echo ==========================================================
echo   PIONA KIS Token Re-issue Start
echo ==========================================================
echo.

REM 1) Move to working directory
cd /d D:\piona_trader
echo Current path: %cd%
echo.

REM 2) Clear environment variables (batch version only)
set KIS_APP_KEY=
set KIS_APP_SECRET=
set KIS_MODE=
echo Environment variables cleared.
echo.

REM 3) Set python interpreter in venv
set PYTHON_EXE=D:\piona_trader\.venv\Scripts\python.exe
echo Using python: %PYTHON_EXE%
echo.

REM 4) Run token request
echo Running token request...
"%PYTHON_EXE%" kis_token_test.py
echo.

echo ==========================================================
echo   Token refresh completed
echo   Saved: D:\piona_trader\access_token.json
echo ==========================================================
echo.

pause
