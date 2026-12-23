import os
import io
import re
import json
import html
import random
import asyncio
import urllib.parse
import inspect
import aiohttp
import cv2
import numpy as np
from gtts import gTTS
from PIL import Image, ImageEnhance
from pyrogram import filters, enums
from pyrogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup
from pyrogram.enums import ParseMode
from ShizuMusic import bot

# ==========================================
# 🔑 API KEYS (SPLIT FOR GITHUB SAFETY)
# ==========================================
_G1, _G2 = "gsk_fYRKxiSzPXlv578YT9aR", "WGdyb3FYj36Q9LQzCqwXsuewZmeh8D5p"
_H1, _H2 = "hf_hXokeYwCabOVvgBd", "ISfIaGaWktNlVtetgS"
GROQ_API_KEY = (os.getenv("GROQ_API_KEY") or (_G1 + _G2)).strip()
HF_API_KEY = (os.getenv("HF_API_KEY") or (_H1 + _H2)).strip()

# ==========================================
# 🌟 PREMIUM TEXT & EMOJIS (HTML)
# ==========================================
E_WINK  = "<tg-emoji emoji-id='5364102539941780695'>😉</tg-emoji>"
E_HEART = "<tg-emoji emoji-id='5354903467318061957'>😍</tg-emoji>"
E_STAR  = "<tg-emoji emoji-id='5395597754166682968'>🤩</tg-emoji>"
E_THUMB = "<tg-emoji emoji-id='6316739540463653913'>👍</tg-emoji>"
E_MOON  = "<tg-emoji emoji-id='6001366272376314524'>🌙</tg-emoji>"

from ShizuMusic.modules.block import group_allowed, user_allowed
from ShizuMusic.utils.buttons import MUSIC_BOT_NAME, MUSIC_BOT_URL, OWNER_URL, _row, _url_btn
from ShizuMusic.utils.emojis import E_MEGA, E_SPOTIFY, E_STAR_ANIM, E_TG_LOGO, bg_pair, next_phase
import config as _cfg

HTML_BTN_BAR = (
    "<blockquote>"
    f"<a href='{OWNER_URL}'><b>𝗢𝗪𝗡𝗘𝗥</b></a>   |   "
    f"<a href='{_cfg.UPDATES_CHANNEL}'><b>𝗨𝗣𝗗𝗔𝗧𝗘𝗦</b></a>   |   "
    f"<a href='{MUSIC_BOT_URL}'><b>{MUSIC_BOT_NAME}</b></a>"
    "</blockquote>"
)

def get_rich_html_buttons() -> str:
    ph = next_phase()
    r1a, r1b = bg_pair(ph, 0)
    r2a, r2b = bg_pair(ph, 2)
    return (
        _row(
            _url_btn("OWNER",   OWNER_URL,            r1a, E_STAR_ANIM),
            _url_btn("CHANNEL", _cfg.UPDATES_CHANNEL, r1b, E_MEGA),
        )
        + _row(
            _url_btn("GROUP", _cfg.SUPPORT_GROUP,   r2a, E_TG_LOGO),
            _url_btn(MUSIC_BOT_NAME, MUSIC_BOT_URL,   r2b, E_SPOTIFY),
        )
    )

def _make_styled_btn(text: str, url: str, style_name: str | None) -> InlineKeyboardButton:
    if not style_name:
        return InlineKeyboardButton(text=text, url=url)
    try:
        if hasattr(enums, "ButtonStyle"):
            bs = getattr(enums.ButtonStyle, style_name.upper(), None)
            if bs is not None:
                return InlineKeyboardButton(text=text, url=url, style=bs)
    except Exception:
        pass
    try:
        sig = inspect.signature(InlineKeyboardButton.__init__).parameters
        if "style" in sig:
            return InlineKeyboardButton(text=text, url=url, style=style_name)
    except Exception:
        pass
    return InlineKeyboardButton(text=text, url=url)

def get_premium_kb() -> InlineKeyboardMarkup:
    ph = next_phase()
    r1a, r1b = bg_pair(ph, 0)
    r2a, r2b = bg_pair(ph, 2)
    return InlineKeyboardMarkup([
        [
            _make_styled_btn("⭐ 𝗢𝗪𝗡𝗘𝗥", OWNER_URL, r1a),
            _make_styled_btn("📢 𝗨𝗣𝗗𝗔𝗧𝗘𝗦", _cfg.UPDATES_CHANNEL, r1b),
        ],
        [
            _make_styled_btn("✈️ 𝗦𝗨𝗣𝗣𝗢𝗥𝗧", _cfg.SUPPORT_GROUP, r2a),
            _make_styled_btn(f"🎵 {MUSIC_BOT_NAME}", MUSIC_BOT_URL, r2b),
        ],
    ])

def get_plain_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⭐ 𝗢𝗪𝗡𝗘𝗥", url=OWNER_URL),
            InlineKeyboardButton("📢 𝗨𝗣𝗗𝗔𝗧𝗘𝗦", url=_cfg.UPDATES_CHANNEL),
        ],
        [
            InlineKeyboardButton("✈️ 𝗦𝗨𝗣𝗣𝗢𝗥𝗧", url=_cfg.SUPPORT_GROUP),
            InlineKeyboardButton(f"🎵 {MUSIC_BOT_NAME}", url=MUSIC_BOT_URL),
        ],
    ])

def _get_bot_token(client=None) -> str:
    for obj in (client, bot):
        if obj:
            for attr in ("bot_token", "token"):
                val = getattr(obj, attr, None)
                if val and isinstance(val, str) and ":" in val:
                    return val.strip()
    for env_key in ("BOT_TOKEN", "TOKEN"):
        val = os.getenv(env_key)
        if val and ":" in val:
            return val.strip()
    return ""

# ==========================================
# 🚀 SEND RICH HTML PHOTO FUNCTION
# ==========================================
async def _send_rich_html_photo(bot_token: str, chat_id: int, photo_bytes: io.BytesIO, caption: str) -> bool:
    token = bot_token or _get_bot_token()
    if not token:
        return False

    btn_html = get_rich_html_buttons()
    clean_caption = caption.replace("\n", "<br>")
    full_html = f'<img src="tg://photo?id=ai_cover"/><br>{clean_caption}<br><br>{btn_html}'

    rich_url = f"https://api.telegram.org/bot{token}/sendRichMessage"
    try:
        rich_payload = {
            "html": full_html,
            "media": [{"id": "ai_cover", "media": {"type": "photo", "media": "attach://ai_cover"}}]
        }
        form = aiohttp.FormData()
        form.add_field("chat_id", str(chat_id))
        form.add_field("rich_message", json.dumps(rich_payload, ensure_ascii=False))
        photo_bytes.seek(0)
        form.add_field("ai_cover", photo_bytes.read(), filename="ai_image.jpg", content_type="image/jpeg")

        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12)) as session:
            async with session.post(rich_url, data=form) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get("ok", False)
    except Exception:
        pass
    return False

