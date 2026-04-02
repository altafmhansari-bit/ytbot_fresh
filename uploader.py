import os
import logging
import time
from datetime import datetime, timezone
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle

from config import (
    YOUTUBE_CLIENT_SECRETS_FILE,
    YOUTUBE_CREDENTIALS_FILE,
    YOUTUBE_SCOPES,
    DEFAULT_CATEGORY_ID,
)

logger = logging.getLogger(__name__)


# ───────── AUTH ─────────
def get_authenticated_service():
    credentials = None

    if os.path.exists(YOUTUBE_CREDENTIALS_FILE):
        with open(YOUTUBE_CREDENTIALS_FILE, "rb") as f:
            credentials = pickle.load(f)

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                YOUTUBE_CLIENT_SECRETS_FILE, YOUTUBE_SCOPES
            )
            credentials = flow.run_local_server(port=0)

        with open(YOUTUBE_CREDENTIALS_FILE, "wb") as f:
            pickle.dump(credentials, f)

    return build("youtube", "v3", credentials=credentials)


# ───────── CLEANUP ─────────
def safe_delete(filepath):
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            logger.info(f"Deleted file: {filepath}")
    except Exception as e:
        logger.warning(f"Failed to delete file: {e}")


# ───────── UPLOAD WITH RETRY ─────────
def upload_to_youtube(
    filepath: str,
    title: str,
    description: str = "",
    tags: list = None,
    publish_time: datetime = None,
    max_retries: int = 3
) -> dict:

    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    youtube = get_authenticated_service()

    publish_at = None
    if publish_time:
        publish_at = publish_time.astimezone(timezone.utc).isoformat()

    body = {
        "snippet": {
            "title": (title + " #shorts")[:100],
            "description": description[:5000],
            "tags": tags or [],
            "categoryId": DEFAULT_CATEGORY_ID,
        },
        "status": {
            "privacyStatus": "private" if publish_at else "public",
            "publishAt": publish_at,
            "selfDeclaredMadeForKids": False,
        },
    }

    attempt = 0

    while attempt < max_retries:
        try:
            logger.info(f"Upload attempt {attempt + 1}")

            media = MediaFileUpload(
                filepath,
                mimetype="video/mp4",
                resumable=True
            )

            request = youtube.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media
            )

            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    logger.info(f"Upload progress: {progress}%")

            video_id = response["id"]
            url = f"https://www.youtube.com/watch?v={video_id}"

            logger.info(f"Upload successful: {url}")

            # ✅ DELETE FILE AFTER SUCCESS
            safe_delete(filepath)

            return {
                "video_id": video_id,
                "url": url,
                "title": title
            }

        except Exception as e:
            attempt += 1
            logger.error(f"Upload failed (attempt {attempt}): {e}")

            if attempt >= max_retries:
                logger.error("Max retries reached. Upload failed permanently.")

                # ❗ DO NOT DELETE FILE (so you can debug or retry later)
                raise e

            # ⏳ Wait before retry
            time.sleep(5)