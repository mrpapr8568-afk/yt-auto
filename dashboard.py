from flask import Flask, render_template_string, request, redirect
import json, os, subprocess, sys
from pathlib import Path

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>YT Auto Engine</title>
<style>
body{background:#0d0d0d;color:#fff;font-family:Arial;padding:20px}
h1{color:#ff4444}
h2{color:#ff8888}
.card{background:#1a1a1a;padding:15px;margin:10px 0;border-radius:8px}
input,select{background:#222;color:#fff;border:1px solid #444;padding:8px;width:100%;margin:5px 0;border-radius:4px}
button{background:#ff4444;color:#fff;border:none;padding:10px 20px;border-radius:4px;cursor:pointer;margin:5px}
button:hover{background:#cc0000}
.log{font-family:monospace;font-size:12px;background:#111;padding:10px;height:200px;overflow-y:auto;white-space:pre-wrap}
.video-item{padding:8px;border-bottom:1px solid #333}
</style>
</head>
<body>
<h1>🚀 YT Auto Engine</h1>

<div class="card">
<h2>⚙️ Config</h2>
<form method="POST" action="/save_config">
  <label>Niche/Game:</label>
  <input name="niche" value="{{ config.get('niche','gaming') }}">
  <label>Game Type:</label>
  <select name="game_type">
    <option value="fps" {{ 'selected' if config.get('game_type')=='fps' }}>FPS</option>
    <option value="general" {{ 'selected' if config.get('game_type')=='general' }}>General</option>
  </select>
  <label>Schedule (hours between runs):</label>
  <input name="interval_hours" type="number" value="{{ config.get('interval_hours',6) }}">
  <label>YouTube Auto Upload:</label>
  <select name="youtube_upload">
    <option value="false" {{ 'selected' if not config.get('youtube_upload') }}>Off</option>
    <option value="true" {{ 'selected' if config.get('youtube_upload') }}>On</option>
  </select>
  <button type="submit">💾 Save Config</button>
</form>
</div>

<div class="card">
<h2>▶️ Run Pipeline</h2>
<form method="POST" action="/run">
  <label>Video filename (must be in input/ folder):</label>
  <input name="filename" placeholder="gameplay.mp4">
  <button type="submit">🚀 Run Now</button>
</form>
<form method="POST" action="/run_batch">
  <button type="submit">📦 Run Batch (all files in input/)</button>
</form>
</div>

<div class="card">
<h2>📹 Output Videos</h2>
{% for v in videos %}
<div class="video-item">{{ v }}</div>
{% else %}
<p>No videos yet. Run the pipeline first.</p>
{% endfor %}
</div>

<div class="card">
<h2>📋 Recent Logs</h2>
<div class="log">{{ logs }}</div>
</div>

</body>
</html>
"""

def load_config():
    with open("config.json", "r") as f:
        return json.load(f)

def get_recent_logs():
    log_files = sorted(Path("logs").glob("*.log"), key=os.path.getmtime, reverse=True)
    if not log_files:
        return "No logs yet."
    with open(log_files[0], "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    return "".join(lines[-30:])

@app.route("/")
def index():
    config = load_config()
    videos = [f.name for f in sorted(Path("output").glob("*_final.mp4"), key=os.path.getmtime, reverse=True)]
    logs = get_recent_logs()
    return render_template_string(HTML, config=config, videos=videos, logs=logs)

@app.route("/save_config", methods=["POST"])
def save_config_route():
    config = load_config()
    config["niche"] = request.form.get("niche", "gaming")
    config["game_type"] = request.form.get("game_type", "fps")
    config["interval_hours"] = int(request.form.get("interval_hours", 6))
    config["youtube_upload"] = request.form.get("youtube_upload") == "true"
    with open("config.json", "w") as f:
        json.dump(config, f, indent=2)
    return redirect("/")

@app.route("/run", methods=["POST"])
def run_pipeline():
    filename = request.form.get("filename", "")
    if filename:
        subprocess.Popen([sys.executable, "main.py", "--input", f"input/{filename}"])
    return redirect("/")

@app.route("/run_batch", methods=["POST"])
def run_batch():
    subprocess.Popen([sys.executable, "main.py", "--batch"])
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=False, port=5000)
