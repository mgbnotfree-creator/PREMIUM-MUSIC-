"""
config.py — All environment variables in one place.
Copy sample.env → .env and fill in your values.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── Required ──────────────────────────────────────────────────────────────────
API_ID          = int(os.environ["API_ID"])
API_HASH        = os.environ["API_HASH"]
BOT_TOKEN       = os.environ["BOT_TOKEN"]
STRING_SESSION  = os.environ["STRING_SESSION"]
MONGO_DB_URL    = os.environ["MONGO_DB_URL"]
OWNER_ID        = int(os.environ["OWNER_ID"])

# ── Branding & Links ──────────────────────────────────────────────────────────
BOT_NAME         = os.getenv("BOT_NAME", "╰┈ᴹᴳᴮ┈➤ ᴍᴜꜱɪᴄʙᴏᴛ")
BOT_LINK         = os.getenv("BOT_LINK", "https://t.me/MGB_MUSIC_VIBES_BOT")
OWNER_USERNAME   = os.getenv("OWNER_USERNAME", "MGB_NOT_FREE_1")
UPDATES_CHANNEL  = os.getenv("UPDATES_CHANNEL", "https://t.me/mgb_coder_96")
SUPPORT_GROUP    = os.getenv("SUPPORT_GROUP", "https://t.me/DEVIL_HOUSE_WELLCOM")
REPO_URL         = os.getenv("REPO_URL", "https://github.com/mgbnotfree-creator/MGBMusic")
LOGGER_ID        = int(os.getenv("LOGGER_ID", "-1004438399718"))
PING_IMG_URL     = os.getenv("PING_IMG_URL", "https://files.catbox.moe/ddzvc0.jpg")
PAYMENT_QR_URL   = os.getenv("PAYMENT_QR_URL", "https://graph.org/file/ec12b5f611339d0e12b68-bb2038837e496d0655.jpg")
SESSION_NAME     = os.getenv("SESSION_NAME", "MGBMusic")
PORT             = int(os.getenv("PORT", 10000))

# ── API config ────────────────────────────────────────────────────────────────
YT_API_URL        = os.environ.get("YT_API_URL", "https://api.artistbotsapi.bond")
YT_API_KEY        = os.environ.get("YT_API_KEY", "Artistbots8tse6ftcryc6q")
DOWNLOAD_DIR      = "downloads"
YT_TOKEN_TIMEOUT  = 10    # seconds — fetch download token
YT_STREAM_TIMEOUT = 900   # 15 min  — stream long songs

# ── Start Photos ──────────────────────────────────────────────────────────────
_env_photos = [p.strip() for p in os.getenv("START_PHOTOS", "").split(",") if p.strip()]
START_PHOTOS = _env_photos or [
    "https://graph.org/file/e50ded8572d76cf86256b-5c067cde3b2e25017c.jpg"
]

# ── Limits ────────────────────────────────────────────────────────────────────
MAX_DURATION_SECONDS = int(os.getenv("MAX_DURATION_SECONDS", "10800"))   # 3 hours
QUEUE_LIMIT          = int(os.getenv("QUEUE_LIMIT", "20"))
COOLDOWN             = int(os.getenv("COOLDOWN", "10"))                  # seconds between /play per chat

# ── Playlist limits ───────────────────────────────────────────────────────────
PLAYLIST_LIMIT       = int(os.getenv("PLAYLIST_LIMIT", "10"))
PLAYLIST_SONG_LIMIT  = int(os.getenv("PLAYLIST_SONG_LIMIT", "50"))
