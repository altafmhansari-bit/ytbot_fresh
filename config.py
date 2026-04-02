import os
from dotenv import load_dotenv

load_dotenv()

# ─── Telegram ─────────────────────────────────────────────
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
AUTHORIZED_USER_ID = os.getenv("AUTHORIZED_USER_ID", "")  # Your Telegram user ID

# ─── YouTube OAuth ────────────────────────────────────────
YOUTUBE_CLIENT_SECRETS_FILE = os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secrets.json")
YOUTUBE_CREDENTIALS_FILE = os.getenv("YOUTUBE_CREDENTIALS_FILE", "yt_credentials.json")
YOUTUBE_SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

# ─── Storage ──────────────────────────────────────────────
DOWNLOADS_DIR = os.getenv("DOWNLOADS_DIR", "downloads")
DB_PATH = os.getenv("DB_PATH", "bot_data.db")

# ─── Upload defaults ──────────────────────────────────────
DEFAULT_PRIVACY = os.getenv("DEFAULT_PRIVACY", "public")   # public / private / unlisted
DEFAULT_CATEGORY_ID = "22"                                   # 22 = People & Blogs
