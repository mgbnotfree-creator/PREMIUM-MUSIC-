# ═══════════════════════════════════════════════════════════════
#                  🎵 MGB NOT FREE CODER
#                © 2026 MGB NOT FREE CODER
#     42 Verified Telegram Premium Emojis • Stylish Bold UI
#       Line-by-Line Green ↔ Blue Side-by-Side Auto Cycle
# ═══════════════════════════════════════════════════════════════

import itertools

# ── Verified 19-Digit Telegram Premium Emoji IDs ──────────────────────────────
# Brand & App Logos
ID_TG_LOGO       = "6321231062642986364"  # Telegram Blue Logo
ID_TG_APP        = "5206208353751024833"  # Telegram App Icon
ID_SPOTIFY       = "6319076999105087378"  # Spotify Neon Music Logo
ID_YT_PLAY       = "5206230030450975877"  # YouTube Play Logo
ID_GITHUB_ANIM   = "4999005636604723783"  # Animated GitHub Logo
ID_GITHUB_COLOR  = "6318902906900711458"  # Colorful GitHub Logo

# Glowing Star-Outline Icons (adaptivcandyEmoji)
ID_CD            = "5224457424978593890"  # Glowing Compact Disc with Stars
ID_ORIGAMI       = "5224298992224977817"  # Glowing Origami Crane with Stars
ID_TELESCOPE     = "5224279162360972781"  # Glowing Telescope with Stars

# Digital / Futuristic Gradient Icons (digitalemojipack)
ID_RAINBOW_ORB   = "5422614979654201713"  # Rainbow Gradient Orb
ID_WAVES         = "5424715777007693940"  # Two Blue Sound Waves
ID_SHIELD_BOLT   = "5424849092792561744"  # Red Shield with Lightning

# Animated App Icons (Section 3)
ID_STAR_ANIM     = "5172484558305625218"  # Animated Telegram Star
ID_TOGGLE_ANIM   = "4970142833605345805"  # Animated Toggle Switch
ID_HEART_ANIM    = "4996980495100150380"  # Animated Heart

# Stylish UI & Expressive Icons (stickersbyeasyforbusy)
ID_VINYL         = "5201964689839381437"  # Vinyl Record Player
ID_CAMERA        = "5201710689768461353"  # Retro Camera
ID_GIFT          = "5310304595635875923"  # Gift Box with Bow
ID_DRUM          = "5316881586430422607"  # Drum
ID_TWO_HEARTS    = "5291810853006355258"  # Two Outline Hearts
ID_STAR_PINK     = "5361734891975228533"  # Pink 8-Point Star
ID_STAR_GREEN    = "5362090674181125550"  # Green 8-Point Star
ID_STAR_PURPLE   = "5361678576364042052"  # Purple 8-Point Star
ID_DIAMOND       = "5294375377978797212"  # Shining Blue Diamond
ID_DIAMOND_YEL   = "5291951036443930077"  # Yellow Shining Diamond
ID_DIAMOND_GRN   = "5291927757721186569"  # Green Shining Diamond
ID_BOLT          = "5294232961158229658"  # Yellow Lightning Bolt
ID_FIRE          = "5292159789034386347"  # Flame
ID_ARROW_R       = "5292227366049820577"  # Pink Arrow Right
ID_ARROW_L       = "5292031378102174511"  # Blue Arrow Left
ID_ARROW_U       = "5294068876227653073"  # Green Arrow Up
ID_MEGA          = "5291895124559671372"  # Megaphone
ID_BERRY         = "5294523322422275770"  # Strawberry
ID_CROSS         = "5296719549654118637"  # Red Cross
ID_CHECK         = "5296432001593650655"  # Green Checkmark
ID_ON            = "5309946318053976735"  # ON Badge
ID_OFF           = "5309859602664272424"  # OFF Badge

# Expressive AI Icons (from ai.py)
ID_WINK          = "5364102539941780695"  # Wink
ID_HEART_EYES    = "5354903467318061957"  # Heart Eyes
ID_STAR_EYES     = "5395597754166682968"  # Star Eyes
ID_THUMB_UP      = "6316739540463653913"  # Thumbs Up
ID_MOON          = "6001366272376314524"  # Crescent Moon


def pe(emoji_id: str, fallback: str = "✨") -> str:
    """Build a Telegram Premium custom emoji HTML tag."""
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'


# Ready-to-use Premium Emoji Tags
E_TG_LOGO      = pe(ID_TG_LOGO,      "✈️")
E_TG_APP       = pe(ID_TG_APP,       "✈️")
E_SPOTIFY      = pe(ID_SPOTIFY,      "🎵")
E_YT_PLAY      = pe(ID_YT_PLAY,      "▶️")
E_GITHUB_ANIM  = pe(ID_GITHUB_ANIM,  "🐙")
E_GITHUB_COLOR = pe(ID_GITHUB_COLOR, "🐙")
E_CD           = pe(ID_CD,           "💿")
E_ORIGAMI      = pe(ID_ORIGAMI,      "🕊️")
E_TELESCOPE    = pe(ID_TELESCOPE,    "🔭")
E_RAINBOW_ORB  = pe(ID_RAINBOW_ORB,  "🌈")
E_WAVES        = pe(ID_WAVES,        "🌊")
E_SHIELD_BOLT  = pe(ID_SHIELD_BOLT,  "🛡️")
E_STAR_ANIM    = pe(ID_STAR_ANIM,    "⭐")
E_TOGGLE_ANIM  = pe(ID_TOGGLE_ANIM,  "🔄")
E_HEART_ANIM   = pe(ID_HEART_ANIM,   "❤️")
E_VINYL        = pe(ID_VINYL,        "🎵")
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


# ── Mathematical Sans-Serif Bold Converter (crisp compact bold buttons) ───────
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
# Keeps Green ("success") strictly on ONE side and Blue ("primary") on the OTHER
# side across every row line-by-line, and auto-swaps sides on every refresh!
# Red ("danger") is reserved EXCLUSIVELY for SKIP and CLOSE buttons.
_CYCLE = itertools.cycle((0, 1))


def next_phase() -> int:
    """Advance the automatic Green | Blue ↔ Blue | Green side swap."""
    return next(_CYCLE)


def bg_pair(phase: int, row_idx: int = 0) -> tuple[str, str]:
    """
    Strictly Green on one side, Blue on the other side, aligned line-by-line!
    Phase 0 -> (success [Green], primary [Blue]) on every row
    Phase 1 -> (primary [Blue], success [Green]) on every row
    """
    if phase % 2 == 0:
        return ("success", "primary")
    return ("primary", "success")


def bg_triple(phase: int, row_idx: int = 0) -> tuple[str, str, str]:
    """Left Green, Right Blue cleanly aligned (swaps on next phase)."""
    if phase % 2 == 0:
        return ("success", "primary", "primary")
    return ("primary", "success", "success")


def bg_single(phase: int, row_idx: int = 0) -> str:
    """Single non-red button alternating cleanly between Green & Blue."""
    return "success" if (phase + row_idx) % 2 == 0 else "primary"
