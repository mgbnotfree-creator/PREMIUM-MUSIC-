# ==========================================================
# Copyright (c) 2027 MGB NOT FREE CODER
# All Rights Reserved.
#
# Project      : MGB API Telegram Music Bot (2026 Edition)
# Powered By   : ❖ MGB NOT FREE ❖
# Type         : API Based Telegram Music Bot
#
# Bot          : @MGB_MUSIC_VIBES_BOT
# Channel      : https://t.me/mgb_coder_96
# ==========================================================

import asyncio
import html
import json
import logging
import os
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import aiohttp
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps
from pyrogram import enums, filters
from pyrogram.errors import TopicClosed
from pyrogram.types import (
    ChatMemberUpdated,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# ─────────────────── SMART SHIZUMUSIC IMPORTS ───────────────────
logger = logging.getLogger(__name__)

try:
    from ShizuMusic import bot as app
except Exception:
    try:
        from ShizuMusic import app
    except Exception:
        from ArtistMusic import app

try:
    from ShizuMusic import config
except Exception:
    try:
        import config
    except Exception:
        config = None

try:
    from ShizuMusic.utils.db import get_db as _get_sync_db
except Exception:
    _get_sync_db = None
db = None

def _get_bot_token() -> str:
    for obj in (app, config):
        if obj:
            for attr in ("bot_token", "BOT_TOKEN", "token", "TOKEN"):
                val = getattr(obj, attr, None)
                if val and isinstance(val, str) and ":" in val:
                    return val.strip()
    for env_k in ("BOT_TOKEN", "TOKEN"):
        val = os.getenv(env_k)
        if val and ":" in val:
            return val.strip()
    return ""

# ─────────────────── BUILT-IN TEXT ENGINE (_textimg) ───────────────────
try:
    from ._textimg import draw_text
except Exception:
    def _load_pil_font(font_name: str, size: int) -> ImageFont.FreeTypeFont:
        base_dir = Path(__file__).parent
        candidates = [
            base_dir / "assets" / font_name,
            base_dir / "acid" / font_name,
            base_dir.parent / "assets" / font_name,
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
            Path("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"),
        ]
        for p in candidates:
            if p.exists():
                try:
                    return ImageFont.truetype(str(p), size)
                except Exception:
                    continue
        try:
            return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
        except Exception:
            return ImageFont.load_default()

    def draw_text(
        img: Image.Image,
        xy: tuple,
        text: str,
        size: int,
        fill=(255, 255, 255, 255),
        max_width: Optional[int] = None,
        min_size: int = 24,
        primary: str = "Poppins-Bold.ttf",
    ):
        draw = ImageDraw.Draw(img)
        clean_t = str(text or "User").strip() or "User"
        cur_size = size
        font = _load_pil_font(primary, cur_size)
        if max_width:
            while cur_size > min_size:
                bbox = draw.textbbox((0, 0), clean_t, font=font)
                if (bbox[2] - bbox[0]) <= max_width:
                    break
                cur_size -= 2
                font = _load_pil_font(primary, cur_size)
        draw.text(xy, clean_t, fill=fill, font=font)

# ─────────────────────────── SMART PATHS ───────────────────────────
_MOD_DIR = Path(__file__).parent
if (_MOD_DIR / "assets" / "welcome_card.png").exists():
    _BASE = _MOD_DIR / "assets"
elif (_MOD_DIR / "acid" / "welcome_card.png").exists():
    _BASE = _MOD_DIR / "acid"
elif (_MOD_DIR.parent / "assets" / "welcome_card.png").exists():
    _BASE = _MOD_DIR.parent / "assets"
elif (_MOD_DIR.parent / "acid" / "welcome_card.png").exists():
    _BASE = _MOD_DIR.parent / "acid"
else:
    _BASE = _MOD_DIR / "assets"

CARD_PATH = str(_BASE / "welcome_card.png")
FALLBACK_PIC = str(_BASE / "upic.png")

# ─────────────────────────── TEXT ────────────────────────────
BTN_VIEW = "ᴠɪєᴡ ϻєϻʙєʀ"
BTN_ADD = "ᴧᴅᴅ ϻє ᴛσ ʏσυʀ ɢʀσυᴘ"

CAPTION_TXT = """<tg-emoji emoji-id="5361734891975228533">✨</tg-emoji> <b>✦ 𝗪𝗘𝗟𝗖𝗢𝗠𝗘 ✦</b> <tg-emoji emoji-id="5361734891975228533">✨</tg-emoji>
<tg-emoji emoji-id="6321231062642986364">✈️</tg-emoji> <b>{chat_title}</b> <tg-emoji emoji-id="5172484558305625218">⭐</tg-emoji>

<blockquote><tg-emoji emoji-id="5224298992224977817">🕊️</tg-emoji> <b>𝗡𝗔𝗠𝗘</b> » {mention}
<tg-emoji emoji-id="5294375377978797212">💎</tg-emoji> <b>𝗨𝗦𝗘𝗥 𝗜𝗗</b> » <code>{uid}</code>
<tg-emoji emoji-id="5422614979654201713">🌈</tg-emoji> <b>𝗨𝗦𝗘𝗥</b> » {uname}
<tg-emoji emoji-id="5294232961158229658">⚡</tg-emoji> <b>𝗠𝗘𝗠𝗕𝗘𝗥𝗦</b> » <code>{count}</code></blockquote>

<tg-emoji emoji-id="4996980495100150380">❤️</tg-emoji> <b>Powered by</b> <a href="https://t.me/MGB_NOT_FREE_1"><b>@MGB_NOT_FREE_1</b></a> <tg-emoji emoji-id="6319076999105087378">🎵</tg-emoji>"""

# ─────────────────────── ANTI-SPAM & STATE ───────────────────────
JOIN_THRESHOLD = 20
TIME_WINDOW = 10
COOL_MINUTES = 5
WELCOME_LIMIT = 5

last_messages: dict[int, list] = {}
_local_state: dict[int, dict] = {}
_recent_joins: dict[tuple[int, int], float] = {}

def _col():
    try:
        if db and hasattr(db, "db") and hasattr(db.db, "welcome"):
            return db.db.welcome
    except Exception:
        pass
    return None

def _sync_col():
    try:
        mdb = _get_sync_db() if _get_sync_db else None
        if mdb is not None:
            return mdb["welcome"]
    except Exception:
        pass
    return None

async def is_on(chat_id: int) -> bool:
    col = _sync_col()
    if col is not None:
        try:
            doc = col.find_one({"_id": chat_id}, {"state": 1})
            return (doc or {}).get("state", "on") == "on"
        except Exception:
            pass
    return _local_state.get(chat_id, {}).get("state", "on") == "on"

async def set_state(chat_id: int, flag: str) -> None:
    col = _sync_col()
    if col is not None:
        try:
            update = {"$set": {"state": flag}}
            if flag == "on":
                update["$unset"] = {"cool_until": ""}
            col.update_one({"_id": chat_id}, update, upsert=True)
            return
        except Exception:
            pass
    st = _local_state.setdefault(chat_id, {})
    st["state"] = flag
    if flag == "on":
        st.pop("cool_until", None)

async def bump(chat_id: int, time_window: int = 8) -> int:
    now = datetime.now(timezone.utc)
    st = _local_state.setdefault(chat_id, {})
    last_ts: Optional[datetime] = st.get("last_ts")
    if last_ts and (now - last_ts).total_seconds() <= time_window:
        cnt = int(st.get("join_cnt") or 0) + 1
    else:
        cnt = 1
    st["last_ts"] = now
    st["join_cnt"] = cnt
    return cnt

async def cool(chat_id: int, cool_minutes: int = 10) -> None:
    now = datetime.now(timezone.utc)
    st = _local_state.setdefault(chat_id, {})
    st["state"] = "off"
    st["cool_until"] = now + timedelta(minutes=cool_minutes)
    await set_state(chat_id, "off")

async def auto_on(chat_id: int) -> bool:
    now = datetime.now(timezone.utc)
    st = _local_state.get(chat_id, {})
    cool_until: Optional[datetime] = st.get("cool_until")
    if cool_until and now >= cool_until:
        await set_state(chat_id, "on")
        return True
    return False
# ═══════════════════════════════════════════════════════════
#  HTML COLORED BUTTONS (sendRichMessage + <tg-button>)
# ═══════════════════════════════════════════════════════════
_http: Optional[aiohttp.ClientSession] = None

def _get_session() -> aiohttp.ClientSession:
    global _http
    if _http is None or _http.closed:
        _http = aiohttp.ClientSession()
    return _http

def styled_button(text: str, url: str, style: str = "primary") -> dict:
    return {"text": text, "url": url, "style": style or "primary"}

def _to_markup(buttons: list[list[dict]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(b["text"], url=b["url"]) for b in row] for row in buttons]
    )

