# ═══════════════════════════════════════════════════════════════
#                     🎵 MGB NOT FREE CODER
#
#                   © 2026 MGB NOT FREE CODER
# ═══════════════════════════════════════════════════════════════

import asyncio
import html
import io
import os
import random
import time
import urllib.parse

import aiohttp
import yt_dlp
from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

import config
from ShizuMusic import bot
from ShizuMusic.modules.block import group_allowed, user_allowed
from ShizuMusic.utils.buttons import MUSIC_BOT_NAME, MUSIC_BOT_URL, OWNER_URL
from ShizuMusic.utils.emojis import E_BOLT, E_CD, E_HEART_ANIM, E_SPOTIFY, E_STAR_ANIM, E_YT_PLAY

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


async def get_dl_image():
    prompt = "anime girl listening to music neon headphones 4k aesthetic"
    url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?seed={random.randint(100,99999)}&width=1024&height=1024&nologo=true"
    try:
        async with aiohttp.ClientSession(headers={"User-Agent": "Mozilla/5.0"}) as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status == 200:
                    bio = io.BytesIO(await resp.read())
                    bio.name = "downloader.jpg"
                    return bio
    except Exception:
        pass
    return url


def download_media_sync(query: str, is_audio: bool = False):
    ts = int(time.time())
    outtmpl = os.path.join(DOWNLOAD_DIR, f"mgb_{ts}_%(id)s.%(ext)s")
    search_target = query if query.startswith(("http://", "https://")) else f"ytsearch1:{query}"

    ydl_opts = {
        "outtmpl": outtmpl,
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "max_filesize": 50 * 1024 * 1024,
        "geo_bypass": True,
        "format": "bestaudio/best" if is_audio else "best[ext=mp4][height<=720]/best[ext=mp4]/best",
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_target, download=True)
        if "entries" in info:
            info = info["entries"][0]
        return ydl.prepare_filename(info), info.get("title", "MGB Media")


def _dl_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⭐ 𝗢𝗪𝗡𝗘𝗥", url=OWNER_URL),
            InlineKeyboardButton("✈️ 𝗦𝗨𝗣𝗣𝗢𝗥𝗧", url=config.SUPPORT_GROUP),
        ],
        [
            InlineKeyboardButton("📢 𝗨𝗣𝗗𝗔𝗧𝗘𝗦", url=config.UPDATES_CHANNEL),
            InlineKeyboardButton(f"🎵 {MUSIC_BOT_NAME}", url=MUSIC_BOT_URL),
        ],
    ])


@bot.on_message(filters.command(["dl", "download", "video", "song"], prefixes=["/", "!", "."]) & group_allowed & user_allowed)
async def media_downloader(client, message: Message):
    kb = _dl_kb()

    if len(message.command) < 2:
        m = await message.reply_text(f"{E_BOLT} <b>Loading MGB Downloader...</b>", parse_mode=enums.ParseMode.HTML)
        caption = (
            f"{E_YT_PLAY} <b>𝗠𝗚𝗕 𝗨𝗟𝗧𝗥𝗔 𝗙𝗔𝗦𝗧 𝗗𝗢𝗪𝗡𝗟𝗢𝗔𝗗𝗘𝗥</b> {E_CD}\n\n"
            f"<blockquote>"
            f"┠ <code>/dl [Link / Name]</code>\n"
            f"┠ <code>/song [Song Name]</code> (Audio)\n"
            f"┗ <code>/video [Name / Link]</code> (Video)"
            f"</blockquote>\n\n"
            f"{E_HEART_ANIM} Powered by <a href='{OWNER_URL}'><b>@MGB_NOT_FREE_1</b></a>"
        )
        img = await get_dl_image()
        try:
            await message.reply_photo(photo=img, caption=caption, reply_markup=kb, parse_mode=enums.ParseMode.HTML)
            await m.delete()
        except Exception:
            await m.edit_text(caption, reply_markup=kb, parse_mode=enums.ParseMode.HTML)
        return

    cmd = message.command[0].lower()
    is_audio = cmd == "song"
    query = message.text.split(None, 1)[1]

    m = await message.reply_text(
        f"{E_BOLT} <b>Fetching <code>{html.escape(query)}</code>...</b>",
        parse_mode=enums.ParseMode.HTML,
    )
    file_path = None
    try:
        file_path, title = await asyncio.to_thread(download_media_sync, query, is_audio)
        mention = message.from_user.mention if message.from_user else "User"
        caption = (
            f"{E_SPOTIFY} <b>Title:</b> <code>{html.escape(title[:80])}</code>\n"
            f"{E_STAR_ANIM} <b>By:</b> {mention}\n\n"
            f"{E_HEART_ANIM} Powered by <a href='{OWNER_URL}'><b>@MGB_NOT_FREE_1</b></a>"
        )
        if is_audio:
            await message.reply_audio(
                audio=file_path, caption=caption, title=title[:60], reply_markup=kb, parse_mode=enums.ParseMode.HTML
            )
        else:
            await message.reply_video(
                video=file_path, caption=caption, reply_markup=kb, parse_mode=enums.ParseMode.HTML
            )
        await m.delete()
    except Exception as e:
        await m.edit_text(
            f"❌ <b>Download Error:</b> <code>{html.escape(str(e)[:200])}</code>\n\n"
            f"{E_HEART_ANIM} Powered by <a href='{OWNER_URL}'><b>@MGB_NOT_FREE_1</b></a>",
            reply_markup=kb,
            parse_mode=enums.ParseMode.HTML,
        )
    finally:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass
