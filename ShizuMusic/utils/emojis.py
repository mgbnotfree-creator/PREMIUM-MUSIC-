# ═══════════════════════════════════════════════════════════════
#                     .˚♬ MGB NOT FREE CODER .˚✦
#                    © 2026 MGB NOT FREE CODER
#      Minimalist Aesthetic Symbols (.˚❆ / .⚠︎ Style) • Zero Old Emojis
#        Live Auto-Color Green ↔ Blue Side-Swap Engine
# ═══════════════════════════════════════════════════════════════

import itertools

# ── Aesthetic Minimalist Symbols (Same Family as .˚❆ & .⚠︎) ──────────────────
# Every symbol uses clean monochrome text presentation so it blends with
# Telegram button colours seamlessly — never turning into ugly 🌐/🤭/😫!
E_SNOW         = ".˚❆"     # Snowflake (Add Me)
E_WARN         = ".⚠︎"     # Warning Triangle (Close / Admin Only)
E_CROWN        = ".˚♔"     # Crown (Owner)
E_STAR_SOLID   = ".˚✦"     # 4-Point Solid Star (Featured / Spark)
E_STAR_OUTLINE = ".˚✧"     # 4-Point Hollow Star (Help / Info)
E_FLOWER_W     = ".˚❀"     # White Florette (Language)
E_FLOWER_B     = ".˚✿"     # Black Florette (Channel)
E_SUNBURST     = ".˚❂"     # Circled Star (Group / Gcast)
E_DIAMOND_X    = ".˚❖"     # Diamond Ornament (Plans)
E_DIAMOND_D    = ".˚◈"     # Nested Diamond (Speed / Pause / Effects)
E_PINWHEEL     = ".˚✵"     # 8-Point Pinwheel Star (Source / Fork)
E_BOLT_MONO    = ".˚⚡︎"    # Monochrome Bolt (Pay QR / Ping / +20s)
E_MUSIC_PAIR   = ".˚♬"     # Beamed Notes (Now Playing / Play / MusicBot)
E_MUSIC_NOTE   = ".˚♪"     # Single Note (Playlist / Resume)
E_LOOP         = ".˚↻"     # Loop Arrow (AutoPlay)
E_HEART_MONO   = ".˚♡"     # Outline Heart (Powered By)
E_HEART_FILL   = ".˚♥︎"    # Solid Monochrome Heart
E_STAR_FIVE    = ".˚★"     # Five-Point Star (Why Choose / Starter)
E_STAR_HOLLOW  = ".˚☆"     # Hollow Five-Point Star
E_PETAL_1      = ".˚✽"     # Heavy Teardrop Asterisk (Admin)
E_PETAL_2      = ".˚❃"     # Four-Teardrop Asterisk (Promo / Special)
E_PETAL_3      = ".˚❈"     # Heavy Sparkle (BL-Chat)
E_PETAL_4      = ".˚❊"     # Eight-Teardrop Propeller (BL-Users)
E_PETAL_5      = ".˚❁"     # Six-Petalled Florette
E_PETAL_6      = ".˚✾"     # Six-Petalled Outline Florette
E_SUN_MONO     = ".˚☀︎"    # Monochrome Sun
E_MOON_MONO    = ".˚☾"     # Crescent Moon (Mood / Baba)
E_COMET        = ".˚☄︎"    # Monochrome Comet
E_CAM_MONO     = ".˚◉"     # Fisheye Lens (Thumbnail / Camera)
E_RIGHT        = ".˚»"     # Double Angle Right (Skip / +10s / Next)
E_LEFT         = ".˚«"     # Double Angle Left (Back / Home)
E_UP           = ".˚↑"     # Up Arrow (Pinned)
E_CHECK_MONO   = ".˚✓"     # Checkmark (ON / Active / Done)
E_CROSS_MONO   = ".˚✕"     # Cross (End / OFF / Clear)
E_LOZENGE      = ".˚⟐"     # White Diamond Centred Dot

