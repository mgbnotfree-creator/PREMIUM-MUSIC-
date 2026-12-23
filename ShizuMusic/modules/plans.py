# ═══════════════════════════════════════════════════════════════
#                     🎵 MGB NOT FREE CODER
#
#                   © 2026 MGB NOT FREE CODER
# ═══════════════════════════════════════════════════════════════

from pyrogram import filters
from pyrogram.types import Message

import config
from ShizuMusic import bot
from ShizuMusic.modules.block import group_allowed, user_allowed
from ShizuMusic.utils.buttons import OWNER_URL, PAYMENT_QR_URL, _grid, _row, _tg_btn, _url_btn
from ShizuMusic.utils.color_cycle import start_color_cycle
from ShizuMusic.utils.emojis import (
    E_BOLT,
    E_CHECK,
    E_CROSS,
    E_DIAMOND,
    E_DIAMOND_GRN,
    E_DIAMOND_YEL,
    E_FIRE,
    E_GIFT,
    E_MEGA,
    E_ORIGAMI,
    E_STAR_ANIM,
    E_STAR_GREEN,
    E_STAR_PINK,
    E_STAR_PURPLE,
    E_TG_LOGO,
    bg_pair,
    color_at,
    next_phase,
)
from richgram import (
    rich_details,
    rich_esc,
    rich_heading,
    rich_img,
    rich_note,
    rich_send,
    rich_table,
    sanitize_display_name,
)


@bot.on_message(filters.command("plans") & group_allowed & user_allowed)
async def plans_command_handler(_, message: Message) -> None:
    name    = sanitize_display_name(message.from_user.first_name) if message.from_user else "User"
    chat_id = message.chat.id

    try:
        await message.delete()
    except Exception:
        pass

    headers = [f"{E_DIAMOND} <b>PLAN</b>", f"{E_DIAMOND_YEL} <b>PRICE</b>", f"{E_BOLT} <b>REQ/DAY</b>"]
    rows = [
        [f"{E_GIFT} Free",             "Free",   "100"],
        [f"{E_STAR_GREEN} Lite",       "₹49",    "1,500"],
        [f"{E_STAR_PINK} Basic",       "₹79",    "3,000"],
        [f"{E_STAR_ANIM} Starter",     "₹99",    "5,000"],
        [f"{E_STAR_PURPLE} Standard",  "₹199",   "10,000"],
        [f"{E_DIAMOND_GRN} Pro",       "₹329",   "25,000"],
        [f"{E_DIAMOND} Business",      "₹569",   "50,000"],
        [f"{E_FIRE} Enterprise",       "₹1,099", "100,000"],
    ]

    caption = (
        rich_img(PAYMENT_QR_URL)
        + rich_heading(f"{E_DIAMOND} <b>API SUBSCRIPTION PLANS</b> {E_STAR_ANIM}", level=2)
        + rich_note(f"{E_ORIGAMI} Hello <b>{rich_esc(name)}</b>! {E_STAR_PINK} Scan QR or tap Owner to upgrade.")
        + rich_details(f"{E_BOLT} <b>Plans &amp; Rate Limits</b> {E_DIAMOND_YEL}", rich_table(headers, rows), open=True)
        + rich_note(f"{E_CHECK} After QR payment, send screenshot to Owner or Group to activate instantly.")
    )

    def _build_kb(ph: int = 0) -> str:
        r1a, r1b = bg_pair(ph, 0)
        r2a, r2b = bg_pair(ph, 2)
        c3       = color_at(ph, 1)
        return _grid(
            _row(
                _url_btn("PAY QR",  PAYMENT_QR_URL,         r1a, E_BOLT),
                _url_btn("OWNER",   OWNER_URL,              r1b, E_STAR_ANIM),
            ),
            _row(
                _url_btn("GROUP",   config.SUPPORT_GROUP,   r2a, E_TG_LOGO),
                _url_btn("CHANNEL", config.UPDATES_CHANNEL, r2b, E_MEGA),
            ),
            _row(_tg_btn("CLOSE", "close_help", c3, E_CROSS)),
        )

    try:
        sent = await rich_send(bot, chat_id, caption + _build_kb(0))
        if sent:
            start_color_cycle(sent, caption, _build_kb, interval=4.0, cycles=16, start_phase=0)
    except Exception as e:
        print(f"[plans_command_handler] Error: {e}")
