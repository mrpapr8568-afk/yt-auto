import os
import json
import pickle
from pathlib import Path
from utils.logger import setup_logger

try:
    import google_auth_oauthlib.flow
    import googleapiclient.discovery
    import googleapiclient.errors
    from googleapiclient.http import MediaFileUpload
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    GOOGLE_API_AVAILABLE = True
except ImportError:
    GOOGLE_API_AVAILABLE = False

log = setup_logger("upload_agent")
TOKEN_PATH = "token.pickle"

class UploadAgent:
    def __init__(self):
        self.scopes = ["https://www.googleapis.com/auth/youtube.upload"]

    def _get_credentials(self):
        creds = None
        if os.path.exists(TOKEN_PATH):
            with open(TOKEN_PATH, "rb") as f:
                creds = pickle.load(f)
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        if not creds or not creds.valid:
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                "credentials.json", self.scopes)
            creds = flow.run_local_server(port=0)
            with open(TOKEN_PATH, "wb") as f:
                pickle.dump(creds, f)
        return creds

    def run(self, metadata: dict, run_id: str):
        if not GOOGLE_API_AVAILABLE:
            log.warning("Google API client not installed. Upload skipped.")
            return

        creds_path = "credentials.json"
        if not os.path.exists(creds_path):
            log.warning("credentials.json not found in project root.")
            log.info(
                "To enable YouTube uploads:\n"
                "1. Go to Google Cloud Console (https://console.cloud.google.com/)\n"
                "2. Create a Project and enable 'YouTube Data API v3'\n"
                "3. Configure OAuth consent screen (Desktop app)\n"
                "4. Create OAuth client ID credentials and download as 'credentials.json'\n"
                "5. Place it in the project root directory.\n"
                "Skipping upload gracefully."
            )
            return

        log.info("Starting YouTube upload...")
        try:
            credentials = self._get_credentials()
            youtube = googleapiclient.discovery.build("youtube", "v3", credentials=credentials)

            # Metadata
            title = metadata.get("title", f"Clip {run_id}")
            description = metadata.get("description", "")
            hashtags = metadata.get("hashtags", "").split()
            tags = [t.replace("#", "") for t in hashtags]

            body = {
                "snippet": {
                    "title": title,
                    "description": description,
                    "tags": tags,
                    "categoryId": "20" # Gaming
                },
                "status": {
                    "privacyStatus": "public"
                }
            }

            video_path = metadata.get("metadata_file", "").replace("_metadata.txt", "_final.mp4")
            if not os.path.exists(video_path):
                # Fallback to output folder
                video_path = f"output/{run_id}_final.mp4"

            if not os.path.exists(video_path):
                log.error(f"Final video not found for upload: {video_path}")
                return

            media = MediaFileUpload(video_path, chunksize=-1, resumable=True)

            request = youtube.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media
            )
            
            response = request.execute()
            video_url = f"https://www.youtube.com/watch?v={response.get('id')}"
            log.info(f"Upload successful! Video URL: {video_url}")
            return video_url

        except Exception as e:
            log.error(f"YouTube upload failed: {e}")
            return None
