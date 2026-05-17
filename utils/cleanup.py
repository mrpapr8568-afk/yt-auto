import os
import shutil
import time
from pathlib import Path
import logging

def setup_cleanup_logger():
    logger = logging.getLogger("cleanup")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    os.makedirs("logs", exist_ok=True)
    fh = logging.FileHandler("logs/cleanup.log", encoding="utf-8")
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    return logger

log = setup_cleanup_logger()

def cleanup_run(run_id: str):
    log.info(f"Starting cleanup for run_id: {run_id}")
    
    # 1. Move all temp/ files to archive/{run_id}/
    archive_dir = Path(f"archive/{run_id}")
    temp_dir = Path("temp")
    
    if temp_dir.exists():
        archive_dir.mkdir(parents=True, exist_ok=True)
        for item in temp_dir.iterdir():
            if item.is_file() and run_id in item.name:
                dest = archive_dir / item.name
                try:
                    shutil.move(str(item), str(dest))
                    log.info(f"Archived {item.name}")
                except Exception as e:
                    log.error(f"Failed to move {item.name}: {e}")

    # 2. Delete .srt files older than 7 days from archive (if any exist there)
    # The prompt actually says "Delete .srt files older than 7 days", typically in archive or temp
    now = time.time()
    archive_root = Path("archive")
    if archive_root.exists():
        for root, dirs, files in os.walk(str(archive_root)):
            for file in files:
                if file.endswith(".srt"):
                    filepath = Path(root) / file
                    try:
                        file_age_days = (now - filepath.stat().st_mtime) / (24 * 3600)
                        if file_age_days > 7:
                            filepath.unlink()
                            log.info(f"Deleted old subtitle file: {filepath}")
                    except Exception as e:
                        log.error(f"Error checking/deleting {filepath}: {e}")

    log.info(f"Cleanup finished for run_id: {run_id}")

if __name__ == "__main__":
    # Test cleanup
    cleanup_run("test")
