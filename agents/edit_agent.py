import subprocess
import json
import os
from pathlib import Path
from utils.logger import setup_logger
from utils.config import (TEMP_DIR, OUTPUT_DIR, MUSIC_DIR,
                          VERTICAL_WIDTH, VERTICAL_HEIGHT,
                          ORIGINAL_AUDIO_VOL, VOICEOVER_VOL,
                          BACKGROUND_MUSIC_VOL, FFMPEG_CRF,
                          FFMPEG_AUDIO_BITRATE)

log = setup_logger("edit_agent")

class EditAgent:
    def __init__(self):
        self.width = VERTICAL_WIDTH
        self.height = VERTICAL_HEIGHT

    def _get_duration(self, path: str) -> float:
        cmd = ["ffprobe", "-v", "error", "-show_entries",
               "format=duration", "-of", "json", path]
        result = subprocess.run(cmd, capture_output=True, text=True)
        data = json.loads(result.stdout)
        return float(data["format"]["duration"])

    def crop_vertical(self, clip_path: str, run_id: str) -> str:
        out = str(TEMP_DIR / f"{run_id}_vertical.mp4")
        cmd = [
            "ffmpeg", "-y", "-i", clip_path,
            "-vf", f"crop=ih*9/16:ih,scale={self.width}:{self.height}",
            "-c:v", "libx264", "-preset", "fast",
            "-c:a", "aac", out
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        log.info("Cropped to 9:16 vertical")
        return out

    def add_zoom_pulse(self, clip_path: str, run_id: str) -> str:
        out = str(TEMP_DIR / f"{run_id}_zoom.mp4")
        # Zoom pulse every 2.5 seconds using zoompan
        cmd = [
            "ffmpeg", "-y", "-i", clip_path,
            "-vf", (
                f"scale={self.width*2}:{self.height*2},"
                f"zoompan=z='if(eq(mod(on,75),0),1.08,max(1,zoom-0.002))':"
                f"d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                f"s={self.width}x{self.height}:fps=30"
            ),
            "-c:v", "libx264", "-preset", "fast",
            "-c:a", "aac", out
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            log.warning("Zoom pulse failed, skipping zoom effect")
            return clip_path
        log.info("Applied zoom pulse effect")
        return out

    def generate_subtitle_file(self, script_data: dict, run_id: str) -> str:
        srt_path = str(TEMP_DIR / f"{run_id}.srt")
        words = script_data.get("words", [])

        if not words:
            full = script_data.get("full_script", "")
            word_list = full.split()
            chunk_size = 3
            chunks = [" ".join(word_list[i:i+chunk_size]) for i in range(0, len(word_list), chunk_size)]
            total_duration = 30.0
            card_duration = max(1.5, total_duration / max(len(chunks), 1))
            words = [{"word": c, "start": i * card_duration, "end": (i + 1) * card_duration} for i, c in enumerate(chunks)]

        # Group words into 3-word subtitle cards
        grouped = []
        for i in range(0, len(words), 3):
            chunk = words[i:i+3]
            text = " ".join(w["word"] for w in chunk)
            grouped.append({"word": text, "start": chunk[0]["start"], "end": chunk[-1]["end"]})
        words = grouped

        with open(srt_path, "w", encoding="utf-8") as f:
            for i, w in enumerate(words):
                start = self._sec_to_srt(w["start"])
                end = self._sec_to_srt(w["end"])
                f.write(f"{i+1}\n{start} --> {end}\n{w['word'].upper()}\n\n")

        log.info(f"Subtitle file created: {srt_path}")
        return srt_path

    def _sec_to_srt(self, s: float) -> str:
        h = int(s // 3600)
        m = int((s % 3600) // 60)
        sec = int(s % 60)
        ms = int((s - int(s)) * 1000)
        return f"{h:02}:{m:02}:{sec:02},{ms:03}"

    def burn_subtitles(self, clip_path: str, srt_path: str, run_id: str) -> str:
        out = str(TEMP_DIR / f"{run_id}_subbed.mp4")
        style = "FontName=Arial,FontSize=22,Bold=1,PrimaryColour=&HFFFFFF,OutlineColour=&H000000,Outline=3,Shadow=1,Alignment=2,MarginV=40"
        # FFmpeg on Windows needs forward slashes and escaped colons in subtitle paths
        safe_srt = srt_path.replace("\\", "/").replace(":", r"\\:")
        cmd = [
            "ffmpeg", "-y", "-i", clip_path,
            "-vf", f"subtitles={safe_srt}:force_style='{style}'",
            "-c:v", "libx264", "-preset", "fast",
            "-c:a", "aac", out
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            log.warning(f"Subtitle burn failed: {result.stderr[-300:]}")
            return clip_path
        log.info("Subtitles burned in")
        return out

    def overlay_audio(self, clip_path: str, voice_path: str, run_id: str) -> str:
        if not voice_path or not os.path.exists(voice_path):
            log.warning("No voiceover file found, skipping audio overlay.")
            return clip_path
        out = str(TEMP_DIR / f"{run_id}_voiced.mp4")
        # Mix original audio (low) with voiceover (high)
        cmd = [
            "ffmpeg", "-y",
            "-i", clip_path,
            "-i", voice_path,
            "-filter_complex",
            f"[0:a]volume={ORIGINAL_AUDIO_VOL}[orig];[1:a]volume={VOICEOVER_VOL}[voice];[orig][voice]amix=inputs=2:duration=shortest[aout]",
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "libx264", "-preset", "fast",
            "-c:a", "aac", "-shortest", out
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            log.warning("Audio overlay failed, using video audio only")
            return clip_path
        log.info("Voiceover overlaid")
        return out

    def add_background_music(self, clip_path: str, run_id: str) -> str:
        music_files = list(MUSIC_DIR.glob("*.mp3"))
        if not music_files:
            log.info("No background music found in music/ -- skipping")
            return clip_path
        music = str(music_files[0])
        out = str(TEMP_DIR / f"{run_id}_music.mp4")
        cmd = [
            "ffmpeg", "-y",
            "-i", clip_path,
            "-i", music,
            "-filter_complex",
            f"[0:a]volume=1.0[main];[1:a]volume={BACKGROUND_MUSIC_VOL}[bg];[main][bg]amix=inputs=2:duration=shortest[aout]",
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac", "-shortest", out
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            log.warning("Background music failed, skipping")
            return clip_path
        log.info("Background music added")
        return out

    def final_export(self, clip_path: str, run_id: str) -> str:
        out = str(OUTPUT_DIR / f"{run_id}_final.mp4")
        cmd = [
            "ffmpeg", "-y", "-i", clip_path,
            "-c:v", "libx264", "-preset", "slow", "-crf", FFMPEG_CRF,
            "-c:a", "aac", "-b:a", FFMPEG_AUDIO_BITRATE,
            "-movflags", "+faststart",
            out
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        log.info(f"Final video exported: {out}")
        return out

    def run(self, clip_path: str, voice_path: str, script_data: dict, run_id: str) -> str:
        clip = self.crop_vertical(clip_path, run_id)
        clip = self.add_zoom_pulse(clip, run_id)
        srt = self.generate_subtitle_file(script_data, run_id)
        clip = self.burn_subtitles(clip, srt, run_id)
        clip = self.overlay_audio(clip, voice_path, run_id)
        clip = self.add_background_music(clip, run_id)
        return self.final_export(clip, run_id)
