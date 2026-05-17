import random
from pathlib import Path
from utils.logger import setup_logger
from utils.config import OUTPUT_DIR

log = setup_logger("packaging_agent")

TITLE_TEMPLATES = [
    "They Didn't See This Coming 💀",
    "This Clip Broke the Lobby 🔥",
    "No One Was Ready For This 😤",
    "Pure Skill, Zero Luck 🎯",
    "How Is This Even Legal?! 🤯",
    "Wait For It... ⚡",
    "This Should Be Illegal 👀",
    "They Thought They Had Me 😈",
    "The Lobby Was Never The Same 💥",
    "I Can't Believe This Worked 🤦",
]

HASHTAG_POOLS = {
    "fps": ["#gaming", "#fps", "#clips", "#highlights", "#clutch", "#gamer",
            "#gamingclips", "#shooter", "#ranked", "#pro", "#fyp", "#viral",
            "#shorts", "#youtube", "#youtubeshortsclips", "#gamingshorts"],
    "general": ["#gaming", "#clips", "#highlights", "#gamer", "#gamingcommunity",
                "#fyp", "#viral", "#shorts", "#youtube", "#streamer",
                "#twitch", "#gameplay", "#gamingshorts", "#insane", "#trending"]
}

class PackagingAgent:
    def __init__(self, game_type="fps"):
        self.game_type = game_type

    def generate_title(self, script_data: dict) -> str:
        title = random.choice(TITLE_TEMPLATES)
        log.info(f"Title: {title}")
        return title

    def generate_description(self, script_data: dict, title: str) -> str:
        hook = script_data.get("hook", "Watch this insane clip.")
        niche = self.game_type.upper()
        desc = (
            f"{hook}\n\n"
            f"Best {niche} clips daily. Drop a comment if you've ever pulled off something like this.\n"
            f"Like + Subscribe for more 🔥\n\n"
            f"#gaming #shorts #viral"
        )
        return desc

    def generate_hashtags(self) -> str:
        pool = HASHTAG_POOLS.get(self.game_type, HASHTAG_POOLS["general"])
        tags = random.sample(pool, min(12, len(pool)))
        return " ".join(tags)

    def save(self, title, description, hashtags, video_path, run_id):
        out_path = str(OUTPUT_DIR / f"{run_id}_metadata.txt")
        content = f"TITLE:\n{title}\n\nDESCRIPTION:\n{description}\n\nHASHTAGS:\n{hashtags}\n\nVIDEO FILE:\n{video_path}\n"
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content)
        log.info(f"Metadata saved: {out_path}")
        return out_path

    def run(self, script_data, video_path, run_id):
        title = self.generate_title(script_data)
        description = self.generate_description(script_data, title)
        hashtags = self.generate_hashtags()
        metadata_path = self.save(title, description, hashtags, video_path, run_id)
        return {
            "title": title,
            "description": description,
            "hashtags": hashtags,
            "metadata_file": metadata_path,
            "hook": script_data.get("hook", ""),
        }
