"""
Run this script ONCE to authenticate your YouTube account.
It will open a browser window for Google sign-in.
After that, credentials are saved to yt_credentials.json
and the bot will auto-refresh them forever.

Usage:
    python setup_youtube.py
"""
from uploader import get_authenticated_service

if __name__ == "__main__":
    print("🔐 Starting YouTube OAuth flow...")
    print("A browser window will open. Sign in and allow access.\n")
    service = get_authenticated_service()
    # Test the connection
    channels = service.channels().list(part="snippet", mine=True).execute()
    channel_name = channels["items"][0]["snippet"]["title"]
    print(f"\n✅ Authenticated as: {channel_name}")
    print("Credentials saved to yt_credentials.json")
    print("You can now run the bot with: python bot.py")
