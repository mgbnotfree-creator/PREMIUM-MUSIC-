# ═══════════════════════════════════════════════════════════════
#                     🎵 MGB NOT FREE CODER
#
#                   © 2026 MGB NOT FREE CODER
# ═══════════════════════════════════════════════════════════════

import asyncio
import logging
import random
import re
from collections import deque
from typing import Dict, List, Optional

import config
from py_yt import VideosSearch

from ShizuMusic.core.queue import add_to_queue, get_queue
from ShizuMusic.utils.db import (
    get_autoplay_lang as _db_get_lang,
    get_autoplay_mood as _db_get_mood,
    is_autoplay_enabled as _db_get_enabled,
    set_autoplay_enabled as _db_set_enabled,
    set_autoplay_lang as _db_set_lang,
    set_autoplay_mood as _db_set_mood,
)
from ShizuMusic.utils.youtube import extract_video_id, related_videos

logger = logging.getLogger(__name__)
AUTOPLAY_TAG = "🔁 AutoPlay"

AUTOPLAY_BUFFER_SIZE = 6
AUTOPLAY_MIN_BUFFER = 2
HISTORY_SIZE = 80
FETCH_TIMEOUT = 25

_enabled: Dict[int, bool] = {}
_buffer: Dict[int, List[dict]] = {}
_history: Dict[int, deque] = {}
_tasks: Dict[int, "asyncio.Task"] = {}
_locks: Dict[int, asyncio.Lock] = {}
_YT_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def is_autoplay(chat_id: int) -> bool:
    mode = _enabled.get(chat_id)
    if mode is not None:
        return mode
    mode = _db_get_enabled(chat_id)
    _enabled[chat_id] = mode
    return mode


def get_autoplay_lang(chat_id: int) -> str:
    return _db_get_lang(chat_id) or "auto"


def set_autoplay_lang(chat_id: int, lang: str) -> None:
    _db_set_lang(chat_id, lang)


def get_autoplay_mood(chat_id: int) -> str:
    return _db_get_mood(chat_id) or "any"


def set_autoplay_mood(chat_id: int, mood: str) -> None:
    _db_set_mood(chat_id, mood)


def start_autoplay(chat_id: int) -> None:
    _enabled[chat_id] = True
    _db_set_enabled(chat_id, True)
    current = get_queue(chat_id)
    if current:
        schedule_prefetch(chat_id, current[0])


def stop_autoplay(chat_id: int) -> None:
    _enabled[chat_id] = False
    _db_set_enabled(chat_id, False)
    _buffer.pop(chat_id, None)


def reset_autoplay_state(chat_id: int) -> None:
    _buffer.pop(chat_id, None)
    task = _tasks.pop(chat_id, None)
    if task and not task.done():
        task.cancel()


def toggle_autoplay(chat_id: int) -> bool:
    enable = not is_autoplay(chat_id)
    if enable:
        start_autoplay(chat_id)
    else:
        stop_autoplay(chat_id)
    return enable


