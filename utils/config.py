"""
Central configuration — all paths resolved from PROJECT_ROOT.
Every agent imports paths from here instead of using relative strings.
"""
from pathlib import Path

# Resolve project root (parent of utils/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Directory paths
INPUT_DIR   = PROJECT_ROOT / "input"
OUTPUT_DIR  = PROJECT_ROOT / "output"
TEMP_DIR    = PROJECT_ROOT / "temp"
SCRIPTS_DIR = PROJECT_ROOT / "scripts"
AUDIO_DIR   = PROJECT_ROOT / "audio"
MUSIC_DIR   = PROJECT_ROOT / "music"
LOGS_DIR    = PROJECT_ROOT / "logs"

# Ensure all output directories exist at import time
for d in [INPUT_DIR, OUTPUT_DIR, TEMP_DIR, SCRIPTS_DIR, AUDIO_DIR, MUSIC_DIR, LOGS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Video processing defaults
DEFAULT_GAME_TYPE   = "fps"
MIN_CLIP_DURATION   = 15   # seconds
MAX_CLIP_DURATION   = 30   # seconds
VERTICAL_WIDTH      = 1080
VERTICAL_HEIGHT     = 1920
WHISPER_MODEL_SIZE  = "base"

# Audio mix levels
ORIGINAL_AUDIO_VOL  = 0.15
VOICEOVER_VOL       = 1.0
BACKGROUND_MUSIC_VOL = 0.08

# FFmpeg encoding
FFMPEG_PRESET_FAST  = "fast"
FFMPEG_PRESET_FINAL = "slow"
FFMPEG_CRF          = "22"
FFMPEG_AUDIO_BITRATE = "192k"

# Supported input formats
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv"}
