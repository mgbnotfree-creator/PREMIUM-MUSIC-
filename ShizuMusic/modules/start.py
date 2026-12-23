# ═══════════════════════════════════════════════════════════════
#                     🎵 MGB NOT FREE CODER
#
#                   © 2026 MGB NOT FREE CODER
# ═══════════════════════════════════════════════════════════════

import asyncio
import random

from pyrogram import filters
from pyrogram.enums import ChatType
from pyrogram.errors import FloodWait
from pyrogram.types import Message

import config
from ShizuMusic import bot
from ShizuMusic.modules.block import user_allowed
from ShizuMusic.strings import DEFAULT_LANG, get_string
from ShizuMusic.utils.buttons import (
    help_menu_kb,
    make_admin_kb,
    start_group_kb,
    start_private_kb,
)
from ShizuMusic.utils.color_cycle import start_color_cycle
from ShizuMusic.utils.db import add_broadcast_chat, add_served_chat, add_served_user
from ShizuMusic.utils.language import chat_strings
from ShizuMusic.utils.logs import logger_active
from richgram import (
    rich_details,
    rich_esc,
    rich_heading,
    rich_img,
    rich_kv_table,
    rich_note,
    rich_send,
    rich_table,
    sanitize_display_name,
)


def _onboarding_body(lang: dict, uid: int, name: str) -> str:
    """Clean private-chat onboarding text (no duplicate pills above the button grid!)."""
    return (
        rich_note(
            lang["onboarding_greeting"].format(uid, rich_esc(name))
            + lang["onboarding_intro"].format(rich_esc(config.BOT_NAME))
        )
        + rich_details(
            lang["onboarding_features_heading"],
            rich_table(lang["onboarding_features_headers"], lang["onboarding_features_rows"]),
            open=True,
        )
        + rich_details(
            lang["onboarding_why_heading"],
            lang["onboarding_why_body"],
            open=True,
        )
        + rich_note(lang["onboarding_powered_by"])
    )


@bot.on_message(filters.command("start") & user_allowed)
async def start_handler(_, message: Message) -> None:
    uid       = message.from_user.id if message.from_user else 0
    name      = sanitize_display_name(message.from_user.first_name) if message.from_user else "User"
    chat_id   = message.chat.id
    chat_type = message.chat.type
    photo     = random.choice(config.START_PHOTOS)
    lang      = chat_strings(chat_id)

    try:
        await message.delete()
    except Exception:
        pass

    try:
        add_served_user(uid)
        add_served_chat(chat_id)
    except Exception:
        pass

    if chat_type == ChatType.PRIVATE:
        caption = rich_img(photo) + _onboarding_body(lang, uid, name)
        kb = start_private_kb(lang, phase=0)

        try:
            sent = await rich_send(bot, chat_id, caption + kb)
        except FloodWait as fw:
            await asyncio.sleep(fw.value + 1)
            sent = await rich_send(bot, chat_id, caption + kb)

        if sent:
            start_color_cycle(
                sent,
                caption,
                lambda ph, _l=lang: start_private_kb(_l, phase=ph),
                interval=4.0,
                cycles=16,
                start_phase=0,
            )

        try:
            add_broadcast_chat(chat_id, "private")
        except Exception:
            pass

        if logger_active():
            try:
                en = get_string(DEFAULT_LANG)
                logger_caption = (
                    rich_heading(en["logger_newuser_title"], level=2)
                    + rich_kv_table([
                        (en["kv_name"], f'<a href="tg://user?id={uid}">{rich_esc(name)}</a>'),
                    ])
                )
                await rich_send(bot, config.LOGGER_ID, logger_caption)
            except Exception as e:
                print(f"[start_handler] Failed to send LOGGER_ID message: {e}")

    else:
        chat_title = message.chat.title or "this chat"
        mention = f'<a href="tg://user?id={uid}">{rich_esc(name)}</a>'

        caption = (
            rich_img(photo)
            + f"<p>{lang['group_thanks_title'].format(mention, rich_esc(config.BOT_NAME))}</p>"
            + rich_note(lang["group_thanks_note"].format(rich_esc(chat_title), rich_esc(name)))
        )
        kb = start_group_kb(lang, phase=0)

        try:
            sent = await rich_send(bot, chat_id, caption + kb)
        except FloodWait as fw:
            await asyncio.sleep(fw.value + 1)
            sent = await rich_send(bot, chat_id, caption + kb)

        if sent:
            start_color_cycle(
                sent,
                caption,
                lambda ph, _l=lang: start_group_kb(_l, phase=ph),
                interval=4.0,
                cycles=16,
                start_phase=0,
            )

        admin_msg = (
            rich_heading(lang["group_admin_request_title"], level=2)
            + rich_note(lang["group_admin_request_note1"])
            + rich_note(lang["group_admin_request_note2"])
        )
        me_id = (await bot.get_me()).id
        admin_kb = make_admin_kb(me_id, styled=True, lang=lang, phase=0)
        try:
            admin_sent = await rich_send(bot, chat_id, admin_msg + admin_kb)
            if admin_sent:
                start_color_cycle(
                    admin_sent,
                    admin_msg,
                    lambda ph, _id=me_id, _l=lang: make_admin_kb(_id, styled=True, lang=_l, phase=ph),
                    interval=4.0,
                    cycles=12,
                    start_phase=0,
                )
        except Exception:
            pass

        try:
            add_broadcast_chat(chat_id, "group")
        except Exception:
            pass


@bot.on_message(filters.command("help") & user_allowed)
async def help_handler(_, message: Message) -> None:
    uid   = message.from_user.id if message.from_user else 0
    name  = sanitize_display_name(message.from_user.first_name) if message.from_user else "User"
    lang  = chat_strings(message.chat.id)
    photo = random.choice(config.START_PHOTOS)

    try:
        await message.delete()
    except Exception:
        pass

    caption = (
        rich_heading(lang["help_pick_category_title"], level=3)
        + rich_img(photo)
        + rich_note(lang["help_pick_category_note"].format(uid, rich_esc(name)))
        + rich_details(
            lang["help_features_heading"],
            rich_table(lang["onboarding_features_headers"], lang["help_features_rows"]),
            open=True,
        )
        + rich_note(lang["onboarding_powered_by"])
    )
    kb = help_menu_kb(lang, phase=0)
    sent = await rich_send(bot, message.chat.id, caption + kb)
    if sent:
        start_color_cycle(
            sent,
            caption,
            lambda ph, _l=lang: help_menu_kb(_l, phase=ph),
            interval=4.0,
            cycles=16,
            start_phase=0,
        )
