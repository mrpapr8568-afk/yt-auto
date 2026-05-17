import os
from datetime import datetime
from pathlib import Path
from utils.logger import setup_logger

log = setup_logger("knowledge_writer")

def write_knowledge_entry(run_id: str, metadata: dict, config: dict):
    date = datetime.now().strftime("%Y-%m-%d %H:%M")
    title = metadata.get("title", "Unknown")
    hook = metadata.get("hook", "")
    hashtags = metadata.get("hashtags", "")
    video_file = metadata.get("metadata_file", "").replace("_metadata.txt", "_final.mp4")

    content = f"""# {title}

Date: {date}
Run ID: {run_id}
Hook: {hook}
Video: {video_file}

## Hashtags
{hashtags}

## Performance (fill after posting)
Views:
Likes:
Watch Time %:
Hook Strength (1-10):
Should Repeat: YES / NO

## What Worked
-

## What Failed
-

## Notes
-
"""

    os.makedirs("knowledge", exist_ok=True)
    local_path = f"knowledge/{run_id}.md"
    with open(local_path, "w", encoding="utf-8") as f:
        f.write(content)
    log.info(f"Knowledge entry saved: {local_path}")

    vault_path = config.get("obsidian_vault_path", "").strip()
    if vault_path:
        analytics_dir = Path(vault_path) / "08_ANALYTICS" / "videos"
        analytics_dir.mkdir(parents=True, exist_ok=True)
        obsidian_path = analytics_dir / f"{run_id}.md"
        with open(obsidian_path, "w", encoding="utf-8") as f:
            f.write(content)
        log.info(f"Obsidian entry saved: {obsidian_path}")

        hook_lib = Path(vault_path) / "03_HOOKS" / "hook-library.md"
        if hook_lib.exists() and hook:
            with open(hook_lib, "a", encoding="utf-8") as f:
                f.write(f"\n- {hook}  <!-- auto-added {date} -->")
            log.info("Hook appended to Obsidian hook library")
