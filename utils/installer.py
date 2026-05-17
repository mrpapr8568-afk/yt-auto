import subprocess
import sys
import platform
import shutil
import os

def install(package):
    try:
        __import__(package.split("=")[0] if "==" in package else package.replace("-", "_"))
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", package], check=True)

def install_dependencies():
    packages = [
        "yt-dlp",
        "faster-whisper",
        "opencv-python",
        "numpy",
        "gTTS",
        "pydub",
        "schedule",
        "watchdog",
        "google-api-python-client",
        "google-auth-httplib2",
        "google-auth-oauthlib"
    ]
    for pkg in packages:
        # map package name to import name if necessary, though subprocess pip install works either way.
        # We will just run pip install if not present.
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", pkg], check=True)
        except subprocess.CalledProcessError:
            print(f"Failed to install {pkg}")

    if shutil.which("ffmpeg") is None:
        print("ffmpeg not found, installing...")
        sys_os = platform.system()
        if sys_os == "Windows":
            print("Please download ffmpeg from https://github.com/BtbN/FFmpeg-Builds/releases/latest and extract to C:/ffmpeg, then add to PATH.")
            # We can automate it, but a simple script for now:
            import urllib.request
            import zipfile
            url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
            zip_path = "ffmpeg.zip"
            urllib.request.urlretrieve(url, zip_path)
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall("C:/ffmpeg_temp")
            
            # move to C:/ffmpeg
            ffmpeg_dir = "C:/ffmpeg_temp/" + os.listdir("C:/ffmpeg_temp")[0] + "/bin"
            os.environ["PATH"] += os.pathsep + ffmpeg_dir
            print(f"Added {ffmpeg_dir} to PATH for this session.")
        elif sys_os == "Darwin":
            subprocess.run(["brew", "install", "ffmpeg"], check=True)
        elif sys_os == "Linux":
            subprocess.run(["sudo", "apt", "install", "ffmpeg", "-y"], check=True)

if __name__ == "__main__":
    install_dependencies()
