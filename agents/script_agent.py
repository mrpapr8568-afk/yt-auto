import json
import random
from faster_whisper import WhisperModel
from pathlib import Path
from utils.logger import setup_logger
import os

log = setup_logger("script_agent")

HOOK_TEMPLATES = [
    "You won't believe what happened next...",
    "This is why they're scared of me...",
    "No one saw this coming...",
    "This clip broke the lobby...",
    "They had no idea what was about to happen...",
    "Watch this play until the end...",
    "I can't believe I pulled this off...",
    "They thought they had me...",
    "This is the craziest moment ever...",
    "Wait for it..."
]

class ScriptAgent:
    def __init__(self, model_size="base"):
        log.info(f"Loading faster-whisper model: {model_size}")
        # Note: Set compute_type="int8" or "float16" for CPU/GPU efficiency.
        self.model = WhisperModel(model_size, device="cpu", compute_type="int8")

    def transcribe(self, clip_path: str) -> dict:
        log.info(f"Transcribing: {clip_path}")
        segments, info = self.model.transcribe(clip_path, word_timestamps=True)
        
        words = []
        text_parts = []
        for segment in segments:
            text_parts.append(segment.text.strip())
            for word in segment.words:
                words.append({
                    "word": word.word.strip(),
                    "start": word.start,
                    "end": word.end
                })
        
        body_text = " ".join(text_parts)
        log.info(f"Transcription complete: {len(body_text)} chars")
        return {"text": body_text, "words": words}

    def generate_script(self, transcription: dict, run_id: str) -> dict:
        hook = random.choice(HOOK_TEMPLATES)
        body = transcription.get("text", "").strip()
        
        if not body:
            # If transcription is empty, use hook only as full script
            full_script = hook
            # Create synthetic word timestamps for the hook
            words = []
            hook_words = hook.split()
            duration = 3.0 / max(len(hook_words), 1)
            for i, w in enumerate(hook_words):
                words.append({
                    "word": w,
                    "start": i * duration,
                    "end": (i + 1) * duration
                })
            cta = ""
            body = ""
        else:
            cta = "Follow for more clips like this."
            full_script = f"{hook} {body} {cta}"
            words = transcription.get("words", [])
            # Append CTA synthetic timestamps if wanted, or just leave it for TTS
            # In a real implementation we would run forced alignment, but we just use TTS later anyway.

        script_data = {
            "hook": hook,
            "body": body,
            "cta": cta,
            "full_script": full_script,
            "words": words,
            "run_id": run_id,
        }

        os.makedirs("scripts", exist_ok=True)
        out_path = f"scripts/{run_id}_script.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(script_data, f, indent=2, ensure_ascii=False)

        log.info(f"Script saved: {out_path}")
        return script_data

    def run(self, clip_path: str, run_id: str) -> dict:
        try:
            transcription = self.transcribe(clip_path)
        except Exception as e:
            log.error(f"Transcription failed: {e}")
            transcription = {"text": "", "words": []}
        return self.generate_script(transcription, run_id)
