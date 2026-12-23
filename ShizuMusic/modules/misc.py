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
from ShizuMusic.utils.buttons import OWNER_URL, REPO_URL, repo_kb
from ShizuMusic.utils.color_cycle import start_color_cycle
from ShizuMusic.utils.emojis import (
    E_BOLT,
    E_CD,
    E_CHECK,
    E_DIAMOND,
    E_FIRE,
    E_GITHUB_ANIM,
    E_HEART_ANIM,
    E_ORIGAMI,
    E_SPOTIFY,
    E_STAR_ANIM,
    E_STAR_PINK,
    E_TELESCOPE,
    E_TG_LOGO,
)
from ShizuMusic.utils.language import chat_strings
from richgram import (
    rich_details,
    rich_heading,
    rich_kv_table,
    rich_note,
    rich_reply,
)

SOURCE_URL = getattr(config, "REPO_URL", REPO_URL)


@bot.on_message(filters.command("repo") & group_allowed & user_allowed)
async def repo_cmd(_, message: Message) -> None:
    lang = chat_strings(message.chat.id)
    kb = repo_kb(SOURCE_URL, lang, phase=0)
    content = (
        rich_heading(lang["repo_title"], level=3)
        + f"<p>{E_GITHUB_ANIM} <b>Open Source Music Bot</b> by <a href='{OWNER_URL}'><b>@MGB_NOT_FREE_1</b></a> {E_HEART_ANIM}</p>"
        + rich_details(
            f"{E_BOLT} <b>HOSTING SUPPORT</b> {E_STAR_PINK}",
            rich_kv_table([
                (f"{E_CHECK} <b>FREE</b>",    f"{E_STAR_ANIM} Render · Koyeb · Railway"),
                (f"{E_DIAMOND} <b>PREMIUM</b>", f"{E_FIRE} Heroku · VPS (24×7 Zero-Lag)"),
            ]),
            open=True,
        )
        + rich_note(f"{lang['repo_note']} <a href='{SOURCE_URL}'><b>GitHub Repo</b></a> {E_STAR_ANIM}")
    )
    sent = await rich_reply(message, content + kb)
    if sent:
        start_color_cycle(
            sent,
            content,
            lambda ph, _u=SOURCE_URL, _l=lang: repo_kb(_u, _l, phase=ph),
            interval=4.0,
            cycles=16,
            start_phase=0,
        )


@bot.on_message(filters.command("id") & group_allowed & user_allowed)
async def id_cmd(client, message: Message) -> None:
    chat       = message.chat
    your_id    = message.from_user.id if message.from_user else "N/A"
    message_id = message.id
    reply      = message.reply_to_message

    rows = [
        (f"{E_CD} <a href='{message.link}'><b>Message ID</b></a>" if message.link else f"{E_CD} <b>Message ID</b>", f"<code>{message_id}</code>"),
        (f"{E_ORIGAMI} <a href='tg://user?id={your_id}'><b>Your ID</b></a>", f"<code>{your_id}</code>"),
    ]

    args = message.command[1:]
    if args:
        try:
            target    = await client.get_users(args[0])
            target_id = target.id
            rows.append((f"{E_STAR_ANIM} <a href='tg://user?id={target_id}'><b>User ID</b></a>", f"<code>{target_id}</code>"))
        except Exception:
            await rich_reply(message, rich_heading(f"{E_TELESCOPE} <b>User Not Found</b>", level=3))
            return

    if chat.username:
        rows.append((f"{E_TG_LOGO} <a href='https://t.me/{chat.username}'><b>Chat ID</b></a>", f"<code>{chat.id}</code>"))
    else:
        rows.append((f"{E_TG_LOGO} <b>Chat ID</b>", f"<code>{chat.id}</code>"))

    if reply and not getattr(reply, "empty", True):
        if reply.from_user and not getattr(reply, "sender_chat", None):
            rows.append((f"{E_SPOTIFY} <a href='{reply.link}'><b>Replied Msg</b></a>" if reply.link else f"{E_SPOTIFY} <b>Replied Msg</b>", f"<code>{reply.id}</code>"))
            rows.append((f"{E_STAR_PINK} <a href='tg://user?id={reply.from_user.id}'><b>Replied User</b></a>", f"<code>{reply.from_user.id}</code>"))
        fwd_chat = getattr(reply, "forward_from_chat", None)
        if fwd_chat:
            rows.append((f"{E_TG_LOGO} <b>Fwd Channel</b>", fwd_chat.title))
            rows.append((f"{E_BOLT} <b>Fwd ID</b>", f"<code>{fwd_chat.id}</code>"))
        sender_chat = getattr(reply, "sender_chat", None)
        if sender_chat:
            rows.append((f"{E_TG_LOGO} <b>Sender Chat</b>", sender_chat.title))
            rows.append((f"{E_BOLT} <b>Sender ID</b>", f"<code>{sender_chat.id}</code>"))

    await rich_reply(message, rich_heading(f"{E_TELESCOPE} <b>ID INFO</b> {E_STAR_PINK}", level=3) + rich_kv_table(rows))
