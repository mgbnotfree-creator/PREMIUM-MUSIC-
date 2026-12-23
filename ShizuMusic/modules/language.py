# ═══════════════════════════════════════════════════════════════
#                     .˚♬ MGB NOT FREE CODER .˚✦
#                    © 2026 MGB NOT FREE CODER
# ═══════════════════════════════════════════════════════════════

from pyrogram import filters
from pyrogram.enums import ChatType
from pyrogram.types import CallbackQuery, Message

from ShizuMusic import bot
from ShizuMusic.modules.block import group_allowed, user_allowed
from ShizuMusic.strings import languages_present
from ShizuMusic.utils.buttons import language_kb
from ShizuMusic.utils.color_cycle import start_color_cycle, stop_color_cycle
from ShizuMusic.utils.db import get_chat_lang, set_chat_lang
from ShizuMusic.utils.language import chat_strings
from ShizuMusic.utils.permissions import is_user_authorized
from richgram import rich_edit, rich_heading, rich_note, rich_send


def _head(lang: dict) -> str:
    return rich_heading(lang["lang_title"], level=3) + rich_note(lang["lang_1"])


@bot.on_message(
    filters.command(["language", "setlang", "lang"])
    & group_allowed
    & user_allowed
)
async def language_cmd(_, message: Message) -> None:
    chat_id = message.chat.id
    is_private = message.chat.type == ChatType.PRIVATE
    lang = chat_strings(chat_id)
    cur = get_chat_lang(chat_id)
    head = _head(lang)
    sent = await rich_send(
        bot, chat_id,
        head + language_kb(languages_present, cur, lang=lang, show_home=is_private, phase=0),
    )
    if sent:
        start_color_cycle(
            sent,
            head,
            lambda ph, _c=cur, _l=lang, _p=is_private: language_kb(
                languages_present, _c, lang=_l, show_home=_p, phase=ph
            ),
            interval=4.0,
            cycles=16,
            start_phase=0,
        )


@bot.on_callback_query(filters.regex(r"^show_lang$"))
async def show_lang_cb(_, cbq: CallbackQuery) -> None:
    stop_color_cycle(cbq.message.chat.id, cbq.message.id)
    await cbq.answer()
    chat_id = cbq.message.chat.id
    is_private = cbq.message.chat.type == ChatType.PRIVATE
    lang = chat_strings(chat_id)
    cur = get_chat_lang(chat_id)
    head = _head(lang)
    try:
        await cbq.message.delete()
    except Exception:
        pass
    sent = await rich_send(
        bot, chat_id,
        head + language_kb(languages_present, cur, lang=lang, show_home=is_private, phase=0),
    )
    if sent:
        start_color_cycle(
            sent,
            head,
            lambda ph, _c=cur, _l=lang, _p=is_private: language_kb(
                languages_present, _c, lang=_l, show_home=_p, phase=ph
            ),
            interval=4.0,
            cycles=16,
            start_phase=0,
        )


@bot.on_callback_query(filters.regex(r"^setlang:(.+)$"))
async def language_cb(_, cbq: CallbackQuery) -> None:
    chat_id = cbq.message.chat.id
    is_private = cbq.message.chat.type == ChatType.PRIVATE
    lang = chat_strings(chat_id)

    if not is_private and not await is_user_authorized(cbq):
        await cbq.answer(lang["lang_5"], show_alert=True)
        return

    code = cbq.data.split(":", 1)[1]
    if code not in languages_present:
        await cbq.answer(lang["lang_3"], show_alert=True)
        return
    if code == get_chat_lang(chat_id):
        await cbq.answer(lang["lang_4"], show_alert=True)
        return

    stop_color_cycle(cbq.message.chat.id, cbq.message.id)
    set_chat_lang(chat_id, code)
    if not is_private and cbq.from_user:
        try:
            set_chat_lang(cbq.from_user.id, code)
        except Exception:
            pass

    new_lang = chat_strings(chat_id)
    await cbq.answer(new_lang["lang_2"], show_alert=True)
    try:
        head = _head(new_lang)
        sent = await rich_edit(
            cbq.message,
            head + language_kb(languages_present, code, lang=new_lang, show_home=is_private, phase=0),
        ) or cbq.message
        if sent:
            start_color_cycle(
                sent,
                head,
                lambda ph, _c=code, _l=new_lang, _p=is_private: language_kb(
                    languages_present, _c, lang=_l, show_home=_p, phase=ph
                ),
                interval=4.0,
                cycles=16,
                start_phase=0,
            )
    except Exception:
        pass
