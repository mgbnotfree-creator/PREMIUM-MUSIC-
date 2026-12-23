# ═══════════════════════════════════════════════════════════════
#                     🎵 MGB NOT FREE CODER
#
#                   © 2026 MGB NOT FREE CODER
# ═══════════════════════════════════════════════════════════════

import asyncio
import random

from pyrogram.types import CallbackQuery

import config
from ShizuMusic import bot, call_py
from ShizuMusic.core.call import leave_vc
from ShizuMusic.core.player import mark_panel_closed, play_song
from ShizuMusic.core.queue import clear_queue, peek_current, pop_current, queue_size
from ShizuMusic.utils.buttons import (
    OWNER_URL,
    PAYMENT_QR_URL,
    _grid,
    _row,
    _tg_btn,
    _url_btn,
    help_back_kb,
    help_menu_home_kb,
    player_controls_kb,
    start_private_kb,
)
from ShizuMusic.utils.color_cycle import start_color_cycle, stop_color_cycle
from ShizuMusic.utils.db import is_thumbnail_enabled, is_user_blocked_db, set_thumbnail_enabled
from ShizuMusic.utils.emojis import (
    E_ARROW_L,
    E_BOLT,
    E_CHECK,
    E_CROSS,
    E_DIAMOND,
    E_DIAMOND_GRN,
    E_DIAMOND_YEL,
    E_FIRE,
    E_GIFT,
    E_STAR_ANIM,
    E_STAR_GREEN,
    E_STAR_PINK,
    E_STAR_PURPLE,
    E_TWO_HEARTS,
    bg_pair,
    color_at,
)
from ShizuMusic.utils.formatters import parse_dur, short
from ShizuMusic.utils.helpers import delete_file
from ShizuMusic.utils.language import chat_strings
from ShizuMusic.utils.permissions import is_user_authorized
from ShizuMusic.utils.routes import panel_target
from richgram import (
    rich_details,
    rich_edit,
    rich_esc,
    rich_heading,
    rich_img,
    rich_kv_table,
    rich_note,
    rich_send,
    rich_table,
    sanitize_display_name,
)


def _category_html(lang: dict, title: str, desc: str, rows, photo: str = None) -> str:
    html = rich_img(photo) if photo else ""
    return (
        html
        + rich_heading(title, level=3)
        + f"<p>{desc}</p>"
        + rich_table([lang["kv_command"], lang["kv_description"]], rows)
    )


def _onboarding_body(lang: dict, uid: int, name: str) -> str:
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


def _plans_kb(phase: int = 0) -> str:
    r1a, r1b = bg_pair(phase, 0)
    r2a, r2b = bg_pair(phase, 2)
    c3       = color_at(phase, 1)
    return _grid(
        _row(
            _url_btn("PAY QR", PAYMENT_QR_URL,       r1a, E_BOLT),
            _url_btn("OWNER",  OWNER_URL,            r1b, E_STAR_ANIM),
        ),
        _row(
            _url_btn("GROUP",  config.SUPPORT_GROUP, r2a, E_TWO_HEARTS),
            _tg_btn("BACK",    "go_back",            r2b, E_ARROW_L),
        ),
        _row(_tg_btn("CLOSE", "close_help", c3, E_CROSS)),
    )


async def _refresh_player_kb(cbq: CallbackQuery, chat_id: int, lang: dict) -> None:
    try:
        from ShizuMusic.core.player import _now_playing_content, get_panel_content
        from ShizuMusic.modules.seek import get_current_position

        song    = peek_current(chat_id)
        total   = parse_dur(song.get("duration", "0:00")) if song else 0
        elapsed = min(get_current_position(chat_id), total) if song else 0

        content = get_panel_content(chat_id, cbq.message.id)
        if content is None and song:
            content = _now_playing_content(song, lang, is_thumbnail_enabled(chat_id))
        if content is None:
            return

        await rich_edit(
            cbq.message,
            content + player_controls_kb(elapsed, total, chat_id, lang),
        )
    except Exception:
        pass


