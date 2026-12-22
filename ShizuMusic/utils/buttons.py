# ═══════════════════════════════════════════════════════════════
#                     🎵 MGB NOT FREE CODER
#
#                   © 2026 MGB NOT FREE CODER
#
#   Equal-Size Aligned Buttons • Clean Spacing • Live Auto-Color
#   Green One Side | Blue Other Side • Red ONLY on Skip & Close
# ═══════════════════════════════════════════════════════════════

from typing import Optional

from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

import config
from ShizuMusic.utils.db import is_thumbnail_enabled
from ShizuMusic.utils.emojis import (
    E_ARROW_L,
    E_ARROW_R,
    E_BOLT,
    E_CAMERA,
    E_CD,
    E_CROSS,
    E_DIAMOND,
    E_DIAMOND_GRN,
    E_DIAMOND_YEL,
    E_DRUM,
    E_FIRE,
    E_GIFT,
    E_MEGA,
    E_OFF,
    E_ON,
    E_STAR_ANIM,
    E_STAR_GREEN,
    E_STAR_PINK,
    E_STAR_PURPLE,
    E_TELESCOPE,
    E_TWO_HEARTS,
    bg_pair,
    bg_single,
    next_phase,
    to_bold,
)
from ShizuMusic.utils.formatters import progress_bar
from richgram import rich_esc

MUSIC_BOT_NAME = "╰┈ᴹᴳᴮ┈➤ ᴍᴜꜱɪᴄʙᴏᴛ"
MUSIC_BOT_URL  = "https://t.me/MGB_MUSIC_VIBES_BOT"
REPO_URL       = getattr(config, "REPO_URL", "https://github.com/mgbnotfree-creator/MGBMusic")
OWNER_URL      = f"https://t.me/{getattr(config, 'OWNER_USERNAME', 'MGB_NOT_FREE_1').lstrip('@')}"
PAYMENT_QR_URL = getattr(
    config,
    "PAYMENT_QR_URL",
    "https://graph.org/file/ec12b5f611339d0e12b68-bb2038837e496d0655.jpg",
)


def _t(lang: Optional[dict], key: str, default: str) -> str:
    return (lang or {}).get(key, default)


def _fmt_btn_label(text: str, emoji_html: str = "", right_emoji: str = "") -> str:
    """Crisp bold text framed with verified Telegram Premium Emoji."""
    safe = rich_esc(to_bold(text))
    parts = [p for p in (emoji_html, safe, right_emoji) if p]
    return " ".join(parts)


def _tg_btn(
    text: str,
    callback_data: str,
    style: Optional[str] = "success",
    emoji_html: str = "",
    right_emoji: str = "",
) -> str:
    style_attr = f' style="{style}"' if style else ""
    label = _fmt_btn_label(text, emoji_html, right_emoji)
    return (
        f'<tg-button type="callback_data"{style_attr} '
        f'data="{callback_data}">{label}</tg-button>'
    )


def _url_btn(
    text: str,
    url: str,
    style: Optional[str] = "primary",
    emoji_html: str = "",
    right_emoji: str = "",
) -> str:
    style_attr = f' style="{style}"' if style else ""
    label = _fmt_btn_label(text, emoji_html, right_emoji)
    return f'<tg-button type="url"{style_attr} url="{url}">{label}</tg-button>'


def _lbl(lang: Optional[dict], key: str, default: str) -> str:
    return _t(lang, key, default)


def random_style() -> str:
    """Auto-alternating Green ↔ Blue (never Red)."""
    return bg_single(next_phase())


