import subprocess
import sys
import os

# Fix Windows console encoding
os.environ["PYTHONIOENCODING"] = "utf-8"

def test():
    print("\n" + "="*50)
    print("HELLO FROM THE VIDEO AUTO ENGINE")
    print("="*50)
    
    print(f"\n[1] Python Version: {sys.version}")
    print(f"    Python Location: {sys.executable}")
    
    # Check FFmpeg
    print("\n[2] Checking FFmpeg Path...")
    try:
        result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"  [OK] FFmpeg found: {version_line}")
        else:
            print("  [FAIL] FFmpeg found but returned error code.")
    except FileNotFoundError:
        print("  [FAIL] FFmpeg NOT found in PATH.")

    # Check dependencies
    print("\n[3] Checking Core Dependencies...")
    deps = {
        "cv2": "opencv-python",
        "whisper": "openai-whisper",
        "moviepy": "moviepy",
        "gtts": "gTTS",
        "pydub": "pydub",
        "numpy": "numpy",
        "pyttsx3": "pyttsx3",
        "requests": "requests",
    }
    all_ok = True
    for module, name in deps.items():
        try:
            __import__(module)
            print(f"  [OK]   {name:20}")
        except ImportError:
            print(f"  [FAIL] {name:20} - NOT INSTALLED")
            all_ok = False

    print("\n" + "="*50)
    if all_ok:
        print("ALL CHECKS PASSED - ENGINE READY")
    else:
        print("SOME CHECKS FAILED - SEE ABOVE")
    print("="*50 + "\n")

if __name__ == "__main__":
    test()
