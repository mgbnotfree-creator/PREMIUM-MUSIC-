# ═══════════════════════════════════════════════════════════════
#                     .˚♬ MGB NOT FREE CODER .˚✦
#                    © 2026 MGB NOT FREE CODER
#
#    Exact 1-3-2-2-2 Custom UI Layout • Aesthetic .˚❆ / .⚠︎ Symbols
#    Auto Green ↔ Blue Live Color Cycle • Red ONLY on Skip & Close
# ═══════════════════════════════════════════════════════════════

from typing import Optional

from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

import config
from ShizuMusic.utils.db import is_thumbnail_enabled
from ShizuMusic.utils.emojis import (
    E_BOLT_MONO,
    E_CAM_MONO,
    E_CHECK_MONO,
    E_CROSS_MONO,
    E_CROWN,
    E_DIAMOND_D,
    E_DIAMOND_X,
    E_FLOWER_B,
    E_FLOWER_W,
    E_LEFT,
    E_LOOP,
    E_MUSIC_NOTE,
    E_MUSIC_PAIR,
    E_PETAL_1,
    E_PETAL_3,
    E_PETAL_4,
    E_PETAL_5,
    E_PETAL_6,
    E_PINWHEEL,
    E_RIGHT,
    E_SNOW,
    E_STAR_FIVE,
    E_STAR_OUTLINE,
    E_STAR_SOLID,
    E_SUNBURST,
    E_WARN,
    bg_pair,
    bg_single,
    bg_triple,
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


def _fmt_btn_label(text: str, sym: str = "", right_sym: str = "") -> str:
    """Bold compact text with crisp aesthetic monochrome symbol (.˚❆ / .⚠︎ style)."""
    safe = rich_esc(to_bold(text))
    parts = [p for p in (rich_esc(sym) if sym else "", safe, rich_esc(right_sym) if right_sym else "") if p]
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
    """Full-width balanced button row (buttons share row width evenly)."""
    return "<tg-button-row>" + "".join(buttons) + "</tg-button-row>"


def _grid(*rows: str) -> str:
    """Join button rows cleanly with a breathing gap above the panel."""
    return "<br>" + "".join(rows)


# ═════════════════════════════════════════════════════════════════════════════
# /start PRIVATE  — EXACT 1-3-2-2-2 (+ MusicBot) Pattern from Reference Image
#   Row 1 (1): [ .˚❆ 𝗔𝗗𝗗 𝗠𝗘 ]
#   Row 2 (3): [ .˚♔ 𝗢𝗪𝗡𝗘𝗥 ] [ .˚✧ 𝗛𝗘𝗟𝗣 ] [ .˚❀ 𝗟𝗔𝗡𝗚 ]
#   Row 3 (2): [ .˚❂ 𝗚𝗥𝗢𝗨𝗣 ] [ .˚✿ 𝗖𝗛𝗔𝗡𝗡𝗘𝗟 ]
#   Row 4 (2): [ .˚❖ 𝗣𝗟𝗔𝗡𝗦 ] [ .˚⚡︎ 𝗣𝗔𝗬 𝗤𝗥 ]
#   Row 5 (2): [ .˚✵ 𝗦𝗢𝗨𝗥𝗖𝗘 ] [ .⚠︎ 𝗖𝗟𝗢𝗦𝗘 (RED) ]
#   Row 6 (1): [ .˚♬ ╰┈ᴹᴳᴮ┈➤ ᴍᴜꜱɪᴄʙᴏᴛ .˚✦ ]
# ═════════════════════════════════════════════════════════════════════════════
def start_private_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    c1 = bg_single(ph, 0)
    t1, t2, t3 = bg_triple(ph, 0)
    r3a, r3b = bg_pair(ph, 0)
    r4a, r4b = bg_pair(ph, 1)
    r5a, _   = bg_pair(ph, 0)
    c6 = bg_single(ph, 1)

    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_add_me",       "ADD ME"),  f"{config.BOT_LINK}?startgroup=true", c1,       E_SNOW),
        ),
        _row(
            _url_btn(_lbl(lang, "btn_owner",        "OWNER"),   OWNER_URL,                            t1,       E_CROWN),
            _tg_btn(_lbl(lang,  "btn_help",         "HELP"),    "show_help",                          t2,       E_STAR_OUTLINE),
            _tg_btn(_lbl(lang,  "btn_language",     "LANG"),    "show_lang",                          t3,       E_FLOWER_W),
        ),
        _row(
            _url_btn(_lbl(lang, "btn_support",      "GROUP"),   config.SUPPORT_GROUP,                 r3a,      E_SUNBURST),
            _url_btn(_lbl(lang, "btn_updates",      "CHANNEL"), config.UPDATES_CHANNEL,               r3b,      E_FLOWER_B),
        ),
        _row(
            _tg_btn(_lbl(lang,  "btn_plans",        "PLANS"),   "show_plans",                         r4a,      E_DIAMOND_X),
            _url_btn(_lbl(lang, "btn_qr",           "PAY QR"),  PAYMENT_QR_URL,                       r4b,      E_BOLT_MONO),
        ),
        _row(
            _url_btn(_lbl(lang, "btn_source_short", "SOURCE"),  REPO_URL,                             r5a,      E_PINWHEEL),
            _tg_btn(_lbl(lang,  "btn_close",        "CLOSE"),   "close_help",                         "danger", E_WARN),
        ),
        _row(
            _url_btn(MUSIC_BOT_NAME,                            MUSIC_BOT_URL,                        c6,       E_MUSIC_PAIR, E_STAR_SOLID),
        ),
    )