GLOBAL_MUSIC_DATABASE = {
    "hindi": {
        "romantic": ["Arijit Singh", "Shreya Ghoshal", "Jubin Nautiyal", "Armaan Malik", "T-Series", "Sonu Nigam", "KK", "Mohit Chauhan", "Atif Aslam", "Darshan Raval", "Vishal Mishra", "Asees Kaur", "Sunidhi Chauhan", "Monali Thakur", "Neeti Mohan", "Palak Muchhal", "Sachet Tandon", "Parampara Tandon", "Papon", "Rahat Fateh Ali Khan", "Javed Ali", "Benny Dayal", "Mithoon", "Tulsi Kumar", "Ankit Tiwari", "Shaan", "Udit Narayan", "Alka Yagnik", "Kumar Sanu", "Stebin Ben"],
        "sad": ["Arijit Singh", "Jubin Nautiyal", "B Praak", "T-Series", "KK", "Atif Aslam", "Vishal Mishra", "Ankit Tiwari", "Sonu Nigam", "Rahat Fateh Ali Khan", "Mohit Chauhan", "Darshan Raval", "Papon", "Mithoon", "Armaan Malik", "Stebin Ben"],
        "happy": ["Neha Kakkar", "Tony Kakkar", "Mika Singh", "Badshah", "T-Series", "Benny Dayal", "Sunidhi Chauhan", "Sukhbir", "Shaan", "Armaan Malik", "Dhvani Bhanushali", "Jonita Gandhi", "Vishal Dadlani", "Guru Randhawa", "Meet Bros", "Kanika Kapoor"],
        "party": ["Neha Kakkar", "Badshah", "Raftaar", "Yo Yo Honey Singh", "T-Series", "Mika Singh", "Aastha Gill", "Guru Randhawa", "Kanika Kapoor", "Meet Bros", "DJ Chetas", "Tanishk Bagchi", "Jasmine Sandlas", "Ikka", "Bohemia"],
        "chill": ["Anuv Jain", "Prateek Kuhad", "Ritviz", "T-Series Acoustic", "When Chai Met Toast", "The Local Train", "Zaeden", "Sanam", "Papon", "Raghav Chaitanya"],
        "workout": ["Badshah", "Raftaar", "Divine", "T-Series", "Yo Yo Honey Singh", "Emiway Bantai", "Ikka", "King", "Krsna", "MC Stan", "Seedhe Maut", "Bohemia"],
        "bhajan": ["T-Series Bhakti Sagar", "Shemaroo Bhakti", "Gulshan Kumar", "Anuradha Paudwal", "Hariharan", "Lakhbir Singh Lakkha", "Jaya Kishori", "Anup Jalota", "Jagjit Singh"],
        "retro": ["Kishore Kumar", "Lata Mangeshkar", "Mohammed Rafi", "Asha Bhosle", "Mukesh", "Manna Dey", "Jagjit Singh", "Yesudas"],
        "rap": ["Divine", "Raftaar", "Badshah", "Emiway Bantai", "Krsna", "MC Stan", "Seedhe Maut", "King", "Ikka", "Bohemia", "Karma", "Young Stunners"],
        "acoustic": ["Anuv Jain", "Prateek Kuhad", "Ritviz", "Sanam", "Papon", "When Chai Met Toast", "The Local Train"],
        "funk": ["Ritviz", "Nucleya", "When Chai Met Toast", "Parvaaz", "The Local Train"],
        "phonk": ["Kordhell", "MoonDeity", "Dxrk", "INTERWORLD", "DVRST", "Pharmacist", "Ghostface Playa"],
    },
    "english": {
        "romantic": ["Alan Walker", "Ed Sheeran", "Taylor Swift", "John Legend", "Sam Smith", "Shawn Mendes", "Adele", "Charlie Puth", "James Arthur", "Lewis Capaldi", "Harry Styles", "Zayn", "Lana Del Rey", "The Weeknd", "Justin Bieber", "Bruno Mars"],
        "sad": ["Billie Eilish", "Lewis Capaldi", "Olivia Rodrigo", "Halsey", "The Weeknd", "Adele", "James Arthur", "Dean Lewis", "Calum Scott", "Lana Del Rey", "Linkin Park", "Cigarettes After Sex"],
        "happy": ["Bruno Mars", "Pharrell Williams", "Justin Bieber", "Katy Perry", "Dua Lipa", "Taylor Swift", "Ed Sheeran", "Ariana Grande", "Maroon 5", "Imagine Dragons", "Charlie Puth"],
        "party": ["David Guetta", "Calvin Harris", "Marshmello", "Martin Garrix", "The Chainsmokers", "DJ Snake", "Tiesto", "Kygo", "Alan Walker", "Avicii", "Zedd", "Skrillex"],
        "chill": ["Alan Walker", "Kygo", "Lofi Girl", "Lauv", "Alec Benjamin", "Khalid", "Joji", "Keshi", "JVKE", "Cigarettes After Sex"],
        "workout": ["Eminem", "Imagine Dragons", "Post Malone", "Kanye West", "Travis Scott", "Drake", "50 Cent", "Kendrick Lamar", "21 Savage", "Linkin Park", "NF"],
        "bhajan": ["Gregorian Chants", "Hillsong Worship", "Elevation Worship"],
        "retro": ["Michael Jackson", "Queen", "The Beatles", "Elton John", "Madonna", "Whitney Houston", "ABBA", "Frank Sinatra", "Bon Jovi", "Eagles"],
        "rap": ["Eminem", "Drake", "Kendrick Lamar", "Jay-Z", "Travis Scott", "J. Cole", "Future", "Lil Wayne", "50 Cent", "21 Savage", "Snoop Dogg", "Tupac", "Juice WRLD"],
        "acoustic": ["Ed Sheeran", "John Mayer", "James Arthur", "Lewis Capaldi", "Passenger", "Jason Mraz", "Hozier"],
        "funk": ["Bruno Mars", "Anderson .Paak", "Jamiroquai", "Stevie Wonder", "Daft Punk", "Silk Sonic"],
        "phonk": ["Kordhell", "MoonDeity", "Dxrk", "Phonk Music", "DVRST", "INTERWORLD", "Ghostface Playa", "Sxmpra"],
    },
    "punjabi": {
        "romantic": ["Guru Randhawa", "Diljit Dosanjh", "Hardy Sandhu", "Jass Manak", "Ammy Virk", "Karan Aujla", "AP Dhillon", "Shubh", "Maninder Buttar", "Jassie Gill", "Akhil", "Satinder Sartaaj", "B Praak", "Amrinder Gill"],
        "sad": ["Sidhu Moose Wala", "B Praak", "Jass Manak", "Karan Aujla", "Kaka", "Amrinder Gill", "Satinder Sartaaj", "Ninja", "Afsana Khan", "Arjan Dhillon", "Shubh", "AP Dhillon"],
        "happy": ["Diljit Dosanjh", "Guru Randhawa", "Mankirt Aulakh", "Ninja", "Ammy Virk", "Gippy Grewal", "Parmish Verma", "Jassie Gill", "Jordan Sandhu", "Sharry Mann"],
        "party": ["Badshah", "Raftaar", "Mika Singh", "Gippy Grewal", "Diljit Dosanjh", "Guru Randhawa", "Yo Yo Honey Singh", "Parmish Verma", "Karan Aujla", "AP Dhillon", "Shubh", "Cheema Y"],
        "chill": ["AP Dhillon", "Shinda Kahlon", "Gurinder Gill", "Shubh", "Karan Aujla", "Amrinder Gill", "Satinder Sartaaj", "Harnoor", "Talwiinder"],
        "workout": ["Sidhu Moose Wala", "Karan Aujla", "Diljit Dosanjh", "Shubh", "AP Dhillon", "Parmish Verma", "Arjan Dhillon", "Bohemia", "Cheema Y"],
        "bhajan": ["Bhai Harjinder Singh", "Gurbani Kirtan", "Bhai Ravinder Singh"],
        "retro": ["Gurdas Maan", "Surinder Kaur", "Kuldeep Manak", "Surjit Bindrakhia", "Amar Singh Chamkila", "Hans Raj Hans", "Sardool Sikander"],
        "rap": ["Sidhu Moose Wala", "Karan Aujla", "Raftaar", "Divine", "Bohemia", "AP Dhillon", "Shubh", "Cheema Y", "Talha Anjum"],
        "acoustic": ["AP Dhillon", "Amrinder Gill", "Satinder Sartaaj", "Harnoor", "Talwiinder"],
        "funk": ["Malkit Singh", "Punjabi MC", "Diljit Dosanjh", "Jazzy B"],
        "phonk": ["Kordhell", "MoonDeity", "Dxrk", "DVRST", "INTERWORLD"],
    },
    "brazilian": {
        "romantic": ["Anitta", "Luan Santana", "Gusttavo Lima", "Jorge & Mateus", "Marilia Mendonca", "Melim"],
        "sad": ["Marilia Mendonca", "Jorge & Mateus", "Henrique & Juliano", "Luan Santana"],
        "happy": ["Anitta", "Luan Santana", "Wesley Safadao", "Ludmilla", "Alok"],
        "party": ["MC Kevinho", "Anitta", "Alok", "Dennis DJ", "Pedro Sampaio", "Vintage Culture"],
        "chill": ["Bossa Nova Music", "Tom Jobim", "Joao Gilberto", "Djavan"],
        "workout": ["MC Kevinho", "Alok", "Brazilian Bass", "Vintage Culture", "Matue"],
        "bhajan": ["Aline Barros", "Fernandinho", "Gospel Music Brasil"],
        "retro": ["Tom Jobim", "Elis Regina", "Caetano Veloso", "Tim Maia"],
        "rap": ["Matue", "Teto", "WIU", "Filipe Ret", "Djonga"],
        "acoustic": ["Tom Jobim", "Djavan", "Tiago Iorc", "Melim"],
        "funk": ["MC Kevinho", "MC Hariel", "KondZilla", "Funk Carioca", "Pedro Sampaio"],
        "phonk": ["Brazilian Phonk", "Phonk Brasil", "Montagem", "DJ GBR", "DJ Arana"],
    },
    "russian": {
        "romantic": ["Zivert", "Artik & Asti", "JONY", "MOT", "Egor Kreed", "HammAli & Navai", "ANNA ASTI"],
        "sad": ["Miyagi & Andy Panda", "JONY", "HammAli & Navai", "Rauf & Faik", "Macan"],
        "happy": ["Zivert", "Artik & Asti", "Niletto", "Egor Kreed", "Little Big"],
        "party": ["Little Big", "Serebro", "DJ Smash", "Zivert", "Gayazovs Brothers"],
        "chill": ["Miyagi & Andy Panda", "JONY", "Rauf & Faik", "Macan"],
        "workout": ["Phonk Russia", "Russian Bass", "Basta", "Morgenshtern", "Kizaru"],
        "bhajan": ["Russian Orthodox Choir"],
        "retro": ["Viktor Tsoi", "Kino", "Alla Pugacheva"],
        "rap": ["Basta", "Oxxxymiron", "Kizaru", "Big Baby Tape", "Miyagi", "Andy Panda"],
        "acoustic": ["Miyagi & Andy Panda", "JONY", "Rauf & Faik"],
        "funk": ["Little Big", "Cream Soda", "Filatov & Karas"],
        "phonk": ["Kordhell", "MoonDeity", "Russian Phonk", "DVRST", "INTERWORLD"],
    },
    "korean": {"romantic": ["HYBE LABELS", "SMTOWN", "JYP Entertainment", "BTS"], "sad": ["HYBE LABELS", "SMTOWN"], "happy": ["HYBE LABELS", "JYP Entertainment"], "party": ["HYBE LABELS", "YG Entertainment"], "chill": ["HYBE LABELS"], "workout": ["HYBE LABELS"], "bhajan": [], "retro": ["Seo Taiji and Boys"], "rap": ["HYBE LABELS", "YG Entertainment"], "acoustic": ["HYBE LABELS"], "funk": [], "phonk": []},
    "japanese": {"romantic": ["Sony Music Japan", "Avex", "King Records"], "sad": ["Sony Music Japan", "Avex"], "happy": ["Sony Music Japan", "Avex"], "party": ["Sony Music Japan", "Avex"], "chill": ["Sony Music Japan", "Lofi Girl Japan"], "workout": ["Sony Music Japan"], "bhajan": [], "retro": ["City Pop Japan"], "rap": [], "acoustic": ["Sony Music Japan"], "funk": [], "phonk": []},
    "spanish": {"romantic": ["Sony Music Latin", "Universal Music Latino", "Shakira"], "sad": ["Sony Music Latin"], "happy": ["Sony Music Latin", "Bad Bunny", "J Balvin"], "party": ["Sony Music Latin", "Bad Bunny", "J Balvin"], "chill": ["Sony Music Latin"], "workout": ["Bad Bunny"], "bhajan": [], "retro": ["Selena", "Ricky Martin"], "rap": ["Bad Bunny", "J Balvin"], "acoustic": ["Sony Music Latin"], "funk": [], "phonk": []},
    "arabic": {"romantic": ["Rotana Music", "Mazzika", "Amr Diab", "Nancy Ajram", "Elissa", "Tamer Hosny", "Saad Lamjarred"], "sad": ["Rotana Music", "Sherine", "Elissa", "Kadim Al Sahir"], "happy": ["Amr Diab", "Nancy Ajram", "Saad Lamjarred"], "party": ["Amr Diab", "Saad Lamjarred", "Mohamed Ramadan", "Wegz"], "chill": ["Amr Diab", "Fairuz", "Sherine"], "workout": ["Mohamed Ramadan", "Wegz", "Balti"], "bhajan": ["Mishary Rashid Alafasy", "Maher Zain"], "retro": ["Umm Kulthum", "Fairuz"], "rap": ["Wegz", "Marwan Moussa", "Balti", "ElGrandeToto"], "acoustic": ["Fairuz", "Kadim Al Sahir"], "funk": ["Cheb Khaled", "Amr Diab"], "phonk": ["Arabic Phonk", "Kordhell"]},
    "turkish": {"romantic": ["Netd Muzik", "DMC Music", "Tarkan"], "sad": ["Netd Muzik"], "happy": ["Netd Muzik", "Tarkan"], "party": ["Netd Muzik"], "chill": ["Netd Muzik"], "workout": [], "bhajan": [], "retro": ["Sezen Aksu"], "rap": [], "acoustic": [], "funk": [], "phonk": []},
    "tamil": {"romantic": ["Sid Sriram", "Anirudh Ravichander", "AR Rahman", "Shreya Ghoshal"], "sad": ["Sid Sriram", "Anirudh Ravichander", "Yuvan Shankar Raja"], "happy": ["Anirudh Ravichander", "Harris Jayaraj"], "party": ["Anirudh Ravichander", "D Imman"], "chill": ["Sid Sriram", "AR Rahman"], "workout": ["Anirudh Ravichander"], "bhajan": ["T-Series Bhakti Tamil"], "retro": ["SP Balasubrahmanyam"], "rap": [], "acoustic": ["Sid Sriram"], "funk": [], "phonk": []},
    "telugu": {"romantic": ["Sid Sriram", "Thaman S", "DSP", "Shreya Ghoshal"], "sad": ["Sid Sriram", "Thaman S", "MM Keeravani"], "happy": ["DSP", "Thaman S"], "party": ["DSP", "Thaman S"], "chill": ["Sid Sriram", "Thaman S"], "workout": ["DSP", "Thaman S"], "bhajan": ["T-Series Bhakti Telugu"], "retro": ["SP Balasubrahmanyam"], "rap": [], "acoustic": ["Sid Sriram"], "funk": [], "phonk": []},
    "bengali": {"romantic": ["Arijit Singh", "Shreya Ghoshal", "Rupam Islam", "Anupam Roy", "Ishan Mitra", "Monali Thakur"], "sad": ["Arijit Singh", "Rupam Islam", "Anupam Roy"], "happy": ["Rupam Islam", "Shreya Ghoshal", "Anupam Roy"], "party": ["Rupam Islam", "Fossils", "Cactus"], "chill": ["Arijit Singh", "Anupam Roy", "Ishan Mitra"], "workout": ["Rupam Islam", "Fossils"], "bhajan": ["T-Series Bhakti Bengali"], "retro": ["Hemanta Mukherjee", "Manna Dey", "Kishore Kumar"], "rap": ["Bengali Rap", "EPR"], "acoustic": ["Arijit Singh", "Anupam Roy"], "funk": ["Fossils", "Cactus"], "phonk": ["Bengali Phonk", "Kordhell"]},
    "marathi": {"romantic": ["Ajay-Atul", "Sonu Nigam", "Shreya Ghoshal"], "sad": ["Ajay-Atul"], "happy": ["Ajay-Atul"], "party": ["Ajay-Atul"], "chill": ["Ajay-Atul"], "workout": [], "bhajan": ["T-Series Bhakti Marathi"], "retro": ["Lata Mangeshkar"], "rap": [], "acoustic": ["Ajay-Atul"], "funk": [], "phonk": []},
    "gujarati": {"romantic": ["T-Series Gujarati", "Gujarati Music"], "sad": ["T-Series Gujarati"], "happy": ["T-Series Gujarati"], "party": ["T-Series Gujarati"], "chill": ["T-Series Gujarati"], "workout": [], "bhajan": ["T-Series Bhakti Gujarati"], "retro": [], "rap": [], "acoustic": [], "funk": [], "phonk": []},
    "bhojpuri": {"romantic": ["T-Series Bhojpuri", "Pawan Singh", "Khesari Lal Yadav", "Ritesh Pandey", "Neelkamal Singh", "Shilpi Raj"], "sad": ["Pawan Singh", "Khesari Lal Yadav", "Ritesh Pandey"], "happy": ["Pawan Singh", "Khesari Lal Yadav", "Neelkamal Singh"], "party": ["Pawan Singh", "Khesari Lal Yadav", "Shilpi Raj"], "chill": ["Pawan Singh", "Khesari Lal Yadav"], "workout": ["Pawan Singh", "Khesari Lal Yadav"], "bhajan": ["T-Series Bhakti Bhojpuri", "Sharda Sinha"], "retro": ["Manoj Tiwari", "Sharda Sinha"], "rap": ["Pawan Singh", "Bhojpuri Hip Hop"], "acoustic": ["Pawan Singh", "Sharda Sinha"], "funk": ["Bhojpuri Dance Hits"], "phonk": ["Bhojpuri Phonk", "Kordhell"]},
    "haryanvi": {"romantic": ["T-Series Haryanvi", "Masoom Sharma", "Ajay Hooda", "Renuka Panwar", "Gulzaar Chhaniwala", "Khasa Aala Chahar"], "sad": ["Masoom Sharma", "Amit Saini Rohtakiya", "Khasa Aala Chahar"], "happy": ["Renuka Panwar", "Ajay Hooda", "Sapna Choudhary"], "party": ["Gulzaar Chhaniwala", "KD Desi Rock", "MC Square", "Dhanda Nyoliwala"], "chill": ["Khasa Aala Chahar", "Masoom Sharma"], "workout": ["Gulzaar Chhaniwala", "MC Square", "Dhanda Nyoliwala"], "bhajan": ["Haryanvi Bhajan", "Kanhaiya Mittal"], "retro": ["Haryanvi Ragni"], "rap": ["MC Square", "KD Desi Rock", "Dhanda Nyoliwala"], "acoustic": ["Masoom Sharma", "Renuka Panwar"], "funk": ["Gulzaar Chhaniwala", "MC Square"], "phonk": ["Haryanvi Phonk", "Kordhell"]},
    "urdu": {"romantic": ["Coke Studio Pakistan", "Atif Aslam", "Ali Zafar"], "sad": ["Coke Studio Pakistan", "Atif Aslam"], "happy": ["Coke Studio Pakistan", "Ali Zafar"], "party": ["Coke Studio Pakistan"], "chill": ["Coke Studio Pakistan"], "workout": [], "bhajan": [], "retro": ["Nusrat Fateh Ali Khan", "Mehdi Hassan"], "rap": [], "acoustic": ["Coke Studio Pakistan"], "funk": [], "phonk": []},
    "french": {"romantic": ["NRJ Hits", "Skyrock", "Edith Piaf"], "sad": ["NRJ Hits"], "happy": ["NRJ Hits"], "party": ["NRJ Hits"], "chill": ["NRJ Hits"], "workout": [], "bhajan": [], "retro": ["Edith Piaf"], "rap": ["Skyrock"], "acoustic": [], "funk": [], "phonk": []},
    "chinese": {"romantic": ["Tencent Music", "Jay Chou", "Eason Chan"], "sad": ["Jay Chou"], "happy": ["Jay Chou"], "party": ["Tencent Music"], "chill": ["Tencent Music"], "workout": [], "bhajan": [], "retro": ["Teresa Teng"], "rap": [], "acoustic": ["Jay Chou"], "funk": [], "phonk": []},
}