def _build_buttons_html(buttons: list[list[dict]]) -> str:
    rows_html = []
    for row in buttons:
        btns_html = []
        for b in row:
            style = b.get("style") or "primary"
            text = html.escape(str(b.get("text", "")))
            if "url" in b:
                url = html.escape(str(b["url"]), quote=True)
                emo = '<tg-emoji emoji-id="5224298992224977817">🕊️</tg-emoji> ' if "openmessage" in url else '<tg-emoji emoji-id="5206208353751024833">✈️</tg-emoji> '
                btns_html.append(f'<tg-button type="url" style="{style}" url="{url}">{emo}{text}</tg-button>')
            elif "callback_data" in b:
                data = html.escape(str(b["callback_data"]), quote=True)
                btns_html.append(f'<tg-button type="callback_data" style="{style}" data="{data}">{text}</tg-button>')
        if btns_html:
            rows_html.append(f'<tg-button-row align="center">{"".join(btns_html)}</tg-button-row>')
    return "".join(rows_html)

async def _send_media_colored(chat_id: int, path: str, caption: str, buttons: list[list[dict]]):
    token = _get_bot_token()
    if not token:
        return None

    session = _get_session()
    timeout = aiohttp.ClientTimeout(total=30, connect=10)
    btn_html = _build_buttons_html(buttons)
    clean_caption = re.sub(r'<a\s+href=([^"\'>\s]+)>', r'<a href="\1">', caption).replace("\n", "<br>")
    full_html = f'<img src="tg://photo?id=welcome_cover"/><br>{clean_caption}<br><br>{btn_html}'

    rich_url = f"https://api.telegram.org/bot{token}/sendRichMessage"
    try:
        rich_payload = {
            "html": full_html,
            "media": [
                {
                    "id": "welcome_cover",
                    "media": {"type": "photo", "media": "attach://welcome_cover"},
                }
            ],
        }
        form = aiohttp.FormData()
        form.add_field("chat_id", str(chat_id))
        form.add_field("rich_message", json.dumps(rich_payload, ensure_ascii=False))
        with open(path, "rb") as f:
            form.add_field("welcome_cover", f.read(), filename="welcome.png", content_type="image/png")

        async with session.post(rich_url, data=form, timeout=timeout) as resp:
            data = await resp.json(content_type=None)
        if data.get("ok"):
            res = data["result"]
            return {"chat_id": res["chat"]["id"], "message_id": res["message_id"]}
    except Exception as e:
        logger.debug(f"Welcome sendRichMessage failed: {e}")

    photo_url = f"https://api.telegram.org/bot{token}/sendPhoto"
    try:
        std_btns = [[{"text": b["text"], "url": b["url"]} for b in row] for row in buttons]
        form = aiohttp.FormData()
        form.add_field("chat_id", str(chat_id))
        form.add_field("caption", caption)
        form.add_field("parse_mode", "HTML")
        form.add_field("reply_markup", json.dumps({"inline_keyboard": std_btns}))
        with open(path, "rb") as f:
            form.add_field("photo", f.read(), filename="welcome.png", content_type="image/png")

        async with session.post(photo_url, data=form, timeout=timeout) as resp:
            data = await resp.json(content_type=None)
        if data.get("ok"):
            res = data["result"]
            return {"chat_id": res["chat"]["id"], "message_id": res["message_id"]}
    except Exception as e:
        logger.warning(f"Welcome fallback sendPhoto error: {e}")
    return None