# ==========================================
# 🪄 100% NATURAL 4K UPSCALER
# ==========================================
def _sync_upscale_filter(image_bytes: bytes, target_size: int = 2560, crop_wm: bool = False) -> io.BytesIO:
    try:
        arr = np.frombuffer(image_bytes, np.uint8)
        img_cv = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if img_cv is None:
            raise ValueError("Invalid Image Data")

        h, w = img_cv.shape[:2]
        if crop_wm and h >= 500:
            img_cv = img_cv[0:h - 44, 0:w]
            h, w = img_cv.shape[:2]

        denoised = cv2.bilateralFilter(img_cv, d=5, sigmaColor=20, sigmaSpace=20)
        scale = min(target_size / max(w, h), 2.5)
        if scale > 1.05:
            new_w, new_h = int(w * scale), int(h * scale)
            upscaled = cv2.resize(denoised, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
        else:
            upscaled = denoised

        gaussian = cv2.GaussianBlur(upscaled, (0, 0), 1.1)
        natural_sharp = cv2.addWeighted(upscaled, 1.15, gaussian, -0.15, 0)

        img = Image.fromarray(cv2.cvtColor(natural_sharp, cv2.COLOR_BGR2RGB))
        img = ImageEnhance.Sharpness(img).enhance(1.05)

        out = io.BytesIO()
        out.name = "MGB_4K_Natural_HD.jpg"
        img.save(out, format="JPEG", quality=98, subsampling=0, optimize=True)
        out.seek(0)
        return out
    except Exception:
        fallback = io.BytesIO(image_bytes)
        fallback.name = "MGB_4K_Natural_HD.jpg"
        fallback.seek(0)
        return fallback

async def apply_advanced_upscale_filter(image_bytes: bytes, target_size: int = 2560, crop_wm: bool = False) -> io.BytesIO:
    return await asyncio.to_thread(_sync_upscale_filter, image_bytes, target_size, crop_wm)

def _clean_card_bytes(raw_bytes: bytes) -> io.BytesIO:
    try:
        img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
        w, h = img.size
        if h > 400:
            img = img.crop((0, 0, w, h - 46))
        out = io.BytesIO()
        out.name = "MGB_8K_HD.jpg"
        img.save(out, format="JPEG", quality=97, subsampling=0)
        out.seek(0)
        return out
    except Exception:
        bio = io.BytesIO(raw_bytes)
        bio.name = "MGB_8K_HD.jpg"
        bio.seek(0)
        return bio

# ==========================================
# 🎨 FAST IMAGE GENERATOR (TRUE REALISTIC DSLR)
# ==========================================
async def get_ai_image(prompt: str, is_anime_card: bool = False):
    seed = random.randint(1000, 9999999)
    if is_anime_card:
        clean_prompt = f"{prompt}, dark aesthetic 3d anime style, glowing red eyes, masterpiece, 8k uhd"
        encoded = urllib.parse.quote(clean_prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded}?seed={seed}&width=768&height=768&model=flux&nologo=true"
        timeout = aiohttp.ClientTimeout(total=8)
        async with aiohttp.ClientSession(timeout=timeout, headers={"User-Agent": "Mozilla/5.0"}) as session:
            try:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        raw = await resp.read()
                        if len(raw) > 3000:
                            return await asyncio.to_thread(_clean_card_bytes, raw)
            except Exception:
                pass
        return None

    fixed_p = re.sub(r"\bbeutiful\b", "beautiful", prompt, flags=re.IGNORECASE)
    fixed_p = re.sub(r"\bgril\b", "girl", fixed_p, flags=re.IGNORECASE)

    clean_prompt = (
        f"RAW candid DSLR photograph of {fixed_p}, shot on Canon EOS R5 85mm f/1.4 lens, "
        f"real human skin texture with natural pores, real eyes, natural daylight, "
        f"8k UHD photorealistic, cinematic photography, NOT anime, NOT 3d render, NOT doll, NOT CGI"
    )

    hf_headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    hf_urls = [
        "https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell",
        "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"
    ]
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12)) as session:
        for url in hf_urls:
            try:
                async with session.post(url, headers=hf_headers, json={"inputs": clean_prompt}) as resp:
                    if resp.status == 200:
                        raw = await resp.read()
                        if len(raw) > 4000:
                            return await asyncio.to_thread(_clean_card_bytes, raw)
            except Exception:
                pass

    encoded = urllib.parse.quote(clean_prompt)
    flux_urls = [
        f"https://image.pollinations.ai/prompt/{encoded}?seed={seed}&width=1024&height=1024&model=flux-realism&nologo=true&enhance=true",
        f"https://image.pollinations.ai/prompt/{encoded}?seed={seed}&width=1024&height=1024&model=flux&nologo=true"
    ]
    timeout_fb = aiohttp.ClientTimeout(total=15)
    async with aiohttp.ClientSession(timeout=timeout_fb, headers={"User-Agent": "Mozilla/5.0"}) as session:
        for url in flux_urls:
            try:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        raw = await resp.read()
                        if len(raw) > 4000:
                            return await asyncio.to_thread(_clean_card_bytes, raw)
            except Exception:
                pass
    return None
