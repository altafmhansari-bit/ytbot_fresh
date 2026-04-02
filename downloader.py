import yt_dlp
import os
import logging
import subprocess
from config import DOWNLOADS_DIR

logger = logging.getLogger(__name__)

os.makedirs(DOWNLOADS_DIR, exist_ok=True)


# ───────── CONVERT TO SHORTS (TRUE 9:16) ─────────
def convert_to_shorts_format(input_path):
    output_path = input_path.replace(".mp4", "_shorts.mp4")

    command = [
        "ffmpeg",
        "-i", input_path,

        # 🔥 Force vertical crop (center)
        "-vf", "crop=ih*9/16:ih,scale=1080:1920",

        # 🔥 Limit duration for Shorts
        "-t", "60",

        # 🔥 Proper encoding
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",

        "-c:a", "aac",
        "-b:a", "128k",

        "-y",
        output_path
    ]

    print("Running FFmpeg:", " ".join(command))

    result = subprocess.run(command)

    if result.returncode != 0:
        print("❌ FFmpeg FAILED")
        return input_path

    if os.path.exists(output_path):
        print("✅ Created Shorts:", output_path)
        return output_path
    else:
        print("❌ Output not found")
        return input_path


# ───────── DOWNLOAD FUNCTION ─────────
def download_youtube_video(url: str, info_only: bool = False):

    ydl_opts_info = {
        "quiet": True,
        "skip_download": True,
    }

    ydl_opts_download = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best",
        "outtmpl": os.path.join(DOWNLOADS_DIR, "%(title)s.%(ext)s"),
        "merge_output_format": "mp4",
    }

    if info_only:
        with yt_dlp.YoutubeDL(ydl_opts_info) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                "title": info.get("title"),
                "description": info.get("description", ""),
                "duration": info.get("duration", 0),
                "tags": info.get("tags", []),
            }

    else:
        with yt_dlp.YoutubeDL(ydl_opts_download) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

            if not os.path.exists(filename):
                filename = filename.rsplit(".", 1)[0] + ".mp4"

            logger.info(f"Downloaded: {filename}")

            # 🔥 Convert to Shorts
            final_file = convert_to_shorts_format(filename)

            # 🔥 Delete original (VERY IMPORTANT)
            if final_file != filename and os.path.exists(filename):
                os.remove(filename)
                logger.info(f"Deleted original: {filename}")

            return final_file, {
                "title": info.get("title"),
                "description": info.get("description", ""),
                "duration": info.get("duration", 0),
                "tags": info.get("tags", []),
            }