async def fetch_channel_videos(channel_name: str, max_results: int = 20) -> list:
    try:
        search = VideosSearch(channel_name, limit=max_results)
        res = await search.next()
        results = []
        if not res or not res.get("result"):
            return results
        for video in res["result"]:
            try:
                channel_info = video.get("channel", {})
                channel_title = channel_info.get("name", "").lower() if channel_info else ""
                if channel_name.lower() not in ["t-series", "sony music", "zee music", "shemaroo", "rotana", "mazzika", "netd"]:
                    if channel_name.lower().split()[0] not in channel_title:
                        continue
                results.append({
                    "id": video.get("id"),
                    "title": video.get("title"),
                    "duration": video.get("duration"),
                    "channel": channel_title,
                })
            except Exception:
                continue
        return results
    except Exception:
        return []


def filter_by_mood(videos: list, mood: str) -> list:
    if mood == "any" or not mood:
        return videos
    mood_keywords = {
        "romantic": ["love", "pyaar", "ishq", "mohabbat", "romantic", "dil", "sanam", "tera", "meri", "heart"],
        "sad": ["sad", "dard", "judaa", "tanha", "alone", "broken", "tears", "heartbroken", "cry"],
        "happy": ["party", "dance", "nacho", "bhangra", "celebration", "happy", "fun"],
        "party": ["party", "club", "dj", "remix", "dance", "bass", "rave"],
        "chill": ["chill", "relax", "lofi", "acoustic", "unplugged", "soft", "slow", "ambient"],
        "workout": ["workout", "gym", "motivation", "energy", "power", "beast", "pump", "fitness"],
        "bhajan": ["bhajan", "aarti", "stotram", "mantra", "shiv", "krishna", "ram", "hanuman", "devotional"],
        "retro": ["old", "classic", "vintage", "70s", "80s", "90s", "retro"],
        "rap": ["rap", "hip hop", "freestyle", "diss", "flow", "bars"],
        "acoustic": ["acoustic", "unplugged", "guitar", "piano"],
        "funk": ["funk", "carioca", "baile", "mc ", "beat"],
        "phonk": ["phonk", "drift", "cowbell"],
    }
    keywords = mood_keywords.get(mood, [])
    filtered = [v for v in videos if any(w in v.get("title", "").lower() for w in keywords)]
    return filtered if filtered else videos


