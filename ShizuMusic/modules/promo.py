# ═══════════════════════════════════════════════════════════════
#                  🥀 MGB NOT FREE CODER 💗
#               © 2026 MGB NOT FREE CODER 🍓
# ═══════════════════════════════════════════════════════════════

import random
import aiohttp
from pyrogram import enums, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

import config
from ShizuMusic import bot
from ShizuMusic.modules.block import group_allowed, user_allowed
from ShizuMusic.utils.buttons import MUSIC_BOT_NAME, MUSIC_BOT_URL, OWNER_URL, _row, _url_btn
from ShizuMusic.utils.emojis import (
    E_BERRY,
    E_BOLT,
    E_CD,
    E_HEART_ANIM,
    E_MEGA,
    E_SPOTIFY,
    E_STAR_ANIM,
    E_TG_APP,
    E_TG_LOGO,
    bg_pair,
    next_phase,
)

_BOT_USERNAME = None

PROMO_IMAGES = [
    "https://i.ibb.co/LXMH418p/uploaded-image.jpg",
    "https://i.ibb.co/Cp5NVjvx/uploaded-image.jpg",
    "https://i.ibb.co/9Hp2dHMs/uploaded-image.jpg",
    "https://i.ibb.co/WNbHdS37/uploaded-image.jpg",
    "https://i.ibb.co/mVnMtcHZ/uploaded-image.jpg",
    "https://i.ibb.co/xtp0rdwq/uploaded-image.jpg",
    "https://i.ibb.co/20f9sJXw/uploaded-image.jpg",
    "https://i.ibb.co/N6hR3YH6/uploaded-image.jpg",
    "https://i.ibb.co/ks4BnCZZ/uploaded-image.jpg",
    "https://i.ibb.co/PG4hQpHm/uploaded-image.jpg",
    "https://i.ibb.co/SDmsMMRF/uploaded-image.jpg",
    "https://i.ibb.co/hRPMstGv/uploaded-image.jpg",
    "https://i.ibb.co/VckR9GtL/uploaded-image.jpg",
    "https://i.ibb.co/MDGLVKD2/uploaded-image.jpg",
    "https://i.ibb.co/JRvwr1qS/uploaded-image.jpg",
    "https://i.ibb.co/qYnk8Sj2/uploaded-image.jpg",
    "https://i.ibb.co/TB53mWhx/uploaded-image.jpg",
    "https://i.ibb.co/zh1wP11d/uploaded-image.jpg",
    "https://i.ibb.co/232czyTT/uploaded-image.jpg",
    "https://i.ibb.co/DgVYqjKH/uploaded-image.jpg",
    "https://i.ibb.co/Vpcfb8M7/uploaded-image.jpg",
    "https://i.ibb.co/F4gQLn27/uploaded-image.jpg",
    "https://i.ibb.co/YT0vWzZs/uploaded-image.jpg",
    "https://i.ibb.co/6R9mXRsb/uploaded-image.jpg",
    "https://i.ibb.co/jPCfz0Y6/uploaded-image.jpg",
    "https://i.ibb.co/bjz5gCw8/uploaded-image.jpg",
    "https://i.ibb.co/B5VxJSnp/uploaded-image.jpg",
    "https://i.ibb.co/bRgqfgCV/uploaded-image.jpg",
    "https://i.ibb.co/JRzRR2TK/uploaded-image.jpg",
    "https://i.ibb.co/7JHdyvDg/uploaded-image.jpg",
    "https://i.ibb.co/xK9xsWfL/uploaded-image.jpg",
    "https://i.ibb.co/HLcBvkWb/uploaded-image.jpg",
    "https://i.ibb.co/YnX0yps/uploaded-image.jpg",
    "https://i.ibb.co/VYWVrVk1/uploaded-image.jpg",
    "https://i.ibb.co/8LxXQHnS/uploaded-image.jpg",
    "https://i.ibb.co/XfqLmYqs/uploaded-image.jpg",
    "https://i.ibb.co/ych4j7SN/uploaded-image.jpg",
    "https://i.ibb.co/YB111tzh/uploaded-image.jpg",
    "https://i.ibb.co/Sg3qzDH/uploaded-image.jpg",
    "https://i.ibb.co/rGr0XMkW/uploaded-image.jpg",
    "https://i.ibb.co/mVJnMhm1/uploaded-image.jpg",
    "https://i.ibb.co/9HPfjy1K/uploaded-image.jpg",
    "https://i.ibb.co/PzbpzjGD/uploaded-image.jpg",
    "https://i.ibb.co/mVQDqVGg/uploaded-image.jpg",
    "https://i.ibb.co/fGGxDLJH/uploaded-image.jpg",
    "https://i.ibb.co/DgTgNRVt/uploaded-image.jpg",
    "https://i.ibb.co/ZzGp75Q9/uploaded-image.jpg",
    "https://i.ibb.co/mVKSdsZ6/uploaded-image.jpg",
    "https://i.ibb.co/VpJ0VRHH/uploaded-image.jpg",
    "https://i.ibb.co/tT20j75p/uploaded-image.jpg",
    "https://i.ibb.co/TxpVRkBM/uploaded-image.jpg",
    "https://i.ibb.co/Pn7KzYd/uploaded-image.jpg",
    "https://i.ibb.co/MrH3z5C/uploaded-image.jpg",
    "https://i.ibb.co/6JH4LZ0k/uploaded-image.jpg",
    "https://i.ibb.co/bgNkVW9s/uploaded-image.jpg",
    "https://i.ibb.co/DHmJL1xN/uploaded-image.jpg",
    "https://i.ibb.co/VYxgH104/uploaded-image.jpg",
    "https://i.ibb.co/9HGfGS6p/uploaded-image.jpg",
    "https://i.ibb.co/kszkYNkC/uploaded-image.jpg",
    "https://i.ibb.co/fGHxQXCg/uploaded-image.jpg",
    "https://i.ibb.co/PGcmJXw4/uploaded-image.jpg",
    "https://i.ibb.co/chb6YRn8/uploaded-image.jpg",
    "https://i.ibb.co/CKZDvQ0S/uploaded-image.jpg",
    "https://i.ibb.co/Xx4Hvw5s/uploaded-image.jpg",
    "https://i.ibb.co/4nMqsdy4/uploaded-image.jpg",
    "https://i.ibb.co/q3wzw41k/uploaded-image.jpg",
    "https://i.ibb.co/kvdh9bP/uploaded-image.jpg",
    "https://i.ibb.co/fY9WMDVz/uploaded-image.jpg",
    "https://i.ibb.co/KxDRsdNs/uploaded-image.jpg",
    "https://i.ibb.co/93H3nvfb/uploaded-image.jpg",
    "https://i.ibb.co/7t9Hbfxq/uploaded-image.jpg",
    "https://i.ibb.co/4gwkDGxm/uploaded-image.jpg",
    "https://i.ibb.co/cS1g750T/uploaded-image.jpg",
    "https://i.ibb.co/HpnM7k0C/uploaded-image.jpg",
    "https://i.ibb.co/FLshfPwm/uploaded-image.jpg",
    "https://i.ibb.co/1GzQ5jDp/uploaded-image.jpg",
    "https://i.ibb.co/Y7qQRxd4/uploaded-image.jpg",
    "https://i.ibb.co/zTJ9fWmD/uploaded-image.jpg",
    "https://i.ibb.co/XxWV4WTG/uploaded-image.jpg",
    "https://i.ibb.co/9kVbs4LS/uploaded-image.jpg",
    "https://i.ibb.co/RkDkPDk6/uploaded-image.jpg",
    "https://i.ibb.co/f3r0p3q/uploaded-image.jpg",
    "https://i.ibb.co/9mFbdpj0/uploaded-image.jpg",
    "https://i.ibb.co/k6WWGcQX/uploaded-image.jpg",
    "https://i.ibb.co/yFXBRxQb/uploaded-image.jpg",
    "https://i.ibb.co/Y4CnRwfV/uploaded-image.jpg",
    "https://i.ibb.co/HfdhzG5F/uploaded-image.jpg",
    "https://i.ibb.co/5WQ1bty3/uploaded-image.jpg",
    "https://i.ibb.co/20xqjmYh/uploaded-image.jpg",
    "https://i.ibb.co/N2rww039/uploaded-image.jpg",
    "https://i.ibb.co/GfMsCgH0/uploaded-image.jpg",
    "https://i.ibb.co/tMyBmNTj/uploaded-image.jpg",
    "https://i.ibb.co/wFH4GhLr/uploaded-image.jpg",
    "https://i.ibb.co/9RKdj23/uploaded-image.jpg",
    "https://i.ibb.co/jPB7xsyB/uploaded-image.jpg",
    "https://i.ibb.co/67bqbYzT/uploaded-image.jpg",
    "https://i.ibb.co/kgVf2F5B/uploaded-image.jpg",
    "https://i.ibb.co/zhdk9pcZ/uploaded-image.jpg",
    "https://i.ibb.co/B1Zxcy5/uploaded-image.jpg",
    "https://i.ibb.co/zMzhGyM/uploaded-image.jpg",
    "https://i.ibb.co/ds45Tgrf/uploaded-image.jpg",
    "https://i.ibb.co/mCgthCCx/uploaded-image.jpg",
    "https://i.ibb.co/pB6B9qHM/uploaded-image.jpg",
    "https://i.ibb.co/NPs4yhn/uploaded-image.jpg",
    "https://i.ibb.co/Jw1n7wZ5/uploaded-image.jpg",
    "https://i.ibb.co/T6b8jn5/uploaded-image.jpg",
    "https://i.ibb.co/QvXh7h7g/uploaded-image.jpg",
    "https://i.ibb.co/JWvmzhWP/uploaded-image.jpg",
    "https://i.ibb.co/23S0n9C7/uploaded-image.jpg",
    "https://i.ibb.co/tff65L7/uploaded-image.jpg",
    "https://i.ibb.co/NdP0fGMG/uploaded-image.jpg",
    "https://i.ibb.co/6zs42kW/uploaded-image.jpg",
    "https://i.ibb.co/mV8ZHyR4/uploaded-image.jpg",
    "https://i.ibb.co/Jww2Jnn4/uploaded-image.jpg",
    "https://i.ibb.co/BVRKg4y0/uploaded-image.jpg",
    "https://i.ibb.co/pj3GzGZS/uploaded-image.jpg",
    "https://i.ibb.co/fdQxCLnP/uploaded-image.jpg",
    "https://i.ibb.co/KzBLWYDc/uploaded-image.jpg",
    "https://i.ibb.co/vxZ80hBs/uploaded-image.jpg",
    "https://i.ibb.co/Q3vKJZks/uploaded-image.jpg",
    "https://i.ibb.co/Zpnj9GYL/uploaded-image.jpg",
    "https://i.ibb.co/rRB6NMk9/uploaded-image.jpg",
    "https://i.ibb.co/tpgzsYmX/uploaded-image.jpg",
    "https://i.ibb.co/5XYRMthx/uploaded-image.jpg",
    "https://i.ibb.co/9kJwBT0d/uploaded-image.jpg",
    "https://i.ibb.co/F9B1mVS/uploaded-image.jpg",
    "https://i.ibb.co/v4Y7w2Q0/uploaded-image.jpg",
    "https://i.ibb.co/ds3g4VmW/uploaded-image.jpg",
    "https://i.ibb.co/cXRMrFJQ/uploaded-image.jpg",
    "https://i.ibb.co/HT2ysxSv/uploaded-image.jpg",
    "https://i.ibb.co/v4QgmRYG/uploaded-image.jpg",
    "https://i.ibb.co/gMmz6QW2/uploaded-image.jpg",
    "https://i.ibb.co/FLmSqPqJ/uploaded-image.jpg",
    "https://i.ibb.co/G3tFw8sj/uploaded-image.jpg",
    "https://i.ibb.co/LdWTwfkj/uploaded-image.jpg",
    "https://i.ibb.co/ccGDq3nk/uploaded-image.jpg"
]


