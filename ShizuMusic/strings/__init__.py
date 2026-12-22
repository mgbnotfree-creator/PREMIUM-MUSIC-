# ═══════════════════════════════════════════════════════════════
#                     🎵 MGB NOT FREE CODER
#
#                   © 2026 MGB NOT FREE CODER
# ═══════════════════════════════════════════════════════════════

import logging
import os
import re

import yaml

logger = logging.getLogger(__name__)

_LANGS_DIR = os.path.join(os.path.dirname(__file__), "langs")
_CODE_RE = re.compile(r"^[a-z]{2,3}(-[a-z]{2,3})?$")

languages: dict = {}
languages_present: dict = {}

DEFAULT_LANG = "en"


def get_string(lang: str) -> dict:
    """Strings for `lang`, or English if it isn't loaded/valid."""
    return languages.get(lang) or languages[DEFAULT_LANG]


def _load_one(code: str, path: str) -> dict | None:
    try:
        with open(path, encoding="utf8") as f:
            data = yaml.safe_load(f) or {}
    except Exception as e:
        logger.warning(f"[strings] {code}.yml is not valid YAML, skipping: {e}")
        return None

    if not isinstance(data, dict) or not data.get("name"):
        logger.warning(f"[strings] {code}.yml has no top-level 'name:' key, skipping.")
        return None

    return data


def _load_all() -> None:
    languages.clear()
    languages_present.clear()

    if not os.path.isdir(_LANGS_DIR):
        logger.error(f"[strings] langs directory missing: {_LANGS_DIR}")
        return

    en_path = os.path.join(_LANGS_DIR, f"{DEFAULT_LANG}.yml")
    base = _load_one(DEFAULT_LANG, en_path) if os.path.exists(en_path) else None
    if base is None:
        logger.error("[strings] strings/langs/en.yml is missing or broken.")
        base = {"name": "🇺🇸 English"}
    languages[DEFAULT_LANG] = base
    languages_present[DEFAULT_LANG] = base["name"]

    for filename in sorted(os.listdir(_LANGS_DIR)):
        if not filename.endswith(".yml"):
            continue
        code = filename[:-4]
        if code == DEFAULT_LANG:
            continue
        if not _CODE_RE.match(code):
            continue
        data = _load_one(code, os.path.join(_LANGS_DIR, filename))
        if data is None:
            continue
        for key, value in languages[DEFAULT_LANG].items():
            data.setdefault(key, value)
        languages[code] = data
        languages_present[code] = data["name"]


_load_all()
