# ═══════════════════════════════════════════════════════════════
#                  🎵 MGB NOT FREE CODER
#                © 2026 MGB NOT FREE CODER
#   Verified Telegram Premium Emojis (Clean Fallbacks — Zero 🌐/😫)
#    Line-by-Line Green | Blue Auto-Color Swap Engine
# ═══════════════════════════════════════════════════════════════

import itertools

# ── Verified 19-Digit Telegram Premium Emoji IDs (ALL Clean Fallbacks!) ──────
ID_CD            = "5224457424978593890"  # Glowing Compact Disc (💿)
ID_TELESCOPE     = "5224279162360972781"  # Glowing Telescope (🔭)
ID_STAR_ANIM     = "5172484558305625218"  # Animated Telegram Star (⭐)
ID_HEART_ANIM    = "4996980495100150380"  # Animated Red Heart (❤️)
ID_CAMERA        = "5201710689768461353"  # Retro Camera (📸)
ID_GIFT          = "5310304595635875923"  # Gift Box (🎁)
ID_DRUM          = "5316881586430422607"  # Music Drum (🥁)
ID_TWO_HEARTS    = "5291810853006355258"  # Two Hearts / Group (💕)
ID_STAR_PINK     = "5361734891975228533"  # Pink 8-Point Star (✨)
ID_STAR_GREEN    = "5362090674181125550"  # Green 8-Point Star (✳️)
ID_STAR_PURPLE   = "5361678576364042052"  # Purple 8-Point Star (✴️)
ID_DIAMOND       = "5294375377978797212"  # Shining Blue Diamond (💎)
ID_DIAMOND_YEL   = "5291951036443930077"  # Yellow Diamond (🔶)
ID_DIAMOND_GRN   = "5291927757721186569"  # Green Diamond (❇️)
ID_BOLT          = "5294232961158229658"  # Yellow Lightning Bolt (⚡)
ID_FIRE          = "5292159789034386347"  # Flame (🔥)
ID_ARROW_R       = "5292227366049820577"  # Right Arrow (➡️)
ID_ARROW_L       = "5292031378102174511"  # Left Arrow (⬅️)
ID_ARROW_U       = "5294068876227653073"  # Up Arrow (⬆️)
ID_MEGA          = "5291895124559671372"  # Megaphone (📢)
ID_BERRY         = "5294523322422275770"  # Strawberry (🍓)
ID_CROSS         = "5296719549654118637"  # Red Cross (❌)
ID_CHECK         = "5296432001593650655"  # Green Checkmark (✅)
ID_ON            = "5309946318053976735"  # ON Badge (🔛)
ID_OFF           = "5309859602664272424"  # OFF Badge (📴)
ID_WINK          = "5364102539941780695"  # Wink (😉)
ID_HEART_EYES    = "5354903467318061957"  # Heart Eyes (😍)
ID_STAR_EYES     = "5395597754166682968"  # Star Eyes (🤩)
ID_THUMB_UP      = "6316739540463653913"  # Thumbs Up (👍)
ID_MOON          = "6001366272376314524"  # Crescent Moon (🌙)


def pe(emoji_id: str, fallback: str = "✨") -> str:
    """Build a Telegram Premium custom emoji HTML tag."""
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'


# Clean, Stylish Premium Emoji Tags (NO ugly 🌐 or random crying faces!)
E_CD           = pe(ID_CD,           "💿")
E_TELESCOPE    = pe(ID_TELESCOPE,    "🔭")
E_STAR_ANIM    = pe(ID_STAR_ANIM,    "⭐")
E_HEART_ANIM   = pe(ID_HEART_ANIM,   "❤️")
E_CAMERA       = pe(ID_CAMERA,       "📸")
E_GIFT         = pe(ID_GIFT,         "🎁")
E_DRUM         = pe(ID_DRUM,         "🥁")
E_TWO_HEARTS   = pe(ID_TWO_HEARTS,   "💕")
E_STAR_PINK    = pe(ID_STAR_PINK,    "✨")
E_STAR_GREEN   = pe(ID_STAR_GREEN,   "✳️")
E_STAR_PURPLE  = pe(ID_STAR_PURPLE,  "✴️")
E_DIAMOND      = pe(ID_DIAMOND,      "💎")
E_DIAMOND_YEL  = pe(ID_DIAMOND_YEL,  "🔶")
E_DIAMOND_GRN  = pe(ID_DIAMOND_GRN,  "❇️")
E_BOLT         = pe(ID_BOLT,         "⚡")
E_FIRE         = pe(ID_FIRE,         "🔥")
E_ARROW_R      = pe(ID_ARROW_R,      "➡️")
E_ARROW_L      = pe(ID_ARROW_L,      "⬅️")
E_ARROW_U      = pe(ID_ARROW_U,      "⬆️")
E_MEGA         = pe(ID_MEGA,         "📢")
E_BERRY        = pe(ID_BERRY,        "🍓")
E_CROSS        = pe(ID_CROSS,        "❌")
E_CHECK        = pe(ID_CHECK,        "✅")
E_ON           = pe(ID_ON,           "🔛")
E_OFF          = pe(ID_OFF,          "📴")
E_WINK         = pe(ID_WINK,         "😉")
E_HEART_EYES   = pe(ID_HEART_EYES,   "😍")
E_STAR_EYES    = pe(ID_STAR_EYES,    "🤩")
E_THUMB_UP     = pe(ID_THUMB_UP,     "👍")
E_MOON         = pe(ID_MOON,         "🌙")

# Semantic aliases (so all modules stay 100% import-compatible with ZERO 🌐/😫 fallbacks!)
E_TG_LOGO      = E_TWO_HEARTS
E_TG_APP       = E_GIFT
E_SPOTIFY      = E_CD
E_YT_PLAY      = E_DRUM
E_GITHUB_ANIM  = E_FIRE
E_GITHUB_COLOR = E_DIAMOND_YEL
E_ORIGAMI      = E_STAR_PINK
E_RAINBOW_ORB  = E_STAR_PURPLE
E_WAVES        = E_DIAMOND_GRN
E_SHIELD_BOLT  = E_BOLT
E_TOGGLE_ANIM  = E_ON
E_VINYL        = E_CD


# ── Mathematical Sans-Serif Bold Converter ───────────────────────────────────
_BOLD_MAP = {}
for _i in range(26):
    _BOLD_MAP[ord("A") + _i] = chr(0x1D5D4 + _i)
    _BOLD_MAP[ord("a") + _i] = chr(0x1D5EE + _i)
for _i in range(10):
    _BOLD_MAP[ord("0") + _i] = chr(0x1D7EC + _i)


def to_bold(text: str) -> str:
    """Convert ASCII letters & digits to sleek Unicode Bold."""
    return str(text).translate(_BOLD_MAP)


# ── Line-by-Line Green-One-Side / Blue-Other-Side Auto-Color Engine ──────────
_CYCLE = itertools.cycle((0, 1))


def next_phase() -> int:
    return next(_CYCLE)


def bg_pair(phase: int, row_idx: int = 0) -> tuple[str, str]:
    """Green on one side, Blue on the other side, straight line-by-line!"""
    if phase % 2 == 0:
        return ("success", "primary")
    return ("primary", "success")


def bg_single(phase: int, row_idx: int = 0) -> str:
    return "success" if (phase + row_idx) % 2 == 0 else "primary"