async def _get_bot_username(client) -> str:
    global _BOT_USERNAME
    if not _BOT_USERNAME:
        me = await client.get_me()
        _BOT_USERNAME = me.username
    return _BOT_USERNAME


def get_promo_image() -> str:
    return random.choice(PROMO_IMAGES)


def get_promo_caption(user_mention: str = None) -> str:
    greeting = f"Hey {user_mention}, Welcome! {E_HEART_ANIM}\n\n" if user_mention else ""
    return (
        f"<blockquote><b>{E_BERRY} 𝐌𝐆𝐁 𝐍𝐎𝐓 𝐅𝐑𝐄𝐄 𝐂𝐎𝐃𝐄𝐑 {E_STAR_ANIM}</b></blockquote>\n\n"
        f"{greeting}"
        f"{E_CD} <b>𝐏𝐫𝐞𝐦𝐢𝐮𝐦 𝐌𝐮𝐬𝐢𝐜 &amp; 𝐀𝐈 𝐁𝐨𝐭𝐬</b>\n\n"
        f"<blockquote>"
        f"{E_BOLT} <b>𝐔𝐥𝐭𝐫𝐚-𝐇𝐃 𝟕𝟐𝟎𝐩/𝟏𝟎𝟖𝟎𝐩 𝐙𝐞𝐫𝐨-𝐋𝐚𝐠</b>\n"
        f"{E_SPOTIFY} <b>𝟐𝟒×𝟕 𝐇𝐢𝐠𝐡-𝐒𝐩𝐞𝐞𝐝 𝐕𝐏𝐒 𝐇𝐨𝐬𝐭𝐢𝐧𝐠</b>\n"
        f"{E_TG_LOGO} <b>𝐂𝐮𝐬𝐭𝐨𝐦 𝐔𝐈 &amp; 𝐀𝐈 𝐄𝐧𝐠𝐢𝐧𝐞</b>"
        f"</blockquote>\n\n"
        f"<code>Powered By : @MGB_NOT_FREE_1</code>"
    )