def filter_by_language(videos: list, lang: str) -> list:
    if lang == "auto" or not lang:
        return videos
    lang_keywords = {
        "hindi": ["hindi", "bollywood"],
        "punjabi": ["punjabi", "jatt", "munde", "kudi", "bhangra"],
        "english": ["english", "pop", "rock", "hip hop"],
        "tamil": ["tamil", "kollywood"],
        "telugu": ["telugu", "tollywood"],
        "bengali": ["bengali"],
        "marathi": ["marathi"],
        "gujarati": ["gujarati"],
        "bhojpuri": ["bhojpuri"],
        "haryanvi": ["haryanvi"],
        "urdu": ["urdu", "pakistani"],
        "arabic": ["arabic"],
        "turkish": ["turkish"],
        "korean": ["korean", "kpop"],
        "japanese": ["japanese", "jpop", "anime"],
        "spanish": ["spanish", "latin"],
        "french": ["french"],
        "brazilian": ["brazilian", "portuguese", "funk carioca"],
        "russian": ["russian"],
        "chinese": ["chinese", "mandopop"],
    }
    keywords = lang_keywords.get(lang, [])
    filtered = []
    for video in videos:
        title = video.get("title", "").lower()
        channel = video.get("channel", "").lower()
        if lang == "hindi":
            other = ["punjabi", "tamil", "telugu", "kannada", "malayalam", "bengali", "marathi", "gujarati", "bhojpuri", "haryanvi"]
            if not any(w in title or w in channel for w in other):
                filtered.append(video)
        elif any(w in title or w in channel for w in keywords):
            filtered.append(video)
    return filtered if filtered else videos