# ═══════════════════════════════════════════════════════════
#  IMAGE BUILDER
# ═══════════════════════════════════════════════════════════
def _cooldown_minutes(burst: int, threshold: int = JOIN_THRESHOLD, base: int = COOL_MINUTES) -> int:
    if burst < threshold:
        return 0
    extra = max(0, burst - threshold)
    return min(60, base + extra * 2)

def _circle(im: Image.Image, d: int) -> Image.Image:
    im = ImageOps.fit(im.convert("RGB"), (d, d), Image.LANCZOS).convert("RGBA")
    k = 4
    mask = Image.new("L", (d * k, d * k), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d * k - 1, d * k - 1), fill=255)
    im.putalpha(mask.resize((d, d), Image.LANCZOS))
    return im

AV_CENTER = (424, 435)
AV_RADIUS = 176
BADGE_BOX = (326, 570, 524, 632)
BADGE_RADIUS = 31
NAME_X, NAME_CAP_TOP, NAME_SIZE, NAME_MAXW = 704, 385, 76, 600
ID_X, ID_CAP_TOP, USER_CAP_TOP, ROW_SIZE, ROW_MAXW = 840, 523, 624, 37, 600
FONT_NAME, FONT_ROW = "Poppins-Bold.ttf", "Poppins-Medium.ttf"
TEXT_DARK = (34, 30, 72, 255)
NAME_GRAD = ((92, 70, 226), (150, 72, 232), (214, 62, 172))