# ── Backward-Compatible Aliases (so ALL modules work seamlessly!) ────────────
E_CD           = E_MUSIC_PAIR
E_TELESCOPE    = E_STAR_OUTLINE
E_STAR_ANIM    = E_CROWN
E_HEART_ANIM   = E_HEART_MONO
E_CAMERA       = E_CAM_MONO
E_GIFT         = E_SNOW
E_DRUM         = E_MUSIC_NOTE
E_TWO_HEARTS   = E_SUNBURST
E_STAR_PINK    = E_STAR_SOLID
E_STAR_GREEN   = E_PETAL_5
E_STAR_PURPLE  = E_FLOWER_W
E_DIAMOND      = E_DIAMOND_X
E_DIAMOND_YEL  = E_STAR_FIVE
E_DIAMOND_GRN  = E_DIAMOND_D
E_BOLT         = E_BOLT_MONO
E_FIRE         = E_PINWHEEL
E_ARROW_R      = E_RIGHT
E_ARROW_L      = E_LEFT
E_ARROW_U      = E_UP
E_MEGA         = E_FLOWER_B
E_BERRY        = E_PETAL_2
E_CROSS        = E_WARN
E_CHECK        = E_CHECK_MONO
E_ON           = E_CHECK_MONO
E_OFF          = E_CROSS_MONO
E_WINK         = E_STAR_OUTLINE
E_HEART_EYES   = E_HEART_FILL
E_STAR_EYES    = E_STAR_FIVE
E_THUMB_UP     = E_CHECK_MONO
E_MOON         = E_MOON_MONO
E_TG_LOGO      = E_SUNBURST
E_TG_APP       = E_SNOW
E_SPOTIFY      = E_MUSIC_PAIR
E_YT_PLAY      = E_MUSIC_NOTE
E_GITHUB_ANIM  = E_PINWHEEL
E_GITHUB_COLOR = E_PETAL_6
E_ORIGAMI      = E_STAR_SOLID
E_RAINBOW_ORB  = E_FLOWER_W
E_WAVES        = E_DIAMOND_D
E_SHIELD_BOLT  = E_PETAL_1
E_TOGGLE_ANIM  = E_LOOP
E_VINYL        = E_MUSIC_PAIR


def pe(emoji_id: str, fallback: str = ".˚✦") -> str:
    """Return clean aesthetic symbol (no legacy tg-emoji fallbacks)."""
    return fallback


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


# ── Live 4-Colour Automatic Cycle Engine (ALL Buttons Rotate Through All 4!) ──
# Telegram official 4 button styles:
#   "success" -> Green
#   "primary" -> Blue
#   "danger"  -> Red
#   None      -> Default (Black-text in Light Mode / Dark-Black in Dark Mode)
FOUR_COLORS: tuple[str | None, ...] = ("success", "primary", "danger", None)
_CYCLE = itertools.cycle(range(len(FOUR_COLORS)))


def next_phase() -> int:
    """Advance the 4-colour cycle by one step (0 -> 1 -> 2 -> 3 -> 0)."""
    return next(_CYCLE)


def color_at(phase: int, offset: int = 0) -> str | None:
    """Pick the colour from the 4-colour palette for a given phase + button offset."""
    return FOUR_COLORS[(phase + offset) % len(FOUR_COLORS)]


def bg_pair(phase: int, row_idx: int = 0) -> tuple[str | None, str | None]:
    """Return 2 distinct colours from the 4-colour palette that auto-rotate on every tick."""
    base = phase + row_idx
    return (color_at(base, 0), color_at(base, 1))


def bg_triple(phase: int, row_idx: int = 0) -> tuple[str | None, str | None, str | None]:
    """Return 3 distinct colours from the 4-colour palette that auto-rotate on every tick."""
    base = phase + row_idx
    return (color_at(base, 0), color_at(base, 1), color_at(base, 2))


def bg_single(phase: int, row_idx: int = 0) -> str | None:
    """Return a rotating colour from all 4 styles (Green -> Blue -> Red -> Default/Black)."""
    return color_at(phase, row_idx)