def get_rich_buttons_html(bot_username: str) -> str:
    from ShizuMusic.utils.emojis import E_GITHUB_ANIM
    ph = next_phase()
    r1a, r1b = bg_pair(ph, 0)
    r2a, r2b = bg_pair(ph, 2)
    r3a, r3b = bg_pair(ph, 1)
    return (
        _row(
            _url_btn("OWNER",   OWNER_URL,                                      r1a, E_STAR_ANIM),
            _url_btn("GROUP",   config.SUPPORT_GROUP,                           r1b, E_TG_LOGO),
        )
        + _row(
            _url_btn("CHANNEL", config.UPDATES_CHANNEL,                         r2a, E_MEGA),
            _url_btn("ADD ME",  f"https://t.me/{bot_username}?startgroup=true", r2b, E_TG_APP),
        )
        + _row(
            _url_btn(MUSIC_BOT_NAME, MUSIC_BOT_URL,                             r3a, E_SPOTIFY),
            _url_btn("SOURCE",       config.REPO_URL,                           r3b, E_GITHUB_ANIM),
        )
    )


def _fallback_kb(bot_username: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⭐ 𝗢𝗪𝗡𝗘𝗥", url=OWNER_URL),
            InlineKeyboardButton("✈️ 𝗦𝗨𝗣𝗣𝗢𝗥𝗧", url=config.SUPPORT_GROUP),
        ],
        [
            InlineKeyboardButton("📢 𝗨𝗣𝗗𝗔𝗧𝗘𝗦", url=config.UPDATES_CHANNEL),
            InlineKeyboardButton("✈️ 𝗔𝗗𝗗 𝗠𝗘", url=f"https://t.me/{bot_username}?startgroup=true"),
        ],
        [InlineKeyboardButton(f"🎵 {MUSIC_BOT_NAME}", url=MUSIC_BOT_URL)],
    ])