def _cap_offset(size: int, font: str) -> int:
    try:
        probe = Image.new("RGBA", (size * 3, size * 3), (0, 0, 0, 0))
        draw_text(probe, (0, 0), "H", size, fill=(255, 255, 255, 255), primary=font)
        bbox = probe.getbbox()
        return bbox[1] if bbox else 0
    except Exception:
        return 0

def _put_text(img, x, cap_top, text, size, maxw, font, fill=None, gradient=None):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    off = _cap_offset(size, font)
    draw_text(layer, (x, cap_top - off), text, size, fill=(255, 255, 255, 255), max_width=maxw, min_size=24, primary=font)
    bbox = layer.getbbox()
    if not bbox:
        return
    if gradient:
        w = max(1, bbox[2] - bbox[0])
        strip = Image.new("RGB", (w, 1))
        for i in range(w):
            u = i / max(1, w - 1) * (len(gradient) - 1)
            k = min(int(u), len(gradient) - 2)
            c = [round(gradient[k][j] + (gradient[k + 1][j] - gradient[k][j]) * (u - k)) for j in range(3)]
            strip.putpixel((i, 0), tuple(c))
        tint = Image.new("RGB", img.size, (255, 255, 255))
        tint.paste(strip.resize((w, img.height)), (bbox[0], 0))
    else:
        tint = Image.new("RGB", img.size, (fill or TEXT_DARK)[:3])
    rgb = ImageChops.multiply(layer.convert("RGB"), tint)
    layer = Image.merge("RGBA", (*rgb.split(), layer.getchannel("A")))
    img.alpha_composite(layer)

def _badge_mask(size: tuple) -> Image.Image:
    k = 4
    x0, y0, x1, y1 = BADGE_BOX
    m = Image.new("L", (size[0] * k, size[1] * k), 0)
    ImageDraw.Draw(m).rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), radius=BADGE_RADIUS * k, fill=255)
    return m.resize(size, Image.LANCZOS)

def _open_avatar(av: Optional[str]) -> Image.Image:
    if av and os.path.exists(av):
        try:
            return Image.open(av)
        except Exception:
            pass
    if os.path.exists(FALLBACK_PIC):
        try:
            return Image.open(FALLBACK_PIC)
        except Exception:
            pass
    return Image.new("RGBA", (400, 400), (92, 70, 226, 255))

def _open_card() -> Image.Image:
    if os.path.exists(CARD_PATH):
        return Image.open(CARD_PATH).convert("RGBA")
    return Image.new("RGBA", (1672, 941), (20, 18, 40, 255))

def build_pic(av: Optional[str], fn: str, uid: int, un: str) -> str:
    card = _open_card()
    base = card.copy()
    d = AV_RADIUS * 2
    cx, cy = AV_CENTER
    card.alpha_composite(_circle(_open_avatar(av), d), (cx - AV_RADIUS, cy - AV_RADIUS))
    if os.path.exists(CARD_PATH):
        card.paste(base, (0, 0), _badge_mask(card.size))
    _put_text(card, NAME_X, NAME_CAP_TOP, fn, NAME_SIZE, NAME_MAXW, FONT_NAME, gradient=NAME_GRAD)
    _put_text(card, ID_X, ID_CAP_TOP, str(uid), ROW_SIZE, ROW_MAXW, FONT_ROW, fill=TEXT_DARK)
    _put_text(card, ID_X, USER_CAP_TOP, un, ROW_SIZE, ROW_MAXW, FONT_ROW, fill=TEXT_DARK)
    os.makedirs("downloads", exist_ok=True)
    path = f"downloads/welcome_{uid}.png"
    card.convert("RGB").save(path)
    return path

