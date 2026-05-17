@echo off
echo ===================================================
echo   AI CONTENT ENGINE
echo ===================================================

REM Set E drive paths
set PATH=E:\ffmpeg\bin;E:\Python312;E:\Python312\Scripts;%PATH%

REM Activate venv
call "E:\VIDEO AUTO\project\venv\Scripts\activate.bat"

REM Check for input argument
if "%~1"=="" (
    if "%~2"=="batch" goto BATCH
    echo.
    echo Usage:
    echo   run.bat [video_file] [game_type]
    echo   run.bat --batch [game_type]
    echo.
    echo Examples:
    echo   run.bat input\gameplay.mp4
    echo   run.bat input\gameplay.mp4 fps
    echo   run.bat --batch
    echo.
    echo Available videos in input\:
    dir /b input\*.mp4 input\*.mkv input\*.avi 2>nul
    echo.
    pause
    exit /b
)

if "%~1"=="--batch" goto BATCH

set GAME_TYPE=fps
if not "%~2"=="" set GAME_TYPE=%~2

echo Running pipeline on: %~1 (game type: %GAME_TYPE%)
echo.
python main.py --input "%~1" --game %GAME_TYPE%
goto DONE

:BATCH
set GAME_TYPE=fps
if not "%~2"=="" set GAME_TYPE=%~2
echo Running batch mode (game type: %GAME_TYPE%)
echo.
python main.py --batch --game %GAME_TYPE%

:DONE
echo.
echo ===================================================
echo   DONE! Check the output\ folder for results.
echo ===================================================
pause
