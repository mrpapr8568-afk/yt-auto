import os
from utils.logger import setup_logger

log = setup_logger("voice_agent")

class VoiceAgent:
    def __init__(self):
        pass

    def generate(self, text: str, run_id: str):
        os.makedirs("audio", exist_ok=True)
        out_path = f"audio/{run_id}_voiceover.mp3"

        # Try gTTS first
        try:
            from gtts import gTTS
            log.info("Using gTTS for voiceover.")
            tts = gTTS(text=text, lang="en", slow=False)
            tts.save(out_path)
            log.info(f"Voiceover saved: {out_path}")
            return out_path
        except Exception as e:
            log.warning(f"gTTS failed: {e}")

        # Fallback to pyttsx3
        try:
            import pyttsx3
            log.info("Using pyttsx3 for voiceover.")
            engine = pyttsx3.init()
            engine.setProperty("rate", 185)
            engine.save_to_file(text, out_path)
            engine.runAndWait()
            log.info(f"Voiceover saved: {out_path}")
            return out_path
        except Exception as e:
            log.error(f"pyttsx3 failed: {e}")
            
        log.error("All TTS engines failed. Continuing pipeline without voiceover.")
        return None

    def run(self, script_data: dict, run_id: str):
        text = script_data.get("full_script", "")
        if not text:
            log.warning("No script text found for voiceover.")
            return None
        return self.generate(text, run_id)