# ═══════════════════════════════════════════════════════════
#  /welcome on | off
# ═══════════════════════════════════════════════════════════
async def _is_admin(client, chat_id: int, user_id: int) -> bool:
    sudoers = getattr(app, "sudoers", None) or []
    owner_id = getattr(config, "OWNER_ID", None)
    if user_id in sudoers or (owner_id and user_id == owner_id):
        return True
    try:
        mem = await client.get_chat_member(chat_id, user_id)
        return mem.status in (enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.OWNER)
    except Exception:
        return False

@app.on_message(filters.command(["welcome"], prefixes=["/", "!", "."]) & filters.group)
async def welcome_toggle(client, m: Message):
    if not m.from_user:
        return
    if not await _is_admin(client, m.chat.id, m.from_user.id):
        return await m.reply_text("<blockquote>❌  σηʟʏ ᴧᴅϻɪηs ᴄᴧη υsє ᴛʜɪs ᴄσϻϻᴧηᴅ.</blockquote>", parse_mode=enums.ParseMode.HTML)

    state = "єηᴧʙʟєᴅ" if await is_on(m.chat.id) else "ᴅɪsᴧʙʟєᴅ"
    if len(m.command) < 2 or m.command[1].lower() not in ("on", "off", "enable", "disable"):
        return await m.reply_text(
            f"<blockquote>👋  ᴡєʟᴄσϻє ϻєssᴧɢєs: <b>{state}</b></blockquote>\n\n"
            "<blockquote><b>υsᴧɢє:</b>\n"
            "▸  <code>/welcome on</code>\n"
            "▸  <code>/welcome off</code></blockquote>",
            parse_mode=enums.ParseMode.HTML,
        )

    flag = "on" if m.command[1].lower() in ("on", "enable") else "off"
    await set_state(m.chat.id, flag)
    await m.reply_text(
        "<blockquote>✅  ᴡєʟᴄσϻє ϻєssᴧɢєs єηᴧʙʟєᴅ.</blockquote>"
        if flag == "on"
        else "<blockquote>✅  ᴡєʟᴄσϻє ϻєssᴧɢєs ᴅɪsᴧʙʟєᴅ.</blockquote>",
        parse_mode=enums.ParseMode.HTML,
    )

# ═══════════════════════════════════════════════════════════
#  WELCOME HANDLERS (BOTH MEMBER UPDATE & SERVICE MESSAGE)
# ═══════════════════════════════════════════════════════════
_bg_tasks: set = set()
_card_sem: Optional[asyncio.Semaphore] = None

def _get_card_sem() -> asyncio.Semaphore:
    global _card_sem
    if _card_sem is None:
        _card_sem = asyncio.Semaphore(3)
    return _card_sem

async def _trigger_welcome(client, chat, user):
    if not user or user.is_bot:
        return
    me_id = getattr(getattr(client, "me", None), "id", None)
    if me_id and user.id == me_id:
        return

    cid = chat.id
    now_t = time.time()
    key = (cid, user.id)
    if now_t - _recent_joins.get(key, 0) < 12:
        return
    _recent_joins[key] = now_t

    if not await is_on(cid):
        if await auto_on(cid):
            try:
                await client.send_message(cid, "**ᴡєʟᴄσϻє ϻєssᴧɢєs ʀє-єηᴧʙʟєᴅ.**")
            except Exception:
                return
        else:
            return

    burst = await bump(cid, TIME_WINDOW)
    if burst >= JOIN_THRESHOLD:
        minutes = _cooldown_minutes(burst, JOIN_THRESHOLD, COOL_MINUTES)
        await cool(cid, minutes)
        try:
            await client.send_message(
                cid,
                f"**ϻᴧssɪᴠє ᴊσɪη ᴅєᴛєᴄᴛєᴅ (x{burst}). ᴡєʟᴄσϻє ϻєssᴧɢєs ᴅɪsᴧʙʟєᴅ ғσʀ {minutes} ϻɪηυᴛєs.**",
            )
        except Exception:
            pass
        return

    task = asyncio.create_task(_send_welcome(client, chat, user))
    _bg_tasks.add(task)
    task.add_done_callback(_bg_tasks.discard)