def _bar_style(elapsed: float, total: float, phase: int) -> str:
    pct = int((elapsed / total) * 100) if total else 0
    return "success" if ((pct // 10) + phase) % 2 == 0 else "primary"


def _row(*buttons: str) -> str:
    """
    Full-width EQUAL-SIZE button row!
    Without align="center", every button in a 2-button row has the EXACT SAME
    width (50% / 50%) in a clean straight vertical grid with neat spacing.
    """
    return "<tg-button-row>" + "".join(buttons) + "</tg-button-row>"


def _grid(*rows: str) -> str:
    """Join button rows cleanly with a subtle breathing gap above the panel."""
    return "<br>" + "".join(rows)


# ═════════════════════════════════════════════════════════════════════════════
# PLAYER CONTROLS  (Same-Size Rows • Live Auto Green ↔ Blue • Red on Skip/Close)
# ═════════════════════════════════════════════════════════════════════════════
def player_controls_kb(
    elapsed: float,
    total: float,
    chat_id: Optional[int] = None,
    lang: Optional[dict] = None,
    phase: Optional[int] = None,
) -> str:
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph)
    bar = progress_bar(elapsed, total)

    rows = [
        _row(_tg_btn(bar, "noop", _bar_style(elapsed, total, ph), E_CD, E_BOLT)),
        _row(
            _tg_btn("PLAY",  "resume", left_c,  E_CD),
            _tg_btn("PAUSE", "pause",  right_c, E_DIAMOND_GRN),
        ),
        _row(
            _tg_btn("SKIP",  "skip",   "danger", E_ARROW_R),
            _tg_btn("END",   "stop",   right_c,  E_BOLT),
        ),
        _row(
            _tg_btn("+10s",  "seek_10", left_c,  E_ARROW_R),
            _tg_btn("+20s",  "seek_20", right_c, E_FIRE),
        ),
    ]

    if chat_id is not None:
        thumb_on = is_thumbnail_enabled(chat_id)
        try:
            from ShizuMusic.core.autoplay import is_autoplay
            autoplay_on = is_autoplay(chat_id)
        except Exception:
            autoplay_on = False

        rows.append(
            _row(
                _tg_btn("AUTO",  "autoplay_toggle", left_c,  E_ON if autoplay_on else E_OFF),
                _tg_btn("THUMB", "thumb_toggle",    right_c, E_CAMERA if thumb_on else E_OFF),
            )
        )
        rows.append(
            _row(_tg_btn(_lbl(lang, "btn_close", "CLOSE"), "close_player", "danger", E_CROSS))
        )

    return _grid(*rows)


def support_updates_pills(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    """Equal-size side-by-side Group & Channel bar (used only on cards without a main button grid)."""
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph)
    return _row(
        _url_btn(_lbl(lang, "pill_support", "GROUP"),   config.SUPPORT_GROUP,   left_c,  E_TWO_HEARTS),
        _url_btn(_lbl(lang, "pill_updates", "CHANNEL"), config.UPDATES_CHANNEL, right_c, E_MEGA),
    )


# ═════════════════════════════════════════════════════════════════════════════
# QUEUE  (Red ONLY on Skip • Equal 50/50 Width)
# ═════════════════════════════════════════════════════════════════════════════
def skip_clear_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    _, right_c = bg_pair(ph)
    return _grid(
        _row(
            _tg_btn(_lbl(lang, "btn_skip",  "SKIP"),  "skip",  "danger", E_ARROW_R),
            _tg_btn(_lbl(lang, "btn_clear", "CLEAR"), "clear", right_c,  E_DIAMOND_GRN),
        )
    )


# ═════════════════════════════════════════════════════════════════════════════
# SUPPORT / REPO  (Equal-Size 2-Column Green | Blue)
# ═════════════════════════════════════════════════════════════════════════════
def repo_kb(source_url: str = REPO_URL, lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    repo = (source_url or REPO_URL).rstrip("/")
    if repo.endswith("/fork"):
        repo = repo[:-5]
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph)
    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_source",  "SOURCE"),  repo,                   left_c,  E_FIRE),
            _url_btn(_lbl(lang, "btn_fork",    "FORK"),    f"{repo}/fork",         right_c, E_DIAMOND_YEL),
        ),
        _row(
            _url_btn(_lbl(lang, "btn_support", "GROUP"),   config.SUPPORT_GROUP,   left_c,  E_TWO_HEARTS),
            _url_btn(_lbl(lang, "btn_updates", "CHANNEL"), config.UPDATES_CHANNEL, right_c, E_MEGA),
        ),
    )


