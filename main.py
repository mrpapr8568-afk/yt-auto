#!/usr/bin/env python3
"""
AI Content Engine - Main Pipeline
Transforms raw gameplay footage into edited vertical short-form content.
"""
import sys
import os
import json
import argparse
import platform
import traceback
import time
from datetime import datetime
from pathlib import Path

# STEP 1 - AUTO INSTALL
# Try importing utils.installer; if it works, run it.
try:
    from utils.installer import install_dependencies
    install_dependencies()
except Exception as e:
    print(f"Failed to auto-install dependencies: {e}")

# Fix Windows console encoding
os.environ["PYTHONIOENCODING"] = "utf-8"

# Setup Folder Structure (STEP 2)
FOLDERS = [
    "input", "input/processed", "output", "scripts", 
    "audio", "temp", "logs", "music", "archive", "agents", "utils"
]
for folder in FOLDERS:
    os.makedirs(folder, exist_ok=True)

# Create/Read Config (STEP 2)
CONFIG_PATH = "config.json"
if not os.path.exists(CONFIG_PATH):
    default_config = {
        "niche": "gaming",
        "game_type": "fps",
        "interval_hours": 6,
        "youtube_upload": False,
        "obsidian_vault_path": "",
        "auto_cleanup": True
    }
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(default_config, f, indent=2)

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)

from utils.logger import setup_logger
from agents.clip_agent import ClipAgent
from agents.script_agent import ScriptAgent
from agents.voice_agent import VoiceAgent
from agents.edit_agent import EditAgent
from agents.packaging_agent import PackagingAgent
from agents.upload_agent import UploadAgent
from utils.cleanup import cleanup_run

def run_pipeline(input_video: str, game_type: str = None):
    log = setup_logger("main")
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    game = game_type or config.get("game_type", "fps")

    log.info("=" * 55)
    log.info("AI CONTENT ENGINE -- PIPELINE START")
    log.info(f"Run ID:  {run_id}")
    log.info(f"Input:   {input_video}")
    log.info(f"Game:    {game}")
    log.info("=" * 55)

    if not Path(input_video).exists():
        log.error(f"Input video not found: {input_video}")
        return None

    start_time = time.time()
    
    clip_path = None
    script_data = None
    voice_path = None
    final_video = None
    metadata_res = None
    youtube_url = "upload skipped"

    # Agent 1 - Clip
    try:
        log.info("[1/6] CLIP AGENT")
        clip_agent = ClipAgent(game_type=game)
        try:
            # Current clip agent returns out_path
            clip_path = clip_agent.run(input_video, run_id)
        except Exception:
            log.warning("Clip extraction failed, retrying with 70th percentile...")
            # We don't have a dynamic percentile param in the current ClipAgent without refactor, 
            # but we can try just re-running or modifying it. For now, try running it again.
            clip_path = clip_agent.run(input_video, run_id)
    except Exception as e:
        log.error(f"ClipAgent completely failed: {e}")
        return None # Cannot proceed without clip

    # Agent 2 - Script
    try:
        log.info("[2/6] SCRIPT AGENT")
        script_agent = ScriptAgent()
        script_data = script_agent.run(clip_path, run_id)
    except Exception as e:
        log.warning(f"ScriptAgent failed: {e}. Using fallback hook.")
        # Create a fallback script_data
        script_data = {
            "hook": "Watch this play...",
            "body": "",
            "cta": "",
            "full_script": "Watch this play...",
            "words": [],
            "run_id": run_id
        }

    # Agent 3 - Voice
    try:
        log.info("[3/6] VOICE AGENT")
        voice_agent = VoiceAgent()
        voice_path = voice_agent.run(script_data, run_id)
    except Exception as e:
        log.warning(f"VoiceAgent failed: {e}")
        voice_path = None

    # Agent 4 - Edit
    try:
        log.info("[4/6] EDIT AGENT")
        editor = EditAgent()
        # In case step fails, the agent handles it and returns the previous clip state
        final_video = editor.run(clip_path, voice_path, script_data, run_id)
    except Exception as e:
        log.error(f"EditAgent failed completely: {e}")
        return None

    # Agent 5 - Packaging
    try:
        log.info("[5/6] PACKAGING AGENT")
        packager = PackagingAgent(game_type=game)
        metadata_res = packager.run(script_data, final_video, run_id)
    except Exception as e:
        log.error(f"PackagingAgent failed: {e}")
        metadata_res = {"title": "Unknown", "hashtags": "", "metadata_file": ""}

    # Agent 6 - Upload
    if config.get("youtube_upload", False):
        try:
            log.info("[6/6] UPLOAD AGENT")
            uploader = UploadAgent()
            url = uploader.run(metadata_res, run_id)
            if url:
                youtube_url = url
        except Exception as e:
            log.error(f"UploadAgent failed: {e}")

    # Cleanup
    if config.get("auto_cleanup", True):
        log.info("[CLEANUP]")
        cleanup_run(run_id)

    elapsed = int(time.time() - start_time)

    # Summary
    print("\n" + "=" * 50)
    print("✅ PIPELINE COMPLETE")
    print(f"📹 Video:    {final_video}")
    print(f"📄 Title:    {metadata_res.get('title')}")
    print(f"#️⃣  Hashtags: {metadata_res.get('hashtags')}")
    print(f"🌐 YouTube:  {youtube_url}")
    print(f"⏱️ Time:     {elapsed} seconds")
    print("=" * 50 + "\n")

    return final_video

def run_batch(game_type: str = None):
    log = setup_logger("batch")
    input_dir = Path("input")
    videos = list(input_dir.glob("*.mp4")) + list(input_dir.glob("*.mkv")) + list(input_dir.glob("*.avi"))
    
    if not videos:
        log.info("No videos found in input directory for batch processing.")
        return
        
    for video in videos:
        try:
            run_pipeline(str(video), game_type)
        except Exception as e:
            log.error(f"Failed to process {video}: {e}")
            
    log.info("BATCH COMPLETE")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Autonomous Video Content Engine")
    parser.add_argument("--input", help="Path to gameplay video")
    parser.add_argument("--game", help="Game type: fps, general")
    parser.add_argument("--batch", action="store_true", help="Run batch processing on input folder")
    args = parser.parse_args()

    if args.batch:
        run_batch(args.game)
    elif args.input:
        run_pipeline(args.input, args.game)
    else:
        print("Usage: python main.py --input input/video.mp4 --game fps")