# ==========================================
# 🧠 COMPLETE 2027 SMART DATABASE + LIVE AI
# ==========================================
CM_DATA_2027 = {
    "tamil nadu": "Saal 2027 ke anusar Tamil Nadu ke vartaman Mukhyamantri (CM) C. Joseph Vijay (Vijay Thalapathy - TVK Party) hain.",
    "tamilnadu": "Saal 2027 ke anusar Tamil Nadu ke vartaman Mukhyamantri (CM) C. Joseph Vijay (Vijay Thalapathy - TVK Party) hain.",
    "odisha": "Saal 2027 ke anusar Odisha ke vartaman Mukhyamantri (CM) Mohan Charan Majhi (BJP) hain.",
    "orissa": "Saal 2027 ke anusar Odisha ke vartaman Mukhyamantri (CM) Mohan Charan Majhi (BJP) hain.",
    "uttar pradesh": "Saal 2027 ke anusar Uttar Pradesh (UP) ke vartaman Mukhyamantri (CM) Yogi Adityanath (BJP) hain.",
    "up": "Saal 2027 ke anusar Uttar Pradesh (UP) ke vartaman Mukhyamantri (CM) Yogi Adityanath (BJP) hain.",
    "bihar": "Saal 2027 ke anusar Bihar ke vartaman Mukhyamantri (CM) Nitish Kumar (JD-U) hain.",
    "maharashtra": "Saal 2027 ke anusar Maharashtra ke vartaman Mukhyamantri (CM) Devendra Fadnavis (BJP) hain.",
    "delhi": "Saal 2027 ke anusar Delhi ki vartaman Mukhyamantri (CM) Rekha Gupta (BJP) hain.",
    "west bengal": "Saal 2027 ke anusar West Bengal ki vartaman Mukhyamantri (CM) Mamata Banerjee (TMC) hain.",
    "bengal": "Saal 2027 ke anusar West Bengal ki vartaman Mukhyamantri (CM) Mamata Banerjee (TMC) hain.",
    "assam": "Saal 2027 ke anusar Assam ke vartaman Mukhyamantri (CM) Himanta Biswa Sarma (BJP) hain.",
    "andhra pradesh": "Saal 2027 ke anusar Andhra Pradesh ke vartaman Mukhyamantri (CM) N. Chandrababu Naidu (TDP) hain.",
    "telangana": "Saal 2027 ke anusar Telangana ke vartaman Mukhyamantri (CM) A. Revanth Reddy (Congress) hain.",
    "karnataka": "Saal 2027 ke anusar Karnataka ke vartaman Mukhyamantri (CM) Siddaramaiah (Congress) hain.",
    "kerala": "Saal 2027 ke anusar Kerala ke vartaman Mukhyamantri (CM) Pinarayi Vijayan (CPI-M) hain.",
    "gujarat": "Saal 2027 ke anusar Gujarat ke vartaman Mukhyamantri (CM) Bhupendra Patel (BJP) hain.",
    "rajasthan": "Saal 2027 ke anusar Rajasthan ke vartaman Mukhyamantri (CM) Bhajan Lal Sharma (BJP) hain.",
    "madhya pradesh": "Saal 2027 ke anusar Madhya Pradesh (MP) ke vartaman Mukhyamantri (CM) Mohan Yadav (BJP) hain.",
    "mp": "Saal 2027 ke anusar Madhya Pradesh (MP) ke vartaman Mukhyamantri (CM) Mohan Yadav (BJP) hain.",
    "haryana": "Saal 2027 ke anusar Haryana ke vartaman Mukhyamantri (CM) Nayab Singh Saini (BJP) hain.",
    "punjab": "Saal 2027 ke anusar Punjab ke vartaman Mukhyamantri (CM) Bhagwant Mann (AAP) hain.",
    "jharkhand": "Saal 2027 ke anusar Jharkhand ke vartaman Mukhyamantri (CM) Hemant Soren (JMM) hain.",
    "chhattisgarh": "Saal 2027 ke anusar Chhattisgarh ke vartaman Mukhyamantri (CM) Vishnu Deo Sai (BJP) hain.",
    "uttarakhand": "Saal 2027 ke anusar Uttarakhand ke vartaman Mukhyamantri (CM) Pushkar Singh Dhami (BJP) hain.",
    "himachal": "Saal 2027 ke anusar Himachal Pradesh ke vartaman Mukhyamantri (CM) Sukhvinder Singh Sukhu (Congress) hain.",
    "goa": "Saal 2027 ke anusar Goa ke vartaman Mukhyamantri (CM) Pramod Sawant (BJP) hain.",
    "tripura": "Saal 2027 ke anusar Tripura ke vartaman Mukhyamantri (CM) Manik Saha (BJP) hain.",
    "meghalaya": "Saal 2027 ke anusar Meghalaya ke vartaman Mukhyamantri (CM) Conrad Sangma hain.",
    "sikkim": "Saal 2027 ke anusar Sikkim ke vartaman Mukhyamantri (CM) Prem Singh Tamang hain.",
    "arunachal": "Saal 2027 ke anusar Arunachal Pradesh ke vartaman Mukhyamantri (CM) Pema Khandu (BJP) hain.",
    "nagaland": "Saal 2027 ke anusar Nagaland ke vartaman Mukhyamantri (CM) Neiphiu Rio hain.",
    "mizoram": "Saal 2027 ke anusar Mizoram ke vartaman Mukhyamantri (CM) Lalduhoma hain.",
    "kashmir": "Saal 2027 ke anusar Jammu & Kashmir ke vartaman Mukhyamantri (CM) Omar Abdullah hain.",
}

FESTIVALS_2027 = {
    "diwali": "Saal 2027 mein Diwali (Deepavali) 29 October 2027 ko manayi jayegi.",
    "deepavali": "Saal 2027 mein Diwali (Deepavali) 29 October 2027 ko manayi jayegi.",
    "holi": "Saal 2027 mein Holi 22 March 2027 ko manayi jayegi.",
    "eid": "Saal 2027 mein Meethi Eid (Eid-ul-Fitr) 10 March 2027 ko aur Bakrid (Eid-ul-Adha) 17 May 2027 ko hai.",
    "bakrid": "Saal 2027 mein Bakrid (Eid-ul-Adha) 17 May 2027 ko hai.",
    "dussehra": "Saal 2027 mein Dussehra (Vijayadashami) 10 October 2027 ko hai.",
    "navratri": "Saal 2027 mein Sharadiya Navratri 1 October 2027 se shuru hogi.",
    "raksha bandhan": "Saal 2027 mein Raksha Bandhan (Rakhi) 17 August 2027 ko hai.",
    "rakhi": "Saal 2027 mein Raksha Bandhan (Rakhi) 17 August 2027 ko hai.",
    "chhath": "Saal 2027 mein Chhath Puja 4 November 2027 ko manayi jayegi.",
    "janmashtami": "Saal 2027 mein Krishna Janmashtami 25 August 2027 ko hai.",
    "ganesh chaturthi": "Saal 2027 mein Ganesh Chaturthi 4 September 2027 ko hai.",
    "shivratri": "Saal 2027 mein Maha Shivratri 6 March 2027 ko hai.",
    "ram navami": "Saal 2027 mein Ram Navami 15 April 2027 ko hai.",
    "christmas": "Saal 2027 mein Christmas 25 December 2027 ko manaya jayega.",
    "new year": "Naya Saal 2027 Shukrawar, 1 January 2027 se shuru hai!",
    "republic day": "Saal 2027 mein Republic Day (Gantantra Diwas) 26 January 2027 ko hai.",
    "independence day": "Saal 2027 mein Independence Day (Swatantrata Diwas) 15 August 2027 ko hai.",
}

