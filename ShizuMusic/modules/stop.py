# ═══════════════════════════════════════════════════════════════
#                     🎵 MGB NOT FREE CODER
#
#                   © 2026 MGB NOT FREE CODER
# ═══════════════════════════════════════════════════════════════

from pyrogram import filters
from pyrogram.types import Message

from ShizuMusic import bot
from ShizuMusic.core.call import leave_vc
from ShizuMusic.core.channels import target_chat
from ShizuMusic.core.queue import clear_queue
from ShizuMusic.modules.block import group_allowed, user_allowed
from ShizuMusic.modules.seek import clear_seek_state
from ShizuMusic.utils.helpers import delete_file
from ShizuMusic.utils.language import chat_strings
from ShizuMusic.utils.permissions import is_user_authorized
from richgram import rich_heading, rich_note, rich_send


@bot.on_message(
    filters.group
    & filters.command(["stop", "end", "cstop", "cend"])
    & group_allowed
    & user_allowed
)
async def stop_cmd(_, message: Message) -> None:
    chat_id = await target_chat(message)
    if chat_id is None:
        return
    lang = chat_strings(chat_id)
    if not await is_user_authorized(message):
        await rich_send(
            bot, chat_id,
            rich_heading(lang["admin_only_title"], level=3)
            + rich_note(lang["admin_only_note"]),
        )
        return

    clear_seek_state(chat_id)
    await leave_vc(chat_id)
    await rich_send(
        bot, chat_id,
        rich_heading(lang["stop_stopped_title"], level=3)
        + rich_note(lang["stop_stopped_note"]),
    )


@bot.on_message(
    filters.group
    & filters.command(["clear", "cclear"])
    & group_allowed
    & user_allowed
)
async def clear_cmd(_, message: Message) -> None:
    chat_id = await target_chat(message)
    if chat_id is None:
        return
    lang = chat_strings(chat_id)
    if not await is_user_authorized(message):
        await rich_send(
            bot, chat_id,
            rich_heading(lang["admin_only_title"], level=3)
            + rich_note(lang["admin_only_note"]),
        )
        return

    for song in clear_queue(chat_id):
        delete_file(song.get("file_path", ""))
    await rich_send(
        bot, chat_id,
        rich_heading(lang["clear_cleared_title"], level=3)
        + rich_note(lang["clear_cleared_note"]),
    )


@bot.on_message(
    filters.group
    & filters.command(["reboot", "creboot"])
    & group_allowed
    & user_allowed
)
async def reboot_cmd(_, message: Message) -> None:
    chat_id = await target_chat(message)
    if chat_id is None:
        return
    lang = chat_strings(chat_id)
    if not await is_user_authorized(message):
        await rich_send(
            bot, chat_id,
            rich_heading(lang["admin_only_title"], level=3)
            + rich_note(lang["admin_only_note"]),
        )
        return

    clear_seek_state(chat_id)
    await leave_vc(chat_id)
    await rich_send(
        bot, chat_id,
        rich_heading(lang["reboot_title"], level=3)
        + rich_note(lang["reboot_note"]),
    )
