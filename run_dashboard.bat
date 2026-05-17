@echo off
echo ===================================================
echo   AI CONTENT ENGINE - DASHBOARD
echo ===================================================

REM Set E drive paths
set PATH=E:\ffmpeg\bin;E:\Python312;E:\Python312\Scripts;%PATH%

REM Activate venv
call "E:\VIDEO AUTO\project\venv\Scripts\activate.bat"

echo Starting Dashboard...
echo Open your browser to: http://localhost:8000
echo.

uvicorn dashboard:app --host 0.0.0.0 --port 8000 --reload
pause