@bot.on_callback_query()
async def on_callback(client, cbq: CallbackQuery) -> None:
    chat_id = panel_target(cbq.message.chat.id, cbq.message.id)
    user    = cbq.from_user
    data    = cbq.data
    lang    = chat_strings(chat_id)

    if user and is_user_blocked_db(user.id):
        await cbq.answer()
        return

    # Always stop previous color loop on this message before navigating/closing
    if data in ("show_help", "show_plans", "help_plans", "go_back", "close_help", "close_player", "clear", "skip", "stop") or data.startswith("help_"):
        stop_color_cycle(cbq.message.chat.id, cbq.message.id)

    if data in (
        "pause", "resume", "skip", "stop", "clear",
        "seek_10", "seek_20", "thumb_toggle", "autoplay_toggle",
    ):
        if not await is_user_authorized(cbq):
            await cbq.answer(lang["cb_admins_only"], show_alert=True)
            return

    # ── PAUSE ────────────────────────────────────────────────────────────
    if data == "pause":
        try:
            await call_py.pause(chat_id)
            await cbq.answer(lang["cb_paused_toast"])
            await rich_send(
                bot, chat_id,
                rich_heading(lang["pause_title"], level=3)
                + rich_note(lang["cb_by_footer"].format(user.mention)),
            )
        except Exception:
            await cbq.answer(lang["cb_pause_failed_toast"], show_alert=True)

    # ── RESUME ───────────────────────────────────────────────────────────
    elif data == "resume":
        try:
            await call_py.resume(chat_id)
            await cbq.answer(lang["cb_resumed_toast"])
            await rich_send(
                bot, chat_id,
                rich_heading(lang["resume_title"], level=3)
                + rich_note(lang["cb_by_footer"].format(user.mention)),
            )
        except Exception:
            await cbq.answer(lang["cb_resume_failed_toast"], show_alert=True)

    # ── +10s / +20s SKIP (SEEK FORWARD) ──────────────────────────────────
    elif data in ("seek_10", "seek_20"):
        from ShizuMusic.modules.seek import _seek_to, get_current_position

        delta = 10 if data == "seek_10" else 20
        song  = peek_current(chat_id)
        if not song:
            await cbq.answer(lang["cb_queue_empty_toast"], show_alert=True)
            return

        total_sec   = parse_dur(song.get("duration", "0:00"))
        current_pos = get_current_position(chat_id)
        target      = current_pos + delta

        if total_sec <= 0 or current_pos >= total_sec - 2:
            await cbq.answer("Song is almost finished!", show_alert=True)
            return

        target = min(target, max(0, total_sec - 2))
        await cbq.answer(f".˚» +{delta}s Skipped")

        mark_panel_closed(chat_id, cbq.message.id)
        try:
            await cbq.message.delete()
        except Exception:
            pass
        await _seek_to(chat_id, target, cbq.message)

    # ── SKIP ─────────────────────────────────────────────────────────────
    elif data == "skip":
        if not queue_size(chat_id):
            await cbq.answer(lang["cb_queue_empty_toast"], show_alert=True)
            return

        mark_panel_closed(chat_id, cbq.message.id)
        skipped = pop_current(chat_id)
        try:
            delete_file(skipped.get("file_path", ""))
        except Exception:
            pass

        await rich_send(
            bot, chat_id,
            rich_heading(lang["skip_skipped_title"], level=3)
            + rich_kv_table([
                (lang["kv_by"],   user.mention),
                (lang["kv_song"], f"<code>{rich_esc(short(skipped['title']))}</code>"),
            ]),
        )

        nxt = peek_current(chat_id)
        if not nxt:
            try:
                from ShizuMusic.core.autoplay import autoplay_next
                if await autoplay_next(chat_id, skipped):
                    nxt = peek_current(chat_id)
            except Exception:
                pass

        if nxt:
            try:
                from ShizuMusic.core.autoplay import schedule_prefetch
                schedule_prefetch(chat_id, nxt)
            except Exception:
                pass
            await cbq.answer(lang["cb_playing_next_toast"])
            dm = await rich_send(
                bot, chat_id,
                rich_heading(lang["next_track_title"], level=3)
                + rich_kv_table([(lang["kv_song"], f"<code>{rich_esc(short(nxt['title']))}</code>")]),
            )
            await play_song(chat_id, dm, nxt)
        else:
            await cbq.answer(lang["cb_queue_empty_toast"], show_alert=True)

    # ── STOP ─────────────────────────────────────────────────────────────
    elif data == "stop":
        mark_panel_closed(chat_id, cbq.message.id)
        await leave_vc(chat_id)
        await cbq.answer(lang["cb_stopped_toast"])
        await rich_send(
            bot, chat_id,
            rich_heading(lang["stop_stopped_title"], level=3)
            + rich_note(lang["cb_by_footer"].format(user.mention)),
        )

    # ── CLEAR ────────────────────────────────────────────────────────────
    elif data == "clear":
        mark_panel_closed(chat_id, cbq.message.id)
        clear_queue(chat_id)
        await cbq.answer(lang["cb_queue_cleared_toast"])
        await rich_edit(
            cbq.message,
            rich_heading(lang["clear_cleared_title"], level=3)
            + rich_note(lang["cb_by_footer"].format(user.mention)),
        )

    # ── THUMBNAIL TOGGLE ─────────────────────────────────────────────────
    elif data == "thumb_toggle":
        new_state = not is_thumbnail_enabled(chat_id)
        set_thumbnail_enabled(chat_id, new_state)
        await cbq.answer(lang["thumb_enabled_toast"] if new_state else lang["thumb_disabled_toast"])
        await _refresh_player_kb(cbq, chat_id, lang)

    # ── AUTOPLAY TOGGLE ──────────────────────────────────────────────────
    elif data == "autoplay_toggle":
        from ShizuMusic.core.autoplay import toggle_autoplay
        enabled = toggle_autoplay(chat_id)
        await cbq.answer(lang["autoplay_toggle_on_toast"] if enabled else lang["autoplay_toggle_off_toast"])
        await _refresh_player_kb(cbq, chat_id, lang)

    # ── CLOSE PLAYER PANEL ───────────────────────────────────────────────
    elif data == "close_player":
        await cbq.answer()
        mark_panel_closed(chat_id, cbq.message.id)
        try:
            await cbq.message.delete()
        except Exception:
            pass
        try:
            note = await rich_send(
                bot, chat_id,
                rich_note(lang["player_closed_by"].format(user.mention)),
            )
            await asyncio.sleep(2)
            await note.delete()
        except Exception:
            pass

    elif data == "noop":
        await cbq.answer()

    elif data == "close_help":
        await cbq.answer()
        try:
            await cbq.message.delete()
        except Exception:
            pass

    # ── HELP ─────────────────────────────────────────────────────────────
    elif data == "show_help":
        await cbq.answer()
        uid   = cbq.from_user.id
        name  = sanitize_display_name(cbq.from_user.first_name)
        photo = random.choice(config.START_PHOTOS)
        content = (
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
        kb = help_menu_home_kb(lang, phase=0)
        if getattr(cbq.message, "photo", None):
            try:
                await cbq.message.delete()
            except Exception:
                pass
            sent = await rich_send(bot, chat_id, content + kb)
        else:
            sent = await rich_edit(cbq.message, content + kb) or cbq.message
        if sent:
            start_color_cycle(
                sent,
                content,
                lambda ph, _l=lang: help_menu_home_kb(_l, phase=ph),
                interval=4.0,
                cycles=16,
                start_phase=0,
            )

    # ── API PLANS PANEL ──────────────────────────────────────────────────
    elif data in ("show_plans", "help_plans"):
        await cbq.answer()
        headers = [f"{E_DIAMOND} <b>PLAN</b>", f"{E_DIAMOND_YEL} <b>PRICE</b>", f"{E_BOLT} <b>REQ/DAY</b>"]
        rows = [
            [f"{E_GIFT} Free",            "Free",   "100"],
            [f"{E_STAR_GREEN} Lite",      "₹49",    "1,500"],
            [f"{E_STAR_PINK} Basic",      "₹79",    "3,000"],
            [f"{E_STAR_ANIM} Starter",    "₹99",    "5,000"],
            [f"{E_STAR_PURPLE} Standard", "₹199",   "10,000"],
            [f"{E_DIAMOND_GRN} Pro",      "₹329",   "25,000"],
            [f"{E_DIAMOND} Business",     "₹569",   "50,000"],
            [f"{E_FIRE} Enterprise",      "₹1,099", "100,000"],
        ]

        plans_content = (
            rich_img(PAYMENT_QR_URL)
            + rich_heading(f"{E_DIAMOND} <b>𝗔𝗣𝗜 𝗣𝗟𝗔𝗡𝗦 &amp; 𝗣𝗥𝗜𝗖𝗜𝗡𝗚</b> {E_STAR_ANIM}", level=3)
            + rich_table(headers, rows)
            + rich_note(f"{E_CHECK} After QR payment, send screenshot to Owner or Group to activate.")
        )
        kb = _plans_kb(phase=0)
        if getattr(cbq.message, "photo", None):
            try:
                await cbq.message.delete()
            except Exception:
                pass
            sent = await rich_send(bot, chat_id, plans_content + kb)
        else:
            sent = await rich_edit(cbq.message, plans_content + kb) or cbq.message
        if sent:
            start_color_cycle(
                sent,
                plans_content,
                lambda ph: _plans_kb(phase=ph),
                interval=4.0,
                cycles=16,
                start_phase=0,
            )

    elif data == "go_back":
        await _go_back(cbq, lang)

    elif data.startswith("help_"):
        await cbq.answer()
        photo = random.choice(config.START_PHOTOS)
        help_data = lang["help_categories"].get(data)
        if help_data:
            rows = list(help_data["rows"])
            if data == "help_play":
                rows = rows + [
                    (lang["help_play_max_duration"],
                     lang["help_play_max_duration_val"].format(config.MAX_DURATION_SECONDS // 60)),
                    (lang["help_play_queue_limit"],
                     lang["help_play_queue_limit_val"].format(config.QUEUE_LIMIT)),
                    tuple(lang["help_thumbnail_row"]),
                ]
            text = _category_html(lang, help_data["title"], help_data["desc"], rows, photo)
            sent = await rich_edit(cbq.message, text + help_back_kb(lang, phase=0)) or cbq.message
            if sent:
                start_color_cycle(
                    sent,
                    text,
                    lambda ph, _l=lang: help_back_kb(_l, phase=ph),
                    interval=4.0,
                    cycles=16,
                    start_phase=0,
                )


async def _go_back(cbq: CallbackQuery, lang: dict) -> None:
    await cbq.answer()
    uid   = cbq.from_user.id
    name  = sanitize_display_name(cbq.from_user.first_name)
    photo = random.choice(config.START_PHOTOS)

    caption = rich_img(photo) + _onboarding_body(lang, uid, name)
    kb = start_private_kb(lang, phase=0)
    chat_id = cbq.message.chat.id
    try:
        await cbq.message.delete()
    except Exception:
        pass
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