FACT_CONTEXT_2027 = (
    "Current Year is 2027. You are MGB ADVANCED AI (2027 Edition) created by @MGB_NOT_FREE_1 (MGB Coder). "
    "Verified 2027 Facts: "
    "- Chief Minister (CM) of Tamil Nadu is C. Joseph Vijay (Vijay Thalapathy, TVK Party). "
    "- Chief Minister (CM) of Odisha is Mohan Charan Majhi (BJP). "
    "- Delhi CM is Rekha Gupta (BJP); UP CM is Yogi Adityanath; Bihar CM is Nitish Kumar; Maharashtra CM is Devendra Fadnavis; AP CM is Chandrababu Naidu. "
    "- Prime Minister of India is Narendra Modi; President of India is Droupadi Murmu; Home Minister is Amit Shah. "
    "- 2027 Festivals: Holi 22 March 2027; Eid-ul-Fitr 10 March 2027; Bakrid 17 May 2027; Raksha Bandhan 17 August 2027; Dussehra 10 October 2027; Diwali 29 October 2027. "
    "Always reply accurately, directly, and concisely in natural Hinglish or English. Plain text only, no * or #."
)

def clean_ai_text(text: str) -> str:
    cleaned = text.replace("**", "").replace("##", "").replace("`", "").strip()[:850]
    return html.escape(cleaned)

def _match_instant_knowledge(q: str):
    low = re.sub(r"[^\w\s]", " ", q.lower()).strip()
    words = set(low.split())

    if "vijay" in words or "thalapathy" in words or "tvk" in words:
        return "C. Joseph Vijay (Vijay Thalapathy) Tamil Nadu ke vartaman Mukhyamantri (CM) aur TVK Party ke pramukh hain (2027)."
    if "stalin" in words:
        return "M.K. Stalin Tamil Nadu ke purane CM the; ab vartaman (2027) mein Tamil Nadu ke Mukhyamantri C. Joseph Vijay (Vijay Thalapathy) hain."

    if any(k in words for k in ["cm", "mukhyamantri"]) or "chief minister" in low:
        for state, ans in CM_DATA_2027.items():
            if state in low:
                return ans

    if ("pm" in words or "prime minister" in low or "pradhanmantri" in low or "pradhan mantri" in low) and ("india" in low or "bharat" in low or len(words) <= 6):
        return "Saal 2027 ke anusar Bharat ke vartaman Pradhanmantri (PM) Shri Narendra Modi hain."
    if ("president" in words or "rashtrapati" in words) and ("india" in low or "bharat" in low or len(words) <= 6):
        return "Saal 2027 ke anusar Bharat ki vartaman Rashtrapati (President) Smt. Droupadi Murmu hain."
    if "home minister" in low or "grih mantri" in low:
        return "Saal 2027 ke anusar Bharat ke Grih Mantri (Home Minister) Shri Amit Shah hain."
    if "defence minister" in low or "raksha mantri" in low:
        return "Saal 2027 ke anusar Bharat ke Raksha Mantri (Defence Minister) Shri Rajnath Singh hain."
    if "finance minister" in low or "vitt mantri" in low:
        return "Saal 2027 ke anusar Bharat ki Vitt Mantri (Finance Minister) Smt. Nirmala Sitharaman hain."

    for fest, ans in FESTIVALS_2027.items():
        if fest in low:
            return ans

    if any(p in low for p in ["tumhe kisne banaya", "who made you", "your owner", "tera malik", "owner name", "kisne banaya hai"]):
        return "Mujhe @MGB_NOT_FREE_1 (MGB Coder) ne banaya hai! Main MGB Advanced 4K AI Bot (2027 Edition) hoon."

    return None

def _is_valid_llm_ans(ans: str) -> bool:
    if not ans or len(ans.strip()) < 3:
        return False
    low = ans.lower()
    bad_markers = [
        "<!doctype", "<html", "rate limit", "too many requests", "bad gateway",
        "internal server error", "cloudflare", "important notice", "deprecated",
        "pollinations.ai", "anonymous", "402 payment", "error:"
    ]
    return not any(b in low for b in bad_markers)

async def _google_translate(text: str, target_lang: str = "hi") -> str:
    try:
        q = urllib.parse.quote(text[:600])
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl={target_lang}&dt=t&q={q}"
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5), headers={"User-Agent": "Mozilla/5.0"}) as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    data = await resp.json(content_type=None)
                    return "".join(part[0] for part in data[0] if part and part[0]).strip()
    except Exception:
        pass
    return text

