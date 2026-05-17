import random
from pathlib import Path
from utils.logger import setup_logger
from utils.config import OUTPUT_DIR

log = setup_logger("packaging_agent")

TITLE_TEMPLATES = [
    "They Didn't See This Coming",
    "This Clip Broke the Lobby",
    "No One Was Ready For This",
    "The Moment Everything Changed",
    "Pure Skill, Zero Luck",
    "How Is This Even Legal?!",
    "Wait For It...",
    "This Should Be Illegal",
]

HASHTAG_POOLS = {
    "fps": ["#gaming", "#fps", "#clips", "#highlights", "#clutch", "#gamer",
            "#gamingclips", "#shooter", "#noob", "#ranked", "#pro", "#gaming2024",
            "#fyp", "#viral", "#shorts"],
    "general": ["#gaming", "#clips", "#highlights", "#gamer", "#gamingcommunity",
                "#fyp", "#viral", "#shorts", "#youtube", "#content", "#streamer",
                "#twitch", "#gameplay", "#gaminglife", "#insane"]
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
        desc = (
            f"{hook}\n\n"
            f"Drop a comment if you've ever pulled off something like this. "
            f"Like and subscribe for daily clips!\n\n"
            f"Raw gameplay -> fully edited -> zero manual work."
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
        return {"title": title, "description": description, "hashtags": hashtags, "metadata_file": metadata_path}