# ═════════════════════════════════════════════════════════════════════════════
# HELP MENU  — Matching Custom 1-3-2-3-3-2 Pattern + Aesthetic Symbols
#   Row 1 (1): [ .˚♬ 𝗣𝗟𝗔𝗬 ]
#   Row 2 (3): [ .˚✽ 𝗔𝗗𝗠𝗜𝗡 ] [ .˚↻ 𝗔𝗨𝗧𝗢 ] [ .˚⚡︎ 𝗣𝗜𝗡𝗚 ]
#   Row 3 (2): [ .˚◈ 𝗦𝗣𝗘𝗘𝗗 ] [ .˚♪ 𝗟𝗜𝗦𝗧 ]
#   Row 4 (3): [ .˚✿ 𝗖𝗛-𝗣𝗟𝗔𝗬 ] [ .˚❖ 𝗣𝗟𝗔𝗡𝗦 ] [ .˚✧ 𝗜𝗡𝗙𝗢 ]
#   Row 5 (3): [ .˚❂ 𝗚𝗖𝗔𝗦𝗧 ] [ .˚❈ 𝗕𝗟-𝗖𝗛𝗔𝗧 ] [ .˚❊ 𝗕𝗟-𝗨𝗦𝗘𝗥 ]
#   Row 6 (2): [ .˚« 𝗛𝗢𝗠𝗘 / .˚❂ 𝗚𝗥𝗢𝗨𝗣 ] [ .⚠︎ 𝗖𝗟𝗢𝗦𝗘 (RED) ]
# ═════════════════════════════════════════════════════════════════════════════
def _help_grid(lang: Optional[dict] = None, phase: Optional[int] = None) -> tuple[str, str]:
    ph = next_phase() if phase is None else phase
    c1 = bg_single(ph, 0)
    a1, a2, a3 = bg_triple(ph, 0)
    r3a, r3b   = bg_pair(ph, 0)
    b1, b2, b3 = bg_triple(ph, 1)
    d1, d2, d3 = bg_triple(ph, 0)
    foot_c     = bg_single(ph, 0)

    def b(key: str, default: str, data: str, style: str, sym: str) -> str:
        return _tg_btn(_lbl(lang, key, default), data, style, sym)

    grid = (
        _row(
            b("help_btn_play",     "PLAY",    "help_play",     c1,  E_MUSIC_PAIR),
        )
        + _row(
            b("help_btn_admin",    "ADMIN",   "help_admin",    a1,  E_PETAL_1),
            b("help_btn_autoplay", "AUTO",    "help_autoplay", a2,  E_LOOP),
            b("help_btn_ping",     "PING",    "help_ping",     a3,  E_BOLT_MONO),
        )
        + _row(
            b("help_btn_speed",    "SPEED",   "help_speed",    r3a, E_DIAMOND_D),
            b("help_btn_playlist", "LIST",    "help_playlist", r3b, E_MUSIC_NOTE),
        )
        + _row(
            b("help_btn_channel",  "CH-PLAY", "help_channel",  b1,  E_FLOWER_B),
            b("help_btn_plans",    "PLANS",   "show_plans",    b2,  E_DIAMOND_X),
            b("help_btn_info",     "INFO",    "help_info",     b3,  E_STAR_OUTLINE),
        )
        + _row(
            b("help_btn_gcast",    "GCAST",   "help_gcast",    d1,  E_SUNBURST),
            b("help_btn_blchat",   "BL-CHAT", "help_blchat",   d2,  E_PETAL_3),
            b("help_btn_blusers",  "BL-USER", "help_blusers",  d3,  E_PETAL_4),
        )
    )
    return grid, foot_c


def help_menu_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    grid, foot_c = _help_grid(lang, phase)
    return _grid(
        grid,
        _row(
            _url_btn(_lbl(lang, "btn_support", "GROUP"), config.SUPPORT_GROUP, foot_c,   E_SUNBURST),
            _tg_btn(_lbl(lang,  "btn_close",   "CLOSE"), "close_help",         "danger", E_WARN),
        ),
    )


