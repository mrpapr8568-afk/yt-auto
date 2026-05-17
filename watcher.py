import time
import os
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from main import run_pipeline
from utils.logger import setup_logger

log = setup_logger("watcher")

class VideoHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        if event.src_path.lower().endswith(".mp4"):
            log.info(f"New video detected: {event.src_path}")
            # Wait a moment to ensure file is fully written
            time.sleep(2)
            try:
                run_pipeline(event.src_path)
                
                # Move to processed
                os.makedirs("input/processed", exist_ok=True)
                filename = os.path.basename(event.src_path)
                dest = os.path.join("input/processed", filename)
                shutil.move(event.src_path, dest)
                log.info(f"Moved {filename} to processed folder.")
            except Exception as e:
                log.error(f"Pipeline failed for {event.src_path}: {e}")

if __name__ == "__main__":
    path = "input"
    os.makedirs(path, exist_ok=True)
    os.makedirs(os.path.join(path, "processed"), exist_ok=True)
    
    event_handler = VideoHandler()
    observer = Observer()
    observer.schedule(event_handler, path, recursive=False)
    observer.start()
    
    print("System online — drop footage into input/ to begin")
    log.info("Watcher started. Monitoring input/ folder.")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
