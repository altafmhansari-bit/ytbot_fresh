# 🎬 YouTube Auto-Poster Telegram Bot

A Telegram bot that downloads YouTube videos, analyzes the best upload time, and auto-posts them to your YouTube channel.

---

## ✨ Features
- **Download** any YouTube video via link
- **Analyze** best upload times (IST, research-based)
- **Schedule** uploads to your YouTube channel
- **Upload Now** option for instant posting
- **Queue management** via `/queue` command
- **Notifications** when uploads complete
- SQLite-based job tracking

---

## ⚙️ Setup (Step by Step)

### Step 1 — Clone & Install

```bash
git clone <your-repo>
cd yt_telegram_bot
pip install -r requirements.txt
```

Also install FFmpeg (required for video merging):
- **Ubuntu/Debian**: `sudo apt install ffmpeg`
- **Mac**: `brew install ffmpeg`
- **Windows**: Download from https://ffmpeg.org/download.html and add to PATH

---

### Step 2 — Create Telegram Bot

1. Open Telegram → search `@BotFather`
2. Send `/newbot` → follow steps → copy the **token**
3. To get your user ID: message `@userinfobot`

---

### Step 3 — Google / YouTube API Setup

1. Go to https://console.cloud.google.com
2. Create a new project (e.g. "YT Poster Bot")
3. Enable **YouTube Data API v3**
4. Go to **Credentials** → Create **OAuth 2.0 Client ID**
   - Application type: **Desktop app**
5. Download JSON → rename to `client_secrets.json` → place in project folder
6. Go to **OAuth consent screen** → add your Google account as test user

---

### Step 4 — Configure .env

```bash
cp .env.example .env
```

Edit `.env`:
```
TELEGRAM_BOT_TOKEN=your_token_here
AUTHORIZED_USER_ID=your_telegram_id
YOUTUBE_CLIENT_SECRETS_FILE=client_secrets.json
```

---

### Step 5 — Authenticate YouTube (One-Time)

```bash
python setup_youtube.py
```

A browser will open → sign in with your Google account → allow access.
This saves `yt_credentials.json` — the bot will use it automatically from now on.

---

### Step 6 — Run the Bot

```bash
python bot.py
```

---

## 📱 Bot Commands

| Command | Description |
|---|---|
| `/start` | Show help |
| `/queue` | View scheduled uploads |
| `/stats` | See best upload times |
| `/cancel <id>` | Cancel a scheduled upload |

Just send a YouTube URL to start the flow!

---

## 🗂️ Project Structure

```
yt_telegram_bot/
├── bot.py              # Main bot logic + handlers
├── downloader.py       # yt-dlp download wrapper
├── uploader.py         # YouTube Data API v3 upload
├── scheduler.py        # APScheduler job management
├── analyzer.py         # Best-time logic (IST)
├── database.py         # SQLite job tracking
├── config.py           # Env config loader
├── setup_youtube.py    # One-time OAuth setup
├── requirements.txt
├── .env.example
├── downloads/          # Temp video storage
└── logs/               # Bot logs
```

---

## 🚀 Running on a VPS / Server

For 24/7 operation, use `systemd` or `screen`:

```bash
# Using screen
screen -S ytbot
python bot.py
# Ctrl+A+D to detach
```

Or create a systemd service for auto-restart.

---

## 📊 Best Upload Times (IST)

Based on research for Indian + global audiences:

| Time | Score |
|---|---|
| Saturday 9:00 AM | 96% |
| Sunday 10:00 AM | 94% |
| Saturday 11:00 AM | 91% |
| Thursday 12:00 PM | 88% |
| Friday 2:00 PM | 87% |

---

## 🔒 Privacy

The `AUTHORIZED_USER_ID` in `.env` ensures only you can use the bot.