def help_menu_home_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    grid, foot_c = _help_grid(lang, phase)
    return _grid(
        grid,
        _row(
            _tg_btn(_lbl(lang, "btn_home",  "HOME"),  "go_back",    foot_c,   E_LEFT),
            _tg_btn(_lbl(lang, "btn_close", "CLOSE"), "close_help", "danger", E_WARN),
        ),
    )


def help_back_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    left_c = bg_single(ph, 0)
    return _grid(
        _row(
            _tg_btn(_lbl(lang, "btn_back",  "BACK"),  "show_help",  left_c,   E_LEFT),
            _tg_btn(_lbl(lang, "btn_close", "CLOSE"), "close_help", "danger", E_WARN),
        )
    )


# ═════════════════════════════════════════════════════════════════════════════
# PLAYER CONTROLS  — Sleek 1-3-3-2-1 Layout (+10s / +20s • Red ONLY Skip/Close)
#   Row 1 (1): [ .˚♬ 0:42 —♡———— 3:20 .˚✦ ]
#   Row 2 (3): [ .˚♪ 𝗣𝗟𝗔𝗬 ] [ .˚◈ 𝗣𝗔𝗨𝗦𝗘 ] [ .˚» 𝗦𝗞𝗜𝗣 (RED) ]
#   Row 3 (3): [ .˚» +𝟭𝟬𝘀 ] [ .˚⚡︎ +𝟮𝟬𝘀 ] [ .˚✕ 𝗘𝗡𝗗 ]
#   Row 4 (2): [ .˚↻ 𝗔𝗨𝗧𝗢 ] [ .˚◉ 𝗧𝗛𝗨𝗠𝗕 ]
#   Row 5 (1): [ .⚠︎ 𝗖𝗟𝗢𝗦𝗘 (RED) ]
# ═════════════════════════════════════════════════════════════════════════════
def player_controls_kb(
    elapsed: float,
    total: float,
    chat_id: Optional[int] = None,
    lang: Optional[dict] = None,
    phase: Optional[int] = None,
) -> str:
    ph = next_phase() if phase is None else phase
    r2a, r2b = bg_pair(ph, 0)
    r3a, r3b, r3c = bg_triple(ph, 1)
    r4a, r4b = bg_pair(ph, 0)
    bar = progress_bar(elapsed, total)

    rows = [
        _row(_tg_btn(bar, "noop", _bar_style(elapsed, total, ph), E_MUSIC_PAIR, E_STAR_SOLID)),
        _row(
            _tg_btn("PLAY",  "resume", r2a,      E_MUSIC_NOTE),
            _tg_btn("PAUSE", "pause",  r2b,      E_DIAMOND_D),
            _tg_btn("SKIP",  "skip",   "danger", E_RIGHT),
        ),
        _row(
            _tg_btn("+10s",  "seek_10", r3a, E_RIGHT),
            _tg_btn("+20s",  "seek_20", r3b, E_BOLT_MONO),
            _tg_btn("END",   "stop",    r3c, E_CROSS_MONO),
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
                _tg_btn("AUTO",  "autoplay_toggle", r4a, E_LOOP if autoplay_on else E_CROSS_MONO),
                _tg_btn("THUMB", "thumb_toggle",    r4b, E_CAM_MONO if thumb_on else E_CROSS_MONO),
            )
        )
        rows.append(
            _row(_tg_btn(_lbl(lang, "btn_close", "CLOSE"), "close_player", "danger", E_WARN))
        )

    return _grid(*rows)


def support_updates_pills(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    """Clean side-by-side Group & Channel bar with aesthetic symbols."""
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph, 0)
    return _row(
        _url_btn(_lbl(lang, "pill_support", "GROUP"),   config.SUPPORT_GROUP,   left_c,  E_SUNBURST),
        _url_btn(_lbl(lang, "pill_updates", "CHANNEL"), config.UPDATES_CHANNEL, right_c, E_FLOWER_B),
    )


# ═════════════════════════════════════════════════════════════════════════════
# QUEUE  (Red ONLY on Skip)
# ═════════════════════════════════════════════════════════════════════════════
def skip_clear_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    right_c = bg_single(ph, 1)
    return _grid(
        _row(
            _tg_btn(_lbl(lang, "btn_skip",  "SKIP"),  "skip",  "danger", E_RIGHT),
            _tg_btn(_lbl(lang, "btn_clear", "CLEAR"), "clear", right_c,  E_CROSS_MONO),
        )
    )


