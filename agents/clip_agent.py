import cv2
import subprocess
import numpy as np
from pathlib import Path
from utils.logger import setup_logger
from utils.config import TEMP_DIR, MIN_CLIP_DURATION, MAX_CLIP_DURATION

log = setup_logger("clip_agent")


class ClipAgent:
    def __init__(self, game_type="fps", min_clip=None, max_clip=None):
        self.game_type = game_type
        self.min_clip = min_clip or MIN_CLIP_DURATION
        self.max_clip = max_clip or MAX_CLIP_DURATION

    def detect_highlights(self, video_path: str, percentile: int = 85) -> list:
        log.info(f"Analyzing video: {video_path}")
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps
        log.info(f"Video: {duration:.1f}s at {fps:.1f}fps ({total_frames} frames)")

        # Sample every Nth frame for speed (analyze ~5 frames/sec instead of all)
        sample_interval = max(1, int(fps / 5))
        scores = []
        prev_gray = None
        frame_idx = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_idx % sample_interval == 0:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                # Downscale for faster diff calculation
                gray = cv2.resize(gray, (320, 180))
                if prev_gray is not None:
                    diff = cv2.absdiff(gray, prev_gray)
                    score = float(np.mean(diff))
                    scores.append((frame_idx / fps, score))
                prev_gray = gray

            frame_idx += 1

        cap.release()
        log.info(f"Sampled {len(scores)} frames for motion analysis")

        if not scores:
            log.warning("No frames analyzed. Using first 30 seconds.")
            return [{"start": 0, "end": min(30, duration), "score": 0,
                     "duration": min(30, duration)}]

        # Smooth scores with sliding window
        window = max(1, int(len(scores) * 0.05))
        smoothed = []
        for i in range(len(scores)):
            start = max(0, i - window)
            end = min(len(scores), i + window)
            avg = np.mean([s[1] for s in scores[start:end]])
            smoothed.append((scores[i][0], avg))

        # Find top moments above percentile threshold
        threshold = np.percentile([s[1] for s in smoothed], percentile)
        highlights = []
        in_highlight = False
        start_time = 0

        for t, score in smoothed:
            if score > threshold and not in_highlight:
                start_time = max(0, t - 2)
                in_highlight = True
            elif score <= threshold and in_highlight:
                end_time = min(t + 2, duration)
                clip_len = end_time - start_time
                if self.min_clip <= clip_len <= self.max_clip:
                    highlights.append({"start": start_time, "end": end_time,
                                       "score": score, "duration": clip_len})
                elif clip_len < self.min_clip:
                    end_time = min(start_time + self.min_clip, duration)
                    highlights.append({"start": start_time, "end": end_time,
                                       "score": score, "duration": self.min_clip})
                elif clip_len > self.max_clip:
                    highlights.append({"start": start_time,
                                       "end": start_time + self.max_clip,
                                       "score": score, "duration": self.max_clip})
                in_highlight = False

        if not highlights:
            log.warning("No highlights found via motion. Using first 30 seconds.")
            highlights = [{"start": 0, "end": min(30, duration),
                          "score": 0, "duration": min(30, duration)}]

        highlights.sort(key=lambda x: x["score"], reverse=True)
        log.info(f"Found {len(highlights)} highlight(s)")
        return highlights[:3]

    def extract_clip(self, video_path: str, highlight: dict, run_id: str) -> str:
        out_path = str(TEMP_DIR / f"{run_id}_clip.mp4")
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(highlight["start"]),
            "-i", video_path,
            "-t", str(highlight["duration"]),
            "-c:v", "libx264", "-preset", "fast",
            "-c:a", "aac",
            out_path
        ]
        log.info(f"Extracting clip: {highlight['start']:.1f}s -> {highlight['end']:.1f}s")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            log.error(f"FFmpeg error: {result.stderr[-500:]}")
            raise RuntimeError("Clip extraction failed")
        log.info(f"Clip saved: {out_path}")
        return out_path

    def run(self, video_path: str, run_id: str) -> str:
        highlights = self.detect_highlights(video_path)
        return self.extract_clip(video_path, highlights[0], run_id)

    def run_with_fallback(self, video_path: str, run_id: str) -> str:
        highlights = self.detect_highlights(video_path, percentile=85)
        if highlights and highlights[0]["score"] > 0:
            return self.extract_clip(video_path, highlights[0], run_id)
        log.warning("No strong highlights at 85th percentile, retrying at 70th...")
        highlights = self.detect_highlights(video_path, percentile=70)
        if highlights and highlights[0]["score"] > 0:
            return self.extract_clip(video_path, highlights[0], run_id)
        log.warning("No highlights found at all. Using first 30 seconds.")
        fallback = {"start": 0, "end": 30, "score": 0, "duration": 30}
        return self.extract_clip(video_path, fallback, run_id)