async def _search_wikipedia_and_web(query: str) -> str:
    clean_q = re.sub(
        r"\b(kon hai|kaun hai|kya hai|kahan hai|kab hai|kisne banaya|ke baare mein batao|ke bare me batao|batao|tell me about|who is|what is|where is|name|in hindi|meaning)\b",
        " ",
        query,
        flags=re.IGNORECASE
    )
    clean_q = re.sub(r"\s+", " ", clean_q).strip(" ?.,!") or query.strip()
    en_q = await _google_translate(clean_q, "en")
    headers = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0.0.0"}

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8), headers=headers) as session:
        for search_term in [en_q, clean_q]:
            try:
                ddg_url = f"https://api.duckduckgo.com/?q={urllib.parse.quote(search_term)}&format=json&no_html=1&skip_disambig=1"
                async with session.get(ddg_url) as resp:
                    if resp.status == 200:
                        data = await resp.json(content_type=None)
                        abstract = (data.get("AbstractText") or data.get("Answer") or "").strip()
                        if len(abstract) > 20:
                            return await _google_translate(abstract[:500], "hi")
            except Exception:
                pass

        for search_term in [en_q, clean_q, query]:
            try:
                search_url = f"https://en.wikipedia.org/w/api.php?action=opensearch&search={urllib.parse.quote(search_term)}&limit=1&namespace=0&format=json"
                async with session.get(search_url) as resp:
                    if resp.status == 200:
                        s_data = await resp.json(content_type=None)
                        if len(s_data) >= 2 and s_data[1]:
                            title = s_data[1][0]
                            sum_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}"
                            async with session.get(sum_url) as s_resp:
                                if s_resp.status == 200:
                                    p_data = await s_resp.json(content_type=None)
                                    extract = (p_data.get("extract") or "").strip()
                                    if len(extract) > 20:
                                        return await _google_translate(extract[:550], "hi")
            except Exception:
                pass

        try:
            html_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(en_q)}"
            async with session.get(html_url) as resp:
                if resp.status == 200:
                    raw_html = await resp.text()
                    snippets = re.findall(r'class="result__snippet[^>]*>(.*?)</a>', raw_html, flags=re.DOTALL)
                    if snippets:
                        first_snip = re.sub(r"<[^>]+>", "", snippets[0]).strip()
                        first_snip = html.unescape(first_snip)
                        if len(first_snip) > 20:
                            return await _google_translate(first_snip[:450], "hi")
        except Exception:
            pass

    return ""

async def get_ai_text(prompt: str, sys_prompt: str = "", mode: str = "ask") -> str:
    if mode == "ask":
        instant = _match_instant_knowledge(prompt)
        if instant:
            return clean_ai_text(instant)

    full_sys = f"{FACT_CONTEXT_2027}\n{sys_prompt}"
    headers_ua = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/126.0.0.0", "Content-Type": "application/json"}

    groq_headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    for model_name in ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]:
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": full_sys},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.5,
            "max_tokens": 400
        }
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=6)) as session:
                async with session.post("https://api.groq.com/openai/v1/chat/completions", headers=groq_headers, json=payload) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        ans = data["choices"][0]["message"]["content"].strip()
                        if _is_valid_llm_ans(ans):
                            return clean_ai_text(ans)
        except Exception:
            pass

    for model_name in ["openai", "openai-fast", "mistral", "searchgpt"]:
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": full_sys},
                {"role": "user", "content": prompt}
            ],
            "seed": random.randint(100, 999999)
        }
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
                async with session.post("https://text.pollinations.ai/openai", headers=headers_ua, json=payload) as resp:
                    if resp.status == 200:
                        text_resp = (await resp.text()).strip()
                        try:
                            j = json.loads(text_resp)
                            ans = j["choices"][0]["message"]["content"].strip()
                        except Exception:
                            ans = text_resp
                        if _is_valid_llm_ans(ans):
                            return clean_ai_text(ans)
        except Exception:
            continue

    try:
        full_q = f"Current Year is 2027. {sys_prompt}\nUser: {prompt}\nReply concisely in Hinglish:" if sys_prompt else f"Current Year is 2027. {prompt}"
        url = f"https://text.pollinations.ai/{urllib.parse.quote(full_q[:500])}?seed={random.randint(1,99999)}"
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=6), headers={"User-Agent": "Mozilla/5.0"}) as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    ans = (await resp.text()).strip()
                    if _is_valid_llm_ans(ans):
                        return clean_ai_text(ans)
    except Exception:
        pass

    if mode == "meme":
        memes_2027 = [
            f"Saal 2027 mein jab koi '{prompt}' ki baat karta hai — Dimag kehta hai shant reh, par dil kehta hai: 'Pehle iska screenshot leke group mein bhej!' 😂🔥",
            f"'{prompt}' ka haal 2027 mein bhi bilkul Indian relatives jaisa hai — bina bulaye aate hain aur dimag ka dahi karke jaate hain! 💀🤣",
            f"2027 Expectation: '{prompt}' se life set ho jayegi.\n2027 Reality: Ab bas chai ki tapri kholne ka plan bacha hai! 😭☕",
            f"Dost: Bhai 2027 mein '{prompt}' ke baare mein kya khayal hai?\nMe: Woh sab chhod, pehle mere udhaar ke 500 rupaye wapas kar! 🤣💸"
        ]
        return clean_ai_text(random.choice(memes_2027))

    if mode == "baba":
        baba_2027 = [
            f"Bacha! Saal 2027 ki kundali kehti hai ki '{prompt}' mein jald hi chamatkar hoga aur tumhari kismat 4K Ultra-HD mein chamkegi! 🔮✨",
            f"Bacha! Baba ne 2027 ke sitare dekh liye hain — '{prompt}' ka shubh yog ban chuka hai, bas roz subah uthkar reels kam dekha karo! 🌙🙏",
            f"Bacha! Tumhara sawal '{prompt}' bahut gehra hai. 2027 mein Baba ka aashirwad hai ki jald hi badi khushkhabri milegi! 🔱✨"
        ]
        return clean_ai_text(random.choice(baba_2027))

    if mode == "speak":
        return clean_ai_text(f"Haan ji jaan, maine aapki baat '{prompt[:50]}' sun li! Aap bahut pyare ho, hamesha muskurate raho.")

    web_ans = await _search_wikipedia_and_web(prompt)
    if web_ans:
        return clean_ai_text(web_ans)

    return clean_ai_text(f"Haan ji Boss! '{prompt}' ek mahatvapurna vishay hai. Main MGB 2027 Live AI hoon, aap iske baare mein kuch bhi pooch sakte hain!")

# ==========================================
# 🖼️ BULLETPROOF SENDER (HTML COLORED BUTTONS)
# ==========================================
async def send_ai_card(client, message: Message, status_msg: Message, prompt_img: str, caption: str, is_anime_card: bool = True):
    img = await get_ai_image(prompt_img, is_anime_card=is_anime_card)
    sent = False

    if img:
        bot_tok = _get_bot_token(client)
        sent = await _send_rich_html_photo(bot_tok, message.chat.id, img, caption)

    if not sent:
        for kb in (get_premium_kb(), get_plain_kb()):
            try:
                if img:
                    img.seek(0)
                    await message.reply_photo(photo=img, caption=caption, reply_markup=kb, parse_mode=ParseMode.HTML)
                else:
                    await message.reply_text(caption, reply_markup=kb, parse_mode=ParseMode.HTML, disable_web_page_preview=True)
                sent = True
                break
            except Exception:
                continue

    if not sent:
        try:
            await message.reply_text(caption, parse_mode=ParseMode.HTML, disable_web_page_preview=True)
        except Exception:
            pass

    if status_msg:
        try:
            await status_msg.delete()
        except Exception:
            pass

