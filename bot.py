import logging
import os
import asyncio
from functools import partial

# Fix for Windows + Python 3.13
asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

from downloader import download_youtube_video
from analyzer import get_best_upload_times
from uploader import upload_to_youtube
from database import Database
from config import BOT_TOKEN, AUTHORIZED_USER_ID

# Ensure logs folder exists
os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=[
        logging.FileHandler("logs/bot.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
db = Database()


# ───────── AUTH ─────────
def authorized_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id

        if AUTHORIZED_USER_ID and str(user_id) != str(AUTHORIZED_USER_ID):
            await update.message.reply_text("⛔ Unauthorized. This bot is private.")
            return

        return await func(update, context)
    return wrapper


# ───────── START ─────────
@authorized_only
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎬 Send a YouTube link to start."
    )


# ───────── HANDLE URL ─────────
@authorized_only
async def handle_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not url.startswith("http"):
        url = "https://" + url

    if not ("youtube.com" in url or "youtu.be" in url):
        await update.message.reply_text("❌ Invalid YouTube URL.")
        return

    context.user_data["url"] = url

    msg = await update.message.reply_text("⏳ Fetching video info...")

    try:
        info = await asyncio.get_event_loop().run_in_executor(
            None,
            partial(download_youtube_video, url, info_only=True)
        )

        title = info.get("title", "Unknown")

        keyboard = [
            [
                InlineKeyboardButton("📅 Schedule", callback_data="schedule"),
                InlineKeyboardButton("⚡ Upload Now", callback_data="upload_now"),
            ],
            [
                InlineKeyboardButton("❌ Cancel", callback_data="cancel_action"),
            ]
        ]

        await msg.edit_text(
            f"📹 {title}\n\nWhat do you want to do?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except Exception as e:
        logger.error(e)
        await msg.edit_text(f"❌ Error:\n{str(e)}")


# ───────── CALLBACK ─────────
@authorized_only
async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    url = context.user_data.get("url")

    if not url:
        await query.edit_message_text("❌ Session expired. Send link again.")
        return

    try:
        # 📅 SCHEDULE (YouTube handles publish)
        if data == "schedule":
            await query.edit_message_text("⬇️ Downloading...")

            filepath, info = await asyncio.get_event_loop().run_in_executor(
                None,
                partial(download_youtube_video, url, False)
            )

            schedule_time = get_best_upload_times()[0]["datetime"]

            await query.edit_message_text("⬆️ Uploading & Scheduling...")

            result = await asyncio.get_event_loop().run_in_executor(
                None,
                partial(
                    upload_to_youtube,
                    filepath,
                    info["title"],
                    info["description"],
                    info["tags"],
                    schedule_time
                )
            )

            db.add_video(
                result["video_id"],
                url,
                filepath,
                info["title"],
                schedule_time
            )

            await query.edit_message_text(
                f"✅ Scheduled on YouTube!\n\n"
                f"📹 {info['title']}\n"
                f"📅 Publish at: {schedule_time}\n"
                f"🔗 {result['url']}"
            )

        # ⚡ UPLOAD NOW
        elif data == "upload_now":
            await query.edit_message_text("⬇️ Downloading...")

            filepath, info = await asyncio.get_event_loop().run_in_executor(
                None,
                partial(download_youtube_video, url, False)
            )

            await query.edit_message_text("⬆️ Uploading...")

            result = await asyncio.get_event_loop().run_in_executor(
                None,
                partial(
                    upload_to_youtube,
                    filepath,
                    info["title"],
                    info["description"],
                    info["tags"],
                    None  # No schedule → immediate
                )
            )

            await query.edit_message_text(
                f"🎉 Uploaded Successfully!\n\n"
                f"📹 {info['title']}\n"
                f"🔗 {result['url']}"
            )

        elif data == "cancel_action":
            await query.edit_message_text("❌ Cancelled.")

    except Exception as e:
        logger.error(e)
        await query.edit_message_text(f"❌ Error:\n{str(e)}")


# ───────── MAIN ─────────
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_url))

    logger.info("Bot running...")
    app.run_polling()


if __name__ == "__main__":
    main()