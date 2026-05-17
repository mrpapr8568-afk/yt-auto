@echo off
echo ═══════════════════════════════════════════════════
echo   AI CONTENT ENGINE — SETUP SCRIPT
echo   Installing all dependencies to E: drive
echo ═══════════════════════════════════════════════════
echo.

REM Create a virtual environment on E: drive to avoid C: space issues
echo [1/4] Creating Python virtual environment on E: drive...
python -m venv "E:\VIDEO AUTO\project\venv"
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to create venv. Trying with --without-pip...
    python -m venv --without-pip "E:\VIDEO AUTO\project\venv"
)

REM Activate the virtual environment
echo [2/4] Activating virtual environment...
call "E:\VIDEO AUTO\project\venv\Scripts\activate.bat"

REM Upgrade pip
echo [3/4] Upgrading pip...
python -m pip install --upgrade pip

REM Install all dependencies
echo [4/4] Installing dependencies...
echo.
echo Installing openai-whisper...
pip install openai-whisper
echo.
echo Installing TTS (Coqui)...
pip install TTS
echo.
echo Installing pyttsx3...
pip install pyttsx3
echo.
echo Installing moviepy...
pip install moviepy
echo.
echo Installing opencv-python...
pip install opencv-python
echo.
echo Installing numpy...
pip install numpy
echo.
echo Installing requests...
pip install requests
echo.
echo Installing pydub...
pip install pydub
echo.
echo Installing gTTS...
pip install gTTS
echo.

REM Check ffmpeg
echo.
echo ═══════════════════════════════════════════════════
echo   Checking FFmpeg...
echo ═══════════════════════════════════════════════════
where ffmpeg >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ⚠️  FFmpeg NOT FOUND in PATH!
    echo.
    echo You need to install FFmpeg manually:
    echo   1. Download from: https://github.com/BtbN/FFmpeg-Builds/releases
    echo      ^(Get ffmpeg-master-latest-win64-gpl.zip^)
    echo   2. Extract to E:\ffmpeg
    echo   3. Add E:\ffmpeg\bin to your system PATH
    echo   4. Restart this terminal and run setup.bat again
    echo.
    echo Or run this PowerShell command as Admin:
    echo   winget install ffmpeg
    echo.
) else (
    echo ✅ FFmpeg found!
    ffmpeg -version 2>&1 | findstr "version"
)

echo.
echo ═══════════════════════════════════════════════════
echo   SETUP COMPLETE!
echo ═══════════════════════════════════════════════════
echo.
echo To run the pipeline:
echo   1. Activate venv:  call venv\Scripts\activate.bat
echo   2. Put a video in: input\
echo   3. Run:  python main.py --input input\your_video.mp4 --game fps
echo.
pause