# ═════════════════════════════════════════════════════════════════════════════
# ADMIN INVITE
# ═════════════════════════════════════════════════════════════════════════════
def make_admin_kb(bot_id: int, styled: bool = False, lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph)
    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_make_admin", "ADMIN"), f"tg://user?id={bot_id}", left_c,  E_BOLT),
            _url_btn(_lbl(lang, "btn_support",    "GROUP"), config.SUPPORT_GROUP,     right_c, E_TWO_HEARTS),
        )
    )


def added_by_kb(user_id: int, user_name: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(f"👤 {user_name}", user_id=user_id),
    ]])


# ═════════════════════════════════════════════════════════════════════════════
# /start PRIVATE  (100% Equal-Size Straight Columns • Green | Blue Auto-Swap)
# ═════════════════════════════════════════════════════════════════════════════
def start_private_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph)
    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_add_me",       "ADD ME"),  f"{config.BOT_LINK}?startgroup=true", left_c,  E_GIFT),
            _tg_btn(_lbl(lang,  "btn_help",         "HELP"),    "show_help",                          right_c, E_TELESCOPE),
        ),
        _row(
            _url_btn(_lbl(lang, "btn_support",      "GROUP"),   config.SUPPORT_GROUP,                 left_c,  E_TWO_HEARTS),
            _url_btn(_lbl(lang, "btn_updates",      "CHANNEL"), config.UPDATES_CHANNEL,               right_c, E_MEGA),
        ),
        _row(
            _tg_btn(_lbl(lang,  "btn_plans",        "PLANS"),   "show_plans",                         left_c,  E_DIAMOND),
            _url_btn(_lbl(lang, "btn_qr",           "PAY QR"),  PAYMENT_QR_URL,                       right_c, E_BOLT),
        ),
        _row(
            _url_btn(_lbl(lang, "btn_owner",        "OWNER"),   OWNER_URL,                            left_c,  E_STAR_ANIM),
            _url_btn(_lbl(lang, "btn_source_short", "SOURCE"),  REPO_URL,                             right_c, E_FIRE),
        ),
        _row(
            _tg_btn(_lbl(lang,  "btn_language",     "LANG"),    "show_lang",                          left_c,  E_STAR_PURPLE),
            _tg_btn(_lbl(lang,  "btn_close",        "CLOSE"),   "close_help",                         "danger", E_CROSS),
        ),
        "<br>",
        _row(
            _url_btn(MUSIC_BOT_NAME, MUSIC_BOT_URL, right_c, E_CD, E_STAR_ANIM),
        ),
    )


# ═════════════════════════════════════════════════════════════════════════════
# HELP MENU  (Equal-Size 2-Column Straight Grid • Green Left | Blue Right)
# ═════════════════════════════════════════════════════════════════════════════
def _help_grid(lang: Optional[dict] = None, phase: Optional[int] = None) -> tuple[str, str, str]:
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph)

    def b(key: str, default: str, data: str, style: str, emoji: str) -> str:
        return _tg_btn(_lbl(lang, key, default), data, style, emoji)

    grid = (
        _row(
            b("help_btn_admin",    "ADMIN",   "help_admin",    left_c,  E_BOLT),
            b("help_btn_autoplay", "AUTO",    "help_autoplay", right_c, E_ON),
        )
        + _row(
            b("help_btn_gcast",    "GCAST",   "help_gcast",    left_c,  E_MEGA),
            b("help_btn_blchat",   "BL-CHAT", "help_blchat",   right_c, E_TWO_HEARTS),
        )
        + _row(
            b("help_btn_blusers",  "BL-USER", "help_blusers",  left_c,  E_STAR_PINK),
            b("help_btn_ping",     "PING",    "help_ping",     right_c, E_FIRE),
        )
        + _row(
            b("help_btn_play",     "PLAY",    "help_play",     left_c,  E_DRUM),
            b("help_btn_speed",    "SPEED",   "help_speed",    right_c, E_DIAMOND_GRN),
        )
        + _row(
            b("help_btn_info",     "INFO",    "help_info",     left_c,  E_TELESCOPE),
            b("help_btn_playlist", "LIST",    "help_playlist", right_c, E_CAMERA),
        )
        + _row(
            b("help_btn_channel",  "CH-PLAY", "help_channel",  left_c,  E_CD),
            b("help_btn_plans",    "PLANS",   "show_plans",    right_c, E_DIAMOND),
        )
    )
    return grid, left_c, right_c