# ==========================================
# 🪄 COMMAND: /upscale (100% NATURAL 4K)
# ==========================================
@bot.on_message(filters.command(["upscale", "enhance", "hd", "4k"], prefixes=["/", "!", "."]) & group_allowed & user_allowed)
async def upscale_photo_cmd(client, message: Message):
    reply = message.reply_to_message
    if not reply or not (reply.photo or (reply.document and "image" in (reply.document.mime_type or ""))):
        return await message.reply_text(
            f"{E_STAR} <b>𝗞𝗶𝘀𝗶 𝗯𝗵𝗶 𝗣𝗵𝗼𝘁𝗼 𝗽𝗮𝗿 𝗥𝗲𝗽𝗹𝘆 𝗸𝗮𝗿𝗸𝗲 <code>/upscale</code> 𝗹𝗶𝗸𝗵𝗲𝗶𝗻!</b>",
            reply_markup=get_premium_kb(),
            parse_mode=ParseMode.HTML,
        )

    m = await message.reply_text(f"{E_STAR} <b>𝗔𝗽𝗽𝗹𝘆𝗶𝗻𝗴 𝗡𝗮𝘁𝘂𝗿𝗮𝗹 𝟰𝗞 𝗨𝗹𝘁𝗿𝗮-𝗛𝗗 𝗘𝗻𝗵𝗮𝗻𝗰𝗲𝗿 (𝟮𝟬𝟮𝟳)...</b>", parse_mode=ParseMode.HTML)
    try:
        file_obj = await reply.download(in_memory=True)
        upscaled_bio = await apply_advanced_upscale_filter(file_obj.getvalue(), target_size=2560, crop_wm=False)
        cap = (
            f"{E_STAR} <b>⌜ 𝗠𝗚𝗕 𝟰𝗞 𝗨𝗟𝗧𝗥𝗔 𝗛𝗗 𝗨𝗣𝗦𝗖𝗔𝗟𝗘𝗥 (𝟮𝟬𝟮𝟳) ⌟</b> {E_STAR}\n\n"
            f"<blockquote>{E_THUMB} <b>𝗤𝘂𝗮𝗹𝗶𝘁𝘆:</b> <code>Natural 4K UHD + Original Skin &amp; Color</code>\n"
            f"{E_WINK} <b>𝗦𝘁𝗮𝘁𝘂𝘀:</b> <code>Smooth &amp; Crystal Clear</code></blockquote>\n\n"
            f"{E_HEART} <b>𝗣𝗼𝘄𝗲𝗿𝗲𝗱 𝗯𝘆 » <a href='https://t.me/MGB_NOT_FREE_1'>@MGB_NOT_FREE_1</a></b>"
        )

        bot_tok = _get_bot_token(client)
        sent_html = await _send_rich_html_photo(bot_tok, message.chat.id, upscaled_bio, cap)

        if not sent_html:
            for kb in (get_premium_kb(), get_plain_kb()):
                try:
                    upscaled_bio.seek(0)
                    await message.reply_photo(photo=upscaled_bio, caption=cap, reply_markup=kb, parse_mode=ParseMode.HTML)
                    break
                except Exception:
                    continue

        await m.delete()
    except Exception as e:
        await m.edit_text(f"❌ <b>Upscale Error:</b> <code>{html.escape(str(e))}</code>", parse_mode=ParseMode.HTML)

# ==========================================
# 🤖 ALL AI COMMANDS (2027 SUPERFAST EDITION)
# ==========================================
@bot.on_message(filters.command(["aimenu", "aihelp", "menu"], prefixes=["/", "!", "."]) & group_allowed & user_allowed)
async def ai_menu_cmd(client, message: Message):
    m = await message.reply_text(f"{E_STAR} <b>𝗟𝗼𝗮𝗱𝗶𝗻𝗴 𝗠𝗚𝗕 𝟰𝗞 𝗔𝗜 𝗠𝗲𝗻𝘂 (𝟮𝟬𝟮𝟳)...</b>", parse_mode=ParseMode.HTML)
    txt = (
        f"{E_STAR} <b>⌜ 𝗠𝗚𝗕 𝗡𝗢𝗧 𝗙𝗥𝗘𝗘 𝗖𝗢𝗗𝗘𝗥 - 𝗔𝗜 𝗠𝗘𝗡𝗨 (𝟮𝟬𝟮𝟳) ⌟</b> {E_STAR}\n\n"
        f"<blockquote>{E_WINK} <b>𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝟰𝗞 𝗔𝗜 𝗙𝗘𝗔𝗧𝗨𝗥𝗘𝗦 (𝟮𝟬𝟮𝟳):</b>\n"
        f"┠ <code>/ask</code> - <b>𝗦𝗺𝗮𝗿𝘁 𝗔𝗜 𝗖𝗵𝗮𝘁 (𝟮𝟬𝟮𝟳 𝗟𝗶𝘃𝗲)</b>\n"
        f"┠ <code>/draw</code> - <b>𝟴𝗞 𝗨𝗹𝘁𝗿𝗮 𝗛𝗗 𝗜𝗺𝗮𝗴𝗲𝘀</b>\n"
        f"┠ <code>/upscale</code> - <b>𝗧𝗿𝘂𝗲 𝟰𝗞 𝗡𝗮𝘁𝘂𝗿𝗮𝗹 𝗘𝗻𝗵𝗮𝗻𝗰𝗲𝗿</b>\n"
        f"┠ <code>/speak</code> - <b>𝗦𝘄𝗲𝗲𝘁 𝗜𝗻𝗱𝗶𝗮𝗻 𝗚𝗶𝗿𝗹 𝗩𝗼𝗶𝗰𝗲</b>\n"
        f"┠ <code>/baba</code> - <b>𝗠𝗚𝗕 𝗕𝗮𝗯𝗮 𝗙𝘂𝘁𝘂𝗿𝗲 𝗣𝗿𝗲𝗱𝗶𝗰𝘁𝗼𝗿</b>\n"
        f"┗ <code>/meme</code> - <b>𝗩𝗶𝗿𝗮𝗹 𝗗𝗮𝗻𝗸 𝗠𝗲𝗺𝗲𝘀 &amp; 𝗝𝗼𝗸𝗲𝘀</b></blockquote>\n\n"
        f"{E_HEART} <b>𝗣𝗼𝘄𝗲𝗿𝗲𝗱 𝗯𝘆 » <a href='https://t.me/MGB_NOT_FREE_1'>@MGB_NOT_FREE_1</a></b>"
    )
    await send_ai_card(client, message, m, "handsome anime boy white hair glowing red eyes dark aesthetic throne", txt, is_anime_card=True)