def extract_song_name(title: str) -> str:
    if not title:
        return ""
    title = re.sub(r"\([^)]*\)", "", title.lower())
    title = re.sub(r"\[[^\]]*\]", "", title)
    for sep in [" | ", " - ", " by ", " from ", " ft. ", " feat. "]:
        if sep in title:
            title = title.split(sep)[0]
    noise = {"official", "video", "audio", "full", "song", "title", "hd", "4k", "8k", "new", "latest", "lyrics", "lyrical"}
    words = [w for w in title.split() if w not in noise]
    cleaned = "".join(c for c in " ".join(words) if c.isalnum() or c.isspace())
    return " ".join(cleaned.split()).strip()


def is_same_song(title1: str, title2: str) -> bool:
    s1, s2 = extract_song_name(title1), extract_song_name(title2)
    if not s1 or not s2:
        return False
    if s1 == s2:
        return True
    w1, w2 = set(s1.split()), set(s2.split())
    if not w1 or not w2:
        return False
    return (len(w1 & w2) / min(len(w1), len(w2))) >= 0.7


_BAD_PHRASES = [
    "jukebox", "mashup", "compilation", "playlist", "medley",
    "non stop", "non-stop", "nonstop", "megamix", "full album", "top 10", "top 20",
    "top 50", "best of", "hits of", "songs of", "full movie", "movie clip",
    "official trailer", "trailer", "teaser", "promo", "making of", "behind the scenes",
    "live stream", "livestream", "watch live", "24/7", "24x7", "hour loop", "1 hour", "10 hours",
    "podcast", "interview", "reaction", "review", "explained",
    "#shorts", "youtube shorts", "short video", "gameplay", "gaming", "breaking news", "vlog", "recipe",
]
_BAD_RE = re.compile(r"(?<![a-z0-9])(?:" + "|".join(re.escape(p) for p in _BAD_PHRASES) + r"|mix)(?![a-z0-9])")