def help_menu_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    grid, left_c, _ = _help_grid(lang, phase)
    return _grid(
        grid,
        "<br>",
        _row(
            _url_btn(_lbl(lang, "btn_support", "GROUP"), config.SUPPORT_GROUP, left_c,   E_TWO_HEARTS),
            _tg_btn(_lbl(lang,  "btn_close",   "CLOSE"), "close_help",         "danger", E_CROSS),
        ),
    )


def help_menu_home_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    grid, left_c, _ = _help_grid(lang, phase)
    return _grid(
        grid,
        "<br>",
        _row(
            _tg_btn(_lbl(lang, "btn_home",  "HOME"),  "go_back",    left_c,   E_ARROW_L),
            _tg_btn(_lbl(lang, "btn_close", "CLOSE"), "close_help", "danger", E_CROSS),
        ),
    )


def help_back_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    left_c, _ = bg_pair(ph)
    return _grid(
        _row(
            _tg_btn(_lbl(lang, "btn_back",  "BACK"),  "show_help",  left_c,   E_ARROW_L),
            _tg_btn(_lbl(lang, "btn_close", "CLOSE"), "close_help", "danger", E_CROSS),
        )
    )


# ═════════════════════════════════════════════════════════════════════════════
# /language  (Equal-Size 2-Column Green | Blue + Red ONLY on Close)
# ═════════════════════════════════════════════════════════════════════════════
def language_kb(
    languages_present: dict,
    current: str,
    row_width: int = 2,
    lang: Optional[dict] = None,
    show_home: bool = False,
    phase: Optional[int] = None,
) -> str:
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph)
    styles = (left_c, right_c)
    em_pool = (E_STAR_PURPLE, E_STAR_GREEN, E_DIAMOND_YEL, E_DIAMOND_GRN)
    items = list(languages_present.items())
    rows_html = []
    for i in range(0, len(items), row_width):
        chunk = items[i:i + row_width]
        btns = []
        for idx, (code, name) in enumerate(chunk):
            mark = "✓ " if code == current else ""
            em = E_STAR_PINK if code == current else em_pool[(i + idx) % len(em_pool)]
            btns.append(_tg_btn(f"{mark}{name}", f"setlang:{code}", styles[idx % 2], em))
        rows_html.append(_row(*btns))

    footer = (
        _row(
            _tg_btn(_lbl(lang, "btn_home",  "HOME"),  "go_back",    left_c,   E_ARROW_L),
            _tg_btn(_lbl(lang, "btn_close", "CLOSE"), "close_help", "danger", E_CROSS),
        )
        if show_home
        else _row(
            _url_btn(_lbl(lang, "btn_support", "GROUP"), config.SUPPORT_GROUP, left_c,   E_TWO_HEARTS),
            _tg_btn(_lbl(lang,  "btn_close",   "CLOSE"), "close_help",         "danger", E_CROSS),
        )
    )
    return _grid(*rows_html, "<br>", footer)


def support_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph)
    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_support", "GROUP"),   config.SUPPORT_GROUP,   left_c,  E_TWO_HEARTS),
            _url_btn(_lbl(lang, "btn_updates", "CHANNEL"), config.UPDATES_CHANNEL, right_c, E_MEGA),
        )
    )


def start_group_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    """Equal-Size 2-Row Green | Blue panel for groups."""
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph)
    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_add_me",  "ADD ME"), f"{config.BOT_LINK}?startgroup=true", left_c,  E_GIFT),
            _url_btn(_lbl(lang, "btn_support", "GROUP"),  config.SUPPORT_GROUP,                 right_c, E_TWO_HEARTS),
        ),
        _row(
            _tg_btn(_lbl(lang,  "btn_help",    "HELP"),   "show_help",                          left_c,  E_TELESCOPE),
            _url_btn(_lbl(lang, "btn_updates", "CHANNEL"), config.UPDATES_CHANNEL,              right_c, E_MEGA),
        ),
        "<br>",
        _row(
            _url_btn(MUSIC_BOT_NAME, MUSIC_BOT_URL, left_c, E_CD, E_STAR_ANIM),
        ),
    )