# ═════════════════════════════════════════════════════════════════════════════
# SUPPORT / REPO
# ═════════════════════════════════════════════════════════════════════════════
def repo_kb(source_url: str = REPO_URL, lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    repo = (source_url or REPO_URL).rstrip("/")
    if repo.endswith("/fork"):
        repo = repo[:-5]
    ph = next_phase() if phase is None else phase
    r1a, r1b = bg_pair(ph, 0)
    r2a, r2b = bg_pair(ph, 1)
    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_source",  "SOURCE"),  repo,                   r1a, E_PINWHEEL),
            _url_btn(_lbl(lang, "btn_fork",    "FORK"),    f"{repo}/fork",         r1b, E_PETAL_6),
        ),
        _row(
            _url_btn(_lbl(lang, "btn_support", "GROUP"),   config.SUPPORT_GROUP,   r2a, E_SUNBURST),
            _url_btn(_lbl(lang, "btn_updates", "CHANNEL"), config.UPDATES_CHANNEL, r2b, E_FLOWER_B),
        ),
    )


# ═════════════════════════════════════════════════════════════════════════════
# ADMIN INVITE
# ═════════════════════════════════════════════════════════════════════════════
def make_admin_kb(bot_id: int, styled: bool = False, lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph, 0)
    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_make_admin", "ADMIN"), f"tg://user?id={bot_id}", left_c,  E_PETAL_1),
            _url_btn(_lbl(lang, "btn_support",    "GROUP"), config.SUPPORT_GROUP,     right_c, E_SUNBURST),
        )
    )


def added_by_kb(user_id: int, user_name: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(f".˚✦ {user_name}", user_id=user_id),
    ]])


# ═════════════════════════════════════════════════════════════════════════════
# /language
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
    sym_pool = (E_FLOWER_W, E_PETAL_5, E_STAR_FIVE, E_DIAMOND_D, E_STAR_OUTLINE)
    items = list(languages_present.items())
    rows_html = []
    for row_idx, i in enumerate(range(0, len(items), row_width)):
        chunk = items[i:i + row_width]
        styles = bg_pair(ph, row_idx)
        btns = []
        for idx, (code, name) in enumerate(chunk):
            # Strip flag emojis from language display names for ultra-clean aesthetic look
            clean_name = "".join(ch for ch in name if ord(ch) < 0x1F1E6 or ord(ch) > 0x1F1FF).strip()
            sym = E_CHECK_MONO if code == current else sym_pool[(i + idx) % len(sym_pool)]
            btns.append(_tg_btn(clean_name or name, f"setlang:{code}", styles[idx % 2], sym))
        rows_html.append(_row(*btns))

    left_c = bg_single(ph, 0)
    footer = (
        _row(
            _tg_btn(_lbl(lang, "btn_home",  "HOME"),  "go_back",    left_c,   E_LEFT),
            _tg_btn(_lbl(lang, "btn_close", "CLOSE"), "close_help", "danger", E_WARN),
        )
        if show_home
        else _row(
            _url_btn(_lbl(lang, "btn_support", "GROUP"), config.SUPPORT_GROUP, left_c,   E_SUNBURST),
            _tg_btn(_lbl(lang,  "btn_close",   "CLOSE"), "close_help",         "danger", E_WARN),
        )
    )
    return _grid(*rows_html, footer)


def support_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    left_c, right_c = bg_pair(ph, 0)
    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_support", "GROUP"),   config.SUPPORT_GROUP,   left_c,  E_SUNBURST),
            _url_btn(_lbl(lang, "btn_updates", "CHANNEL"), config.UPDATES_CHANNEL, right_c, E_FLOWER_B),
        )
    )


# ═════════════════════════════════════════════════════════════════════════════
# /start GROUP  — Matching 1-2-1 Aesthetic Layout
# ═════════════════════════════════════════════════════════════════════════════
def start_group_kb(lang: Optional[dict] = None, phase: Optional[int] = None) -> str:
    ph = next_phase() if phase is None else phase
    c1 = bg_single(ph, 0)
    r2a, r2b, r2c = bg_triple(ph, 0)
    c3 = bg_single(ph, 1)
    return _grid(
        _row(
            _url_btn(_lbl(lang, "btn_add_me",  "ADD ME"),  f"{config.BOT_LINK}?startgroup=true", c1,  E_SNOW),
        ),
        _row(
            _url_btn(_lbl(lang, "btn_support", "GROUP"),   config.SUPPORT_GROUP,                 r2a, E_SUNBURST),
            _tg_btn(_lbl(lang,  "btn_help",    "HELP"),    "show_help",                          r2b, E_STAR_OUTLINE),
            _url_btn(_lbl(lang, "btn_updates", "CHANNEL"), config.UPDATES_CHANNEL,               r2c, E_FLOWER_B),
        ),
        _row(
            _url_btn(MUSIC_BOT_NAME, MUSIC_BOT_URL, c3, E_MUSIC_PAIR, E_STAR_SOLID),
        ),
    )