@app.on_chat_member_updated(filters.group, group=-3)
async def welcome_member_update(client, update: ChatMemberUpdated):
    old = update.old_chat_member
    new = update.new_chat_member
    if not (new and new.status == enums.ChatMemberStatus.MEMBER):
        return
    valid_old = (enums.ChatMemberStatus.LEFT, enums.ChatMemberStatus.BANNED, enums.ChatMemberStatus.RESTRICTED)
    if old and old.status not in valid_old:
        return
    await _trigger_welcome(client, update.chat, new.user)

@app.on_message(filters.new_chat_members & filters.group, group=-2)
async def welcome_service_msg(client, message: Message):
    for user in (message.new_chat_members or []):
        await _trigger_welcome(client, message.chat, user)

async def _send_welcome(client, chat, user) -> None:
    cid = chat.id
    avatar = img = None
    os.makedirs("downloads", exist_ok=True)
    pp_path = f"downloads/pp_{user.id}.png"
    try:
        async def _get_avatar():
            if not user.photo:
                return FALLBACK_PIC if os.path.exists(FALLBACK_PIC) else None
            try:
                got = await asyncio.wait_for(
                    client.download_media(user.photo.big_file_id, file_name=pp_path), timeout=10
                )
                return got or (FALLBACK_PIC if os.path.exists(FALLBACK_PIC) else None)
            except Exception:
                return FALLBACK_PIC if os.path.exists(FALLBACK_PIC) else None

        async def _count():
            try:
                return await client.get_chat_members_count(cid)
            except Exception:
                return "?"

        avatar, members = await asyncio.gather(_get_avatar(), _count())
        name = user.first_name or "υsєʀ"
        uname_txt = user.username or "No Username"

        async with _get_card_sem():
            img = await asyncio.to_thread(build_pic, avatar, name, user.id, uname_txt)

        caption = CAPTION_TXT.format(
            chat_title=html.escape(str(chat.title or "Group")),
            mention=user.mention,
            uid=user.id,
            uname=f"@{html.escape(user.username)}" if user.username else "No Username",
            count=members,
        )

        bot_uname = getattr(getattr(client, "me", None), "username", None) or getattr(app, "username", None) or "MGB_MUSIC_VIBES_BOT"
        from ShizuMusic.utils.emojis import bg_pair, next_phase
        c1, c2 = bg_pair(next_phase())
        buttons = [
            [
                styled_button("𝗩𝗜𝗘𝗪", f"tg://openmessage?user_id={user.id}", c1),
                styled_button("𝗔𝗗𝗗 𝗠𝗘", f"https://t.me/{bot_uname}?startgroup=true", c2),
            ],
        ]

        sent = await _send_media_colored(cid, img, caption, buttons)
        if not sent:
            sent = await client.send_photo(
                cid, img, caption=caption, reply_markup=_to_markup(buttons), parse_mode=enums.ParseMode.HTML
            )

        last_messages.setdefault(cid, []).append(sent)
        if len(last_messages[cid]) > WELCOME_LIMIT:
            old_msg = last_messages[cid].pop(0)
            try:
                if isinstance(old_msg, dict):
                    await client.delete_messages(old_msg["chat_id"], old_msg["message_id"])
                elif old_msg:
                    await old_msg.delete()
            except Exception:
                pass

    except TopicClosed:
        return
    except Exception as e:
        logger.warning(f"Welcome card failed in {cid}: {e}")
        try:
            await client.send_message(cid, f"🎉  ᴡєʟᴄσϻє, {user.mention}!", parse_mode=enums.ParseMode.HTML)
        except Exception:
            return
    finally:
        for f in (avatar, img, pp_path):
            if f and os.path.exists(f) and str(_BASE) not in os.path.abspath(f):
                try:
                    os.remove(f)
                except Exception:
                    pass
    