def is_bad_song(title: str, duration_sec: int) -> bool:
    if not title:
        return True
    t = title.lower().strip()
    if t.startswith("http") or "youtu.be/" in t or "youtube.com/" in t:
        return True
    if _BAD_RE.search(t):
        return True
    return duration_sec < 90 or duration_sec > 900


def _seed_id(track: Optional[dict]) -> Optional[str]:
    if not track:
        return None
    vid = track.get("vidid")
    if isinstance(vid, str) and _YT_ID.match(vid):
        return vid
    vid = extract_video_id(track.get("url") or "")
    return vid if isinstance(vid, str) and _YT_ID.match(vid) else None


def _to_seconds(value) -> int:
    if value is None:
        return 0
    if isinstance(value, (int, float)):
        return int(value)
    try:
        return sum(int(x) * 60 ** i for i, x in enumerate(reversed(str(value).strip().split(":"))))
    except Exception:
        return 0


def _fmt_duration(sec: int) -> str:
    sec = int(sec)
    h, rest = divmod(sec, 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def _candidate(vid, title, duration, channel="") -> Optional[dict]:
    if not vid or not title:
        return None
    sec = _to_seconds(duration)
    return {
        "id": vid,
        "title": str(title).strip(),
        "duration_sec": sec,
        "duration_min": _fmt_duration(sec) if sec else "0:00",
        "channel": (channel or "").lower(),
    }


def remember(chat_id: int, track: Optional[dict]):
    if not track:
        return
    vid = _seed_id(track)
    title = track.get("title") or ""
    hist = _history.setdefault(chat_id, deque(maxlen=HISTORY_SIZE))
    if hist and hist[-1]["vidid"] == vid and hist[-1]["title"] == title:
        return
    hist.append({"vidid": vid, "title": title})


def _is_dup(chat_id: int, vid: str, title: str) -> bool:
    hist = list(_history.get(chat_id, ()))
    if any(h["vidid"] == vid for h in hist):
        return True
    known = [h["title"] for h in hist[-15:]]
    for item in get_queue(chat_id) or []:
        if extract_video_id(item.get("url") or "") == vid:
            return True
        known.append(item.get("title") or "")
    return any(is_same_song(t, title) for t in known if t)


def _usable(cands: List[dict], chat_id: int, seed_vid: Optional[str]) -> List[dict]:
    seen, out = set(), []
    for c in cands:
        cid = c["id"]
        if cid in seen or cid == seed_vid:
            continue
        seen.add(cid)
        if is_bad_song(c["title"], c["duration_sec"]):
            continue
        if c["duration_sec"] > config.MAX_DURATION_SECONDS:
            continue
        if _is_dup(chat_id, cid, c["title"]):
            continue
        out.append(c)
    return out


def _soft_shuffle(items: List[dict], group: int = 3) -> List[dict]:
    out = []
    for i in range(0, len(items), group):
        chunk = items[i:i + group]
        random.shuffle(chunk)
        out.extend(chunk)
    return out


def _build_queries(seed_title: str, lang: str, mood: str) -> List[str]:
    name = extract_song_name(seed_title)
    queries = []
    if name:
        queries += [f"{name} similar songs", f"songs like {name}"]
    l = "" if lang in ("", "auto") else lang
    m = "" if mood in ("", "any") else mood
    if l or m:
        queries.append(f"{l} {m} songs".strip())
    if not queries:
        queries.append("latest songs")
    return queries


async def _search(query: str, limit: int = 15) -> List[dict]:
    try:
        res = await VideosSearch(query, limit=limit).next()
    except Exception as e:
        logger.warning(f"[AutoPlay] search '{query}' failed: {e}")
        return []
    out = []
    for v in (res or {}).get("result") or []:
        c = _candidate(v.get("id"), v.get("title"), v.get("duration"), (v.get("channel") or {}).get("name"))
        if c:
            out.append(c)
    return out


async def _channel_candidates(lang: str, mood: str, count: int = 3) -> List[dict]:
    moods = GLOBAL_MUSIC_DATABASE.get(lang) or {}
    if not moods:
        return []
    channels = moods.get(mood) if mood not in ("", "any") else None
    if not channels:
        channels = random.choice([c for c in moods.values() if c] or [[]])
    if not channels:
        return []
    picked = random.sample(channels, min(count, len(channels)))
    lists = await asyncio.gather(*[fetch_channel_videos(ch, max_results=15) for ch in picked], return_exceptions=True)
    out = []
    for lst in lists:
        if isinstance(lst, list):
            for v in lst:
                c = _candidate(v.get("id"), v.get("title"), v.get("duration"), v.get("channel"))
                if c:
                    out.append(c)
    return out


async def fetch_candidates(chat_id: int, seed: dict) -> List[dict]:
    lang = get_autoplay_lang(chat_id)
    mood = get_autoplay_mood(chat_id)
    prefs = lang not in ("", "auto") or mood not in ("", "any")
    seed_vid = _seed_id(seed)
    seed_title = (seed or {}).get("title") or ""

    def apply_prefs(items):
        return filter_by_language(filter_by_mood(items, mood), lang) if prefs else items

    pool: List[dict] = []
    if seed_vid:
        try:
            for r in await related_videos(seed_vid, limit=30):
                c = _candidate(r.get("id"), r.get("title"), r.get("duration"), r.get("channel"))
                if c:
                    pool.append(c)
        except Exception as e:
            logger.warning(f"[AutoPlay] related lookup failed: {e}")
    usable = _usable(apply_prefs(pool), chat_id, seed_vid)

    if len(usable) < AUTOPLAY_BUFFER_SIZE:
        jobs = [_search(q) for q in _build_queries(seed_title, lang, mood)]
        if prefs and lang not in ("", "auto"):
            jobs.append(_channel_candidates(lang, mood))
        extra: List[dict] = []
        for r in await asyncio.gather(*jobs, return_exceptions=True):
            if isinstance(r, list):
                extra += r
        usable = _usable(apply_prefs(pool + extra), chat_id, seed_vid)

    if not usable:
        base = "" if lang in ("", "auto") else f"{lang} "
        extra = []
        for r in await asyncio.gather(_search(f"{base}trending songs"), _search(f"{base}latest hit songs"), return_exceptions=True):
            if isinstance(r, list):
                extra += r
        usable = _usable(pool + extra, chat_id, seed_vid)

    return _soft_shuffle(usable)


async def _fill_buffer(chat_id: int, seed: dict):
    try:
        cands = await fetch_candidates(chat_id, seed)
    except Exception as e:
        logger.warning(f"[AutoPlay] fetch failed: {e}")
        return
    if not is_autoplay(chat_id):
        return
    buf = _buffer.setdefault(chat_id, [])
    for c in cands:
        if len(buf) >= AUTOPLAY_BUFFER_SIZE:
            break
        if any(b["id"] == c["id"] or is_same_song(b["title"], c["title"]) for b in buf):
            continue
        buf.append(c)


def _start_fill(chat_id: int, seed: dict) -> "asyncio.Task":
    task = _tasks.get(chat_id)
    if task and not task.done():
        return task
    task = asyncio.create_task(_fill_buffer(chat_id, seed))
    _tasks[chat_id] = task

    def _cleanup(t, cid=chat_id):
        if _tasks.get(cid) is t:
            _tasks.pop(cid, None)

    task.add_done_callback(_cleanup)
    return task


def schedule_prefetch(chat_id: int, track: Optional[dict]):
    try:
        if not track or not is_autoplay(chat_id):
            return
        remember(chat_id, track)
        if str(track.get("requester")) != AUTOPLAY_TAG:
            _buffer.pop(chat_id, None)
        if len(_buffer.get(chat_id, [])) >= AUTOPLAY_MIN_BUFFER:
            return
        _start_fill(chat_id, track)
    except Exception as e:
        logger.warning(f"[AutoPlay] prefetch error: {e}")


def _pop_valid(chat_id: int) -> Optional[dict]:
    buf = _buffer.get(chat_id) or []
    while buf:
        c = buf.pop(0)
        if not _is_dup(chat_id, c["id"], c["title"]):
            return c
    return None


async def autoplay_next(chat_id: int, last_track: Optional[dict]) -> bool:
    try:
        if not last_track or not is_autoplay(chat_id):
            return False
        lock = _locks.setdefault(chat_id, asyncio.Lock())
        async with lock:
            remember(chat_id, last_track)
            item = _pop_valid(chat_id)
            if not item:
                task = _start_fill(chat_id, last_track)
                try:
                    await asyncio.wait_for(asyncio.shield(task), FETCH_TIMEOUT)
                except Exception:
                    pass
                item = _pop_valid(chat_id)
            if not item:
                try:
                    await asyncio.wait_for(_fill_buffer(chat_id, last_track), FETCH_TIMEOUT)
                except Exception:
                    pass
                item = _pop_valid(chat_id)
            if not item:
                return False
            add_to_queue(chat_id, {
                "url": f"https://www.youtube.com/watch?v={item['id']}",
                "title": item["title"],
                "duration": item["duration_min"],
                "duration_seconds": item["duration_sec"],
                "requester": AUTOPLAY_TAG,
                "requester_id": last_track.get("requester_id") or 0,
                "thumbnail": f"https://i.ytimg.com/vi/{item['id']}/hqdefault.jpg",
                "vidid": item["id"],
            })
            remember(chat_id, {"vidid": item["id"], "title": item["title"]})
            return True
    except Exception as e:
        logger.warning(f"[AutoPlay] autoplay_next failed: {e}")
        return False


AUTOPLAY_LANGS = ["auto"] + list(GLOBAL_MUSIC_DATABASE.keys())
AUTOPLAY_MOODS = ["any"] + list(GLOBAL_MUSIC_DATABASE["hindi"].keys())