async def send_rich_promo_message(client, chat_id: int, photo_url: str, caption: str, buttons_html: str) -> bool:
    if not client.bot_token:
        return False

    safe_caption = caption.replace("\n", "<br>")
    full_html = f'<img src="tg://photo?id=promo_cover"/><br>{safe_caption}<br><br>{buttons_html}'
    rich_payload = {
        "html": full_html,
        "media": [{"id": "promo_cover", "media": {"type": "photo", "media": photo_url}}],
    }
    url = f"https://api.telegram.org/bot{client.bot_token}/sendRichMessage"
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
            async with session.post(url, json={"chat_id": chat_id, "rich_message": rich_payload}) as resp:
                data = await resp.json(content_type=None)
                return bool(data.get("ok", False))
    except Exception:
        return False


@bot.on_message(filters.command(["promo", "promotion"], prefixes=["/", "!", "."]) & group_allowed & user_allowed)
async def promo_command(client, message: Message):
    m = await message.reply_text(
        f"<blockquote><b>{E_BERRY} 𝐌𝐆𝐁 𝟒𝐊 𝐏𝐫𝐨𝐦𝐨 loading... {E_STAR_ANIM}</b></blockquote>",
        parse_mode=enums.ParseMode.HTML,
    )

    bot_username = await _get_bot_username(client)
    user_mention = message.from_user.mention if message.from_user else None

    caption      = get_promo_caption(user_mention)
    html_buttons = get_rich_buttons_html(bot_username)
    img_url      = get_promo_image()

    sent = await send_rich_promo_message(client, message.chat.id, img_url, caption, html_buttons)
    if not sent:
        try:
            await message.reply_photo(
                photo=img_url,
                caption=caption,
                reply_markup=_fallback_kb(bot_username),
                parse_mode=enums.ParseMode.HTML,
            )
        except Exception:
            await message.reply_text(
                caption,
                reply_markup=_fallback_kb(bot_username),
                parse_mode=enums.ParseMode.HTML,
                disable_web_page_preview=True,
            )

    try:
        await m.delete()
    except Exception:
        pass