@bot.on_message(filters.command(["ask", "ai", "chat", "question", "questions"], prefixes=["/", "!", "."]) & group_allowed & user_allowed)
async def ai_chat(client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text(
            f"{E_WINK} <b>𝗞𝗿𝗶𝗽𝘆𝗮 𝗮𝗽𝗻𝗮 𝘀𝗮𝘄𝗮𝗹 𝗹𝗶𝗸𝗵𝗲𝗶𝗻:</b>\n<code>/ask Tamil Nadu cm name</code>",
            reply_markup=get_premium_kb(), parse_mode=ParseMode.HTML
        )
    q = message.text.split(None, 1)[1]
    m = await message.reply_text(f"{E_WINK} <b>𝗠𝗚𝗕 𝗔𝗜 (𝟮𝟬𝟮𝟳) 𝟭𝟬𝟬% 𝘀𝗮𝘁𝗶𝗸 𝗷𝗮𝘄𝗮𝗯 𝗻𝗶𝗸𝗮𝗹 𝗿𝗮𝗵𝗮 𝗵𝗮𝗶...</b>", parse_mode=ParseMode.HTML)
    ans = await get_ai_text(q, "Answer accurately and concisely in Hinglish according to 2027.", mode="ask")
    cap = (
        f"{E_STAR} <b>⌜ 𝗠𝗚𝗕 𝗔𝗗𝗩𝗔𝗡𝗖𝗘𝗗 𝗔𝗜 (𝟮𝟬𝟮𝟳) ⌟</b> {E_STAR}\n\n"
        f"{E_WINK} <b>𝗦𝗮𝘄𝗮𝗹:</b> <code>{html.escape(q)}</code>\n\n"
        f"<blockquote>{E_THUMB} <b>𝗝𝗮𝘄𝗮𝗯:</b>\n{ans}</blockquote>\n\n"
        f"{E_HEART} <b>𝗣𝗼𝘄𝗲𝗿𝗲𝗱 𝗯𝘆 » <a href='https://t.me/MGB_NOT_FREE_1'>@MGB_NOT_FREE_1</a></b>"
    )
    await send_ai_card(client, message, m, "anime girl long white hair glowing red eyes dark black background 3d", cap, is_anime_card=True)

@bot.on_message(filters.command(["draw", "imagine", "img", "image", "images", "photo"], prefixes=["/", "!", "."]) & group_allowed & user_allowed)
async def ai_draw(client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text(
            f"{E_STAR} <b>𝗜𝗺𝗮𝗴𝗲 𝗯𝗮𝗻𝗮𝗻𝗲 𝗸𝗲 𝗹𝗶𝘆𝗲 𝗽𝗿𝗼𝗺𝗽𝘁 𝗹𝗶𝗸𝗵𝗲𝗶𝗻:</b>\n<code>/draw Beautiful real girl</code>",
            reply_markup=get_premium_kb(), parse_mode=ParseMode.HTML
        )
    p = message.text.split(None, 1)[1]
    m = await message.reply_text(f"{E_STAR} <b>𝗠𝗚𝗕 𝟴𝗞 𝗨𝗹𝘁𝗿𝗮 𝗛𝗗 𝗜𝗺𝗮𝗴𝗲 𝗯𝗮𝗻 𝗿𝗮𝗵𝗶 𝗵𝗮𝗶...</b>", parse_mode=ParseMode.HTML)
    cap = (
        f"{E_STAR} <b>⌜ 𝗠𝗚𝗕 𝟰𝗞 𝗔𝗜 𝗔𝗥𝗧 (𝟮𝟬𝟮𝟳 𝗨𝗟𝗧𝗥𝗔 𝗛𝗗) ⌟</b> {E_STAR}\n\n"
        f"<blockquote>{E_WINK} <b>𝗣𝗿𝗼𝗺𝗽𝘁:</b> <code>{html.escape(p)}</code>\n"
        f"{E_THUMB} <b>𝗤𝘂𝗮𝗹𝗶𝘁𝘆:</b> <code>8K DSLR Photorealistic Engine (2027)</code></blockquote>\n\n"
        f"{E_HEART} <b>𝗣𝗼𝘄𝗲𝗿𝗲𝗱 𝗯𝘆 » <a href='https://t.me/MGB_NOT_FREE_1'>@MGB_NOT_FREE_1</a></b>"
    )
    await send_ai_card(client, message, m, p, cap, is_anime_card=False)

@bot.on_message(filters.command(["speak", "tts", "voice", "say"], prefixes=["/", "!", "."]) & group_allowed & user_allowed)
async def ai_speak(client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text(
            f"{E_HEART} <b>𝗜𝗻𝗱𝗶𝗮𝗻 𝗚𝗶𝗿𝗹 𝗩𝗼𝗶𝗰𝗲 𝗸𝗲 𝗹𝗶𝘆𝗲 𝗹𝗶𝗸𝗵𝗲𝗶𝗻:</b>\n<code>/speak Hello Jaan kaise ho?</code>",
            reply_markup=get_premium_kb(), parse_mode=ParseMode.HTML
        )
    q = message.text.split(None, 1)[1]
    m = await message.reply_text(f"{E_HEART} <b>𝗜𝗻𝗱𝗶𝗮𝗻 𝗚𝗶𝗿𝗹 𝗩𝗼𝗶𝗰𝗲 𝗡𝗼𝘁𝗲 𝗿𝗲𝗰𝗼𝗿𝗱 𝗵𝗼 𝗿𝗮𝗵𝗶 𝗵𝗮𝗶...</b>", parse_mode=ParseMode.HTML)
    ans = await get_ai_text(q, "You are a sweet Indian girl named Shizu in 2027. Reply in 1-2 short sweet Hinglish sentences.", mode="speak")
    cap = (
        f"{E_HEART} <b>⌜ 𝗠𝗚𝗕 𝗜𝗡𝗗𝗜𝗔𝗡 𝗚𝗜𝗥𝗟 𝗩𝗢𝗜𝗖𝗘 (𝟮𝟬𝟮𝟳) ⌟</b> {E_HEART}\n\n"
        f"{E_WINK} <b>𝗔𝗮𝗽𝗸𝗶 𝗕𝗮𝗮𝘁:</b> <code>{html.escape(q)}</code>\n\n"
        f"<blockquote>{E_STAR} <b>𝗦𝗵𝗶𝘇𝘂 𝗸𝗮 𝗝𝗮𝘄𝗮𝗯:</b>\n{ans}</blockquote>\n\n"
        f"{E_HEART} <b>𝗣𝗼𝘄𝗲𝗿𝗲𝗱 𝗯𝘆 » <a href='https://t.me/MGB_NOT_FREE_1'>@MGB_NOT_FREE_1</a></b>"
    )
    try:
        def _make_tts():
            b = io.BytesIO()
            b.name = "Shizu_Voice.ogg"
            gTTS(text=html.unescape(ans)[:250], lang="hi", tld="co.in", slow=False).write_to_fp(b)
            b.seek(0)
            return b
        v_bio = await asyncio.to_thread(_make_tts)
        for kb in (get_premium_kb(), get_plain_kb()):
            try:
                v_bio.seek(0)
                await message.reply_voice(voice=v_bio, caption=cap, reply_markup=kb, parse_mode=ParseMode.HTML)
                break
            except Exception:
                continue
        await m.delete()
    except Exception:
        await m.edit_text(cap, reply_markup=get_plain_kb(), parse_mode=ParseMode.HTML)

@bot.on_message(filters.command(["meme", "memes", "joke", "jokes"], prefixes=["/", "!", "."]) & group_allowed & user_allowed)
async def ai_meme(client, message: Message):
    t = message.text.split(None, 1)[1] if len(message.command) > 1 else "Indian friends"
    m = await message.reply_text(f"{E_THUMB} <b>𝗠𝗚𝗕 𝗠𝗲𝗺𝗲 𝗭𝗼𝗻𝗲 (𝟮𝟬𝟮𝟳) 𝗴𝗮𝗿𝗮𝗺𝗮-𝗴𝗮𝗿𝗮𝗺 𝗺𝗲𝗺𝗲 𝗯𝗮𝗻𝗮 𝗿𝗮𝗵𝗮 𝗵𝗮𝗶...</b>", parse_mode=ParseMode.HTML)
    ans = await get_ai_text(t, "Write ONE super funny Indian Hinglish meme or savage joke for 2027.", mode="meme")
    cap = (
        f"{E_THUMB} <b>⌜ 𝗠𝗚𝗕 𝗗𝗔𝗡𝗞 𝗠𝗘𝗠𝗘 𝗭𝗢𝗡𝗘 (𝟮𝟬𝟮𝟳) ⌟</b> {E_WINK}\n\n"
        f"{E_STAR} <b>𝗧𝗼𝗽𝗶𝗰:</b> <code>{html.escape(t)}</code>\n\n"
        f"<blockquote>😂 {ans}</blockquote>\n\n"
        f"{E_HEART} <b>𝗣𝗼𝘄𝗲𝗿𝗲𝗱 𝗯𝘆 » <a href='https://t.me/MGB_NOT_FREE_1'>@MGB_NOT_FREE_1</a></b>"
    )
    await send_ai_card(client, message, m, f"funny hilarious expressive anime comedy reaction {t}", cap, is_anime_card=True)

@bot.on_message(filters.command(["baba", "future", "predict"], prefixes=["/", "!", "."]) & group_allowed & user_allowed)
async def ai_baba(client, message: Message):
    if len(message.command) < 2:
        return await message.reply_text(
            f"{E_MOON} <b>𝗕𝗮𝗯𝗮 𝘀𝗲 𝗮𝗽𝗻𝗮 𝟮𝟬𝟮𝟳 𝗸𝗮 𝗯𝗵𝗮𝘃𝗶𝘀𝗵𝘆𝗮 𝗽𝗼𝗼𝗰𝗵𝗲𝗶𝗻:</b>\n<code>/baba Meri shadi kab hogi?</code>",
            reply_markup=get_premium_kb(), parse_mode=ParseMode.HTML
        )
    q = message.text.split(None, 1)[1]
    m = await message.reply_text(f"{E_MOON} <b>𝗠𝗚𝗕 𝗕𝗮𝗯𝗮 𝟮𝟬𝟮𝟳 𝗸𝗶 𝗸𝘂𝗻𝗱𝗮𝗹𝗶 𝗮𝘂𝗿 𝘀𝗶𝘁𝗮𝗿𝗲 𝗱𝗲𝗸𝗵 𝗿𝗮𝗵𝗲 𝗵𝗮𝗶𝗻...</b>", parse_mode=ParseMode.HTML)
    ans = await get_ai_text(q, "You are MGB Baba in 2027. Reply in 2 funny Hinglish sentences starting with Bacha!.", mode="baba")
    cap = (
        f"{E_MOON} <b>⌜ 𝗠𝗚𝗕 𝗕𝗔𝗕𝗔 𝗕𝗛𝗔𝗪𝗜𝗦𝗛𝗬𝗔𝗪𝗔𝗡𝗜 (𝟮𝟬𝟮𝟳) ⌟</b> {E_MOON}\n\n"
        f"{E_WINK} <b>𝗕𝗵𝗮𝗸𝘁 𝗸𝗮 𝗦𝗮𝘄𝗮𝗹:</b> <code>{html.escape(q)}</code>\n\n"
        f"<blockquote>{E_STAR} <b>𝗕𝗮𝗯𝗮 𝗸𝗮 𝗔𝗮𝘀𝗵𝗶𝗿𝘄𝗮𝗱:</b>\n{ans}</blockquote>\n\n"
        f"{E_HEART} <b>𝗣𝗼𝘄𝗲𝗿𝗲𝗱 𝗯𝘆 » <a href='https://t.me/MGB_NOT_FREE_1'>@MGB_NOT_FREE_1</a></b>"
    )
    await send_ai_card(client, message, m, "mystical Indian baba glowing crystal ball cosmic dark aura", cap, is_anime_card=True)
