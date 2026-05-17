import os
import glob
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from datetime import datetime

# Import our pipeline
from main import run_pipeline, run_batch
from utils.config import INPUT_DIR, OUTPUT_DIR, LOGS_DIR

app = FastAPI(title="Video Auto Engine Dashboard")

# Enable CORS for local dev if needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static dir exists
os.makedirs("static", exist_ok=True)

# Mount static files for HTML/JS/CSS
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/videos", StaticFiles(directory=str(OUTPUT_DIR)), name="videos")

@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.post("/api/upload")
async def upload_video(file: UploadFile = File(...)):
    file_location = INPUT_DIR / file.filename
    with open(file_location, "wb+") as file_object:
        file_object.write(file.file.read())
    return {"info": f"file '{file.filename}' saved at '{file_location}'"}

def process_batch_background(game_type: str):
    try:
        run_batch(game_type)
    except Exception as e:
        print(f"Error in background processing: {e}")

@app.post("/api/process")
async def process_videos(background_tasks: BackgroundTasks, game_type: str = "fps"):
    background_tasks.add_task(process_batch_background, game_type)
    return {"message": "Processing started in the background."}

@app.get("/api/status")
async def get_status():
    """Reads the latest log file to get the current status."""
    log_files = sorted(LOGS_DIR.glob("engine_*.log"), key=os.path.getmtime, reverse=True)
    if not log_files:
        return {"logs": [], "status": "idle"}
    
    latest_log = log_files[0]
    try:
        with open(latest_log, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Get last 50 lines
        recent_lines = lines[-50:]
        
        # Determine status
        status = "idle"
        current_step = 0
        
        # We should read the whole file to find the latest step reliably
        try:
            with open(latest_log, "r", encoding="utf-8") as f:
                full_content = f.read()
            
            if "PIPELINE START" in full_content and "BATCH COMPLETE" not in full_content and "PIPELINE COMPLETE" not in full_content[-500:]:
                status = "processing"
            elif "BATCH COMPLETE" in full_content or "PIPELINE COMPLETE" in full_content[-500:]:
                status = "completed"
                current_step = 6
                
            if status == "processing":
                if "[6/6] UPLOAD AGENT" in full_content: current_step = 6
                elif "[5/6] PACKAGING AGENT" in full_content: current_step = 5
                elif "[4/6] EDIT AGENT" in full_content: current_step = 4
                elif "[3/6] VOICE AGENT" in full_content: current_step = 3
                elif "[2/6] SCRIPT AGENT" in full_content: current_step = 2
                elif "[1/6] CLIP AGENT" in full_content: current_step = 1
        except Exception:
            pass

        return {"logs": [line.strip() for line in recent_lines], "status": status, "current_step": current_step}
    except Exception as e:
        return {"logs": [str(e)], "status": "error", "current_step": 0}

@app.get("/api/outputs")
async def get_outputs():
    outputs = []
    for f in OUTPUT_DIR.glob("*.mp4"):
        # Get metadata file if it exists
        meta_file = OUTPUT_DIR / f"{f.stem.replace('_final', '')}_metadata.txt"
        title = "No metadata found"
        if meta_file.exists():
             with open(meta_file, "r", encoding="utf-8") as mf:
                 for line in mf:
                     if line.startswith("TITLE:"):
                         # The title is usually the next line
                         pass
                     elif "💀" in line or "🔥" in line or "😤" in line or "⚡" in line or "🎯" in line or "🤯" in line or len(line.strip()) > 5:
                         title = line.strip()
                         break
                         
        outputs.append({
            "filename": f.name,
            "url": f"/videos/{f.name}",
            "size": round(f.stat().st_size / (1024 * 1024), 2),
            "created": datetime.fromtimestamp(f.stat().st_ctime).strftime("%Y-%m-%d %H:%M:%S")
        })
    return sorted(outputs, key=lambda x: x["created"], reverse=True)

if __name__ == "__main__":
    uvicorn.run("dashboard:app", host="0.0.0.0", port=8000, reload=True)
