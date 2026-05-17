import schedule
import time
import json
import os
import shutil
import logging
from main import run_pipeline

def setup_scheduler_logger():
    logger = logging.getLogger("scheduler")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    os.makedirs("logs", exist_ok=True)
    fh = logging.FileHandler("logs/scheduler.log", encoding="utf-8")
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    # console
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(formatter)
    logger.addHandler(ch)
    return logger

log = setup_scheduler_logger()

def job():
    log.info("Scheduler waking up... scanning input/")
    input_dir = "input"
    processed_dir = os.path.join(input_dir, "processed")
    os.makedirs(processed_dir, exist_ok=True)
    
    for filename in os.listdir(input_dir):
        if filename.lower().endswith(".mp4"):
            filepath = os.path.join(input_dir, filename)
            if os.path.isfile(filepath):
                log.info(f"Processing found video: {filename}")
                try:
                    run_pipeline(filepath)
                    dest = os.path.join(processed_dir, filename)
                    shutil.move(filepath, dest)
                    log.info(f"Moved {filename} to processed folder.")
                except Exception as e:
                    log.error(f"Pipeline failed for {filename}: {e}")
    log.info("Scan complete. Going back to sleep.")

if __name__ == "__main__":
    try:
        with open("config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        interval = config.get("interval_hours", 6)
    except Exception as e:
        log.warning(f"Failed to read config.json, defaulting to 6 hours: {e}")
        interval = 6
        
    schedule.every(interval).hours.do(job)
    
    log.info(f"Scheduler started. Running every {interval} hours.")
    # Run once immediately on startup
    job()
    
    while True:
        schedule.run_pending()
        time.sleep(60)
