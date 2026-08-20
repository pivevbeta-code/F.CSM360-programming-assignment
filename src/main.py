# Neon Type Defender - a touch typing tutor for absolute beginners.
#
# Guided training teaches the keyboard two keys at a time, in English or Mongolian
# Cyrillic, with an on-screen keyboard and hand diagrams so learners never need to
# look down at their hands. A free-play challenge mode is unlocked alongside it.
#
# Requires Python 3.10+ and pygame. Run "python src/main.py --check" to verify that
# a machine is ready (font with Cyrillic support, writable save folder, audio).
#
# Licensed under the MIT License - see LICENSE.

import array  # дууны sample buffer үүсгэнэ
import json  # JSON файлд ашиглана
import math  # өнцөг, arc тооцно
import os  # хадгалах folder хайхад
import random  # санамсаргүй сонголт
import sys  # program exit болон OS шалгахад
from pathlib import Path  # file path-д ашиглана

import pygame  # game window library


# *==================== ТОГЛООМЫН ҮНДСЭН ТОХИРГОО ====================*

WIDTH = 900  # цонхны өргөн
HEIGHT = 720  # цонхны өндөр (доор keyboard зурахад зай гаргав)
FPS = 60  # секундэд зурах frame
MAX_LEVEL = 5  # дуусах level

TOP_BAR = 82  # дээд panel өндөр
DANGER_LINE = 400  # амь хасах шугам
PLAYER_Y = 446  # ship-ийн y байрлал
HOVER_Y = 240  # тайван дасгалын үед үг зогсох y
STATUS_Y = 496  # доод status мөрийн y
KB_TOP = 548  # on-screen keyboard эхлэх y
KB_KEY_W = 34  # keyboard key өргөн
KB_KEY_H = 26  # keyboard key өндөр
KB_GAP = 4  # key хоорондын зай
KB_ROW_PITCH = 30  # мөр хоорондын зай

PAUSE_KEY = pygame.K_SPACE  # зөвхөн pause дэлгэц дээр үргэлжлүүлэхэд ашиглана
# Анхаар: зай нь бичих товч тул тоглох үед pause хийхгүй. Тоглохдоо ESC-ээр зогсооно.
SPACE_REFLEX_HINTS = 2  # зай дарсныг зүгээр гэж хэдэн удаа тайлбарлах

PROFILE_COUNT = 12  # нэг компьютер дээр хадгалах сурагчийн тоо
PROGRESS_VERSION = 2  # progress.json-ий бүтцийн хувилбар
NAME_MAX_LENGTH = 14  # нэрний хамгийн их урт
LAYOUT_WARNING_STREAK = 3  # хэдэн буруу хэлний товчийн дараа анхааруулах

BOOST_LESSON_ID = "boost"  # сул товчны дасгалын id
BOOST_GOAL = 16  # сул товчны дасгалын target тоо
BREAK_SECONDS = 600  # 10 минут дасгалласны дараа амралт санал болгоно

# Хоёр гараар бичиж байгаа эсэхийг цохилтын хугацаагаар шалгах хязгаарууд.
# Зөв бичдэг хүн гар сольж дарахдаа (жишээ нь F -> J) нэг гараар дарахаас
# мэдэгдэхүйц хурдан байдаг. Нэг хуруугаар "хайж" дардаг хүнд энэ зөрүү гарахгүй.
HAND_SAMPLE_MIN = 8  # дүгнэлт гаргахад хэрэгтэй хамгийн бага sample
HAND_INTERVAL_MAX = 2000  # 2 секундээс их зогсолтыг тооцохгүй (бодож байсан)
HAND_INTERVAL_MIN = 20  # хэт жижиг зөрүүг тооцохгүй
HAND_SPEED_RATIO = 0.90  # гар солих нь ийнхүү хурдан байвал хоёр гар ажиллаж байна

FINGER_NUMBERS = {  # хурууны дугаар (өнгө харахгүй сурагчид ч ойлгомжтой байлгах)
    "Left pinky": "1", "Left ring": "2", "Left middle": "3", "Left index": "4",
    "Right index": "4", "Right middle": "3", "Right ring": "2", "Right pinky": "1",
    "Thumbs": "T",
}
RESTART_TEXT_KEYS = {"r", "р", "к", "ж"}  # restart товчнууд
MENU_TEXT_KEYS = {"m", "м", "ь", "т"}  # menu товчнууд
KEYBOARD_TOGGLE_KEY = pygame.K_F1  # on-screen keyboard нуух/харуулах
SOUND_TOGGLE_KEY = pygame.K_F2  # дуу хаах/асаах
HANDS_TOGGLE_KEY = pygame.K_F3  # гарын зураг нуух/харуулах

BLACK = (8, 10, 22)  # background өнгө
PANEL = (18, 24, 44)  # panel өнгө
WHITE = (235, 245, 255)  # text өнгө
MUTED = (116, 132, 160)  # бүдэг text
CYAN = (0, 220, 255)  # normal өнгө
GREEN = (48, 230, 145)  # easy өнгө
YELLOW = (250, 214, 82)  # target өнгө
RED = (255, 72, 92)  # warning өнгө
PINK = (255, 72, 190)  # combo өнгө
PURPLE = (140, 108, 255)  # WPM өнгө
ORANGE = (255, 148, 60)  # flame өнгө

FINGER_AREAS = [  # keyboard area map
    # Tutorial болон weak-area result-д ашиглах хурууны бүсүүд.
    ("Left pinky", "Q A Z !", GREEN),
    ("Left ring", "W S X", YELLOW),
    ("Left middle", "E D C", PINK),
    ("Left index", "R T F G V B", ORANGE),
    ("Right index", "Y U H J N M", CYAN),
    ("Right middle", "I K ,", PURPLE),
    ("Right ring", "O L .", (80, 210, 255)),
    ("Right pinky", "P ; : / ? -", RED),
]
FINGER_KEYS = {name: keys for name, keys, _ in FINGER_AREAS}  # area text
FINGER_KEYS["Thumbs"] = "SPACE"  # space товчны area
FINGER_COLORS = {name: color for name, _, color in FINGER_AREAS}  # area өнгө
FINGER_COLORS["Thumbs"] = YELLOW  # эрхий хурууны өнгө
KEY_TO_FINGER = {
    key.casefold(): name
    for name, keys, _ in FINGER_AREAS
    for key in keys.split()
}  # key -> finger
KEY_TO_FINGER.update({
    "`": "Left pinky", "1": "Left pinky", "~": "Left pinky",
    "2": "Left ring", "@": "Left ring", "3": "Left middle", "#": "Left middle",
    "4": "Left index", "5": "Left index", "$": "Left index", "%": "Left index",
    "6": "Right index", "7": "Right index", "^": "Right index", "&": "Right index",
    "8": "Right middle", "*": "Right middle", "<": "Right middle",
    "9": "Right ring", "(": "Right ring", ">": "Right ring",
    "0": "Right pinky", ")": "Right pinky", "_": "Right pinky", "+": "Right pinky",
    "[": "Right pinky", "]": "Right pinky", "\\": "Right pinky", "|": "Right pinky",
    "{": "Right pinky", "}": "Right pinky", "'": "Right pinky", '"': "Right pinky",
})  # English тоо, symbol -> finger

# Монгол Cyrillic layout-ийн үсгийг ижил physical key-ийн хуруутай холбоно.
MN_KEY_TO_FINGER = {
    "=": "Left pinky", "№": "Left pinky", "-": "Left ring",
    '"': "Left middle", "₮": "Left index", ":": "Left index",
    ".": "Right index", "_": "Right index", ",": "Right middle",
    "%": "Right ring", "?": "Right pinky", "е": "Right pinky",
    "щ": "Right pinky", "¥": "Right pinky",
    "ф": "Left pinky", "ц": "Left ring", "у": "Left middle",
    "ж": "Left index", "э": "Left index", "н": "Right index",
    "г": "Right index", "ш": "Right middle", "ү": "Right ring",
    "з": "Right pinky", "к": "Right pinky", "ъ": "Right pinky",
    "й": "Left pinky", "ы": "Left ring", "б": "Left middle",
    "ө": "Left index", "а": "Left index", "х": "Right index",
    "р": "Right index", "о": "Right middle", "л": "Right ring",
    "д": "Right pinky", "п": "Right pinky", "я": "Left pinky",
    "ч": "Left ring", "ё": "Left middle", "с": "Left index",
    "м": "Left index", "и": "Right index", "т": "Right index",
    "ь": "Right middle", "в": "Right ring", "ю": "Right pinky",
}  # Монгол үсэг -> finger
MN_FINGER_KEYS = {
    name: " ".join(
        letter.upper()
        for letter, finger in MN_KEY_TO_FINGER.items()
        if finger == name and letter.isalpha()
    )
    for name, _, _ in FINGER_AREAS
}  # Монгол area text

# *==================== KEYBOARD-ЫН ФИЗИК БАЙРЛАЛ ====================*
# Tutorial болон тоглох үеийн on-screen keyboard хоёулаа доорх нэг л мэдээллийг ашиглана.

KEYBOARD_FINGER_ROWS = [  # мөр бүрийн key-г аль хуруу дарах вэ
    [
        "Left pinky", "Left pinky", "Left ring", "Left middle",
        "Left index", "Left index", "Right index", "Right index",
        "Right middle", "Right ring", "Right pinky", "Right pinky", "Right pinky",
    ],
    [
        "Left pinky", "Left ring", "Left middle", "Left index", "Left index",
        "Right index", "Right index", "Right middle", "Right ring",
        "Right pinky", "Right pinky", "Right pinky", "Right pinky",
    ],
    [
        "Left pinky", "Left ring", "Left middle", "Left index", "Left index",
        "Right index", "Right index", "Right middle", "Right ring",
        "Right pinky", "Right pinky",
    ],
    [
        "Left pinky", "Left ring", "Left middle", "Left index", "Left index",
        "Right index", "Right index", "Right middle", "Right ring", "Right pinky",
    ],
]

KEYBOARD_ROWS = {  # (мөрийн key-нүүд, зүүн offset)
    "en": [
        (["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "="], 0),
        (list("QWERTYUIOP") + ["[", "]", "\\"], 3),
        (list("ASDFGHJKL") + [";", "'"], 12),
        (list("ZXCVBNM") + [",", ".", "/"], 25),
    ],
    "mn": [
        (["=", "№", "-", '"', "₮", ":", ".", "_", ",", "%", "?", "Е", "Щ"], 0),
        (list("ФЦУЖЭНГШҮЗКЪ") + ["¥"], 3),
        (list("ЙЫБӨАХРОЛДП"), 12),
        (list("ЯЧЁСМИТЬВЮ"), 25),
    ],
}

HOME_KEYS = {"en": ("F", "J"), "mn": ("Ө", "Р")}  # долоовор хуруу тавих товч

EN_SHIFT_PAIRS = {
    "~": "`", "!": "1", "@": "2", "#": "3", "$": "4", "%": "5", "^": "6",
    "&": "7", "*": "8", "(": "9", ")": "0", "_": "-", "+": "=",
    "{": "[", "}": "]", "|": "\\", ":": ";", '"': "'", "<": ",", ">": ".", "?": "/",
}  # shift-тэй тэмдэг -> үндсэн key cap


def keyboard_rows(language):  # тухайн хэлний keyboard мөрүүд
    return [
        (keys, offset, KEYBOARD_FINGER_ROWS[index])
        for index, (keys, offset) in enumerate(KEYBOARD_ROWS[language])
    ]


def build_key_positions(language):  # cap -> (мөр, index) хүснэгт
    positions = {}
    for row_index, (keys, _) in enumerate(KEYBOARD_ROWS[language]):
        for key_index, cap in enumerate(keys):
            positions.setdefault(cap, (row_index, key_index))
    return positions


KEY_POSITIONS = {language: build_key_positions(language) for language in KEYBOARD_ROWS}  # хайлтын хүснэгт


def key_position(letter, language="en"):  # үсэг keyboard-ын хаана байгааг олно
    if letter == " ":
        return "space"  # space bar тусдаа зурагдана
    positions = KEY_POSITIONS[language]
    upper = letter.upper()
    if upper in positions:
        return positions[upper]
    if letter in positions:
        return positions[letter]
    base = EN_SHIFT_PAIRS.get(letter)  # shift-тэй тэмдгийг үндсэн key болгоно
    if base and base in positions:
        return positions[base]
    if base and base.upper() in positions:
        return positions[base.upper()]
    return None


FROZEN = getattr(sys, "frozen", False)  # PyInstaller-ээр .exe болсон эсэх

if FROZEN:
    # PyInstaller onefile нь өгөгдлийг түр хавтас (_MEIPASS) руу задалдаг тул
    # words_mn.txt-г тэндээс уншина. Түр хавтас тоглоом хаагдахад устдаг учир
    # явцыг тэнд хадгалж болохгүй.
    BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    PROJECT_DIR = Path(sys.executable).resolve().parent  # exe байгаа хавтас
else:
    BASE_DIR = Path(__file__).resolve().parent  # src path
    PROJECT_DIR = BASE_DIR.parent  # project root
MN_WORDS_FILE = BASE_DIR / "words_mn.txt"  # Монгол үгс


def user_data_dir():  # хэрэглэгчийн бичих боломжтой хавтас
    base = os.environ.get("APPDATA") or os.environ.get("XDG_DATA_HOME") or str(Path.home())
    return Path(base) / "NeonTypeDefender"


def resolve_save_dir():  # бичих боломжтой folder хайна
    # Тоглоом Program Files, зөвхөн уншигдах USB, эсвэл .exe хэлбэрээр байвал
    # хажууд нь бичиж чадахгүй. Тэр үед хэрэглэгчийн folder руу хадгалж, явц
    # алдагдахаас сэргийлнэ.
    candidates = [user_data_dir(), PROJECT_DIR] if FROZEN else [PROJECT_DIR, user_data_dir()]
    for candidate in candidates:
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            probe = candidate / ".ntd_write_test"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink()
            return candidate
        except OSError:
            continue
    return PROJECT_DIR  # хадгалж чадахгүй ч тоглоом ажиллана


SAVE_DIR = resolve_save_dir()  # хадгалах folder
SAVE_FILE = SAVE_DIR / "highscore.json"  # high score файл
PROGRESS_FILE = SAVE_DIR / "progress.json"  # сурагчдын progress файл


def layout_shortcut_text():  # тухайн OS дээрх хэл солих товч
    # Windows 10/11 дээр Win+Space, macOS дээр Ctrl+Space (Ctrl+Space нь Windows дээр
    # хэлний бус Хятад IME-ийн товч тул OS-ээ шалгаж зөв заавар харуулна.)
    if sys.platform.startswith("win"):
        return "Win + Space"
    if sys.platform == "darwin":
        return "Ctrl + Space"
    return "Super + Space"

DIFFICULTY_SETTINGS = {  # difficulty тохиргоо
    "easy": {  # амархан mode
        "label": "Easy", "lives": 8, "speed": 0.60, "spawn": 1.75,
        "min_interval": 1.35, "accent": GREEN, "correct_push": 12,
        "wrong_push": 0, "sentence_speed": 0.18, "mistake_color": ORANGE,
        "max_active": 1, "reward_stars": 12,
    },
    "normal": {  # үндсэн mode
        "label": "Normal", "lives": 5, "speed": 1.00, "spawn": 1.00,
        "min_interval": 0.45, "accent": CYAN, "correct_push": 12,
        "wrong_push": 14, "sentence_speed": 0.32, "mistake_color": RED,
        "max_active": 3, "reward_stars": 6,
    },
    "hard": {  # хэцүү mode
        "label": "Hard", "lives": 3, "speed": 1.35, "spawn": 0.72,
        "min_interval": 0.32, "accent": RED, "correct_push": 8,
        "wrong_push": 24, "sentence_speed": 0.42, "mistake_color": RED,
        "max_active": 5, "reward_stars": 3,
    },
}

LANGUAGE_CHOICES = [  # menu дээрх хэлний сонголтууд
    ("language_en", "en"),
    ("language_mn", "mn"),
]

PRACTICE_CHOICES = [  # menu дээрх дасгалын төрөл
    ("training", "training"),
    ("words", "words"),
    ("sentences", "sentences"),
]


# *==================== ДЭЛГЭЦИЙН ХЭЛНИЙ TEXT ====================*

UI_TEXT = {  # тоглогчид харагдах бүх text
    "en": {
        "window_title": "Neon Type Defender",
        "game_title": "NEON TYPE DEFENDER",
        "subtitle_training": "Follow the lessons or choose a free challenge",
        "subtitle_challenge": "Choose a practice type, language, and difficulty",
        "language": "Language",
        "language_en": "English",
        "language_mn": "Mongolian",
        "practice": "Practice type",
        "training": "Training",
        "words": "Words",
        "sentences": "Sentences",
        "lesson": "Lesson",
        "choose_lesson": "Choose lesson",
        "unlocked": "unlocked",
        "focus": "Practice keys",
        "best": "Best",
        "stars": "stars",
        "difficulty": "Difficulty",
        "easy": "Easy",
        "normal": "Normal",
        "hard": "Hard",
        "menu_help_training": "ENTER: start   1/2: language   3/4/5: mode   ARROWS: choose lesson",
        "menu_help_challenge": "ENTER: start   1/2: language   3/4/5: Training/Words/Sentences   E/N/H: difficulty",
        "start": "Start",
        "tutorial_button": "Keyboard tutorial",
        "back": "Back",
        "tutorial_title": "KEYBOARD TUTORIAL",
        "tutorial_intro": "Colors show which finger controls each key.",
        "space_thumbs": "SPACE - thumbs",
        "left_hand": "Left hand",
        "right_hand": "Right hand",
        "pinky": "Pinky",
        "ring": "Ring",
        "middle": "Middle",
        "index": "Index",
        "left_pinky": "Left pinky",
        "left_ring": "Left ring",
        "left_middle": "Left middle",
        "left_index": "Left index",
        "right_index": "Right index",
        "right_middle": "Right middle",
        "right_ring": "Right ring",
        "right_pinky": "Right pinky",
        "thumbs": "Thumbs",
        "none": "None",
        "tutorial_back_hint": "ESC / T / M - back to the main menu",
        "earth_border": "EARTH BORDER",
        "score": "Score",
        "high": "High",
        "high_score": "High score",
        "level": "Level",
        "lives": "Lives",
        "goal": "Goal",
        "combo": "Combo",
        "best_combo": "Best combo",
        "wpm": "WPM",
        "accuracy": "Accuracy",
        "accuracy_short": "ACC",
        "mode": "Mode",
        "training_short": "TRAIN",
        "sentence_short": "SENT",
        "current_target": "CURRENT TARGET",
        "unknown_area": "Unknown finger",
        "next_key": "Next key",
        "get_ready": "get ready",
        "get_ready_title": "GET READY",
        "go": "GO!",
        "countdown_skip": "ENTER: start now",
        "type_first_letter": "type the first letter",
        "targets": "targets",
        "lesson_progress": "Lesson progress",
        "final_level": "Final level",
        "next_level": "Next level",
        "mission": "Mission",
        "cleared": "Cleared",
        "pause_game_hint": "ESC: pause",
        "paused": "PAUSED",
        "continue": "Continue",
        "restart": "Restart",
        "main_menu": "Main menu",
        "quit": "Quit",
        "pause_shortcuts": "SPACE / ESC: continue   R: restart   M: menu",
        "lesson_complete": "LESSON COMPLETE",
        "keep_practicing": "KEEP PRACTICING",
        "mission_complete": "MISSION COMPLETE",
        "game_over": "GAME OVER",
        "result": "Result",
        "passed": "PASSED",
        "need_pass": "{value}% needed to unlock the next lesson",
        "weak_area": "Weak finger",
        "mistakes": "Mistakes",
        "rank": "Rank",
        "level_reached": "Level reached",
        "missed_letters": "Missed letters",
        "next_lesson": "Next lesson",
        "practice_again": "Practice again",
        "menu": "Menu",
        "result_hint_next": "ENTER: next lesson   R: retry   M: menu",
        "result_hint_retry": "R: retry   M: menu   ESC: quit",
        "result_hint_restart": "R: restart   M: menu   ESC: quit",
        "coach_wrong": "Next: {key}  |  Use {finger}",
        "coach_find_target": "Match the first letter of a falling word",
        "coach_combo_2": "Great rhythm - score x2!",
        "coach_combo_3": "Excellent control - score x3!",
        "coach_level": "Level up - speed increased",
        "coach_miss": "Keep going - focus on the next target",
        "key_space": "SPACE",
        "key_period": "PERIOD (.)",
        "key_comma": "COMMA (,)",
        "key_semicolon": "SEMICOLON (;)",
        "key_colon": "COLON (:)",
        "key_question": "QUESTION (?)",
        "key_exclamation": "EXCLAMATION (!)",
        "key_quote": "QUOTE (\")",
        "key_apostrophe": "APOSTROPHE (')",
        "key_hyphen": "HYPHEN (-)",
        "new_keys": "New keys",
        "tip": "Tip",
        "use_finger": "Press with",
        "calm_lesson": "No rush - it waits!",
        "no_mistakes": "No mistakes at all!",
        "lesson_map": "Lesson map",
        "locked": "Locked",
        "lesson_locked_hint": "Finish lesson {number} to unlock this one",
        "total_stars": "Stars collected",
        "keys_learned": "Keys in this lesson",
        "home_row_ready": "Put your fingers on the home row",
        "home_keys_hint": "Left index on {left}, right index on {right}",
        "toggle_hint": "F1 keyboard   F2 sound   F3 hands",
        "sound_on": "Sound on",
        "sound_off": "Sound off",
        "keyboard_on": "Keyboard shown",
        "keyboard_off": "Keyboard hidden",
        "hands_on": "Hands shown",
        "hands_off": "Hands hidden",
        "pause_game_hint2": "ESC: pause",
        "space_reflex_ok": "Space after a word is fine - keep going",
        "boost_title": "Weak keys",
        "boost_tip": "These are the keys you miss most. A few reps and they will stick.",
        "boost_locked": "Finish lesson 1 to unlock weak-key practice",
        "boost_empty": "No weak keys yet - practice a lesson first",
        "practice_keys": "Keys to practice",
        "both_hands": "Both hands",
        "both_hands_yes": "Yes - well done!",
        "both_hands_no": "Try using both hands",
        "both_hands_unknown": "Not enough typing to tell",
        "coach_two_hands": "Use both hands - one hand is resting",
        "break_time": "You have practiced 10 minutes - take a short break!",
        "finger_number_legend": "1 pinky   2 ring   3 middle   4 index   T thumb",
        "who_are_you": "Who is playing?",
        "student": "Student",
        "profile_hint": "Click your name. Everyone's stars are saved separately.",
        "change_student": "Change student",
        "rename": "Rename",
        "rename_title": "Type your name",
        "rename_hint": "ENTER: save    ESC: cancel",
        "layout_title": "WRONG KEYBOARD LANGUAGE",
        "layout_switch": "Switch the keyboard to {language}",
        "layout_shortcut": "Press {shortcut} to switch the keyboard",
        "practiced": "Practiced",
        "times": "times",
        "times_one": "time",
        "repeat_advice": "Repeat this lesson {count} times so it really sticks",
        "layout_safe": "Do not worry - these presses are not counted as mistakes",
        "caps_title": "CAPS LOCK IS ON",
        "caps_hint": "Press Caps Lock once to turn it off",
        "caps_safe": "Your presses still count - nothing is marked wrong",
        "great_job": "GREAT JOB!",
        "almost_there": "ALMOST THERE",
        "practice_next": "Practice next",
        "correct_letters": "Correct letters",
        "start_lesson": "Start lesson",
        "shift_hint": "Hold Shift for a capital letter",
        "space_hint": "Press space with your thumb",
        "lesson_short": "L",
        "beginner_note": "Lessons 1-6 wait for you. From lesson 7 the words start to move.",
    },
    "mn": {
        "window_title": "Неон Шивэлтийн Хамгаалагч",
        "game_title": "НЕОН ШИВЭЛТИЙН ХАМГААЛАГЧ",
        "subtitle_training": "Хичээлээ дагах эсвэл чөлөөт дасгал сонгоно уу",
        "subtitle_challenge": "Дасгал, хэл, хүндрэлийн түвшнээ сонгоно уу",
        "language": "Хэл",
        "language_en": "Англи",
        "language_mn": "Монгол",
        "practice": "Дасгалын төрөл",
        "training": "Сургалт",
        "words": "Үг",
        "sentences": "Өгүүлбэр",
        "lesson": "Хичээл",
        "choose_lesson": "Хичээл сонгох",
        "unlocked": "нээгдсэн",
        "focus": "Дасгаллах товч",
        "best": "Шилдэг",
        "stars": "од",
        "difficulty": "Хүндрэлийн түвшин",
        "easy": "Амархан",
        "normal": "Энгийн",
        "hard": "Хэцүү",
        "menu_help_training": "ENTER: эхлэх   1/2: хэл   3/4/5: горим   СУМ: хичээл сонгох",
        "menu_help_challenge": "ENTER: эхлэх   1/2: хэл   3/4/5: Сургалт/Үг/Өгүүлбэр   E/N/H: хүндрэл",
        "start": "Эхлэх",
        "tutorial_button": "Товчлуурын заавар",
        "back": "Буцах",
        "tutorial_title": "ТОВЧЛУУРЫН ЗААВАР",
        "tutorial_intro": "Өнгө нь товч бүрийг аль хуруугаар дарахыг заана.",
        "space_thumbs": "ЗАЙ - эрхий хуруу",
        "left_hand": "Зүүн гар",
        "right_hand": "Баруун гар",
        "pinky": "Чигчий",
        "ring": "Ядам",
        "middle": "Дунд",
        "index": "Долоовор",
        "left_pinky": "Зүүн чигчий",
        "left_ring": "Зүүн ядам",
        "left_middle": "Зүүн дунд",
        "left_index": "Зүүн долоовор",
        "right_index": "Баруун долоовор",
        "right_middle": "Баруун дунд",
        "right_ring": "Баруун ядам",
        "right_pinky": "Баруун чигчий",
        "thumbs": "Эрхий хуруу",
        "none": "Алдаагүй",
        "tutorial_back_hint": "ESC / T / M - үндсэн цэс рүү буцах",
        "earth_border": "ХАМГААЛАХ ШУГАМ",
        "score": "Оноо",
        "high": "Дээд",
        "high_score": "Дээд оноо",
        "level": "Түвшин",
        "lives": "Амь",
        "goal": "Зорилт",
        "combo": "Цуврал",
        "best_combo": "Шилдэг цуврал",
        "wpm": "Үг/мин",
        "accuracy": "Зөв бичилт",
        "accuracy_short": "ЗӨВ",
        "mode": "Горим",
        "training_short": "СУРГ",
        "sentence_short": "ӨГҮҮЛ",
        "current_target": "ОДОО БИЧИХ",
        "unknown_area": "Хуруу тодорхойгүй",
        "next_key": "Дараагийн товч",
        "get_ready": "бэлдээрэй",
        "get_ready_title": "ГАРАА БАЙРЛУУЛ",
        "go": "ЭХЭЛ!",
        "countdown_skip": "ENTER: шууд эхлэх",
        "type_first_letter": "эхний үсгийг дар",
        "targets": "дасгал",
        "lesson_progress": "Хичээлийн явц",
        "final_level": "Сүүлийн түвшин",
        "next_level": "Дараагийн түвшин",
        "mission": "Даалгавар",
        "cleared": "Дуусгасан",
        "pause_game_hint": "ESC: түр зогсоох",
        "paused": "ТҮР ЗОГССОН",
        "continue": "Үргэлжлүүлэх",
        "restart": "Дахин эхлэх",
        "main_menu": "Үндсэн цэс",
        "quit": "Гарах",
        "pause_shortcuts": "ЗАЙ / ESC: үргэлжлүүлэх   R/Р: дахин эхлэх   M/М: цэс",
        "lesson_complete": "ХИЧЭЭЛ ДУУСЛАА",
        "keep_practicing": "ДАХИН ДАВТААРАЙ",
        "mission_complete": "ДААЛГАВАР БИЕЛЛЭЭ",
        "game_over": "ТОГЛОЛТ ДУУСЛАА",
        "result": "Үр дүн",
        "passed": "ТЭНЦСЭН",
        "need_pass": "Дараагийн хичээлийг нээхэд {value}% хэрэгтэй",
        "weak_area": "Их алдсан хуруу",
        "mistakes": "Алдаа",
        "rank": "Үнэлгээ",
        "level_reached": "Хүрсэн түвшин",
        "missed_letters": "Алдсан үсэг",
        "next_lesson": "Дараагийн хичээл",
        "practice_again": "Дахин хийх",
        "menu": "Цэс",
        "result_hint_next": "ENTER: дараагийн хичээл   R/Р: давтах   M/М: цэс",
        "result_hint_retry": "R/Р: давтах   M/М: цэс   ESC: гарах",
        "result_hint_restart": "R/Р: дахин эхлэх   M/М: цэс   ESC: гарах",
        "coach_wrong": "Дарах товч: {key}  |  Хуруу: {finger}",
        "coach_find_target": "Унаж буй үгийн эхний үсгийг олоорой",
        "coach_combo_2": "Сайн хэмнэл - оноо x2!",
        "coach_combo_3": "Маш сайн - оноо x3!",
        "coach_level": "Түвшин ахилаа - хурд нэмэгдлээ",
        "coach_miss": "Үргэлжлүүлээрэй - дараагийн байдаа анхаар",
        "key_space": "ЗАЙ",
        "key_period": "ЦЭГ (.)",
        "key_comma": "ТАСЛАЛ (,)",
        "key_semicolon": "ЦЭГТЭЙ ТАСЛАЛ (;)",
        "key_colon": "ХОЁР ЦЭГ (:)",
        "key_question": "АСУУЛТ (?)",
        "key_exclamation": "АНХААРУУЛГА (!)",
        "key_quote": "ХАШИЛТ (\")",
        "key_apostrophe": "ДАН ХАШИЛТ (')",
        "key_hyphen": "ЗУРААС (-)",
        "new_keys": "Шинэ товч",
        "tip": "Зөвлөгөө",
        "use_finger": "Дарах хуруу",
        "calm_lesson": "Тайван - үг хүлээнэ!",
        "no_mistakes": "Нэг ч алдаагүй!",
        "lesson_map": "Хичээлийн зураглал",
        "locked": "Хаалттай",
        "lesson_locked_hint": "{number}-р хичээлийг дуусгавал энэ нээгдэнэ",
        "total_stars": "Цуглуулсан од",
        "keys_learned": "Энэ хичээлийн товч",
        "home_row_ready": "Хуруугаа үндсэн мөр дээр тавь",
        "home_keys_hint": "Зүүн долоовор {left}, баруун долоовор {right} дээр",
        "toggle_hint": "F1 keyboard   F2 дуу   F3 гар",
        "sound_on": "Дуу онтой",
        "sound_off": "Дуу хаалттай",
        "keyboard_on": "Keyboard харагдана",
        "keyboard_off": "Keyboard нуугдав",
        "hands_on": "Гар харагдана",
        "hands_off": "Гар нуугдав",
        "pause_game_hint2": "ESC: түр зогсоох",
        "space_reflex_ok": "Үгийн дараа зай дарсан нь зүгээр - үргэлжлүүл",
        "boost_title": "Сул товч",
        "boost_tip": "Эдгээр нь хамгийн их алддаг товчнууд. Хэд дахин давтвал тогтоно.",
        "boost_locked": "1-р хичээлийг дуусгавал сул товчны дасгал нээгдэнэ",
        "boost_empty": "Сул товч бүртгэгдээгүй - эхлээд хичээл хийгээрэй",
        "practice_keys": "Дасгаллах товч",
        "both_hands": "Хоёр гар",
        "both_hands_yes": "Тийм - сайн байна!",
        "both_hands_no": "Хоёр гараа ашиглаж үзээрэй",
        "both_hands_unknown": "Дүгнэхэд бичилт хүрэлцсэнгүй",
        "coach_two_hands": "Хоёр гараа ашигла - нэг гар нь чөлөөтэй байна",
        "break_time": "10 минут дасгаллаа - бага зэрэг амсхийгээрэй!",
        "finger_number_legend": "1 чигчий   2 ядам   3 дунд   4 долоовор   T эрхий",
        "who_are_you": "Хэн тоглох вэ?",
        "student": "Сурагч",
        "profile_hint": "Нэр дээрээ дар. Хүн бүрийн од тусад нь хадгалагдана.",
        "change_student": "Сурагч солих",
        "rename": "Нэр солих",
        "rename_title": "Нэрээ бич",
        "rename_hint": "ENTER: хадгалах    ESC: болих",
        "layout_title": "ГАРЫН ХЭЛ БУРУУ БАЙНА",
        "layout_switch": "Гарын хэлээ {language} болго",
        "layout_shortcut": "{shortcut} дарж гарын хэлээ солино",
        "practiced": "Дасгалласан",
        "times": "удаа",
        "times_one": "удаа",
        "repeat_advice": "{count} дахин давтвал сайн тогтоно",
        "layout_safe": "Санаа зоволтгүй - эдгээр даралтыг алдаа гэж тооцохгүй",
        "caps_title": "CAPS LOCK АСААЛТТАЙ БАЙНА",
        "caps_hint": "Caps Lock товчийг нэг дарж унтраа",
        "caps_safe": "Даралт чинь зөв тоологдож байгаа - алдаа болоогүй",
        "great_job": "БАЯР ХҮРГЭЕ!",
        "almost_there": "БАГА ЗЭРЭГ ДУТЛАА",
        "practice_next": "Дараа дасгаллах",
        "correct_letters": "Зөв үсэг",
        "start_lesson": "Хичээл эхлэх",
        "shift_hint": "Том үсэг гаргахад Shift дар",
        "space_hint": "Зайг эрхий хуруугаар дар",
        "lesson_short": "Х",
        "beginner_note": "1-6 хичээл хүлээж байдаг. 7-оос үг унаж эхэлнэ.",
    },
}

FINGER_TEXT_KEYS = {  # internal finger нэрийг UI text key-тэй холбоно
    "Left pinky": "left_pinky",
    "Left ring": "left_ring",
    "Left middle": "left_middle",
    "Left index": "left_index",
    "Right index": "right_index",
    "Right middle": "right_middle",
    "Right ring": "right_ring",
    "Right pinky": "right_pinky",
    "Thumbs": "thumbs",
}


# *==================== ҮГИЙН САН БА ТУСЛАХ ФУНКЦҮҮД ====================*

ENGLISH_WORDS = [  # Англи үгийн сан
    "array", "class", "object", "method", "search", "sort", "stack", "queue",
    "tree", "graph", "python", "pygame", "window", "event", "sprite", "level",
    "score", "combo", "logic", "input", "output", "memory", "cache", "file",
    "system", "update", "render", "loop", "random", "keyboard", "project",
    "student", "teacher", "report", "diagram", "algorithm", "function",
    "condition", "variable", "collision", "interface", "accuracy", "typing",
    "defender", "terminal", "computer", "program", "database", "network",
    "quick", "quiz", "query", "zone", "zero", "syntax", "index", "pixel",
    "layout", "focus", "rhythm", "thumb", "space", "finger", "practice",
    "lesson", "answer", "screen", "button", "target", "yellow", "purple",
    "orange", "watch", "write", "learn", "exam", "box", "jump", "value",
]

MONGOLIAN_FALLBACK = [  # нөөц Монгол үгс
    "алгоритм", "өгөгдөл", "класс", "объект", "метод", "функц", "хайлт",
    "тоглоом", "оноо", "түвшин", "комбо", "амь", "шивэх", "хурд",
    "нарийвчлал", "тайлан", "зохиомж", "диаграм", "пайтон", "пигейм",
    "дасгал", "хуруу", "товч", "мөр", "зай", "анхаарал", "хэмнэл",
    "зорилго", "суралцах", "давтах", "амжилт", "шагнал", "түвшин",
]

SENTENCE_BANKS = {  # difficulty-ээр өөрчлөгдөх өгүүлбэрүүд
    "en": {
        "easy": [
            "keep fingers on home row",
            "type slowly and clearly",
            "practice every day",
            "look at the screen",
            "use both hands",
            "press space with thumbs",
            "find each key calmly",
            "left and right hands work",
            "focus on the next letter",
            "quick fox jumps over lazy dog",
            "quiz words help fingers",
            "type one line at a time",
        ],
        "normal": [
            "Keep fingers on the home row.",
            "Type slowly and clearly.",
            "Practice every day.",
            "Look at the screen.",
            "Use both hands.",
            "Press space with your thumbs.",
            "Find each key calmly.",
            "Left and right hands work together.",
            "Focus on the next letter.",
            "Quick foxes jump over lazy dogs.",
            "Quiz words help every finger.",
            "Type one line at a time.",
        ],
        "hard": [
            "Keep fingers on the home row, then type smoothly.",
            "Type slowly, clearly, and without looking down.",
            "Practice every day, even for a short time.",
            "Look at the screen, not at the keyboard.",
            "Use both hands, and keep a steady rhythm.",
            "Press space with your thumbs; keep your wrists relaxed.",
            "Quick foxes jump, while lazy dogs watch.",
            "Quiz words, extra letters, and rhythm build control.",
            "Focus on the next letter: do not rush.",
            "Type one clean line, then prepare for the next.",
        ],
    },
    "mn": {
        "easy": [
            "гараа зөв байрлуул",
            "удаан зөв бич",
            "өдөр бүр давт",
            "дэлгэцээ харж бич",
            "хоёр гараа ашигла",
            "зай товчийг эрхий хуруугаар дар",
            "дараагийн үсгээ тайван хай",
            "алдаанаас айлгүй дахин оролд",
            "нэг мөрийг дуустал бич",
            "зөв хэмнэлээр үргэлжлүүл",
            "анхаарлаа дэлгэц дээр барь",
        ],
        "normal": [
            "Гараа зөв байрлуул.",
            "Удаан зөв бич.",
            "Өдөр бүр давт.",
            "Дэлгэцээ харж бич.",
            "Хоёр гараа ашигла.",
            "Зай товчийг эрхий хуруугаар дар.",
            "Дараагийн үсгээ тайван хай.",
            "Алдаанаас айлгүй дахин оролд.",
            "Нэг мөрийг дуустал бич.",
            "Зөв хэмнэлээр үргэлжлүүл.",
            "Анхаарлаа дэлгэц дээр барь.",
        ],
        "hard": [
            "Гараа зөв байрлуул, дараа нь тайван бич.",
            "Удаан, зөв, тогтвортой бичиж сур.",
            "Өдөр бүр давт, бага багаар сайжир.",
            "Дэлгэцээ харж бич, товчлуур руу бүү ширт.",
            "Хоёр гараа ашигла, хэмнэлээ алдахгүй бай.",
            "Зай товчийг эрхий хуруугаар дар; мөрөө сул байлга.",
            "Дараагийн үсгээ тайван хай, гэхдээ удаан бүү зогс.",
            "Алдаанаас айлгүй дахин оролд, хэмнэлээ хадгал.",
            "Нэг мөрийг дуустал бич, дараагийн мөрөнд бэлд.",
            "Анхаарлаа дэлгэц дээр барь, гараа байрлалаас бүү ав.",
        ],
    },
}


# *==================== GUIDED TRAINING LESSON-ҮҮД ====================*

TRAINING_PASS_ACCURACY = 85  # дараагийн lesson нээх босго

# 6-р класст keyboard-той анх танилцаж байгаа сурагчид зориулж хичээл бүрт
# ердөө 2 шинэ товч нэмдэг 12 шаттай дараалал болгов. Эхний 6 хичээлд үг унахгүй
# (тайван дасгал), дараа нь аажмаар унаж эхэлнэ.
TRAINING_LESSONS = {  # хэл тус бүрийн шаталсан lesson
    "en": [
        {
            "id": "l01", "title": "Home keys F and J", "focus": "F J", "new_keys": "F J",
            "tip": "Feel the two small bumps on F and J. Rest your index fingers there.",
            "goal": 8, "sentence": False, "fall": False,
            "items": ["ff", "jj", "fj", "jf", "ffjj", "jjff", "fjfj", "jfjf"],
        },
        {
            "id": "l02", "title": "Add D and K", "focus": "D F J K", "new_keys": "D K",
            "tip": "Your middle fingers sit right next to your index fingers.",
            "goal": 8, "sentence": False, "fall": False,
            "items": ["dd", "kk", "dk", "kd", "ddkk", "kkdd", "dkfj", "kdjf"],
        },
        {
            "id": "l03", "title": "Add S and L", "focus": "S D F J K L", "new_keys": "S L",
            "tip": "Ring fingers reach out to S and L, then come straight back.",
            "goal": 8, "sentence": False, "fall": False,
            "items": ["ss", "ll", "sl", "ls", "ssll", "llss", "slkd", "lsdk"],
        },
        {
            "id": "l04", "title": "Add A and ;", "focus": "A S D F J K L ;", "new_keys": "A ;",
            "tip": "Little fingers cover A and the ; key. Now all eight fingers have a home.",
            "goal": 8, "sentence": False, "fall": False,
            "items": ["aa", ";;", "a;", ";a", "asdf", "jkl;", "fdsa", ";lkj"],
        },
        {
            "id": "l05", "title": "Home row words", "focus": "A S D F J K L ;", "new_keys": "-",
            "tip": "Real words now. Keep every finger touching its home key.",
            "goal": 10, "sentence": False, "fall": False,
            "items": ["sad", "dad", "fad", "lad", "ask", "all", "fall", "flask", "salad", "asks"],
        },
        {
            "id": "l06", "title": "Add G and H", "focus": "A S D F G H J K L ;", "new_keys": "G H",
            "tip": "Index fingers stretch inward for G and H, then jump back to F and J.",
            "goal": 10, "sentence": False, "fall": False,
            "items": ["gg", "hh", "gh", "hg", "gag", "hah", "glad", "flash", "hall", "gash"],
        },
        {
            "id": "l07", "title": "Top row: E and I", "focus": "E I", "new_keys": "E I",
            "tip": "Middle fingers reach up. Words move now - look at the screen, not your hands.",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["ee", "ii", "ie", "ei", "die", "led", "fig", "kid", "file", "field"],
        },
        {
            "id": "l08", "title": "Top row: R U T Y", "focus": "R T Y U", "new_keys": "R U T Y",
            "tip": "Index fingers do the most work up here. Keep your wrists quiet.",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["rr", "uu", "tt", "yy", "rug", "fur", "try", "stay", "rush", "guard"],
        },
        {
            "id": "l09", "title": "Top row: W O Q P", "focus": "Q W O P", "new_keys": "W O Q P",
            "tip": "Ring and little fingers finish the top row. The top row is done!",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["ww", "oo", "qq", "pp", "who", "top", "quiet", "paper", "proper", "query"],
        },
        {
            "id": "l10", "title": "Bottom row: V B N M", "focus": "V B N M", "new_keys": "V B N M",
            "tip": "Curl your index fingers down. Your palms stay still.",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["vv", "bb", "nn", "mm", "van", "big", "name", "number", "brave", "mobile"],
        },
        {
            "id": "l11", "title": "Bottom row: C X Z , .", "focus": "Z X C , . /", "new_keys": "C X Z , .",
            "tip": "The last three fingers reach down. After this you know every letter!",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["cc", "xx", "zz", "cat", "zone", "exam", "voice", "excel", "comma", "zebra"],
        },
        {
            "id": "l12", "title": "Sentences and capitals", "focus": "Shift, space, punctuation",
            "new_keys": "Shift  Space  .",
            "tip": "Hold Shift with the opposite little finger, and press space with a thumb.",
            "goal": 5, "sentence": True, "fall": True,
            "items": [
                "Keep both hands on the home row.",
                "Type slowly, then build speed.",
                "Look at the screen, not the keys.",
                "Press space with your thumbs.",
                "Sit up straight and relax.",
                "Stay calm and keep a steady beat.",
            ],
        },
    ],
    "mn": [
        {
            "id": "l01", "title": "Үндсэн товч Ө ба Р", "focus": "Ө Р", "new_keys": "Ө Р",
            "tip": "Ө ба Р товч дээрх жижиг сэвх мэдрэгдэнэ. Долоовор хуруугаа тэнд тавь.",
            "goal": 8, "sentence": False, "fall": False,
            "items": ["өө", "рр", "өр", "рө", "өөрр", "ррөө", "өрөр", "рөрө"],
        },
        {
            "id": "l02", "title": "Б ба О нэмнэ", "focus": "Б Ө Р О", "new_keys": "Б О",
            "tip": "Дунд хуруу нь долоовор хурууны хажууд байрлана.",
            "goal": 8, "sentence": False, "fall": False,
            "items": ["бб", "оо", "бо", "об", "ббоо", "ообб", "боб", "обо"],
        },
        {
            "id": "l03", "title": "Ы ба Л нэмнэ", "focus": "Ы Б Ө Р О Л", "new_keys": "Ы Л",
            "tip": "Ядам хуруу Ы ба Л руу хүрээд шууд буцаж ирнэ.",
            "goal": 8, "sentence": False, "fall": False,
            "items": ["ыы", "лл", "ыл", "лы", "ыылл", "ллыы", "бол", "лоб"],
        },
        {
            "id": "l04", "title": "Й ба Д нэмнэ", "focus": "Й Ы Б Ө Р О Л Д", "new_keys": "Й Д",
            "tip": "Чигчий хуруу Й ба Д товчийг хариуцна. Одоо найман хуруу бүгд байрандаа.",
            "goal": 8, "sentence": False, "fall": False,
            "items": ["йй", "дд", "йд", "дй", "ййдд", "ддйй", "бод", "дор"],
        },
        {
            "id": "l05", "title": "Үндсэн мөрийн үгс", "focus": "Й Ы Б Ө | Р О Л Д", "new_keys": "-",
            "tip": "Одоо жинхэнэ үг. Хуруу бүр байрандаа хүрсэн байг.",
            "goal": 10, "sentence": False, "fall": False,
            "items": ["бол", "бод", "дор", "олд", "бор", "бөөр", "дөрөө", "оролд", "долоо", "бодол", "боодол"],
        },
        {
            "id": "l06", "title": "А ба Х нэмнэ", "focus": "Й Ы Б Ө А | Х Р О Л Д", "new_keys": "А Х",
            "tip": "Долоовор хуруу дотогш А, Х руу сунгаад Ө, Р дээрээ буцаж ирнэ.",
            "goal": 10, "sentence": False, "fall": False,
            "items": ["аа", "хх", "ах", "ха", "аахх", "хол", "хар", "хад", "алх", "ахлах"],
        },
        {
            "id": "l07", "title": "Дээд мөр: У ба Ш", "focus": "У Ш", "new_keys": "У Ш",
            "tip": "Дунд хуруу дээшээ хүрнэ. Одооноос үг унана - гар биш дэлгэцээ хар.",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["уу", "шш", "уш", "шу", "уушш", "шар", "уул", "уур", "хашаа", "шуу"],
        },
        {
            "id": "l08", "title": "Дээд мөр: Ж Г Э Н", "focus": "Ж Э Н Г", "new_keys": "Ж Г Э Н",
            "tip": "Дээд мөрөнд долоовор хуруу их ажиллана. Мөрөө сул байлга.",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["жж", "гг", "ээ", "нн", "гар", "нар", "гэр", "нэг", "жаахан", "хэн"],
        },
        {
            "id": "l09", "title": "Дээд мөр: Ц Ү Ф З", "focus": "Ф Ц Ү З", "new_keys": "Ц Ү Ф З",
            "tip": "Ядам ба чигчий хуруу дээд мөрийг дуусгана. Дээд мөр бүтэн сурлаа!",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["цц", "үү", "фф", "зз", "цаг", "үзэг", "зураг", "хүн", "нүд", "цэцэг"],
        },
        {
            "id": "l10", "title": "Доод мөр: С М И Т", "focus": "С М И Т", "new_keys": "С М И Т",
            "tip": "Долоовор хуруугаа доошоо мурий. Алга нь хөдөлгөөнгүй байна.",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["сс", "мм", "ии", "тт", "сар", "мал", "мод", "талх", "тас", "нэрс"],
        },
        {
            "id": "l11", "title": "Доод мөр: Ё Ь Ч В Я Ю", "focus": "Я Ч Ё Ь В Ю", "new_keys": "Ё Ь Ч В Я Ю",
            "tip": "Сүүлийн гурван хуруу доошоо хүрнэ. Үүний дараа бүх үсэг сурсан болно!",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["чч", "вв", "яя", "юм", "чоно", "ямар", "морь", "аяга", "ваар", "ёс"],
        },
        {
            "id": "l12", "title": "Өгүүлбэр ба том үсэг", "focus": "Том үсэг, зай, цэг таслал",
            "new_keys": "Shift  Зай  .",
            "tip": "Том үсэг гаргахад эсрэг гарын чигчийгээр Shift дарж, зайг эрхий хуруугаар дар.",
            "goal": 5, "sentence": True, "fall": True,
            "items": [
                "Гараа зөв байрлуул.",
                "Удаан, зөв бич.",
                "Хоёр гараа ашигла.",
                "Дэлгэцээ харж бич.",
                "Өдөр бүр тайван давт.",
                "Алдаанаас айлгүй оролд.",
            ],
        },
    ],
}

# *==================== ДАВТАЛТЫН ХЭМЖЭЭ ====================*
# Хуруунд тогтоход олон зуун давталт хэрэгтэй. Эхний хувилбарт нэг хичээл ~30
# даралт байсан нь ердөө 1 минут болж, мотор дадал тогтох хугацаа хүрэлцэхгүй байв.
# Тиймээс target-ийн тоог нэг хичээл 3-4 минут болтол нэмэв. Хичээлийн үгс дуусвал
# WordBank дахин холиод давтдаг тул шинэ үг нэмэх шаардлагагүй.
DRILL_GOAL_FIRST = 28  # 1-4 хичээл: 2-4 үсэгтэй хуурай дасгал
DRILL_GOAL_LATER = 24  # 5-11 хичээл: үгтэй дасгал (2 үсэгтэй дасгал ч 60+ даралт болно)
SENTENCE_GOAL = 6  # 12 хичээл: өгүүлбэр
RECOMMENDED_RUNS = 3  # нэг хичээлийг хэд дахин давтахыг зөвлөх


def apply_practice_volume():  # хичээл бүрийн target тоог давталтад хүрэлцэхээр тохируулна
    for lessons in TRAINING_LESSONS.values():
        for number, lesson in enumerate(lessons, start=1):
            if lesson["sentence"]:
                lesson["goal"] = SENTENCE_GOAL
            elif number <= 4:
                lesson["goal"] = DRILL_GOAL_FIRST
            else:
                lesson["goal"] = DRILL_GOAL_LATER


apply_practice_volume()  # import хийхэд нэг л удаа ажиллана


PRAISE_MESSAGES = {  # үг дуусгахад гарах дэмжих мессеж
    "en": ["Nice!", "Great!", "Well done!", "Perfect!", "You got it!", "Super!", "Keep going!"],
    "mn": ["Сайн!", "Гоё!", "Бүтлээ!", "Мундаг!", "Зөв!", "Супер!", "Үргэлжлүүл!"],
}

POSTURE_TIPS = {  # countdown болон result дээр гарах богино зөвлөгөө
    "en": [
        "Sit up straight, both feet on the floor.",
        "Elbows close to your body, wrists up.",
        "Look at the screen, not at your fingers.",
        "Slow and correct beats fast and wrong.",
        "Relax your shoulders and breathe.",
    ],
    "mn": [
        "Шулуун сууж, хоёр хөлөө шалан дээр тавь.",
        "Тохойгоо биендээ нааж, бугуйгаа дээш байлга.",
        "Хуруу биш дэлгэцээ хар.",
        "Хурдан алдахаас удаан зөв бичих нь дээр.",
        "Мөрөө сулруулж, амьсгалаа тэгшлээрэй.",
    ],
}


def load_highscore():  # high score уншина
    try:
        with SAVE_FILE.open("r", encoding="utf-8") as file:  # хадгалсан JSON файлыг нээнэ
            data = json.load(file)  # JSON уншина
            return int(data.get("highscore", 0))  # default 0
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return 0  # алдаа бол 0


def save_highscore(score):  # high score хадгална
    if score <= load_highscore():  # шинэ record биш
        return
    try:
        with SAVE_FILE.open("w", encoding="utf-8") as file:  # JSON файл руу бичнэ
            json.dump({"highscore": int(score)}, file, ensure_ascii=False, indent=2)  # score хадгална
    except OSError:
        return  # хадгалалт унавал game үргэлжилнэ


def default_progress():  # training progress-ийн анхны утга
    return {
        language: {"unlocked": 1, "best": {}, "keys": {}}
        for language in TRAINING_LESSONS
    }


def safe_int(value, default=0):  # хадгалсан утгыг эвдэрсэн ч аварна
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def clean_key_stats(raw):  # хадгалсан товч тутмын статистикийг шүүнэ
    # Файл гараар засагдсан ч тоглоом унахгүй байхаар бүх утгыг шалгана.
    stats = {}
    if not isinstance(raw, dict):
        return stats
    for key, value in raw.items():
        if not isinstance(key, str) or len(key) != 1 or not isinstance(value, dict):
            continue
        try:
            hits = max(0, int(value.get("hits", 0)))
            misses = max(0, int(value.get("misses", 0)))
        except (TypeError, ValueError):
            continue
        if hits or misses:
            stats[key] = {"hits": hits, "misses": misses}
    return stats


def sanitize_progress(saved):  # нэг сурагчийн progress-ийг шүүнэ
    progress = default_progress()  # алдаа гарвал ашиглах утга
    if not isinstance(saved, dict):
        return progress
    for language, lessons in TRAINING_LESSONS.items():
        language_data = saved.get(language, {})  # тухайн хэлний progress
        if not isinstance(language_data, dict):
            continue
        try:
            unlocked = int(language_data.get("unlocked", 1))
        except (TypeError, ValueError):
            unlocked = 1
        progress[language]["unlocked"] = max(1, min(unlocked, len(lessons)))
        best = language_data.get("best", {})  # lesson record-ууд
        if isinstance(best, dict):
            progress[language]["best"] = best
        progress[language]["keys"] = clean_key_stats(language_data.get("keys", {}))  # товч тутмын статистик
    return progress


def empty_profiles():  # хоосон 12 сурагчийн байр
    # "lang" нь сурагч сүүлд сонгосон хэл. Нэг компьютер дээр монгол, англи
    # хоёр сурагч ээлжлэн тоглоход бие биенийхээ хэлийг дарж бичихгүй.
    return [{"name": "", "lang": None, "data": default_progress()} for _ in range(PROFILE_COUNT)]


def load_profiles():  # бүх сурагчийн progress-ийг уншина
    # Нэг компьютерийг хэд хэдэн сурагч хуваан ашигладаг тул явцыг тусад нь хадгална.
    profiles = empty_profiles()  # анхны утга
    last = 0  # сүүлд тоглосон сурагч
    try:
        with PROGRESS_FILE.open("r", encoding="utf-8") as file:
            saved = json.load(file)  # JSON уншина
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return profiles, last

    if not isinstance(saved, dict):
        return profiles, last

    raw_profiles = saved.get("profiles")
    if not isinstance(raw_profiles, list):
        # Хуучин (нэг хүний) файлыг эхний сурагч руу шилжүүлнэ - явц алдагдахгүй.
        profiles[0]["data"] = sanitize_progress(saved)
        return profiles, last

    for index, entry in enumerate(raw_profiles[:PROFILE_COUNT]):
        if not isinstance(entry, dict):
            continue
        name = entry.get("name", "")
        profiles[index]["name"] = name[:NAME_MAX_LENGTH] if isinstance(name, str) else ""
        lang = entry.get("lang")
        profiles[index]["lang"] = lang if lang in TRAINING_LESSONS else None  # танигдахгүй хэлийг хаяна
        profiles[index]["data"] = sanitize_progress(entry.get("data", {}))
    try:
        last = int(saved.get("last", 0))
    except (TypeError, ValueError):
        last = 0
    return profiles, clamp(last, 0, PROFILE_COUNT - 1)


def save_profiles(profiles, last=0):  # бүх сурагчийн progress-ийг хадгална
    payload = {
        "version": PROGRESS_VERSION,
        "last": last,
        "profiles": [
            {"name": entry["name"], "lang": entry.get("lang"), "data": entry["data"]}
            for entry in profiles
        ],
    }
    try:
        with PROGRESS_FILE.open("w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)  # JSON бичнэ
    except OSError:
        return  # хадгалалтгүй байсан ч game зогсохгүй


def load_progress():  # эхний сурагчийн progress (энгийн хандалт)
    profiles, _ = load_profiles()
    return profiles[0]["data"]


def load_mongolian_words():  # Монгол үг уншина
    if not MN_WORDS_FILE.exists():  # файл байхгүй
        return MONGOLIAN_FALLBACK[:]

    words = []  # уншсан үгс
    try:
        with MN_WORDS_FILE.open("r", encoding="utf-8") as file:  # words_mn.txt файлыг уншина
            for line in file:  # мөр бүрийг шалгана
                word = line.strip().casefold()  # мөр цэвэрлэнэ
                if word and not word.startswith("#"):  # хоосон/comment биш
                    words.append(word)  # үг нэмнэ
    except OSError:
        return MONGOLIAN_FALLBACK[:]
    return words or MONGOLIAN_FALLBACK[:]  # хоосон бол fallback


CYRILLIC_SAMPLE = "ӨҮЖ"  # Кирилл дэмждэг эсэхийг шалгах үсгүүд

FONT_CANDIDATES = [  # боломжит font-ууд (Windows, macOS, Linux бүгдийг хамруулав)
    "arial",  # Windows + macOS
    "segoeui",  # Windows 10/11 default
    "tahoma",  # Windows, Кирилл бүрэн
    "verdana",  # Windows
    "calibri",  # Windows
    "arialunicode",  # macOS
    "helvetica",  # macOS
    "notosans",  # Linux
    "dejavusans",  # Linux, Кирилл бүрэн
    "liberationsans",  # Linux
    "freesans",  # Linux
    "menlo",  # macOS mono
    "couriernew",  # хаа сайгүй байдаг нөөц
]


def font_has_cyrillic(font):  # font Кирилл үсгийг зурж чадах эсэх
    # Байхгүй үсгийг font-ууд ижил "дөрвөлжин" болгож зурдаг. Тиймээс Кирилл үсгийг
    # тодорхой байхгүй үсэгтэй (U+FFFF) харьцуулж, ижил бол font дэмжихгүй гэж үзнэ.
    try:
        sample = font.render(CYRILLIC_SAMPLE[0], True, WHITE)
        missing = font.render("￿", True, WHITE)
    except (pygame.error, ValueError):
        return False
    if sample.get_size() != missing.get_size():
        return True  # хэмжээ өөр бол жинхэнэ үсэг зурагдсан
    try:
        return pygame.image.tostring(sample, "RGB") != pygame.image.tostring(missing, "RGB")
    except (pygame.error, ValueError):
        return True  # шалгаж чадахгүй бол font-ыг зөвшөөрнө


def find_font_path():  # Кирилл дэмждэг font хайна
    # Монгол хичээл ажиллахын тулд font нь заавал Кирилл дэмжсэн байх шаардлагатай.
    fallbacks = []  # олдсон ч Кирилл дэмжихгүй font-ууд
    for name in FONT_CANDIDATES:  # font нэрсийг дарааллаар шалгана
        path = pygame.font.match_font(name)  # системээс хайна
        if not path:
            continue
        try:
            probe = pygame.font.Font(path, 20)  # шалгах font
        except (OSError, pygame.error):
            continue
        if font_has_cyrillic(probe):
            return path  # Кирилл дэмждэг font олдлоо
        fallbacks.append(path)  # Латин л дэмждэг font-ыг нөөцөд авна
    return fallbacks[0] if fallbacks else None


def clamp(value, low, high):  # утга хязгаарлана
    return max(low, min(high, value))  # min/max барина


def is_cyrillic(letter):  # Кирилл үсэг эсэх
    return "Ѐ" <= letter <= "ӿ"  # Кирилл Unicode блок (ө, ү багтана)


def detect_language():  # системийн хэлээр анхны сонголтыг таамаглана
    # Монгол хэлтэй компьютер дээр хүүхэд англи дэлгэц харах шаардлагагүй.
    # Таамаглал бүрэн биш тул профайл дэлгэц дээр хэлээ солих боломж үлдэнэ.
    tags = [os.environ.get(name, "") for name in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE")]
    if sys.platform == "win32":
        try:
            import ctypes
            import locale as locale_module
            language_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            tags.append(locale_module.windows_locale.get(language_id, ""))
        except Exception:  # ctypes байхгүй / хориотой байсан ч тоглоом зогсохгүй
            pass
    for tag in tags:
        if tag and tag.lower().startswith("mn"):
            return "mn"
    return "en"


def caps_lock_active(event):  # Caps Lock асаалттай эсэх
    # Caps Lock нь үсгийн том/жижигийг эргүүлдэг тул сурагч зөв товч дарсан ч
    # хичээл нь алдаа гэж тоолж эхэлдэг байсан. Үүнийг мэдэрч засах хэрэгтэй.
    mods = getattr(event, "mod", None)
    if mods is None:
        mods = pygame.key.get_mods()  # event дээр байхгүй бол одоогийн төлвийг уншина
    return bool(mods & pygame.KMOD_CAPS)


def wrong_keyboard_layout(letter, language):  # системийн гарын хэл буруу байна уу
    # Монгол хичээл дээр Латин үсэг ирвэл сурагч буруу дараагүй, компьютер нь
    # өөр хэл дээр байна гэсэн үг. Үүнийг алдаа гэж тооцвол шударга бус болно.
    if not letter.isalpha():
        return False  # цэг таслалыг хоёр layout дээр адилхан гэж үзнэ
    cyrillic = is_cyrillic(letter)
    if language == "mn":
        return not cyrillic  # Монгол хичээлд Латин үсэг
    return cyrillic  # Англи хичээлд Кирилл үсэг


def median(values):  # дундаж биш медиан (санамсаргүй том зогсолт нөлөөлөхгүй)
    if not values:
        return 0.0
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return float(ordered[middle])
    return (ordered[middle - 1] + ordered[middle]) / 2.0


def darken(color, amount=0.35):  # өнгө бараан болгоно
    return tuple(int(channel * amount) for channel in color)  # RGB багасгана


def blend_color(first, second, amount):  # хоёр өнгийг холино
    amount = clamp(amount, 0.0, 1.0)  # blend хэмжээг хязгаарлана
    return tuple(
        int(start + (end - start) * amount)
        for start, end in zip(first, second)
    )  # RGB хооронд шилжинэ


def ui_text(language, name):  # сонгосон хэлний UI text авна
    return UI_TEXT[language][name]  # English эсвэл Монгол утга


def key_text(event):  # keyboard text авна
    return getattr(event, "unicode", "").casefold()  # unicode text


def visible_spaces(text, marker=False):  # зайг харагдуулах эсэх
    if marker:
        return text.replace(" ", "·")  # анхан шатны сурагч зай хаана байгааг харна
    return text  # challenge mode-д space нь үгсийн зайгаар харагдана


def key_label(letter, language="en"):  # дарах товчийг ойлгомжтой нэрлэнэ
    label_names = {
        " ": "key_space", ".": "key_period", ",": "key_comma",
        ";": "key_semicolon", ":": "key_colon", "?": "key_question",
        "!": "key_exclamation", '"': "key_quote", "'": "key_apostrophe",
        "-": "key_hyphen",
    }  # тусгай товчны translation key
    name = label_names.get(letter)
    return ui_text(language, name) if name else letter  # нэр эсвэл үсгийг буцаана


def finger_for_letter(letter, language="en"):  # үсгийн хариуцах хурууг олно
    if letter == " ":
        return "Thumbs"  # space-г эрхий хуруугаар дарна
    key = letter.casefold()
    if language == "mn":
        return MN_KEY_TO_FINGER.get(key) or KEY_TO_FINGER.get(key)
    return KEY_TO_FINGER.get(key)


def lesson_pass_accuracy(number):  # хичээлийн дугаараар тэнцэх босго
    # Анхны хичээлүүд дээр босгыг зөөлрүүлж, сурагчийг эхнээсээ бухимдуулахгүй.
    if number <= 4:
        return 70  # эхний 4 хичээл
    if number <= 8:
        return 80  # дунд хичээлүүд
    return TRAINING_PASS_ACCURACY  # сүүлийн хичээлүүд


def training_stars(accuracy, pass_accuracy=TRAINING_PASS_ACCURACY):  # accuracy-гаар lesson star тооцно
    if accuracy < pass_accuracy:
        return 0  # тэнцээгүй
    if accuracy >= 97:
        return 3  # бараг алдаагүй
    if accuracy >= (pass_accuracy + 100) // 2:
        return 2  # босгоос дээгүүр
    return 1  # яг тэнцсэн


class SoundKit:  # тоглоомын жижиг дуунууд (файлгүй, өөрөө үүсгэнэ)
    def __init__(self):  # mixer-ийг эхлүүлж дуунуудыг бэлдэнэ
        # Дууны төхөөрөмж байхгүй компьютер дээр ч тоглоом зогсохгүй байхаар бүрэн хамгаалав.
        self.enabled = False  # дуу гаргах боломжтой эсэх
        self.muted = False  # хэрэглэгч хаасан эсэх
        self.rate = 22050  # sample rate
        self.channels = 1  # mono
        self.sounds = {}  # бэлэн дуунууд
        try:
            pygame.mixer.quit()  # default тохиргоог хаана
            pygame.mixer.init(frequency=self.rate, size=-16, channels=1, buffer=512)  # өөрийн тохиргоо
            info = pygame.mixer.get_init()  # бодит тохиргоо
            if not info:
                return
            self.rate, size, self.channels = info  # бодит утгуудыг авна
            if size != -16:
                pygame.mixer.quit()  # тохирохгүй format бол дуугүй ажиллана
                return
            self.sounds = {
                "hit": self.build_tone([(760, 0.05)], 0.20),  # зөв товч
                "word": self.build_tone([(660, 0.07), (880, 0.10)], 0.24),  # үг дуусгах
                "miss": self.build_tone([(210, 0.09)], 0.18),  # зөөлөн алдааны дуу
                "star": self.build_tone([(1046, 0.06), (1318, 0.09)], 0.20),  # шагнал
                "level": self.build_tone([(660, 0.08), (880, 0.08), (1046, 0.14)], 0.24),  # шат ахих
            }
            self.enabled = True  # дуу ажиллана
        except Exception:
            self.enabled = False  # ямар нэг алдаа гарвал дуугүй үргэлжилнэ

    def build_tone(self, segments, volume):  # sine долгионоос дуу үүсгэнэ
        samples = array.array("h")  # 16-bit sample-ууд
        for freq, seconds in segments:
            count = max(1, int(self.rate * seconds))  # sample тоо
            for index in range(count):
                fade = min(1.0, index / 90.0, (count - index) / 90.0)  # эхэн/адаг дээрх шаржигнааныг арилгана
                value = math.sin(math.tau * freq * index / self.rate)  # sine утга
                sample = int(32000 * volume * max(0.0, fade) * value)  # sample утга
                for _ in range(self.channels):
                    samples.append(sample)  # channel тоогоор бичнэ
        return pygame.mixer.Sound(buffer=samples.tobytes())  # Sound object

    def play(self, name):  # дуу тоглуулна
        if not self.enabled or self.muted:
            return
        sound = self.sounds.get(name)
        if sound is None:
            return
        try:
            sound.play()  # дуу гаргана
        except pygame.error:
            self.enabled = False  # дуу гарахгүй бол дахин оролдохгүй

    def toggle(self):  # дуу хаах/асаах
        self.muted = not self.muted
        return not self.muted  # одоо дуутай эсэх


class TextCache:  # text render cache
    def __init__(self, limit=700):  # cache эхлүүлнэ
        self.limit = limit  # cache-ийн дээд хэмжээ
        self.cache = {}  # render хийсэн text хадгална

    def render(self, font, text, color):  # text surface буцаана
        key = (id(font), text, color)  # cache key
        if key not in self.cache:
            if len(self.cache) > self.limit:
                self.cache.clear()  # cache цэвэрлэнэ
            self.cache[key] = font.render(text, True, color)  # text зурна
        return self.cache[key]  # бэлэн surface


class WordBank:  # үгийн сан
    def __init__(self, words, sentence_mode=False):  # үгийн сан бэлдэнэ
        self.words = sorted(set(words), key=len)  # давхардал арилгана
        self.used_this_level = set()  # энэ level-д гарсан үгс
        self.sentence_mode = sentence_mode  # өгүүлбэрийн mode эсэх

    def reset_level(self):  # level reset
        self.used_this_level.clear()  # used list цэвэрлэнэ

    def next_word(self, level):  # дараагийн үг сонгоно
        if self.sentence_mode:
            candidates = [word for word in self.words if word not in self.used_this_level]  # давхардуулахгүй
            if not candidates:
                self.used_this_level.clear()  # бүгд гарсан бол дахин эхэлнэ
                candidates = self.words
            word = random.choice(candidates)  # sentence сонгоно
            self.used_this_level.add(word)  # used-д нэмнэ
            return word

        # Level өсөхөд арай урт үг сонгогдохоор filter хийнэ.
        min_len = 3 + min(level // 3, 3)  # доод урт
        max_len = 6 + min(level // 2, 6)  # дээд урт
        candidates = [
            word for word in self.words
            if min_len <= len(word) <= max_len and word not in self.used_this_level
        ]

        if not candidates:
            # Тухайн level-ийн үг дуусвал дахин сонгоно.
            self.used_this_level.clear()  # давталт зөвшөөрнө
            candidates = [word for word in self.words if min_len <= len(word) <= max_len]  # уртаар filter
        if not candidates:
            candidates = self.words  # бүх үгээс сонгоно

        word = random.choice(candidates)  # санамсаргүй үг
        self.used_this_level.add(word)  # used-д нэмнэ
        return word  # сонгосон үг


# *==================== ТОГЛООМЫН ОБЪЕКТУУД ====================*

class FallingWord:  # унах үг
    def __init__(self, text, x, y, speed, drift=0, entry_speed=None, settle_y=None, hover=False):  # унах үг үүсгэнэ
        self.text = text  # бүтэн үг
        self.remaining = text  # бичих үлдсэн хэсэг
        self.x = float(x)  # x байрлал
        self.y = float(y)  # y байрлал
        self.speed = float(speed)  # унах хурд
        self.drift = float(drift)  # хажуугийн хөдөлгөөн
        self.entry_speed = float(entry_speed or speed)  # эхэнд орох хурд
        self.settle_y = settle_y  # энэ y-ээс хойш хэвийн хурд
        self.hover = hover  # анхан шатны хичээлд үг унахгүй зогсоно
        self.bob = random.uniform(0, math.tau)  # зогсох үед бага зэрэг найгах өнцөг
        self.locked = False  # target болсон эсэх
        self.hit_flash = 0.0  # онох animation timer
        self.retry_scheduled = False  # training retry нэмсэн эсэх

    def first_letter_matches(self, letter, exact=False):  # эхний үсэг шалгана
        if exact:
            return self.remaining.startswith(letter)  # том/жижиг үсэг ялгана
        return self.remaining.casefold().startswith(letter.casefold())  # үсэг таарсан эсэх

    def type_letter(self, letter, exact=False):  # нэг үсэг бичнэ
        # Дараагийн зөв үсэг орж ирвэл remaining text-ээс нэг үсэг хасна.
        if not self.first_letter_matches(letter, exact):
            return False
        self.remaining = self.remaining[1:]  # эхний үсэг хасна
        self.hit_flash = 0.12  # hit timer
        return True  # зөв

    def completed(self):  # үг дууссан эсэх
        return len(self.remaining) == 0  # үлдсэн үсэггүй

    def update(self, dt):  # байрлал шинэчилнэ
        # Үг доош унаж, бага зэрэг хажуу тийш drift хөдөлгөөнтэй байна.
        self.hit_flash = max(0.0, self.hit_flash - dt)  # timer багасгана
        if self.hover:
            self.bob += dt * 1.8  # зогсох үед зөвхөн бага зэрэг найгана
            return
        current_speed = self.speed  # үндсэн хурд
        if self.settle_y is not None and self.y < self.settle_y:
            current_speed = self.entry_speed  # эхэндээ арай хурдан орж ирнэ
        self.y += current_speed * dt  # доош хөдөлгөнө
        self.x += self.drift * dt  # хажуу тийш хөдөлгөнө
        if self.x < 45 or self.x > WIDTH - 45:
            self.drift *= -1  # чиглэл буцаана

    def draw_y(self):  # зурах y (зогсох үед найгалт нэмнэ)
        if self.hover:
            return self.y + math.sin(self.bob) * 4  # тайван найгалт
        return self.y

    def danger_ratio(self):  # Earth border-д ойртсон хэмжээ
        if self.hover:
            return 0.0  # зогсож байгаа үг хэзээ ч border-т хүрэхгүй
        warning_start = DANGER_LINE - 120  # warning эхлэх y
        return clamp((self.y - warning_start) / 120, 0.0, 1.0)  # 0-1 хэмжээ

    def push_back(self, amount, min_y=-90):  # зөв бичихэд холдуулна
        self.y = max(min_y, self.y - amount)  # дээш түлхэнэ

    def pull_forward(self, amount):  # буруу бичихэд ойртуулна
        self.y += amount  # border руу ойртуулна

    def draw_meteor_piece(self, surface, rect, accent, active=False, damage=0):  # солир хэсэг зурна
        meteor_color = YELLOW if active else accent  # active үед шарлана
        head_x = max(16, rect.left + 2)  # солирын толгой x
        head_y = rect.centery  # солирын толгой y
        flame = [
            (head_x - 18, head_y - 9),
            (head_x - 5, head_y - 4),
            (head_x - 4, head_y + 6),
        ]  # жижиг flame
        pygame.draw.polygon(surface, darken(ORANGE, 0.72), flame)  # flame гадна
        pygame.draw.circle(surface, darken(meteor_color, 0.65), (head_x, head_y), 8)  # жижиг солир
        pygame.draw.circle(surface, meteor_color, (head_x, head_y), 8, 1)  # солир хүрээ
        pygame.draw.circle(surface, WHITE, (head_x - 2, head_y - 2), 2)  # гэрэл
        for index in range(min(4, damage)):  # бичих тусам crack нэмнэ
            dx = [-3, 2, -1, 4][index]  # crack x
            dy = [2, -3, 5, 1][index]  # crack y
            pygame.draw.line(surface, BLACK, (head_x + dx, head_y + dy), (head_x + dx + 4, head_y + dy + 3), 1)  # crack

    def draw(self, surface, font, cache, accent, space_marker=False, highlight_next=False):  # үгийг зурна
        # Бичсэн хэсэг, дараа дарах үсэг, үлдсэн хэсгийг гурван өөр өнгөөр харуулна.
        typed_count = len(self.text) - len(self.remaining)  # бичсэн тоо
        typed_text = visible_spaces(self.text[:typed_count], space_marker)  # бичсэн хэсэг
        next_text = visible_spaces(self.remaining[:1], space_marker)  # дараа дарах үсэг
        rest_text = visible_spaces(self.remaining[1:], space_marker)  # түүний дараах хэсэг
        danger = self.danger_ratio()  # border-д ойртсон хэмжээ
        meteor_accent = blend_color(accent, RED, danger * 0.85)  # warning өнгө
        left = cache.render(font, typed_text, GREEN if self.locked else MUTED)  # бичсэн text
        normal_text = YELLOW if self.locked else WHITE  # үндсэн text өнгө
        right_color = blend_color(normal_text, RED, danger * 0.70)  # danger text
        next_color = WHITE if highlight_next else right_color  # дараагийн үсгийг тод болгоно
        next_image = cache.render(font, next_text, next_color)  # дараа дарах үсэг
        rest = cache.render(font, rest_text, right_color)  # үлдсэн text

        total_width = left.get_width() + next_image.get_width() + rest.get_width()  # нийт өргөн
        x0 = int(self.x - total_width / 2)  # эхлэх x
        y0 = int(self.draw_y())  # y байрлал
        line_height = next_image.get_height() or rest.get_height()  # мөрийн өндөр

        rect = pygame.Rect(x0 - 22, y0 - 7, total_width + 44, line_height + 14)  # meteor body
        self.draw_meteor_piece(surface, rect, meteor_accent, self.locked, typed_count)  # word meteor
        if self.locked:
            box = pygame.Rect(x0 - 12, y0 - 7, total_width + 24, line_height + 14)  # target box
            pygame.draw.rect(surface, (20, 42, 62), box, border_radius=6)  # box background
            pygame.draw.rect(surface, meteor_accent, box, 1, border_radius=6)  # box border

        if highlight_next and next_text:
            # Дараа дарах үсгийг ногоон хүрээгээр тодруулж, сурагч хаана байгааг андуурахгүй.
            pulse = (math.sin(pygame.time.get_ticks() * 0.010) + 1) / 2  # зөөлөн pulse
            focus = pygame.Rect(
                x0 + left.get_width() - 4, y0 - 5,
                max(next_image.get_width(), 10) + 8, line_height + 10,
            )  # дараагийн үсгийн хүрээ
            pygame.draw.rect(surface, (18, 66, 44), focus, border_radius=5)  # тодруулгын дэвсгэр
            pygame.draw.rect(surface, blend_color(GREEN, WHITE, pulse * 0.5), focus, 2, border_radius=5)  # хүрээ

        if danger > 0.65:
            pulse = (math.sin(pygame.time.get_ticks() * 0.012) + 1) / 2  # warning pulse
            radius = 11 + int(5 * pulse)  # pulse хэмжээ
            pygame.draw.circle(surface, meteor_accent, (max(16, rect.left + 2), rect.centery), radius, 1)  # warning ring

        if self.hit_flash > 0:
            pygame.draw.circle(surface, accent, (int(self.x), y0 + 12), int(24 * self.hit_flash), 1)  # hit circle
            for index in range(5):
                angle = index * math.tau / 5  # fragment angle
                dist = int(8 + 30 * self.hit_flash)  # fragment зай
                fx = int(rect.centerx + math.cos(angle) * dist)  # fragment x
                fy = int(rect.centery + math.sin(angle) * dist)  # fragment y
                pygame.draw.circle(surface, YELLOW if self.locked else accent, (fx, fy), 2)  # бутарсан хэлтэрхий

        surface.blit(left, (x0, y0))  # бичсэн хэсэг
        surface.blit(next_image, (x0 + left.get_width(), y0))  # дараа дарах үсэг
        surface.blit(rest, (x0 + left.get_width() + next_image.get_width(), y0))  # үлдсэн хэсэг


class Particle:  # жижиг effect цэг
    def __init__(self, x, y, color):  # particle үүсгэнэ
        angle = random.uniform(0, math.tau)  # цацрах чиглэл
        speed = random.uniform(80, 230)  # particle хурд
        self.x = float(x)  # эхлэх x
        self.y = float(y)  # эхлэх y
        self.vx = math.cos(angle) * speed  # x хурд
        self.vy = math.sin(angle) * speed  # y хурд
        self.life = random.uniform(0.25, 0.55)  # амьдрах хугацаа
        self.color = color  # particle өнгө

    def update(self, dt):  # particle хөдөлгөнө
        self.life -= dt  # хугацаа багасна
        self.x += self.vx * dt  # x шинэчилнэ
        self.y += self.vy * dt  # y шинэчилнэ
        self.vy += 80 * dt  # доош татна

    def draw(self, surface):  # particle зурна
        if self.life <= 0:
            return
        fade = clamp(self.life / 0.55, 0.0, 1.0)  # fade тооцно
        color = tuple(int(channel * fade) for channel in self.color)  # өнгө бүдгэрнэ
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), 2)  # цэг зурна


class RewardStar:  # амжилтын жижиг од
    def __init__(self, x, y, color):  # од үүсгэнэ
        self.x = float(x)  # x байрлал
        self.y = float(y)  # y байрлал
        self.vx = random.uniform(-80, 80)  # x хөдөлгөөн
        self.vy = random.uniform(-155, -65)  # дээш хөдөлгөөн
        self.life = random.uniform(0.45, 0.80)  # амьдрах хугацаа
        self.size = random.randint(4, 7)  # одны хэмжээ
        self.color = color  # одны өнгө

    def update(self, dt):  # од хөдөлгөнө
        self.life -= dt  # хугацаа багасна
        self.x += self.vx * dt  # x шинэчилнэ
        self.y += self.vy * dt  # y шинэчилнэ
        self.vy += 180 * dt  # аажмаар доош эргэнэ

    def draw(self, surface):  # од зурна
        if self.life <= 0:
            return
        fade = clamp(self.life / 0.80, 0.0, 1.0)  # fade
        color = tuple(int(channel * fade) for channel in self.color)  # өнгө бүдгэрнэ
        points = []  # star points
        for index in range(10):
            angle = -math.pi / 2 + index * math.pi / 5  # өнцөг
            radius = self.size if index % 2 == 0 else self.size // 2  # гадна/дотор цэг
            px = int(self.x + math.cos(angle) * radius)  # point x
            py = int(self.y + math.sin(angle) * radius)  # point y
            points.append((px, py))
        pygame.draw.polygon(surface, color, points)  # од зурна


class Shockwave:  # устгалын дугуй долгион
    def __init__(self, x, y, color):  # shockwave үүсгэнэ
        self.x = int(x)  # төв x
        self.y = int(y)  # төв y
        self.radius = 8.0  # эхний radius
        self.life = 0.55  # харагдах хугацаа
        self.color = color  # долгионы өнгө

    def update(self, dt):  # долгион томруулна
        self.life -= dt  # хугацаа багасна
        self.radius += 145 * dt  # radius томорно

    def draw(self, surface):  # shockwave зурна
        if self.life <= 0:
            return
        fade = clamp(self.life / 0.55, 0.0, 1.0)  # fade хэмжээ
        color = tuple(int(channel * fade) for channel in self.color)  # бүдгэрсэн өнгө
        width = max(1, int(3 * fade))  # хүрээний өргөн
        pygame.draw.circle(surface, color, (self.x, self.y), int(self.radius), width)  # долгион


class FloatingScore:  # түр харагдах bonus оноо
    def __init__(self, text, x, y, color):  # score text үүсгэнэ
        self.text = text  # харуулах text
        self.x = float(x)  # x байрлал
        self.y = float(y)  # y байрлал
        self.life = 0.85  # харагдах хугацаа
        self.color = color  # text өнгө

    def update(self, dt):  # text дээш хөвүүлнэ
        self.life -= dt  # хугацаа багасна
        self.y -= 42 * dt  # дээш хөдөлнө

    def draw(self, surface, font, cache):  # bonus text зурна
        if self.life <= 0:
            return
        fade = clamp(self.life / 0.85, 0.0, 1.0)  # fade хэмжээ
        color = tuple(int(channel * fade) for channel in self.color)  # бүдгэрсэн өнгө
        image = cache.render(font, self.text, color)  # text render
        surface.blit(image, image.get_rect(center=(int(self.x), int(self.y))))  # text байрлуулна


class ScoreKeeper:  # score stats
    def __init__(self):  # score object эхлүүлнэ
        self.highscore = load_highscore()  # өмнөх high score
        self.reset()  # шинэ score утгууд

    def reset(self, lives=5):  # score reset
        self.score = 0  # оноо
        self.level = 1  # level
        self.combo = 0  # combo
        self.best_combo = 0  # хамгийн урт зөв дараалал
        self.words_cleared = 0  # level progress
        self.lives = lives  # difficulty-ээс ирсэн амийн тоог онооно
        self.typed = 0  # нийт үсэг
        self.correct = 0  # зөв үсэг
        self.mistakes = 0  # алдаа
        self.total_cleared = 0  # нийт устгасан
        self.active_seconds = 0.0  # зөвхөн тоглосон хугацаа
        self.finger_mistakes = {name: 0 for name in FINGER_KEYS}  # finger mistakes
        self.key_hits = {}  # товч тутмын зөв даралт
        self.key_misses = {}  # товч тутмын алдаа

    def update_time(self, dt):  # active game хугацаа нэмнэ
        self.active_seconds += dt  # pause хугацаа орохгүй

    def add_hit(self):  # зөв даралт нэмнэ
        # Зөв үсэг бүр combo өсгөж, босго давбал онооны үржүүлэгч идэвхжинэ.
        self.typed += 1  # typed нэмнэ
        self.correct += 1  # correct нэмнэ
        self.combo += 1  # combo нэмнэ
        self.best_combo = max(self.best_combo, self.combo)  # record combo
        self.score += (5 + min(self.combo, 20)) * self.combo_multiplier()  # оноо нэмнэ

    def combo_multiplier(self):  # combo-гийн онооны үржүүлэгч
        if self.combo >= 25:
            return 3  # урт дараалал
        if self.combo >= 10:
            return 2  # тогтвортой дараалал
        return 1  # энгийн оноо

    def add_mistake(self):  # алдаа нэмнэ
        # Буруу товч дарахад accuracy буурч, combo тасарна.
        self.typed += 1  # typed нэмнэ
        self.mistakes += 1  # mistake нэмнэ
        self.combo = 0  # combo reset

    def add_key_result(self, letter, correct):  # тухайн товчийг зөв/буруу дарсныг бүртгэнэ
        # Дараа нь хамгийн их алддаг товчнуудаар дасгал үүсгэхэд ашиглана.
        if not letter:
            return
        key = letter.casefold()  # том/жижиг үсгийг нэг товч гэж тооцно
        target = self.key_hits if correct else self.key_misses
        target[key] = target.get(key, 0) + 1

    def add_key_misses(self, text):  # бичиж чадаагүй үсгүүдийг алдаа гэж бүртгэнэ
        for letter in text:
            self.add_key_result(letter, False)

    def add_finger_mistake(self, letter, language="en"):  # finger алдаа
        finger = finger_for_letter(letter, language)  # physical area хайна
        if finger:
            self.finger_mistakes[finger] += 1  # area mistake

    def add_finger_mistakes(self, text, language="en"):  # олон үсэг
        for letter in text:
            self.add_finger_mistake(letter, language)  # үсэг бүрийг тоолно

    def weak_finger_area(self, language="en"):  # хамгийн сул area
        # Тоглолтын дараа хамгийн их алдсан хурууны бүсийг буцаана.
        finger, count = max(self.finger_mistakes.items(), key=lambda item: item[1])  # их алдаа
        if count == 0:
            return ui_text(language, "none")
        if finger == "Thumbs":
            keys = ui_text(language, "key_space")  # space нэрийг хэлээр харуулна
        elif language == "mn":
            keys = MN_FINGER_KEYS[finger]
        else:
            keys = FINGER_KEYS[finger]
        finger_name = ui_text(language, FINGER_TEXT_KEYS[finger])  # хурууны орчуулсан нэр
        return f"{finger_name} ({keys})"

    def finish_word(self, word):  # үг дуусгана
        # Үг бүрэн бичигдсэн үед bonus оноо болон level progress нэмнэ.
        bonus = len(word.text) * 8 + self.combo * 2  # bonus оноо
        earned = bonus * self.combo_multiplier()  # combo-той bonus
        self.score += earned  # bonus нэмнэ
        self.words_cleared += 1  # progress нэмнэ
        self.total_cleared += 1  # total нэмнэ
        return earned  # floating score-д ашиглана

    def miss_word(self, word=None):  # үлдсэн үсгийг missed болгоно
        self.combo = 0  # combo reset
        if word is not None:
            missed_letters = max(1, len(word.remaining))  # алдсан үсэг
            self.typed += missed_letters  # typed-д нэмнэ
            self.mistakes += missed_letters  # mistake-д нэмнэ

    def lose_life(self, word=None):  # амь хасна
        # Үг Earth border давбал амь хасаж, үлдсэн үсгийг missed гэж тооцно.
        self.lives -= 1  # нэг амь хасна
        self.miss_word(word)  # missed үсгийг тоолно

    def accuracy(self):  # accuracy тооцно
        if self.typed == 0:
            return 100
        return int((self.correct / self.typed) * 100)  # хувь гаргана

    def wpm(self):  # WPM тооцно
        minutes = max(self.active_seconds / 60.0, 0.01)  # active минут
        return int((self.correct / 5) / minutes)  # WPM

    def needed_words_for_level(self):  # level goal
        return 5 + self.level  # богино mission goal

    def maybe_level_up(self):  # level нэмэх эсэх
        # Шаардлагатай үгийн тоо хүрвэл дараагийн level рүү шилжинэ.
        needed = self.needed_words_for_level()  # goal авна
        if self.words_cleared >= needed:
            self.level += 1  # level нэмнэ
            self.words_cleared = 0  # progress reset
            return True
        return False


# *==================== ҮНДСЭН ТОГЛООМЫН CLASS ====================*

class TypingGame:  # үндсэн game class
    def __init__(self):  # game object эхлүүлнэ
        # Pygame window, font, state, score зэрэг үндсэн object-ууд энд бэлдэгдэнэ.
        pygame.init()  # pygame эхлүүлнэ
        pygame.display.set_caption(UI_TEXT["en"]["window_title"])  # эхний window title
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))  # game window
        self.clock = pygame.time.Clock()  # FPS барих clock
        self.font_path = find_font_path()  # ашиглах font path
        self.cache = TextCache()  # text render cache

        self.font_big = self.make_font(52)  # том гарчиг
        self.font_hero = self.make_font(40)  # training дээрх том target
        self.font_mid = self.make_font(26)  # үндсэн text
        self.font_small = self.make_font(19)  # жижиг text
        self.font_key = self.make_font(16)  # keyboard key cap
        self.font_tiny = self.make_font(15)  # маш жижиг text
        self.font_micro = self.make_font(11)  # хурууны дугаар

        self.sound = SoundKit()  # дууны effect
        self.show_keyboard = True  # доод on-screen keyboard
        self.show_hands = True  # хажуугийн гарын зураг
        self.praise_index = 0  # дэмжих мессежийн дараалал
        self.tip_index = 0  # зөвлөгөөний дараалал
        self.space_flash = 0.0  # reflex зай дарахад space bar анивчих timer
        self.space_notes = 0  # зайн тайлбарыг хэдэн удаа харуулсан
        self.layout_warning = False  # гарын хэл буруу байгаа эсэх
        self.caps_warning = False  # Caps Lock асаалттай эсэх
        self.exact_case = False  # тухайн дасгал том үсэг заадаг эсэх
        self.wrong_layout_streak = 0  # дараалсан буруу хэлний товч
        self.last_key_time = None  # сүүлийн цохилтын хугацаа
        self.last_hand = None  # сүүлийн цохилтыг аль гараар дарсан
        self.hand_intervals = {"alt": [], "same": []}  # гар солих / нэг гарын хугацаанууд
        self.two_hand_nudged = False  # хоёр гарын зөвлөгөөг хэлсэн эсэх
        self.session_seconds = 0.0  # амралт сануулахад тоолох хугацаа
        self.break_due = False  # амралт санал болгох эсэх
        self.boost_lesson = None  # сул товчны дасгал (шаардлагатай үед үүсгэнэ)

        self.state = "profile"  # эхлээд хэн тоглохоо сонгоно
        self.menu_index = 0  # language index
        self.difficulty = "normal"  # default difficulty
        self.language = detect_language()  # системийн хэлээр тааруулна, дараа нь хүн сонгоно
        self.practice_mode = "training"  # training, words эсвэл sentences
        self.word_bank = WordBank(ENGLISH_WORDS)  # default үгс
        self.score = ScoreKeeper()  # score object
        self.won = False  # ялсан эсэх

        self.profiles, self.profile_index = load_profiles()  # сурагч бүрийн явц
        self.progress = self.profiles[self.profile_index]["data"]  # идэвхтэй сурагчийн явц
        remembered = self.profiles[self.profile_index].get("lang")
        if remembered in TRAINING_LESSONS:
            self.language = remembered  # сүүлд тоглосон сурагчийн хэлээр нээгдэнэ
        self.rename_buffer = ""  # нэр солиход бичиж буй текст
        self.training_lesson_index = 0  # current lesson index
        self.training_passed = False  # lesson босго давсан эсэх
        self.training_result_stars = 0  # lesson-ийн star
        self.training_pass_needed = TRAINING_PASS_ACCURACY  # тэнцэхэд шаардлагатай хувь
        self.completed_runs = 0  # тухайн хичээлийг хэдэн удаа дасгалласан
        self.training_retry_queue = []  # алдсан target-ууд
        self.completed_training_index = 0  # result дээр харуулах lesson
        self.sync_training_lesson()  # unlocked lesson сонгоно

        self.words = []  # active үгс
        self.particles = []  # effect цэгүүд
        self.reward_stars = []  # дуусгасан үгийн star effect
        self.shockwaves = []  # устгал болон мөргөлтийн долгион
        self.floating_scores = []  # түр харагдах bonus оноо
        self.target = None  # active target

        self.spawn_timer = 0.0  # spawn timer
        self.flash_timer = 0.0  # flash timer
        self.flash_color = RED  # flash өнгө
        self.level_message = 0.0  # level text timer
        self.countdown_timer = 0.0  # эхлэхийн өмнөх 3-2-1 timer
        self.coach_message = ""  # тоглолтын үеийн богино зөвлөгөө
        self.coach_color = WHITE  # зөвлөгөөний өнгө
        self.coach_timer = 0.0  # зөвлөгөө харагдах хугацаа
        self.shot_timer = 0.0  # laser timer
        self.shot_end = (WIDTH // 2, TOP_BAR)  # laser төгсгөл
        self.menu_buttons = []  # menu buttons

        self.stars = [
            [random.randint(0, WIDTH), random.randint(TOP_BAR, HEIGHT), random.choice([1, 1, 2])]
            for _ in range(80)
        ]  # background одод
        pygame.mouse.set_visible(True)  # mouse cursor харуулна

    def make_font(self, size):  # font үүсгэнэ
        if self.font_path:
            return pygame.font.Font(self.font_path, size)  # олдсон font
        return pygame.font.SysFont(None, size)  # default font

    def ui(self, name):  # current хэлний UI text авна
        return ui_text(self.language, name)

    # *==================== СУРАГЧИЙН ПРОФАЙЛ ====================*

    def persist_progress(self):  # бүх сурагчийн явцыг файлд бичнэ
        save_profiles(self.profiles, self.profile_index)

    def profile_label(self, index):  # сурагчийн харагдах нэр
        name = self.profiles[index]["name"].strip()
        return name if name else f"{self.ui('student')} {index + 1}"

    def profile_stars(self, index):  # тухайн сурагчийн цуглуулсан нийт од
        data = self.profiles[index]["data"]
        total = 0
        for language, lessons in TRAINING_LESSONS.items():
            best = data.get(language, {}).get("best", {})
            for lesson in lessons:
                try:
                    total += int(best.get(lesson["id"], {}).get("stars", 0))
                except (TypeError, ValueError, AttributeError):
                    continue
        return total

    def select_profile(self, index):  # сурагч сонгоно
        if not 0 <= index < PROFILE_COUNT:
            return False
        self.profile_index = index  # идэвхтэй сурагч
        self.progress = self.profiles[index]["data"]  # түүний явц
        self.boost_lesson = None  # сул товчны дасгалыг дахин үүсгэнэ
        # Өмнөх сурагчийн session статистик үлдвэл дараагийн хүүхдийн сул товчны
        # дасгал түүний алдаанаас үүсэх тул энд цэвэрлэнэ.
        self.score.key_hits = {}
        self.score.key_misses = {}
        saved_language = self.profiles[index].get("lang")
        if saved_language in TRAINING_LESSONS:
            self.select_language(saved_language)  # сурагч сүүлд сонгосон хэлээрээ үргэлжилнэ
        else:
            self.profiles[index]["lang"] = self.language  # шинэ сурагчид одоогийн хэлийг онооно
        self.score.highscore = load_highscore()  # high score нийтийнх хэвээр
        self.sync_training_lesson()  # нээгдсэн хичээлийг тааруулна
        self.persist_progress()  # сүүлд тоглосон сурагчийг тэмдэглэнэ
        self.state = "menu"
        return True

    def start_rename(self):  # нэр солих горимд орно
        self.rename_buffer = self.profiles[self.profile_index]["name"]
        self.state = "rename"

    def apply_rename(self):  # бичсэн нэрийг хадгална
        self.profiles[self.profile_index]["name"] = self.rename_buffer.strip()[:NAME_MAX_LENGTH]
        self.persist_progress()
        self.state = "menu"

    def handle_rename_key(self, event):  # нэр бичих үеийн товч
        if event.key == pygame.K_RETURN:
            self.apply_rename()  # хадгална
        elif event.key == pygame.K_ESCAPE:
            self.state = "menu"  # болино
        elif event.key == pygame.K_BACKSPACE:
            self.rename_buffer = self.rename_buffer[:-1]  # нэг үсэг устгана
        else:
            letter = getattr(event, "unicode", "")
            if letter and letter.isprintable() and len(self.rename_buffer) < NAME_MAX_LENGTH:
                self.rename_buffer += letter  # үсэг нэмнэ

    def select_language(self, language):  # menu-ийн хэл сонгоно
        self.language = language  # current хэл
        if 0 <= self.profile_index < len(self.profiles):
            self.profiles[self.profile_index]["lang"] = language  # сурагчийн сонголтыг санана
        self.menu_index = 0 if language == "en" else 1  # button highlight
        pygame.display.set_caption(self.ui("window_title"))  # window title солино
        self.sync_training_lesson()  # тухайн хэлний progress авна

    def start_game(self, language=None):  # шинэ тоглолт эхэлнэ
        # Сонгосон хэл/difficulty-ээр шинэ тоглолт эхлүүлнэ.
        if language is not None:
            self.language = language  # сонгосон хэл
        pygame.display.set_caption(self.ui("window_title"))  # game title шинэчилнэ
        if self.is_training_mode():
            lesson = self.current_training_lesson()  # current lesson
            words = lesson["items"]  # lesson-ийн target-ууд
            word_bank_sentence = True  # уртаар filter хийхгүй
            lives = 0  # training дээр lives ашиглахгүй
        elif self.is_sentence_mode():
            words = SENTENCE_BANKS[self.language][self.difficulty]  # өгүүлбэрийн сан
            word_bank_sentence = True
            lives = self.difficulty_setting()["lives"]
        else:
            words = ENGLISH_WORDS if self.language == "en" else load_mongolian_words()  # үгийн сан
            word_bank_sentence = False
            lives = self.difficulty_setting()["lives"]
        # Тухайн дасгалын текст өөрөө том үсэг агуулж байвал л ялгана.
        self.exact_case = any(any(ch.isupper() for ch in str(item)) for item in words)
        self.word_bank = WordBank(words, word_bank_sentence)  # word bank
        self.score.reset(lives)  # score reset
        if self.is_training_mode():
            self.score.level = self.training_lesson_index + 1  # lesson дугаар
        self.won = False  # win reset
        self.training_passed = False  # training result reset
        self.training_result_stars = 0  # star reset
        self.training_retry_queue.clear()  # retry reset
        self.completed_training_index = self.training_lesson_index  # current lesson хадгална
        self.words.clear()  # үгс цэвэрлэнэ
        self.particles.clear()  # effect цэвэрлэнэ
        self.reward_stars.clear()  # star effect цэвэрлэнэ
        self.shockwaves.clear()  # shockwave цэвэрлэнэ
        self.floating_scores.clear()  # floating score цэвэрлэнэ
        self.target = None  # target reset
        self.spawn_timer = 0.0  # spawn reset
        self.flash_timer = 0.0  # flash reset
        self.flash_color = RED  # flash reset
        self.countdown_timer = 4.6 if self.is_training_mode() else 3.4  # хуруу байрлуулах хугацаа
        self.tip_index += 1  # дараагийн зөвлөгөө
        self.coach_message = ""  # coach text reset
        self.coach_color = WHITE  # coach color reset
        self.coach_timer = 0.0  # coach timer reset
        self.shot_timer = 0.0  # laser reset
        self.shot_end = (WIDTH // 2, TOP_BAR)  # laser reset
        self.space_flash = 0.0  # space effect reset
        self.space_notes = 0  # шинэ дасгал дээр зайн тайлбарыг дахин харуулна
        self.layout_warning = False  # layout анхааруулга reset
        self.caps_warning = False  # Caps Lock анхааруулга reset
        self.wrong_layout_streak = 0  # дараалал reset
        self.last_key_time = None  # цохилтын хугацааны хэмжилт reset
        self.last_hand = None  # гарын дараалал reset
        self.hand_intervals = {"alt": [], "same": []}  # хугацааны sample reset
        self.two_hand_nudged = False  # зөвлөгөөг дахин хэлж болно
        self.break_due = False  # амралтын сануулга reset
        self.level_message = 0.0  # countdown дууссаны дараа харуулна
        self.state = "countdown"  # target гарахаас өмнө бэлдэх хугацаа өгнө

    def difficulty_setting(self):  # difficulty тохиргоо
        if self.is_training_mode():
            return DIFFICULTY_SETTINGS["easy"]  # beginner setting ашиглана
        return DIFFICULTY_SETTINGS[self.difficulty]  # current setting

    def is_training_mode(self):  # guided training эсэх
        return self.practice_mode == "training"

    def is_sentence_mode(self):  # sentence mode эсэх
        return self.practice_mode == "sentences"

    # *==================== СУЛ ТОВЧНЫ ДАСГАЛ (АДАПТИВ) ====================*

    def key_stats(self):  # хадгалсан болон одоогийн session-ийн статистикийг нэгтгэнэ
        merged = {}
        for key, value in self.progress[self.language].get("keys", {}).items():
            merged[key] = {"hits": value.get("hits", 0), "misses": value.get("misses", 0)}
        for key, count in self.score.key_hits.items():
            merged.setdefault(key, {"hits": 0, "misses": 0})["hits"] += count
        for key, count in self.score.key_misses.items():
            merged.setdefault(key, {"hits": 0, "misses": 0})["misses"] += count
        return merged

    def weak_keys(self, limit=4, letters_only=True):  # хамгийн их алддаг товчнууд
        # Алдааны хувийг Laplace тэгшитгэлээр тооцно: бага давтсан товч хэт өөдөс болохгүй.
        scored = []
        for key, value in self.key_stats().items():
            if letters_only and not key.isalpha():
                continue
            misses = value["misses"]
            attempts = value["hits"] + misses
            if misses == 0 or attempts < 2:
                continue  # алдаагүй эсвэл хэт бага туршилттай товчийг оруулахгүй
            rate = (misses + 0.5) / (attempts + 1.0)
            scored.append((rate, misses, key))
        scored.sort(reverse=True)  # хамгийн сул нь эхэлнэ
        return [key for _, _, key in scored[:limit]]

    def taught_letters(self):  # нээгдсэн хичээлүүдэд гарсан үсгүүд
        lessons = TRAINING_LESSONS[self.language]  # бүх хичээл
        unlocked = clamp(self.progress[self.language]["unlocked"], 1, len(lessons))
        letters = set()
        for lesson in lessons[:unlocked]:
            for item in lesson["items"]:
                for letter in item:
                    if letter.isalpha():
                        letters.add(letter.casefold())
        return letters

    def build_boost_lesson(self):  # сул товчнуудаас дасгал үүсгэнэ
        # Хичээл бүр бүх товчийг тэнцүү давтдаг. Энэ дасгал нь зөвхөн тухайн
        # сурагчийн сул товчнууд дээр давталтыг төвлөрүүлнэ.
        taught = self.taught_letters()  # сурсан үсгүүд
        weak = [key for key in self.weak_keys(4) if key in taught]  # сурсан бөгөөд сул
        anchor_left, anchor_right = (key.casefold() for key in HOME_KEYS[self.language])
        items = []
        for key in weak:
            finger = finger_for_letter(key, self.language) or ""
            anchor = anchor_right if finger.startswith("Right") else anchor_left  # ижил гарын бааз товч
            for drill in (key * 2, key + anchor, anchor + key, key + anchor + key):
                if drill not in items:
                    items.append(drill)

        # Сул товч агуулсан жинхэнэ үгс нь хуурай давталтаас илүү хэрэгтэй.
        lessons = TRAINING_LESSONS[self.language]
        unlocked = clamp(self.progress[self.language]["unlocked"], 1, len(lessons))
        for lesson in lessons[:unlocked]:
            if lesson["sentence"]:
                continue
            for item in lesson["items"]:
                if len(item) >= 3 and any(key in item for key in weak) and item not in items:
                    items.append(item)

        if not items:
            # Сул товч бүртгэгдээгүй бол үндсэн товчны дасгалаар нөөцөлнө.
            items = [anchor_left * 2, anchor_right * 2, anchor_left + anchor_right]
        focus = " ".join(key.upper() for key in weak) if weak else "-"
        return {
            "id": BOOST_LESSON_ID,
            "title": self.ui("boost_title"),
            "focus": focus,
            "new_keys": focus,
            "tip": self.ui("boost_tip") if weak else self.ui("boost_empty"),
            "goal": min(BOOST_GOAL, max(len(items) * 2, 4)),  # goal-ыг бэлэн болсон item-ээс тооцно
            "sentence": False,
            "fall": False,  # сул товч дээр дарамт байх шаардлагагүй
            "items": items,
        }

    def boost_index(self):  # lesson map дээрх сул товчны tile-ийн индекс
        return len(TRAINING_LESSONS[self.language])

    def boost_available(self):  # сул товчны дасгал нээгдсэн эсэх
        return self.progress[self.language]["unlocked"] >= 2  # 1-р хичээлийг дуусгасан байх

    def is_boost_lesson(self):  # одоо сул товчны дасгал сонгогдсон эсэх
        return self.is_training_mode() and self.training_lesson_index == self.boost_index()

    def current_training_lesson(self):  # current lesson data
        lessons = TRAINING_LESSONS[self.language]  # хэлний lesson-үүд
        if self.training_lesson_index == len(lessons):
            if self.boost_lesson is None:
                self.boost_lesson = self.build_boost_lesson()  # сул товчны дасгалыг үүсгэнэ
            return self.boost_lesson
        index = max(0, min(self.training_lesson_index, len(lessons) - 1))
        return lessons[index]

    def sync_training_lesson(self):  # unlocked lesson-ийг current болгоно
        unlocked = self.progress[self.language]["unlocked"]  # 1-based дугаар
        self.training_lesson_index = max(0, min(unlocked - 1, len(TRAINING_LESSONS[self.language]) - 1))
        self.boost_lesson = None  # хэл солигдвол дасгалыг дахин үүсгэнэ

    def set_training_lesson(self, index):  # нээгдсэн lesson сонгоно
        unlocked = self.progress[self.language]["unlocked"]  # нээгдсэн тоо
        if index == self.boost_index() and self.boost_available():
            self.training_lesson_index = index  # сул товчны дасгал
            self.boost_lesson = self.build_boost_lesson()  # шинэ статистикаар дахин үүсгэнэ
            return True
        if 0 <= index < unlocked and index < len(TRAINING_LESSONS[self.language]):
            self.training_lesson_index = index  # сонголт шинэчилнэ
            return True
        return False  # locked lesson өөрчлөхгүй

    def show_coach(self, message, color=WHITE, duration=1.7):  # coach message харуулна
        self.coach_message = message  # text хадгална
        self.coach_color = color  # өнгө хадгална
        self.coach_timer = duration  # хугацаа эхлүүлнэ

    def training_goal(self):  # current lesson-ийн target goal
        return self.current_training_lesson()["goal"]

    def uses_exact_text(self):  # цэг таслалыг зөвшөөрөх эсэх
        return self.is_sentence_mode() or self.is_training_mode()

    def needs_exact_case(self):  # том/жижиг үсгийг ялгах эсэх
        # Зөвхөн том үсэг ЗААДАГ хичээл дээр л том/жижигийг ялгана (одоогоор 12
        # дугаар хичээл ба өгүүлбэрүүд). 1-11 хичээлийн дасгал бүхэлдээ жижиг
        # үсэг тул тэнд ялгах шаардлага байхгүй - ялгаснаар Caps Lock асаалттай
        # хүүхэд зөв товч дарж байж 0% авдаг байсан.
        return self.uses_exact_text() and self.exact_case

    def uses_centered_text(self):  # нэг мөрөөр төвд унах mode
        return self.is_sentence_mode() or self.is_training_mode()

    def calm_lesson(self):  # үг унахгүй тайван хичээл эсэх
        # Анхны 6 хичээлд үг зогсож хүлээдэг тул сурагч цаг хугацааны дарамтгүй сурна.
        if not self.is_training_mode():
            return False
        return not self.current_training_lesson().get("fall", True)

    def target_font(self):  # унах үгийн font
        if self.is_training_mode() and not self.current_training_lesson()["sentence"]:
            return self.font_hero  # дасгалын үсгийг том харуулна
        return self.font_mid

    def space_marker_on(self):  # зайг цэгээр харуулах эсэх
        return self.is_training_mode() or self.is_sentence_mode()

    def next_letter(self):  # дараа дарах үсэг
        if self.target and self.target.remaining:
            return self.target.remaining[0]
        if self.words:
            word = max(self.words, key=lambda item: item.y)  # target сонгоогүй бол эхний үсгийг заана
            return word.remaining[0] if word.remaining else None
        return None

    def lesson_focus_letters(self):  # тухайн хичээлд хэрэглэх үсгүүд
        if not self.is_training_mode():
            return None  # challenge mode-д бүх товчийг ижил өнгөөр харуулна
        letters = set(HOME_KEYS[self.language])  # хуруу тавих товч үргэлж тод байна
        for item in self.current_training_lesson()["items"]:
            for letter in item:
                letters.add(letter.upper())
        return letters

    def praise_message(self):  # дараагийн дэмжих мессеж
        messages = PRAISE_MESSAGES[self.language]
        message = messages[self.praise_index % len(messages)]
        self.praise_index += 1
        return message

    def current_tip(self):  # хичээлийн эсвэл суудлын зөвлөгөө
        if self.is_training_mode():
            return self.current_training_lesson().get("tip", "")
        tips = POSTURE_TIPS[self.language]
        return tips[self.tip_index % len(tips)]

    def total_stars(self):  # тухайн хэлээр цуглуулсан од
        best = self.progress[self.language]["best"]
        total = 0
        for lesson in TRAINING_LESSONS[self.language]:
            record = best.get(lesson["id"], {})
            try:
                total += int(record.get("stars", 0))
            except (TypeError, ValueError):
                continue
        return total

    def mode_color(self):  # mode өнгө
        if self.is_training_mode():
            return GREEN  # training тогтмол ногоон accent
        return self.difficulty_setting()["accent"]  # accent өнгө

    def overdrive_active(self):  # x3 visual mode эсэх
        return self.score.combo >= 25 and self.state in ("playing", "paused")

    def danger_level(self):  # хамгийн ойр target-ийн warning хэмжээ
        return max((word.danger_ratio() for word in self.words), default=0.0)

    def update_starfield(self, dt):  # background оддыг хөдөлгөнө
        if self.state == "paused":
            return  # pause үед background зогсоно
        speed_boost = 2.2 if self.overdrive_active() else 1.0  # x3 үед хурдсана
        for star in self.stars:
            star[1] += (7 + star[2] * 6) * dt * speed_boost  # од доош хөдөлнө
            if star[1] > HEIGHT:
                star[0] = random.randint(0, WIDTH)  # шинэ x
                star[1] = TOP_BAR  # дээрээс дахин эхэлнэ

    def spawn_interval(self):  # spawn delay
        # Level өсөх тусам шинэ үг гарах хугацаа багасна.
        if self.is_training_mode():
            return 0.70  # training target хооронд богино завсар
        setting = self.difficulty_setting()  # setting авна
        base = 1.95 - self.score.level * 0.16  # level-ээр багасна
        if self.is_sentence_mode():
            base += 0.65  # өгүүлбэр урт тул арай удаан spawn хийнэ
        return max(setting["min_interval"], base * setting["spawn"])  # min delay

    def word_speed(self):  # үгийн хурд
        # Үгийн унах хурд level болон difficulty-ээс хамаарна.
        if self.is_training_mode():
            return 12 if self.current_training_lesson()["sentence"] else 18  # beginner хурд
        speed = (50 + self.score.level * 10) * self.difficulty_setting()["speed"]  # base speed
        if self.is_sentence_mode():
            speed *= self.difficulty_setting()["sentence_speed"]  # өгүүлбэр удаан унана
        return int(speed)  # speed тооцно

    def spawn_count(self):  # хэдэн үг гарах
        # Difficulty болон level өсөхөд нэг дор гарах үгийн тоо нэмэгдэнэ.
        if self.is_sentence_mode() or self.is_training_mode():
            return 1  # өгүүлбэр урт тул нэг нэгээр гаргана
        if self.difficulty == "hard":  # hard logic
            if self.score.level >= 5 and random.random() < 0.35:
                return 3  # hard өндөр level дээр 3 үг
            if self.score.level >= 2 and random.random() < 0.55:
                return 2  # hard level 2-оос 2 үг
            return 1  # hard эхэндээ 1 үг
        if self.difficulty == "easy":  # easy logic
            return 1  # easy дээр суралцагчид нэг нэгээр нь өгнө
        if self.score.level >= 7 and random.random() < 0.35:
            return 3  # normal өндөр level дээр 3 үг
        if self.score.level >= 4 and random.random() < 0.45:
            return 2  # normal level 4-өөс 2 үг
        return 1  # normal эхэндээ 1 үг

    def max_active_words(self):  # дэлгэц дээр байх үгийн дээд тоо
        if self.is_sentence_mode() or self.is_training_mode():
            return 1  # урт дасгалууд нэг нэгээр гарна
        return self.difficulty_setting()["max_active"]  # difficulty limit

    def schedule_training_retry(self, text):  # алдсан target-ийг дараа давтана
        if not self.is_training_mode():
            return
        if any(item["text"] == text for item in self.training_retry_queue):
            return  # нэг target-ийг давхар queue-д хийхгүй
        self.training_retry_queue.append({"text": text, "delay": 2})  # хоёр өөр target хүлээнэ

    def next_training_item(self):  # normal эсвэл retry target сонгоно
        for index, item in enumerate(self.training_retry_queue):
            if item["delay"] <= 0:
                return self.training_retry_queue.pop(index)["text"]  # retry гаргана

        text = self.word_bank.next_word(1)  # шинэ target сонгоно
        for item in self.training_retry_queue:
            item["delay"] -= 1  # нэг өөр target өнгөрснийг тоолно
        return text

    def spawn_word(self, start_visible=False):  # шинэ үг гаргана
        # Random үг сонгоод дэлгэцийн дээд хэсгээс унагаж эхлүүлнэ.
        if self.is_training_mode():
            text = self.next_training_item()  # lesson target сонгоно
        else:
            text = self.word_bank.next_word(self.score.level)  # үг сонгоно
        if self.calm_lesson():
            # Тайван хичээлд үг дэлгэцийн дунд зогсож, сурагчийг хүлээнэ.
            self.words.append(FallingWord(text, WIDTH // 2, HOVER_Y, 0, hover=True))  # зогсох үг
            return
        width, _ = self.target_font().size(text)  # text өргөн
        margin = max(55, width // 2 + 20)  # захын зай
        centered = self.uses_centered_text()  # нэг мөрөөр унах эсэх
        x = WIDTH // 2 if centered else random.randint(margin, WIDTH - margin)  # x сонгоно
        if start_visible:
            y = TOP_BAR + 16  # countdown-ийн дараах эхний target шууд харагдана
        else:
            y = TOP_BAR - self.target_font().get_height() - 12 if centered else random.randint(-70, -24)  # эхлэх y
        speed = self.word_speed() if centered else self.word_speed() + random.uniform(-8, 12)  # хурд
        drift = 0 if centered else random.uniform(-14, 14) * self.difficulty_setting()["speed"]  # drift
        entry_speed = max(speed * 5, 150) if centered and not start_visible else None  # эхэндээ хурдан орно
        settle_y = TOP_BAR + 34 if centered and not start_visible else None  # дараа нь хэвийн хурд
        self.words.append(FallingWord(text, x, y, speed, drift, entry_speed, settle_y))  # үг нэмнэ

    def burst(self, x, y, count=12):  # particle effect
        for _ in range(count):
            self.particles.append(Particle(x, y, random.choice([self.mode_color(), GREEN, YELLOW, PINK])))  # particle нэмнэ

    def reward_burst(self, x, y):  # star reward effect
        count = self.difficulty_setting()["reward_stars"]  # difficulty-ээр star count
        for _ in range(count):
            self.reward_stars.append(RewardStar(x, y, random.choice([YELLOW, GREEN, self.mode_color()])))  # star нэмнэ

    def impact_reward(self, x, y, points):  # устгалын reward effect
        color = YELLOW if self.score.combo_multiplier() >= 2 else self.mode_color()  # combo өнгө
        self.shockwaves.append(Shockwave(x, y, color))  # shockwave нэмнэ
        self.floating_scores.append(FloatingScore(f"+{points}", x, y - 18, color))  # bonus text

    def fire_at(self, x, y):  # laser effect
        self.shot_timer = 0.12  # laser timer
        self.shot_end = (int(x), int(y))  # target цэг

    def mission_complete(self):  # ялалт шалгана
        # MAX_LEVEL goal хүрвэл mission complete болно.
        needed = self.score.needed_words_for_level()  # goal
        return self.score.level >= MAX_LEVEL and self.score.words_cleared >= needed  # goal биелсэн

    def finish_training(self):  # lesson result гаргана
        accuracy = self.score.accuracy()  # session accuracy
        lesson = self.current_training_lesson()  # дууссан lesson
        self.completed_training_index = self.training_lesson_index  # result lesson
        if self.is_boost_lesson():
            needed = 70  # сул товчны дасгал нь давтлага тул босгыг зөөлөн барина
        else:
            needed = lesson_pass_accuracy(self.training_lesson_index + 1)  # тухайн хичээлийн босго
        self.training_pass_needed = needed  # result дээр харуулна
        self.training_passed = accuracy >= needed  # pass шалгана
        self.training_result_stars = training_stars(accuracy, needed)  # star тооцно

        language_progress = self.progress[self.language]  # хэлний progress
        old_best = language_progress["best"].get(lesson["id"], {})  # өмнөх record
        if not isinstance(old_best, dict):
            old_best = {}
        language_progress["best"][lesson["id"]] = {
            "accuracy": max(safe_int(old_best.get("accuracy")), accuracy),
            "wpm": max(safe_int(old_best.get("wpm")), self.score.wpm()),
            "stars": max(safe_int(old_best.get("stars")), self.training_result_stars),
            "runs": safe_int(old_best.get("runs")) + 1,  # хэдэн удаа дасгалласан
        }  # best утгуудыг хадгална
        self.completed_runs = language_progress["best"][lesson["id"]]["runs"]  # result дээр харуулна
        if self.training_passed and not self.is_boost_lesson():
            # Сул товчны дасгал нь давтлага учраас шинэ хичээл нээхгүй.
            next_number = min(self.training_lesson_index + 2, len(TRAINING_LESSONS[self.language]))
            language_progress["unlocked"] = max(language_progress["unlocked"], next_number)
        self.persist_progress()  # progress JSON шинэчилнэ
        self.sound.play("star" if self.training_passed else "miss")  # үр дүнгийн дуу
        self.finish_game(self.training_passed)  # training result screen

    def merge_key_stats(self):  # session-ийн товчны статистикийг хадгална
        # Дараагийн удаа сул товчны дасгал үүсгэхэд ашиглагдана.
        stats = self.progress[self.language].setdefault("keys", {})
        for key, count in self.score.key_hits.items():
            entry = stats.setdefault(key, {"hits": 0, "misses": 0})
            entry["hits"] = entry.get("hits", 0) + count
        for key, count in self.score.key_misses.items():
            entry = stats.setdefault(key, {"hits": 0, "misses": 0})
            entry["misses"] = entry.get("misses", 0) + count
        # Нийлүүлсний дараа session тоолуурыг тэглэнэ: дахин нийлүүлбэл давхардах
        # ба сурагч солиход өмнөх хүүхдийн алдаа дагаж гарах эрсдэлийг үндсээр таслана.
        self.score.key_hits = {}
        self.score.key_misses = {}
        self.boost_lesson = None  # шинэ статистикаар дахин үүсгэнэ
        self.persist_progress()  # JSON шинэчилнэ

    def finish_game(self, won=False):  # тоглоом дуусгана
        # Тоглоом дуусах үед result screen рүү шилжиж high score хадгална.
        self.won = won  # result төрөл
        self.state = "game_over"  # result screen
        self.merge_key_stats()  # товч тутмын явцыг хадгална
        if self.session_seconds >= BREAK_SECONDS:
            self.break_due = True  # амралт санал болгоно
            self.session_seconds = 0.0  # дараагийн 10 минутыг дахин тоолно
        if not self.is_training_mode():
            save_highscore(self.score.score)  # challenge high score хадгална
            self.score.highscore = max(self.score.highscore, self.score.score)  # high score update

    def result_rank(self):  # rank тооцно
        # Accuracy болон устгасан үгийн тоогоор энгийн rank гаргана.
        accuracy = self.score.accuracy()  # accuracy авна
        if self.won and accuracy >= 90:
            return "A"
        if accuracy >= 80 and self.score.total_cleared >= 15:
            return "B"
        if accuracy >= 60:
            return "C"
        return "D"

    def completed_lesson(self):  # result дэлгэц дээр харуулах хичээл
        # completed_training_index нь сул товчны дасгал байж болох тул тусад нь шалгана.
        lessons = TRAINING_LESSONS[self.language]
        if self.completed_training_index >= len(lessons):
            if self.boost_lesson is None:
                self.boost_lesson = self.build_boost_lesson()
            return self.boost_lesson
        return lessons[max(0, self.completed_training_index)]

    def completed_is_boost(self):  # дууссан дасгал нь сул товчны дасгал эсэх
        return self.completed_training_index >= len(TRAINING_LESSONS[self.language])

    def result_mode_text(self):  # mode text
        language = self.ui(f"language_{self.language}")  # хэлний нэр
        if self.is_training_mode():
            lesson = self.completed_lesson()
            return f"{language} {self.ui('training')} / {lesson['title']}"
        practice = self.ui("sentences") if self.is_sentence_mode() else self.ui("words")
        difficulty = self.ui(self.difficulty)  # difficulty
        return f"{language} {practice} / {difficulty}"

    def menu_button_rects(self):  # хэлний button rect
        left = WIDTH // 2 - 220  # хоёр товчийг голлуулна
        return [
            (pygame.Rect(left + index * 240, 242, 200, 44), mode)
            for index, (_, mode) in enumerate(LANGUAGE_CHOICES)
        ]  # language buttons

    def practice_button_rects(self):  # practice button rect
        left = WIDTH // 2 - 270  # гурван товчийг голлуулна
        return [
            (pygame.Rect(left + index * 185, 164, 170, 46), mode)
            for index, (_, mode) in enumerate(PRACTICE_CHOICES)
        ]  # practice buttons

    def training_lesson_rect(self):  # menu lesson card
        return pygame.Rect(WIDTH // 2 - 300, 430, 600, 70)

    def training_lesson_button_rects(self):  # lesson map-ийн хичээлийн tile-ууд
        # 12 хичээлийг 6-6-аар хоёр мөрөнд байрлуулж "зураглал" шиг харуулна.
        width = 64  # tile өргөн
        height = 46  # tile өндөр
        gap = 12  # tile хоорондын зай
        per_row = 7  # мөрд байх tile
        count = len(TRAINING_LESSONS[self.language]) + 1  # 12 хичээл + сул товчны дасгал
        row_width = per_row * width + (per_row - 1) * gap  # мөрийн өргөн
        left = WIDTH // 2 - row_width // 2  # мөрийг голлуулна
        rects = []
        for index in range(count):
            column = index % per_row  # мөр дундах багана
            row = index // per_row  # мөрийн дугаар
            rects.append((
                pygame.Rect(left + column * (width + gap), 318 + row * (height + 8), width, height),
                index,
            ))
        return rects

    def difficulty_button_rects(self):  # difficulty button rect
        labels = ["easy", "normal", "hard"]
        return [
            (pygame.Rect(198 + index * 170, 336, 155, 44), key)
            for index, key in enumerate(labels)
        ]  # difficulty buttons

    def start_button_rects(self):  # start button rect
        label = self.ui("start_lesson") if self.is_training_mode() else self.ui("start")
        return [
            (pygame.Rect(WIDTH // 2 - 160, 516, 320, 56), "start", label.upper()),
        ]  # start button

    def tutorial_button_rects(self):  # tutorial button rect
        return [
            (pygame.Rect(WIDTH // 2 - 115, 584, 230, 32), "tutorial", self.ui("tutorial_button")),
        ]  # menu tutorial button

    def profile_button_rects(self):  # сурагч сонгох tile-ууд
        width, height, gap, per_row = 190, 66, 16, 4  # 4 багана, 3 мөр
        row_width = per_row * width + (per_row - 1) * gap  # мөрийн өргөн
        left = WIDTH // 2 - row_width // 2  # голлуулна
        return [
            (
                pygame.Rect(left + (index % per_row) * (width + gap),
                            240 + (index // per_row) * (height + gap), width, height),
                index,
            )
            for index in range(PROFILE_COUNT)
        ]

    # Хэлний товчийг үргэлж тухайн хэлээрээ бичнэ: англи дэлгэц дээр "Mongolian"
    # гэж бичвэл уншиж сураагүй монгол хүүхэд өөрийн хэлээ таних боломжгүй.
    LANGUAGE_ENDONYM = {"en": "English", "mn": "Монгол"}

    def profile_language_rects(self):  # сурагч сонгох дэлгэц дээрх хэлний товчнууд
        # Монгол хүүхэд эхний дэлгэцээ англиар харах ёсгүй тул хэлийг энд сонгоно.
        return [
            (pygame.Rect(WIDTH // 2 - 168, 186, 160, 34), "en"),
            (pygame.Rect(WIDTH // 2 + 8, 186, 160, 34), "mn"),
        ]

    def profile_bar_rects(self):  # цэсний дээд талын сурагчийн товчнууд
        return [
            (pygame.Rect(WIDTH - 316, 12, 150, 26), "profile_switch", self.ui("change_student")),
            (pygame.Rect(WIDTH - 158, 12, 140, 26), "profile_rename", self.ui("rename")),
        ]

    def back_button_rects(self):  # back button rect
        return [
            (pygame.Rect(WIDTH // 2 - 85, 654, 170, 40), "menu", self.ui("back")),
        ]  # буцах button

    def handle_menu_mouse(self, event):  # menu mouse event
        # Hover highlight, click нь сонголтыг батална.
        if event.type == pygame.MOUSEMOTION:
            return  # hover нь сонголт солихгүй
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action, _ in self.profile_bar_rects():
                if rect.collidepoint(event.pos):
                    self.run_action(action)  # сурагч солих / нэр солих
                    return
            for rect, action, _ in self.start_button_rects():
                if rect.collidepoint(event.pos):
                    self.start_game()  # сонгосон тохиргоогоор эхэлнэ
                    return
            for rect, action, _ in self.tutorial_button_rects():
                if rect.collidepoint(event.pos):
                    self.run_action(action)  # tutorial нээнэ
                    return
            for index, (rect, language) in enumerate(self.menu_button_rects()):
                if rect.collidepoint(event.pos):
                    self.select_language(language)  # хэл болон progress солино
                    return
            for rect, practice in self.practice_button_rects():
                if rect.collidepoint(event.pos):
                    self.practice_mode = practice  # дасгал сонгоно
                    if self.is_training_mode():
                        self.sync_training_lesson()  # unlocked lesson сонгоно
                    return
            if self.is_training_mode():
                for rect, lesson_index in self.training_lesson_button_rects():
                    if rect.collidepoint(event.pos):
                        self.set_training_lesson(lesson_index)  # зөвхөн unlocked lesson сонгоно
                        return
            if not self.is_training_mode():
                for rect, difficulty in self.difficulty_button_rects():
                    if rect.collidepoint(event.pos):
                        self.difficulty = difficulty  # difficulty сонгоно
                        return

    def handle_menu_key(self, event):  # menu keyboard event
        # Keyboard-оор хэл, дасгал, хичээл, difficulty, tutorial, start сонгох хэсэг.
        if event.key == pygame.K_LEFT:
            if self.is_training_mode():
                self.set_training_lesson(self.training_lesson_index - 1)  # өмнөх хичээл
            else:
                self.menu_index = (self.menu_index - 1) % len(LANGUAGE_CHOICES)  # зүүн тийш сонгоно
                self.select_language(LANGUAGE_CHOICES[self.menu_index][1])  # хэл солино
        elif event.key == pygame.K_RIGHT and self.is_training_mode():
            self.set_training_lesson(self.training_lesson_index + 1)  # дараагийн хичээл
        elif event.key in (pygame.K_RIGHT, pygame.K_TAB):
            self.menu_index = (self.menu_index + 1) % len(LANGUAGE_CHOICES)  # баруун тийш сонгоно
            self.select_language(LANGUAGE_CHOICES[self.menu_index][1])  # хэл солино
        elif event.key == pygame.K_1:
            self.select_language("en")  # English сонгоно
        elif event.key == pygame.K_2:
            self.select_language("mn")  # Монгол сонгоно
        elif event.key == pygame.K_3:
            self.practice_mode = "training"  # Training сонгоно
            self.sync_training_lesson()  # unlocked lesson
        elif event.key == pygame.K_4:
            self.practice_mode = "words"  # Words сонгоно
        elif event.key == pygame.K_5:
            self.practice_mode = "sentences"  # Sentences сонгоно
        elif event.key == pygame.K_UP and self.is_training_mode():
            self.set_training_lesson(self.training_lesson_index - 7)  # зураглалын дээд мөр
        elif event.key == pygame.K_DOWN and self.is_training_mode():
            self.set_training_lesson(self.training_lesson_index + 7)  # зураглалын доод мөр
        elif event.key == pygame.K_e and not self.is_training_mode():
            self.difficulty = "easy"  # E товчоор Easy mode сонгоно
        elif event.key == pygame.K_n and not self.is_training_mode():
            self.difficulty = "normal"  # N товчоор Normal mode сонгоно
        elif event.key == pygame.K_h and not self.is_training_mode():
            self.difficulty = "hard"  # H товчоор Hard mode сонгоно
        elif event.key == pygame.K_t:
            self.state = "tutorial"  # tutorial нээнэ
        elif event.key == pygame.K_RETURN:
            self.start_game()  # selected тохиргоогоор эхэлнэ
        elif event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()

    def find_target(self, letter):  # target үг хайна
        # Эхний үсгээр таарсан үгсээс хамгийн доорхыг онилно.
        matches = [
            word for word in self.words
            if word.first_letter_matches(letter, self.needs_exact_case())
        ]  # таарах үгс
        if not matches:
            return None
        return max(matches, key=lambda word: word.y)  # хамгийн ойр үг

    def handle_toggle_key(self, event):  # F1/F2/F3 тохиргооны товчнууд
        # Эдгээр товч нь бичих дасгалд оролцохгүй тул хаанаас ч дарж болно.
        if event.key == KEYBOARD_TOGGLE_KEY:
            self.show_keyboard = not self.show_keyboard  # keyboard нуух/харуулах
            self.show_coach(self.ui("keyboard_on") if self.show_keyboard else self.ui("keyboard_off"), CYAN, 1.4)
            return True
        if event.key == SOUND_TOGGLE_KEY:
            sound_on = self.sound.toggle()  # дуу хаах/асаах
            self.show_coach(self.ui("sound_on") if sound_on else self.ui("sound_off"), CYAN, 1.4)
            return True
        if event.key == HANDS_TOGGLE_KEY:
            self.show_hands = not self.show_hands  # гарын зураг нуух/харуулах
            self.show_coach(self.ui("hands_on") if self.show_hands else self.ui("hands_off"), CYAN, 1.4)
            return True
        return False

    def record_hand_timing(self, letter):  # цохилт хоорондын хугацааг гарын хамаараар хуваана
        # Хоёр гараар зөв бичдэг хүн гар сольж дарахдаа (F -> J) нэг гараар дарахаас
        # хурдан байдаг, учир нь хоёр гар зэрэг хөдөлнө. Нэг хуруугаар хайж дардаг
        # сурагчид энэ зөрүү гарахгүй тул үүнийг мэдэж зөвлөгөө өгч чадна.
        now = pygame.time.get_ticks()  # одоогийн хугацаа
        finger = finger_for_letter(letter, self.language)  # дарсан хуруу
        hand = finger.split()[0] if finger and finger != "Thumbs" else None  # Left / Right
        if hand and self.last_hand and self.last_key_time is not None:
            gap = now - self.last_key_time  # хоёр цохилтын зөрүү
            if HAND_INTERVAL_MIN <= gap <= HAND_INTERVAL_MAX:
                bucket = "alt" if hand != self.last_hand else "same"  # гар сольсон эсэх
                self.hand_intervals[bucket].append(gap)
                self.maybe_nudge_two_hands()  # шаардлагатай бол зөвлөнө
        self.last_hand = hand  # эрхий хуруу (зай) дараалал таслана
        self.last_key_time = now

    def uses_both_hands(self):  # хоёр гараар бичиж байгаа эсэх (мэдэгдэхгүй бол None)
        alt = self.hand_intervals["alt"]  # гар сольсон цохилтууд
        same = self.hand_intervals["same"]  # нэг гарын цохилтууд
        if len(alt) < HAND_SAMPLE_MIN or len(same) < HAND_SAMPLE_MIN:
            return None  # дүгнэхэд хэт бага sample
        return median(alt) <= median(same) * HAND_SPEED_RATIO

    def maybe_nudge_two_hands(self):  # нэг гараар бичиж байвал нэг удаа сануулна
        if self.two_hand_nudged:
            return
        if self.uses_both_hands() is False:
            self.two_hand_nudged = True
            self.show_coach(self.ui("coach_two_hands"), ORANGE, 2.6)

    def note_wrong_layout(self):  # буруу хэлний товч дарагдлаа
        self.wrong_layout_streak += 1  # дараалсан тоо
        if self.wrong_layout_streak >= LAYOUT_WARNING_STREAK:
            self.layout_warning = True  # том анхааруулга гаргана

    def clear_layout_warning(self):  # зөв хэлээр бичихэд анхааруулга алга болно
        self.wrong_layout_streak = 0
        self.layout_warning = False

    def space_is_reflex(self):  # дарсан зай нь "үг бүрийн дараах" reflex эсэх
        # Бичиж дассан хүн үг тутмын дараа зайг автоматаар дардаг. Хэрэв тухайн target-ийн
        # эхний үсэг нь хараахан бичигдээгүй бол энэ зай нь өмнөх үгийн үлдэц гэж үзнэ.
        # Цаг хугацаанд биш бичилтийн байдалд тулгуурласан тул хэдэн секундын дараа дарсан
        # ч зөв тоологдоно. Үгийн дундах зай (жишээ нь "Ke ep") нь жинхэнэ алдаа хэвээр.
        if self.target is None:
            return True  # target сонгоогүй байхад дарсан зай
        if self.target.remaining.startswith(" "):
            return False  # яг зай бичих ёстой үе - хэвийн замаар боловсруулна
        return len(self.target.remaining) == len(self.target.text)  # эхний үсэг бичигдээгүй

    def accept_reflex_space(self):  # reflex зайг шийтгэлгүй хүлээж авна
        self.space_flash = 0.35  # space bar-ыг ногооноор анивчуулж баталгаа өгнө
        if self.space_notes < SPACE_REFLEX_HINTS:
            self.space_notes += 1  # эхний хоёр удаа тайлбарлана
            self.show_coach(self.ui("space_reflex_ok"), GREEN, 2.0)

    def handle_play_key(self, event):  # тоглох үеийн key
        # Тоглох үед бүх keyboard input энд орж target, score, effect-ийг шинэчилнэ.
        if event.key == pygame.K_ESCAPE:
            self.state = "paused"  # санамсаргүй гарахгүйн тулд ESC нь зогсоох болов
            return

        letter = event.unicode  # unicode үсэг
        if len(letter) == 1 and letter.isalpha():
            if caps_lock_active(event):
                # Сурагч зөв товчийг дарсан - Caps Lock л том/жижигийг эргүүлсэн.
                # Буцааж эргүүлээд алдаа гэж тоолохгүй, зөвхөн сануулна.
                letter = letter.lower() if letter.isupper() else letter.upper()
                self.caps_warning = True
            else:
                self.caps_warning = False  # унтраамагц анхааруулга алга болно
        if not self.needs_exact_case():
            letter = letter.casefold()  # том/жижиг ялгахгүй горим
        allowed_marks = " .,!?;:-"  # sentence punctuation
        if len(letter) != 1:
            return
        if letter == " " and self.space_is_reflex():
            self.accept_reflex_space()  # үг бүрийн дараах зай нь зөв дадал - алдаа гэж тооцохгүй
            return
        if wrong_keyboard_layout(letter, self.language):
            self.note_wrong_layout()  # компьютерийн гарын хэл буруу - сурагчийн буруу биш
            return
        if letter.isalpha():
            self.clear_layout_warning()  # зөв хэлээр бичиж эхэллээ
        if self.uses_exact_text():
            if not (letter.isalpha() or letter in allowed_marks):
                return
        elif not letter.isalpha():
            return

        # Target байхгүй үед эхний үсгээр active үг сонгож lock хийнэ.
        if self.target is None or self.target.completed():
            self.target = self.find_target(letter)  # target хайна
            if self.target is None and self.uses_centered_text() and self.words:
                self.target = max(self.words, key=lambda word: word.y)  # wrong first key target
            if self.target:
                self.target.locked = True  # target lock

        # Буруу үсэг бол mistake болон weak finger area нэмэгдэнэ.
        expected_letter = letter  # default key
        if self.target and self.target.remaining:
            expected_letter = self.target.remaining[0]  # бичих ёстой key
        if not self.target or not self.target.type_letter(letter, self.needs_exact_case()):
            self.score.add_mistake()  # алдаа нэмнэ
            self.sound.play("miss")  # зөөлөн анхааруулах дуу
            self.score.add_finger_mistake(expected_letter, self.language)  # finger area
            self.score.add_key_result(expected_letter, False)  # тухайн товчийн алдаа
            if self.target and self.target.remaining:
                finger = finger_for_letter(expected_letter, self.language)  # зөв хуруу
                finger_name = self.ui(FINGER_TEXT_KEYS[finger]) if finger else self.ui("unknown_area")
                message = self.ui("coach_wrong").format(
                    key=key_label(expected_letter, self.language), finger=finger_name
                )  # дараагийн зөв key-ийн hint
            else:
                message = self.ui("coach_find_target")  # active target олдоогүй hint
            self.show_coach(message, ORANGE, 2.0)  # gentle feedback
            if self.is_training_mode() and self.target and not self.target.retry_scheduled:
                self.schedule_training_retry(self.target.text)  # хоёр target-ийн дараа давтана
                self.target.retry_scheduled = True  # нэг удаа schedule хийнэ
            wrong_push = self.difficulty_setting()["wrong_push"]  # буруу үед татах хэмжээ
            if self.target and wrong_push > 0:
                self.target.pull_forward(wrong_push)  # буруу бол ойртуулна
            self.flash_color = self.difficulty_setting()["mistake_color"]  # gentle/alert өнгө
            self.flash_timer = 0.16  # flash асаана
            return

        # Зөв үсэг бол score нэмээд laser болон жижиг particle effect гаргана.
        self.score.add_hit()  # зөв үсэг дарсан тул оноо болон combo нэмэгдэнэ
        self.sound.play("hit")  # товч дарсан баталгааны дуу
        self.score.add_key_result(expected_letter, True)  # тухайн товчийн зөв даралт
        self.record_hand_timing(expected_letter)  # хоёр гар ажиллаж байгаа эсэхийг хэмжинэ
        if self.score.combo == 25:
            self.show_coach(self.ui("coach_combo_3"), YELLOW, 2.0)  # x3 milestone
        elif self.score.combo == 10:
            self.show_coach(self.ui("coach_combo_2"), GREEN, 2.0)  # x2 milestone
        top_limit = min(TOP_BAR + 26, self.target.y) if self.uses_centered_text() else -90  # урт text дээш үсрэхгүй
        self.target.push_back(self.difficulty_setting()["correct_push"], top_limit)  # зөв бол холдуулна
        self.fire_at(self.target.x, self.target.y + 10)  # laser
        self.burst(self.target.x, self.target.y + 10, 4)  # жижиг effect

        if self.target.completed():
            # Үг дуусвал list-ээс хасаад mission эсвэл level-up шалгана.
            bonus = self.score.finish_word(self.target)  # bonus авч үг дуусгана
            self.burst(self.target.x, self.target.y + 10, 16)  # дэлбэрэлт
            self.reward_burst(self.target.x, self.target.y + 6)  # star reward
            self.impact_reward(self.target.x, self.target.y + 8, bonus)  # score + shockwave
            self.sound.play("word")  # үг бүтсэн дуу
            self.show_coach(self.praise_message(), GREEN, 1.1)  # сурагчийг дэмжинэ
            if self.target in self.words:
                self.words.remove(self.target)  # list-ээс хасна
            self.target = None  # target reset
            if self.is_training_mode():
                if self.score.total_cleared >= self.training_goal() and not self.training_retry_queue:
                    self.finish_training()  # lesson result
                else:
                    self.spawn_timer = 0.0  # дараагийн target-ийн delay
                return
            if self.mission_complete():
                self.finish_game(True)  # ялалт
                return
            if self.score.maybe_level_up():
                self.word_bank.reset_level()  # used reset
                self.level_message = 1.5  # level text
                self.sound.play("level")  # шат ахисан дуу
                self.show_coach(self.ui("coach_level"), YELLOW, 2.0)  # speed нэмэгдсэнийг хэлнэ

    def handle_game_over_key(self, event):  # result key event
        text = key_text(event)  # key text
        has_next = self.is_training_mode() and self.training_passed and self.completed_training_index < len(TRAINING_LESSONS[self.language]) - 1
        if event.key == pygame.K_RETURN and has_next:
            self.run_action("next_lesson")  # дараагийн lesson
        elif event.key == pygame.K_r or text in RESTART_TEXT_KEYS:
            self.start_game(self.language)  # дахин эхлүүлнэ
        elif event.key == pygame.K_m or text in MENU_TEXT_KEYS:
            self.state = "menu"  # menu рүү буцна
        elif event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()

    def pause_button_rects(self):  # pause button rect
        left = WIDTH // 2 - 130  # голлуулах x
        return [
            (pygame.Rect(left, 340, 260, 38), "continue", self.ui("continue")),
            (pygame.Rect(left, 388, 260, 38), "restart", self.ui("restart")),
            (pygame.Rect(left, 436, 260, 38), "menu", self.ui("main_menu")),
            (pygame.Rect(left, 484, 260, 38), "quit", self.ui("quit")),
        ]

    def game_over_button_rects(self):  # result button rect
        y = 496  # button y
        left = WIDTH // 2 - 300  # гурван өргөн button-ийг голлуулна
        if self.is_training_mode():
            has_next = self.training_passed and self.completed_training_index < len(TRAINING_LESSONS[self.language]) - 1
            first = ("next_lesson", self.ui("next_lesson")) if has_next else ("restart", self.ui("practice_again"))
            actions = [first, ("menu", self.ui("menu")), ("quit", self.ui("quit"))]
        else:
            actions = [("restart", self.ui("restart")), ("menu", self.ui("menu")), ("quit", self.ui("quit"))]
        return [
            (pygame.Rect(left + index * 205, y, 190, 40), action, label)
            for index, (action, label) in enumerate(actions)
        ]

    def run_action(self, action):  # button action
        # Pause, result, tutorial button-ууд нэг action нэрээр энд ажиллана.
        if action == "continue":
            self.state = "playing"  # үргэлжлүүлнэ
        elif action == "restart":
            self.start_game(self.language)  # restart
        elif action == "next_lesson":
            self.training_lesson_index = min(self.completed_training_index + 1, len(TRAINING_LESSONS[self.language]) - 1)
            self.start_game(self.language)  # дараагийн lesson эхлүүлнэ
        elif action == "menu":
            self.state = "menu"  # тоглолтоос гарч үндсэн menu төлөв рүү буцна
        elif action == "tutorial":
            self.state = "tutorial"  # tutorial screen
        elif action == "profile_switch":
            self.state = "profile"  # сурагч солино
        elif action == "profile_rename":
            self.start_rename()  # нэр солино
        elif action == "quit":
            pygame.quit()
            sys.exit()

    def handle_action_mouse(self, event, buttons):  # button click
        # Дэлгэц бүр өөр button list явуулж, click таарсан action-г ажиллуулна.
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        for rect, action, _ in buttons:
            if rect.collidepoint(event.pos):
                self.run_action(action)  # action ажиллуулна
                return

    def handle_events(self):  # бүх event шалгана
        # Pygame event queue-ээс keyboard, mouse, quit event-үүдийг авна.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Mouse click-ийг тухайн state-д тохирох handler руу салгаж өгнө.
            if self.state == "profile" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, language in self.profile_language_rects():
                    if rect.collidepoint(event.pos):
                        self.select_language(language)  # хэлээ эхлээд сонгоно
                        break
                for rect, index in self.profile_button_rects():
                    if rect.collidepoint(event.pos):
                        self.select_profile(index)  # сурагчаа сонголоо
                        break
                continue
            if self.state == "menu" and event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
                self.handle_menu_mouse(event)  # menu mouse
                continue
            if self.state == "tutorial" and event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_action_mouse(event, self.back_button_rects())  # back click
                continue
            if self.state == "paused" and event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_action_mouse(event, self.pause_button_rects())  # pause click
                continue
            if self.state == "game_over" and event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_action_mouse(event, self.game_over_button_rects())  # result click
                continue

            if event.type != pygame.KEYDOWN:
                continue

            if self.state == "rename":
                self.handle_rename_key(event)  # нэр бичиж байхад бусад товч ажиллахгүй
                continue

            if self.handle_toggle_key(event):
                continue  # F1/F2/F3 нь бүх дэлгэцэнд ижил ажиллана

            # Keyboard input-ийг current state-ээр нь тус тусад нь боловсруулна.
            if self.state == "profile":
                if event.key in (pygame.K_1, pygame.K_KP1):
                    self.select_language("en")  # 1 = English
                elif event.key in (pygame.K_2, pygame.K_KP2):
                    self.select_language("mn")  # 2 = Монгол
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.select_profile(self.profile_index)  # тэмдэглэгдсэн сурагчаар үргэлжилнэ
                elif event.key == pygame.K_LEFT:
                    self.profile_index = (self.profile_index - 1) % PROFILE_COUNT
                elif event.key == pygame.K_RIGHT:
                    self.profile_index = (self.profile_index + 1) % PROFILE_COUNT
                elif event.key == pygame.K_UP:
                    self.profile_index = (self.profile_index - 4) % PROFILE_COUNT
                elif event.key == pygame.K_DOWN:
                    self.profile_index = (self.profile_index + 4) % PROFILE_COUNT
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            elif self.state == "menu":
                self.handle_menu_key(event)  # menu key
            elif self.state == "tutorial":
                if event.key in (pygame.K_ESCAPE, pygame.K_t, pygame.K_m):
                    self.state = "menu"  # tutorial-оос буцна
            elif self.state == "playing":
                self.handle_play_key(event)  # typing input
            elif self.state == "countdown":
                text = key_text(event)  # shortcut text
                if event.key == pygame.K_RETURN:
                    self.countdown_timer = 0.0  # countdown алгасаж эхлүүлнэ
                elif event.key == pygame.K_m or text in MENU_TEXT_KEYS:
                    self.state = "menu"  # menu рүү буцна
                elif event.key == pygame.K_ESCAPE:
                    self.state = "menu"  # countdown үед ESC нь цэс рүү буцна
            elif self.state == "paused":
                text = key_text(event)  # pause shortcut-ийн text
                if event.key in (PAUSE_KEY, pygame.K_ESCAPE):
                    self.run_action("continue")  # Space эсвэл ESC дарвал үргэлжилнэ
                elif event.key == pygame.K_r or text in RESTART_TEXT_KEYS:
                    self.run_action("restart")  # restart shortcut
                elif event.key == pygame.K_m or text in MENU_TEXT_KEYS:
                    self.run_action("menu")  # menu shortcut
            elif self.state == "game_over":
                self.handle_game_over_key(event)  # result key

    def update(self, dt):  # game update
        # Frame бүр дээр timer, particle, үгний хөдөлгөөн шинэчлэгдэнэ.
        self.update_starfield(dt)  # background од update
        self.flash_timer = max(0.0, self.flash_timer - dt)  # flash timer
        self.level_message = max(0.0, self.level_message - dt)  # level timer
        self.shot_timer = max(0.0, self.shot_timer - dt)  # laser timer
        self.coach_timer = max(0.0, self.coach_timer - dt)  # coach timer
        self.space_flash = max(0.0, self.space_flash - dt)  # зайн баталгааны timer

        for particle in self.particles:
            particle.update(dt)  # particle update
        self.particles = [particle for particle in self.particles if particle.life > 0]  # expired устгана
        for star in self.reward_stars:
            star.update(dt)  # reward star update
        self.reward_stars = [star for star in self.reward_stars if star.life > 0]  # star устгана
        for wave in self.shockwaves:
            wave.update(dt)  # shockwave update
        self.shockwaves = [wave for wave in self.shockwaves if wave.life > 0]  # wave устгана
        for score_text in self.floating_scores:
            score_text.update(dt)  # floating score update
        self.floating_scores = [score_text for score_text in self.floating_scores if score_text.life > 0]  # text устгана

        if self.state == "countdown":
            self.countdown_timer = max(0.0, self.countdown_timer - dt)  # 3-2-1 timer
            if self.countdown_timer <= 0:
                self.state = "playing"  # active game эхэлнэ
                self.spawn_word(start_visible=True)  # эхний target шууд харагдана
            return

        if self.state != "playing":
            return

        self.score.update_time(dt)  # pause оруулахгүй active time
        self.session_seconds += dt  # амралт сануулах хугацаа

        # Spawn timer хүрэхэд difficulty/level-ээр тохирох тооны шинэ үг гаргана.
        self.spawn_timer += dt  # spawn timer
        if self.spawn_timer >= self.spawn_interval():
            self.spawn_timer = 0.0  # timer reset
            if len(self.words) < self.max_active_words():
                for _ in range(self.spawn_count()):
                    if len(self.words) < self.max_active_words():
                        self.spawn_word()  # үг гаргана

        # Үг бүрийг хөдөлгөж, Earth border давсан эсэхийг шалгана.
        for word in list(self.words):
            word.update(dt)  # үг хөдөлгөнө
            if word.y >= DANGER_LINE:
                if word is self.target:
                    self.target = None  # target reset
                self.words.remove(word)  # үг устгана
                if self.is_training_mode():
                    if not word.retry_scheduled:
                        self.schedule_training_retry(word.text)  # алдсан target-ийг давтана
                    self.score.miss_word(word)  # lives хасахгүй
                else:
                    self.score.lose_life(word)  # challenge амь хасна
                self.score.add_finger_mistakes(word.remaining, self.language)  # missed area
                self.flash_color = ORANGE if self.is_training_mode() else RED  # gentle/warning өнгө
                self.flash_timer = 0.25  # warning flash
                self.shockwaves.append(Shockwave(word.x, DANGER_LINE, self.flash_color))  # border impact
                self.show_coach(self.ui("coach_miss"), self.flash_color, 2.0)  # дараагийн target hint
                self.spawn_timer = 0.0  # дараагийн target-ийн delay
                if not self.is_training_mode() and self.score.lives <= 0:
                    self.finish_game(False)  # game over
                    break

    # *==================== ДЭЛГЭЦ ДЭЭР ЗУРАХ ХЭСЭГ ====================*

    def draw_background(self):  # background зурна
        accent = self.mode_color()  # үндсэн accent
        pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2  # visual pulse
        if self.overdrive_active():
            accent = blend_color(accent, PINK, 0.25 + pulse * 0.20)  # x3 background glow
        danger = self.danger_level() if self.state in ("playing", "paused") else 0.0  # warning
        border_color = blend_color(accent, RED, danger * (0.55 + pulse * 0.35))  # border pulse
        self.screen.fill(BLACK)  # дэлгэц цэвэрлэнэ

        for star in self.stars:
            x, y, size = star
            pygame.draw.circle(self.screen, darken(accent, 0.55), (x, y), size)  # од зурна

        for y in range(TOP_BAR, HEIGHT, 36):
            color = darken(accent, 0.17) if y % 72 else darken(accent, 0.26)  # grid өнгө
            pygame.draw.line(self.screen, color, (0, y), (WIDTH, y))  # хэвтээ line
        for x in range(0, WIDTH, 48):
            pygame.draw.line(self.screen, darken(accent, 0.18), (x, TOP_BAR), (WIDTH // 2, HEIGHT))  # perspective line

        if self.state not in ("playing", "paused", "countdown"):
            return  # menu, tutorial, result дээр Earth border зурахгүй (текстийг дарж бүрхэхгүй)

        earth_rect = pygame.Rect(-120, DANGER_LINE - 32, WIDTH + 240, 180)  # earth arc rect
        earth_color = blend_color(darken(GREEN, 0.55), RED, danger * 0.55)  # danger arc
        pygame.draw.arc(self.screen, earth_color, earth_rect, math.pi, math.tau, 4)  # earth arc
        line_width = 3 if danger > 0.72 else 2  # ойр target үед зузаарна
        pygame.draw.line(self.screen, border_color, (0, DANGER_LINE), (WIDTH, DANGER_LINE), line_width)  # border line
        if danger > 0.72:
            pygame.draw.line(self.screen, darken(border_color, 0.55), (0, DANGER_LINE - 4), (WIDTH, DANGER_LINE - 4), 1)  # pulse line
        for x in range(20, WIDTH, 70):
            pygame.draw.line(self.screen, darken(GREEN, 0.6), (x, DANGER_LINE + 5), (x + 28, DANGER_LINE + 5), 1)  # border detail
        if not self.calm_lesson():
            border_label = self.cache.render(self.font_tiny, self.ui("earth_border"), border_color)  # label render
            label_y = DANGER_LINE - border_label.get_height() - 7  # шугамын дээр байрлуулна
            self.screen.blit(border_label, (WIDTH - border_label.get_width() - 18, label_y))  # label байрлуулна

    def draw_label_value(self, rect, label, value, accent):  # HUD box зурна
        pygame.draw.rect(self.screen, (14, 20, 38), rect, border_radius=6)  # box fill
        pygame.draw.rect(self.screen, accent, rect, 1, border_radius=6)  # box border
        label_img = self.cache.render(self.font_tiny, label, MUTED)  # label render
        value_img = self.cache.render(self.font_small, value, WHITE)  # value render
        self.screen.blit(label_img, (rect.x + 10, rect.y + 8))  # label байрлуулна
        self.screen.blit(value_img, (rect.x + 10, rect.y + 28))  # value байрлуулна

    def draw_action_button(self, rect, label, primary=False):  # action button зурна
        hovered = rect.collidepoint(pygame.mouse.get_pos())  # hover шалгана
        fill = (18, 62, 78) if primary or hovered else (14, 20, 38)  # fill өнгө
        border = CYAN if primary or hovered else MUTED  # border өнгө
        pygame.draw.rect(self.screen, fill, rect, border_radius=7)  # button fill
        pygame.draw.rect(self.screen, border, rect, 2, border_radius=7)  # button border
        font = self.font_mid if primary else self.font_small  # primary том font
        if font.size(label)[0] > rect.width - 18:
            font = self.font_small  # урт label бол жижиг font
        if font.size(label)[0] > rect.width - 18:
            font = self.font_tiny  # button-оос хальвал дахин багасгана
        text = self.cache.render(font, label, WHITE if primary or hovered else MUTED)  # text render
        self.screen.blit(text, text.get_rect(center=rect.center))  # голлуулна

    # *==================== ANHAN SHATNY ТУСЛАМЖ: KEYBOARD БА ГАР ====================*

    def keyboard_geometry(self, top=KB_TOP, key_w=KB_KEY_W, key_h=KB_KEY_H, gap=KB_GAP, pitch=KB_ROW_PITCH):
        # Tutorial болон тоглох үед ижил байрлал ашиглахын тулд нэг л функцээс тооцно.
        rows = keyboard_rows(self.language)  # хэлний мөрүүд
        widest = max(len(keys) for keys, _, _ in rows)  # хамгийн урт мөр
        row_width = widest * key_w + (widest - 1) * gap  # мөрийн өргөн
        left = WIDTH // 2 - row_width // 2  # голлуулна
        geometry = []
        for row_index, (keys, offset, fingers) in enumerate(rows):
            y = top + row_index * pitch  # мөрийн y
            row = []
            for key_index, cap in enumerate(keys):
                rect = pygame.Rect(
                    left + offset + key_index * (key_w + gap), y, key_w, key_h
                )  # key rect
                row.append((rect, cap, fingers[key_index]))
            geometry.append(row)
        return geometry

    def space_key_rect(self, top=KB_TOP, key_h=KB_KEY_H, pitch=KB_ROW_PITCH):  # space bar rect
        return pygame.Rect(WIDTH // 2 - 115, top + 4 * pitch, 230, key_h)

    def next_finger(self):  # дараагийн үсгийг дарах хуруу
        letter = self.next_letter()
        if letter is None:
            return None
        return finger_for_letter(letter, self.language)

    def draw_keyboard_panel(self):  # тоглох үед доор бүтэн keyboard харуулна
        # Анхны сурагч товч хайхдаа гар доош харах шаардлагагүй болгох гол хэсэг.
        next_letter = self.next_letter()  # дараа дарах үсэг
        target_position = key_position(next_letter, self.language) if next_letter else None  # түүний байрлал
        focus_letters = self.lesson_focus_letters()  # хичээлийн үсгүүд
        needs_shift = bool(next_letter) and next_letter != next_letter.lower()  # том үсэг эсэх
        pygame.draw.rect(self.screen, (9, 13, 26), (0, KB_TOP - 14, WIDTH, HEIGHT - KB_TOP + 14))  # panel
        pygame.draw.line(self.screen, darken(self.mode_color(), 0.55), (0, KB_TOP - 14), (WIDTH, KB_TOP - 14), 1)  # тусгаарлагч
        home_left, home_right = HOME_KEYS[self.language]  # долоовор хурууны товч
        pulse = (math.sin(pygame.time.get_ticks() * 0.010) + 1) / 2  # тодруулгын pulse

        countdown = self.state == "countdown"  # эхлэхийн өмнө хуруу байрлуулах үе
        for row_index, row in enumerate(self.keyboard_geometry()):
            for key_index, (rect, cap, finger) in enumerate(row):
                color = FINGER_COLORS[finger]  # хурууны өнгө
                is_next = target_position == (row_index, key_index)  # дараа дарах товч эсэх
                if countdown and cap in (home_left, home_right):
                    is_next = True  # countdown үед долоовор хурууны товчийг тодруулна
                in_lesson = focus_letters is None or cap in focus_letters  # хичээлд байгаа эсэх
                if is_next:
                    fill = blend_color(color, WHITE, 0.45 + pulse * 0.35)  # тод тодруулга
                    border, border_width, label_color = WHITE, 3, BLACK
                elif in_lesson:
                    fill = darken(color, 0.26)  # хичээлийн товч
                    border, border_width, label_color = color, 2, WHITE
                else:
                    fill = (16, 20, 32)  # хараахан сураагүй товч
                    border, border_width, label_color = darken(color, 0.32), 1, darken(MUTED, 0.85)
                pygame.draw.rect(self.screen, fill, rect, border_radius=5)  # key fill
                pygame.draw.rect(self.screen, border, rect, border_width, border_radius=5)  # key border
                text = self.cache.render(self.font_key, cap, label_color)  # key cap
                self.screen.blit(text, text.get_rect(center=(rect.centerx + 3, rect.centery)))  # cap байрлуулна
                # Хурууны дугаарыг булангийн жижиг тоогоор бичнэ: өнгө ялгаж хардаггүй
                # сурагч ч аль хуруугаар дарахыг тоогоор нь харна.
                number = FINGER_NUMBERS.get(finger)
                if number:
                    number_color = BLACK if is_next else (color if in_lesson else darken(MUTED, 0.7))
                    number_image = self.cache.render(self.font_micro, number, number_color)
                    self.screen.blit(number_image, (rect.x + 3, rect.y + 1))
                if cap in (home_left, home_right):
                    # Долоовор хуруу тавих товчийг зураасаар тэмдэглэнэ (F ба J-ийн сэвх).
                    marker_color = WHITE if in_lesson else MUTED
                    pygame.draw.line(
                        self.screen, marker_color,
                        (rect.centerx - 6, rect.bottom - 4), (rect.centerx + 6, rect.bottom - 4), 2,
                    )

        space = self.space_key_rect()  # space bar
        space_next = target_position == "space"  # дараа зай дарах эсэх
        if self.space_flash > 0:
            # Үгийн дараа reflex-ээр дарсан зайг ногооноор баталж, хүлээж авснаа мэдэгдэнэ.
            fade = clamp(self.space_flash / 0.35, 0.0, 1.0)
            space_fill = blend_color(darken(GREEN, 0.30), GREEN, fade)
            space_border, space_text_color = GREEN, WHITE
        elif space_next:
            space_fill = blend_color(YELLOW, WHITE, 0.45 + pulse * 0.35)
            space_border, space_text_color = WHITE, BLACK
        else:
            space_fill = darken(YELLOW, 0.24)
            space_border, space_text_color = YELLOW, WHITE
        pygame.draw.rect(self.screen, space_fill, space, border_radius=6)  # space fill
        pygame.draw.rect(self.screen, space_border, space, 3 if space_next or self.space_flash > 0 else 2, border_radius=6)
        space_label = self.cache.render(self.font_key, self.ui("key_space"), space_text_color)
        self.screen.blit(space_label, space_label.get_rect(center=space.center))  # space text

        # Shift товчийг эсрэг гараар дарахыг сануулна.
        finger = self.next_finger()  # дараагийн хуруу
        left_shift = pygame.Rect(space.left - 118, space.top, 110, KB_KEY_H)  # зүүн shift
        right_shift = pygame.Rect(space.right + 8, space.top, 110, KB_KEY_H)  # баруун shift
        use_left_shift = needs_shift and bool(finger) and finger.startswith("Right")  # баруун гарын үсэгт зүүн shift
        use_right_shift = needs_shift and bool(finger) and finger.startswith("Left")  # эсрэгээр
        for rect, active in ((left_shift, use_left_shift), (right_shift, use_right_shift)):
            fill = blend_color(PURPLE, WHITE, 0.40 + pulse * 0.30) if active else (16, 20, 32)
            pygame.draw.rect(self.screen, fill, rect, border_radius=6)  # shift fill
            pygame.draw.rect(self.screen, WHITE if active else darken(PURPLE, 0.55), rect, 3 if active else 1, border_radius=6)
            label = self.cache.render(self.font_key, "Shift", BLACK if active else darken(MUTED, 0.9))
            self.screen.blit(label, label.get_rect(center=rect.center))  # shift text

    def draw_hand(self, origin_x, base_y, side, active_finger):  # нэг гарыг зурна
        # Хуруу бүрийг өөр өнгийн шулуухан хэлбэрээр зурж, дарах хурууг цайруулж тодруулна.
        order = ["pinky", "ring", "middle", "index"] if side == "Left" else ["index", "middle", "ring", "pinky"]
        heights = [38, 54, 60, 50] if side == "Left" else [50, 60, 54, 38]
        finger_w = 18  # хурууны өргөн
        gap = 4  # хуруу хоорондын зай
        hand_w = 4 * finger_w + 3 * gap  # алгын өргөн
        for index, short in enumerate(order):
            name = f"{side} {short}"  # FINGER_COLORS-ийн key
            height = heights[index]  # хурууны урт
            rect = pygame.Rect(origin_x + index * (finger_w + gap), base_y - height, finger_w, height + 14)
            color = FINGER_COLORS[name]  # хурууны өнгө
            active = name == active_finger  # одоо дарах хуруу эсэх
            fill = blend_color(color, WHITE, 0.55) if active else darken(color, 0.30)
            pygame.draw.rect(self.screen, fill, rect, border_radius=9)  # хуруу
            pygame.draw.rect(self.screen, WHITE if active else color, rect, 3 if active else 1, border_radius=9)

        palm = pygame.Rect(origin_x - 5, base_y + 10, hand_w + 10, 30)  # алга
        pygame.draw.rect(self.screen, (22, 30, 48), palm, border_radius=11)  # алганы дэвсгэр
        pygame.draw.rect(self.screen, MUTED, palm, 1, border_radius=11)  # алганы хүрээ

        thumb_active = active_finger == "Thumbs"  # эрхий хуруу дарах эсэх
        thumb_x = origin_x + hand_w + 6 if side == "Left" else origin_x - 32
        thumb = pygame.Rect(thumb_x, base_y + 12, 26, 16)  # эрхий хуруу
        thumb_fill = blend_color(YELLOW, WHITE, 0.55) if thumb_active else darken(YELLOW, 0.30)
        pygame.draw.rect(self.screen, thumb_fill, thumb, border_radius=8)  # эрхий
        pygame.draw.rect(self.screen, WHITE if thumb_active else YELLOW, thumb, 3 if thumb_active else 1, border_radius=8)

        label = self.ui("left_hand") if side == "Left" else self.ui("right_hand")
        text = self.cache.render(self.font_tiny, label, MUTED)  # гарын нэр
        self.screen.blit(text, text.get_rect(center=(palm.centerx, palm.bottom + 14)))

    def draw_hands(self, active_finger, base_y=640):  # хоёр гарыг зурна
        self.draw_hand(46, base_y, "Left", active_finger)  # зүүн гар
        self.draw_hand(762, base_y, "Right", active_finger)  # баруун гар

    def draw_star_shape(self, x, y, size, color, filled=True):  # жижиг од зурна
        points = []
        for index in range(10):
            angle = -math.pi / 2 + index * math.pi / 5  # одны цэгийн өнцөг
            radius = size if index % 2 == 0 else size * 0.45  # гадна/дотор радиус
            points.append((x + math.cos(angle) * radius, y + math.sin(angle) * radius))
        if filled:
            pygame.draw.polygon(self.screen, color, points)  # дүүрэн од
        else:
            pygame.draw.polygon(self.screen, color, points, 1)  # хүрээ од

    def draw_stars_row(self, center_x, center_y, earned, total=3, size=7):  # 3 одыг зэрэгцүүлж зурна
        step = size * 2 + 3  # од хоорондын зай
        start = center_x - (total - 1) * step / 2  # эхлэх x
        for index in range(total):
            filled = index < earned  # авсан од эсэх
            self.draw_star_shape(start + index * step, center_y, size, YELLOW if filled else darken(MUTED, 0.7), filled)

    def draw_lesson_map(self, mouse):  # хичээлийн зураглалыг зурна
        # 12 хичээл, нээгдсэн эсэх, авсан од - бүгдийг нэг харцаар харуулна.
        lessons = TRAINING_LESSONS[self.language]  # бүх lesson
        unlocked = self.progress[self.language]["unlocked"]  # нээгдсэн тоо
        best = self.progress[self.language]["best"]  # хадгалсан record
        header = (
            f"{self.ui('lesson_map')}   {unlocked}/{len(lessons)} {self.ui('unlocked')}"
            f"   {self.ui('total_stars')}: {self.total_stars()}/{len(lessons) * 3}"
        )  # зураглалын гарчиг
        header_image = self.cache.render(self.font_tiny, header, MUTED)
        self.screen.blit(header_image, header_image.get_rect(center=(WIDTH // 2, 302)))

        for rect, index in self.training_lesson_button_rects():
            is_boost = index == self.boost_index()  # сул товчны дасгалын tile эсэх
            if is_boost:
                lesson_id, locked = BOOST_LESSON_ID, not self.boost_available()
            else:
                lesson_id, locked = lessons[index]["id"], index >= unlocked
            record = best.get(lesson_id, {})  # хадгалсан үр дүн
            try:
                stars = int(record.get("stars", 0))
            except (TypeError, ValueError):
                stars = 0
            selected = index == self.training_lesson_index  # сонгосон эсэх
            hovered = rect.collidepoint(mouse) and not locked  # mouse дээр байгаа эсэх
            accent_color = PINK if is_boost else GREEN  # дасгалыг өнгөөр ялгана
            if locked:
                fill, border = (12, 15, 24), darken(MUTED, 0.5)
            elif selected:
                fill, border = (18, 62, 78), accent_color
            else:
                fill, border = (14, 24, 38), CYAN if hovered else MUTED
            pygame.draw.rect(self.screen, fill, rect, border_radius=8)  # tile fill
            pygame.draw.rect(self.screen, border, rect, 2 if selected or hovered else 1, border_radius=8)
            number_color = darken(MUTED, 0.75) if locked else WHITE
            if is_boost:
                # Font-д од тэмдэг байхгүй байж болох тул polygon-оор зурна.
                self.draw_star_shape(rect.centerx, rect.y + 13, 7, number_color if locked else PINK)
            else:
                number = self.cache.render(self.font_small, str(index + 1), number_color)  # хичээлийн дугаар
                self.screen.blit(number, number.get_rect(center=(rect.centerx, rect.y + 15)))
            if locked:
                # Хаалттай хичээлийг жижиг цоожоор тэмдэглэнэ.
                body = pygame.Rect(rect.centerx - 6, rect.bottom - 17, 12, 9)
                pygame.draw.rect(self.screen, darken(MUTED, 0.8), body, border_radius=2)
                pygame.draw.arc(self.screen, darken(MUTED, 0.8), (rect.centerx - 5, rect.bottom - 24, 10, 13), 0, math.pi, 2)
            else:
                self.draw_stars_row(rect.centerx, rect.bottom - 13, stars, 3, 5)  # авсан од

        card = self.training_lesson_rect()  # сонгосон хичээлийн карт
        lesson = self.current_training_lesson()  # current lesson
        record = best.get(lesson["id"], {})  # record
        pygame.draw.rect(self.screen, (14, 32, 42), card, border_radius=8)  # card fill
        pygame.draw.rect(self.screen, GREEN, card, 2, border_radius=8)  # card border
        title_text = f"{self.ui('lesson').upper()} {self.training_lesson_index + 1}/{len(lessons)}   {lesson['title']}"
        title = self.cache.render(self.font_small, title_text, WHITE)  # хичээлийн нэр
        self.screen.blit(title, title.get_rect(center=(card.centerx, card.y + 16)))
        if self.is_boost_lesson():
            keys_line = f"{self.ui('practice_keys')}: {lesson['focus']}"  # сул товчнууд
        else:
            keys_line = f"{self.ui('new_keys')}: {lesson['new_keys']}    {self.ui('keys_learned')}: {lesson['focus']}"
        if record:
            keys_line += f"    {self.ui('best')}: {record.get('accuracy', 0)}%"
        keys_image = self.cache.render(self.font_tiny, keys_line, CYAN)  # шинэ болон дасгалын товч
        self.screen.blit(keys_image, keys_image.get_rect(center=(card.centerx, card.y + 38)))
        tip_image = self.cache.render(self.font_tiny, lesson.get("tip", ""), MUTED)  # зөвлөгөө
        self.screen.blit(tip_image, tip_image.get_rect(center=(card.centerx, card.y + 57)))

    def draw_profile_screen(self):  # "Хэн тоглох вэ?" дэлгэц
        # Нэг компьютерийг олон сурагч ашигладаг тул эхлээд хэн болохоо сонгоно.
        self.draw_background()  # background
        mouse = pygame.mouse.get_pos()  # mouse байрлал
        title = self.cache.render(self.font_big, self.ui("who_are_you"), CYAN)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 120)))
        hint = self.cache.render(self.font_small, self.ui("profile_hint"), MUTED)
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 160)))

        # Хэлний сонголтыг нэр сонгохоос ӨМНӨ харуулна.
        for rect, language in self.profile_language_rects():
            chosen = self.language == language  # одоо сонгогдсон хэл
            hovered = rect.collidepoint(mouse)
            pygame.draw.rect(self.screen, (18, 62, 78) if chosen else (14, 24, 38), rect, border_radius=8)
            pygame.draw.rect(self.screen, GREEN if chosen else (CYAN if hovered else MUTED),
                             rect, 2 if chosen or hovered else 1, border_radius=8)
            number = "1" if language == "en" else "2"
            label = self.cache.render(self.font_small,
                                      f"{number}  {self.LANGUAGE_ENDONYM[language]}",
                                      WHITE if chosen else MUTED)
            self.screen.blit(label, label.get_rect(center=rect.center))

        for rect, index in self.profile_button_rects():
            hovered = rect.collidepoint(mouse)  # mouse дээр байгаа эсэх
            current = index == self.profile_index  # сүүлд тоглосон сурагч
            fill = (18, 62, 78) if current else (14, 24, 38)
            border = GREEN if current else (CYAN if hovered else MUTED)
            pygame.draw.rect(self.screen, fill, rect, border_radius=9)  # tile fill
            pygame.draw.rect(self.screen, border, rect, 2 if current or hovered else 1, border_radius=9)
            name = self.fit_text(self.font_small, self.profile_label(index), rect.width - 20)
            label = self.cache.render(self.font_small, name, WHITE)
            self.screen.blit(label, label.get_rect(center=(rect.centerx, rect.y + 24)))
            stars = self.profile_stars(index)  # цуглуулсан од
            if stars:
                self.draw_star_shape(rect.centerx - 16, rect.bottom - 20, 7, YELLOW)
                count = self.cache.render(self.font_tiny, f"x {stars}", YELLOW)
                self.screen.blit(count, count.get_rect(midleft=(rect.centerx - 4, rect.bottom - 20)))
            else:
                empty = self.cache.render(self.font_tiny, "- - -", darken(MUTED, 0.8))
                self.screen.blit(empty, empty.get_rect(center=(rect.centerx, rect.bottom - 20)))

        toggles = self.cache.render(self.font_tiny, self.ui("toggle_hint"), darken(MUTED, 0.9))
        self.screen.blit(toggles, toggles.get_rect(center=(WIDTH // 2, HEIGHT - 40)))

    def draw_rename_screen(self):  # нэр бичих дэлгэц
        self.draw_menu()  # ард нь цэс харагдана
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))  # анхаарлыг төвлөрүүлнэ
        self.screen.blit(overlay, (0, 0))

        title = self.cache.render(self.font_mid, self.ui("rename_title"), WHITE)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 280)))
        box = pygame.Rect(WIDTH // 2 - 220, 320, 440, 60)  # бичих талбар
        pygame.draw.rect(self.screen, (14, 24, 38), box, border_radius=8)
        pygame.draw.rect(self.screen, CYAN, box, 2, border_radius=8)
        # Бичиж буй текстийн ард анивчих зураас (cursor) харуулна.
        blink = (pygame.time.get_ticks() // 500) % 2 == 0
        shown = self.rename_buffer + ("|" if blink else "")
        text = self.cache.render(self.font_mid, self.fit_text(self.font_mid, shown, box.width - 24), WHITE)
        self.screen.blit(text, text.get_rect(center=box.center))
        hint = self.cache.render(self.font_small, self.ui("rename_hint"), MUTED)
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 404)))

    def draw_profile_bar(self):  # цэсэн дээрх сурагчийн нэр ба товчнууд
        name = f"{self.ui('student')}: {self.profile_label(self.profile_index)}"
        label = self.cache.render(self.font_small, self.fit_text(self.font_small, name, 300), CYAN)
        self.screen.blit(label, (16, 14))
        for rect, _, text in self.profile_bar_rects():
            hovered = rect.collidepoint(pygame.mouse.get_pos())  # hover
            pygame.draw.rect(self.screen, (18, 62, 78) if hovered else (14, 20, 38), rect, border_radius=6)
            pygame.draw.rect(self.screen, CYAN if hovered else MUTED, rect, 1, border_radius=6)
            image = self.cache.render(self.font_tiny, self.fit_text(self.font_tiny, text, rect.width - 12),
                                      WHITE if hovered else MUTED)
            self.screen.blit(image, image.get_rect(center=rect.center))

    def draw_menu(self):  # menu зурна
        # Эхлэх дэлгэц: хэл, дасгал, хичээлийн зураглал болон difficulty сонголт.
        self.draw_background()  # background
        accent = self.mode_color()  # accent өнгө
        title = self.cache.render(self.font_big, self.ui("game_title"), accent)  # title render
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 64)))  # title байрлуулна

        subtitle_name = "subtitle_training" if self.is_training_mode() else "subtitle_challenge"
        subtitle_text = self.ui(subtitle_name)  # mode-д тохирох тайлбар
        subtitle = self.cache.render(self.font_small, subtitle_text, MUTED)  # subtitle
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 110)))  # subtitle байрлуулна

        # Language buttons: hover нь зөвхөн харагдах байдлыг өөрчилнө.
        mouse = pygame.mouse.get_pos()  # mouse байрлал
        lang_label = self.cache.render(self.font_tiny, self.ui("language"), MUTED)  # language label
        self.screen.blit(lang_label, lang_label.get_rect(center=(WIDTH // 2, 226)))  # label байрлуулна
        self.menu_buttons = self.menu_button_rects()  # button rects
        for i, (label_name, language) in enumerate(LANGUAGE_CHOICES):
            rect, _ = self.menu_buttons[i]  # button rect
            hovered = rect.collidepoint(mouse)  # hover
            selected = self.language == language  # selected
            fill = (18, 58, 78) if selected else PANEL  # fill
            border = accent if selected or hovered else MUTED  # border
            pygame.draw.rect(self.screen, fill, rect, border_radius=7)  # button fill
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=7)  # button border
            if hovered:
                pygame.draw.rect(self.screen, (35, 95, 120), rect.inflate(8, 8), 1, border_radius=9)  # hover outline
            label = self.ui(label_name).upper()  # хэлний орчуулсан нэр
            text = self.cache.render(self.font_mid, label, WHITE if selected else MUTED)  # text render
            self.screen.blit(text, text.get_rect(center=rect.center))  # text голлуулна

        practice_label = self.cache.render(self.font_tiny, self.ui("practice"), MUTED)  # practice label
        self.screen.blit(practice_label, practice_label.get_rect(center=(WIDTH // 2, 148)))  # label байрлуулна
        for rect, practice in self.practice_button_rects():
            hovered = rect.collidepoint(mouse)  # hover
            selected = self.practice_mode == practice  # selected
            fill = (18, 58, 78) if selected else PANEL  # fill
            border = accent if selected or hovered else MUTED  # border
            label = self.ui(practice).upper()  # орчуулсан дасгалын нэр
            pygame.draw.rect(self.screen, fill, rect, border_radius=7)  # button fill
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=7)  # button border
            text = self.cache.render(self.font_small, label, WHITE if selected or hovered else MUTED)  # text render
            self.screen.blit(text, text.get_rect(center=rect.center))  # text голлуулна

        if self.is_training_mode():
            self.draw_lesson_map(mouse)  # 12 хичээлийн зураглал
        else:
            # Challenge үед Easy/Normal/Hard сонголтыг харуулна.
            diff_label = self.cache.render(self.font_tiny, self.ui("difficulty"), MUTED)  # difficulty label
            self.screen.blit(diff_label, diff_label.get_rect(center=(WIDTH // 2, 320)))  # label байрлуулна
            record_text = f"{self.ui('high_score')}: {self.score.highscore}"  # challenge record
            record_image = self.cache.render(self.font_small, record_text, YELLOW)
            self.screen.blit(record_image, record_image.get_rect(center=(WIDTH // 2, 452)))
            for rect, difficulty in self.difficulty_button_rects():
                option_color = DIFFICULTY_SETTINGS[difficulty]["accent"]  # option өнгө
                hovered = rect.collidepoint(mouse)  # hover
                selected = self.difficulty == difficulty  # selected
                label = self.ui(difficulty)  # орчуулсан difficulty
                fill = (18, 58, 78) if selected else (14, 20, 38)  # fill
                border = option_color if selected or hovered else MUTED  # border
                pygame.draw.rect(self.screen, fill, rect, border_radius=7)  # button fill
                pygame.draw.rect(self.screen, border, rect, 2, border_radius=7)  # button border
                text = self.cache.render(self.font_small, label, WHITE if selected or hovered else MUTED)  # text render
                self.screen.blit(text, text.get_rect(center=rect.center))  # text голлуулна

        for rect, _, label in self.start_button_rects():
            self.draw_action_button(rect, label, True)  # start button

        for rect, _, label in self.tutorial_button_rects():
            self.draw_action_button(rect, f"T  {label}")  # tutorial button

        help_name = "menu_help_training" if self.is_training_mode() else "menu_help_challenge"
        help_text = self.cache.render(self.font_tiny, self.ui(help_name), MUTED)  # shortcut help
        self.screen.blit(help_text, help_text.get_rect(center=(WIDTH // 2, 634)))  # help байрлуулна

        if self.is_training_mode():
            note = self.cache.render(self.font_tiny, self.ui("beginner_note"), GREEN)  # анхан шатны тайлбар
            self.screen.blit(note, note.get_rect(center=(WIDTH // 2, 658)))

        toggles = (
            f"{self.ui('toggle_hint')}   |   "
            f"{self.ui('keyboard_on') if self.show_keyboard else self.ui('keyboard_off')}   "
            f"{self.ui('sound_on') if self.sound.enabled and not self.sound.muted else self.ui('sound_off')}"
        )  # тохиргооны товчны сануулга
        toggle_image = self.cache.render(self.font_tiny, toggles, darken(MUTED, 0.9))
        self.screen.blit(toggle_image, toggle_image.get_rect(center=(WIDTH // 2, 684)))

        self.draw_profile_bar()  # аль сурагч тоглож байгааг үргэлж харуулна

    def draw_tutorial(self):  # tutorial зурна
        # Tutorial screen нь keyboard area-г өнгөөр ялгаж, хурууны байрлалыг заана.
        self.draw_background()  # background
        accent = self.mode_color()  # accent
        title = self.cache.render(self.font_big, self.ui("tutorial_title"), accent)  # title
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 62)))  # title байрлуулна

        intro = self.cache.render(self.font_small, self.ui("tutorial_intro"), WHITE)  # intro
        self.screen.blit(intro, intro.get_rect(center=(WIDTH // 2, 110)))  # intro байрлуулна

        # Бүх printable typing key-г физик мөрөөр нь хурууны өнгөөр зурна.
        finger_colors = FINGER_COLORS  # finger colors
        tutorial_top = 152  # keyboard эхлэх y
        key_w, key_h, gap, pitch = 40, 32, 5, 37  # tutorial дээр том key
        home_left, home_right = HOME_KEYS[self.language]  # долоовор хурууны товч
        for row in self.keyboard_geometry(tutorial_top, key_w, key_h, gap, pitch):
            for rect, cap, finger in row:
                color = finger_colors[finger]  # хурууны өнгө
                pygame.draw.rect(self.screen, darken(color, 0.22), rect, border_radius=6)  # key fill
                pygame.draw.rect(self.screen, color, rect, 2, border_radius=6)  # key border
                text = self.cache.render(self.font_small, cap, WHITE)  # key text
                self.screen.blit(text, text.get_rect(center=rect.center))  # key байрлуулна
                if cap in (home_left, home_right):
                    pygame.draw.line(
                        self.screen, WHITE,
                        (rect.centerx - 7, rect.bottom - 5), (rect.centerx + 7, rect.bottom - 5), 2,
                    )  # F/J сэвхийг зураасаар тэмдэглэнэ

        # Space товчийг эрхий хуруунуудын хэсэг гэж тусад нь харуулна.
        space = self.space_key_rect(tutorial_top, key_h, pitch)  # space rect
        pygame.draw.rect(self.screen, darken(YELLOW, 0.22), space, border_radius=7)  # space fill
        pygame.draw.rect(self.screen, YELLOW, space, 2, border_radius=7)  # space border
        space_text = self.cache.render(self.font_small, self.ui("space_thumbs"), WHITE)  # space text
        self.screen.blit(space_text, space_text.get_rect(center=space.center))  # text байрлуулна

        # Хоёр гарын зураг: хуруу бүр ямар өнгөтэй болохыг шууд харуулна.
        self.draw_hands(None, 420)  # tutorial дээр бүх хуруу ижил

        # Доорх legend нь өнгө бүр ямар хуруунд хамаарахыг тайлбарлана.
        display_keys = MN_FINGER_KEYS if self.language == "mn" else FINGER_KEYS  # legend үсгүүд
        guides = [
            (self.ui("pinky"), display_keys["Left pinky"], finger_colors["Left pinky"], 150, 500),
            (self.ui("ring"), display_keys["Left ring"], finger_colors["Left ring"], 150, 524),
            (self.ui("middle"), display_keys["Left middle"], finger_colors["Left middle"], 150, 548),
            (self.ui("index"), display_keys["Left index"], finger_colors["Left index"], 150, 572),
            (self.ui("index"), display_keys["Right index"], finger_colors["Right index"], 540, 500),
            (self.ui("middle"), display_keys["Right middle"], finger_colors["Right middle"], 540, 524),
            (self.ui("ring"), display_keys["Right ring"], finger_colors["Right ring"], 540, 548),
            (self.ui("pinky"), display_keys["Right pinky"], finger_colors["Right pinky"], 540, 572),
        ]  # finger guides
        for name, keys, color, x, y in guides:
            pygame.draw.circle(self.screen, color, (x - 13, y + 8), 5)  # color dot
            text = self.cache.render(self.font_tiny, f"{name}: {keys}", WHITE)  # guide text
            self.screen.blit(text, (x, y))  # guide байрлуулна

        legend = self.cache.render(self.font_tiny, self.ui("finger_number_legend"), CYAN)  # хурууны дугаар
        self.screen.blit(legend, legend.get_rect(center=(WIDTH // 2, 606)))
        posture = self.cache.render(self.font_tiny, POSTURE_TIPS[self.language][0], GREEN)  # суух зөвлөгөө
        self.screen.blit(posture, posture.get_rect(center=(WIDTH // 2, 626)))
        hint = self.cache.render(self.font_tiny, self.ui("tutorial_back_hint"), MUTED)  # hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 646)))  # hint байрлуулна
        for rect, _, label in self.back_button_rects():
            self.draw_action_button(rect, label, True)  # back button

    def draw_hud(self):  # HUD зурна
        # Дээд HUD нь гол хэмжүүрүүдийг харуулна.
        accent = self.mode_color()  # HUD accent
        pygame.draw.rect(self.screen, PANEL, (0, 0, WIDTH, TOP_BAR))  # top panel
        pygame.draw.line(self.screen, accent, (0, TOP_BAR - 2), (WIDTH, TOP_BAR - 2), 2)  # салгах line

        if self.is_training_mode():
            boost = self.is_boost_lesson()  # сул товчны дасгал эсэх
            mode = self.ui("boost_title") if boost else self.ui("training_short")
            level_label = self.ui("lesson").upper()
            level_value = "--" if boost else f"{self.training_lesson_index + 1:02d}"
            lives_label = self.ui("goal").upper()
            lives_value = f"{self.score.total_cleared}/{self.training_goal()}"
            lives_color = GREEN
            lesson = self.current_training_lesson()
            best = self.progress[self.language]["best"].get(lesson["id"], {})
            high_label = self.ui("best").upper()
            high_value = f"{best.get('accuracy', 0)}%"
        else:
            mode = self.ui("sentence_short") if self.is_sentence_mode() else self.ui(self.difficulty).upper()
            level_label = self.ui("level").upper()
            level_value = f"{self.score.level:02d}"
            lives_label = self.ui("lives").upper()
            lives_value = str(self.score.lives)
            lives_color = RED
            high_label = self.ui("high").upper()
            high_value = f"{self.score.highscore:05d}"
        self.draw_label_value(pygame.Rect(16, 11, 106, 55), self.ui("score").upper(), f"{self.score.score:05d}", CYAN)  # score
        self.draw_label_value(pygame.Rect(132, 11, 102, 55), high_label, high_value, YELLOW)  # record
        self.draw_label_value(pygame.Rect(244, 11, 78, 55), level_label, level_value, GREEN)  # level/lesson
        self.draw_label_value(pygame.Rect(332, 11, 82, 55), lives_label, lives_value, lives_color)  # lives/goal
        multiplier = self.score.combo_multiplier()  # current multiplier
        combo_value = f"{self.score.combo} x{multiplier}"  # combo ба multiplier
        combo_color = YELLOW if multiplier == 3 else PINK  # x3 үед тод өнгө
        self.draw_label_value(pygame.Rect(424, 11, 92, 55), self.ui("combo").upper(), combo_value, combo_color)  # combo
        self.draw_label_value(pygame.Rect(526, 11, 84, 55), self.ui("wpm").upper(), str(self.score.wpm()), PURPLE)  # typing speed
        self.draw_label_value(pygame.Rect(620, 11, 86, 55), self.ui("accuracy_short").upper(), f"{self.score.accuracy()}%", ORANGE)  # accuracy
        self.draw_label_value(pygame.Rect(716, 11, 116, 55), self.ui("mode").upper(), mode, accent)  # mode

        if self.score.combo < 10:
            combo_progress = self.score.combo / 10  # x2 хүрэх явц
            meter_color = GREEN
        elif self.score.combo < 25:
            combo_progress = (self.score.combo - 10) / 15  # x3 хүрэх явц
            meter_color = YELLOW
        else:
            combo_progress = 1.0  # overdrive дүүрсэн
            pulse = (math.sin(pygame.time.get_ticks() * 0.012) + 1) / 2
            meter_color = blend_color(YELLOW, PINK, pulse)  # x3 pulse
        combo_bar = pygame.Rect(432, 71, 76, 4)  # combo charge bar
        pygame.draw.rect(self.screen, (35, 40, 58), combo_bar, border_radius=2)  # meter background
        fill_width = int(combo_bar.width * clamp(combo_progress, 0.0, 1.0))
        if fill_width > 0:
            pygame.draw.rect(self.screen, meter_color, (combo_bar.x, combo_bar.y, fill_width, combo_bar.height), border_radius=2)  # meter fill

    def fit_text(self, font, text, max_width):  # хэт урт text-ийг богиносгоно
        if font.size(text)[0] <= max_width:
            return text
        trimmed = text
        while trimmed and font.size(trimmed + "...")[0] > max_width:
            trimmed = trimmed[:-1]  # нэг үсгээр багасгана
        return trimmed + "..."

    def draw_status_panel(self):  # доод status мөрийг зурна
        # Дараа дарах товч, түүнийг дарах хуруу, хичээлийн явц гэсэн 3 хэсэгтэй.
        accent = self.mode_color()  # accent
        next_letter = self.next_letter()  # дараа дарах үсэг
        finger = self.next_finger()  # дарах хуруу

        box = pygame.Rect(14, STATUS_Y, 336, 38)  # зүүн talk box
        pygame.draw.rect(self.screen, (12, 18, 34), box, border_radius=7)  # panel fill
        pygame.draw.rect(self.screen, accent, box, 1, border_radius=7)  # panel border
        if next_letter:
            finger_name = self.ui(FINGER_TEXT_KEYS[finger]) if finger else self.ui("unknown_area")
            color = FINGER_COLORS.get(finger, YELLOW)  # хурууны өнгө
            label = self.cache.render(self.font_tiny, self.ui("next_key"), MUTED)  # "Дараагийн товч"
            self.screen.blit(label, (box.x + 10, box.y + 3))
            value_text = f"{key_label(next_letter, self.language)}   -   {finger_name}"
            value = self.cache.render(self.font_small, self.fit_text(self.font_small, value_text, box.width - 20), color)
            self.screen.blit(value, (box.x + 10, box.y + 18))  # товч ба хуруу
        else:
            waiting = self.ui("get_ready") if self.is_training_mode() else self.ui("type_first_letter")
            text = self.cache.render(self.font_small, waiting, WHITE)
            self.screen.blit(text, (box.x + 10, box.y + 10))  # хүлээж байгаа text

        needed = self.training_goal() if self.is_training_mode() else max(self.score.needed_words_for_level(), 1)  # goal
        cleared_count = self.score.total_cleared if self.is_training_mode() else self.score.words_cleared
        progress = clamp(cleared_count / needed, 0.0, 1.0)  # progress
        bar = pygame.Rect(362, STATUS_Y + 22, 300, 12)  # progress bar
        if self.is_training_mode():
            unit = self.ui("targets")
        elif self.is_sentence_mode():
            unit = self.ui("sentences").lower()
        else:
            unit = self.ui("words").lower()

        pygame.draw.rect(self.screen, (22, 28, 46), bar, border_radius=6)  # bar background
        pygame.draw.rect(self.screen, accent, (bar.x, bar.y, int(bar.width * progress), bar.height), border_radius=6)  # bar fill
        pygame.draw.rect(self.screen, MUTED, bar, 1, border_radius=6)  # bar border

        if self.is_training_mode():
            line = f"{self.ui('lesson_progress')}: {cleared_count}/{needed} {unit}"
        elif self.score.level >= MAX_LEVEL:
            line = f"{self.ui('final_level')}: {self.score.words_cleared}/{needed} {unit}"  # final progress
        else:
            line = f"{self.ui('next_level')}: {self.score.words_cleared}/{needed} {unit}"  # next progress
        text = self.cache.render(self.font_tiny, line, WHITE)  # progress text-ийг render хийнэ
        self.screen.blit(text, (bar.x, STATUS_Y + 2))  # progress text

        if self.is_boost_lesson():
            info = self.current_training_lesson()["title"]  # сул товчны дасгалд дугаар байхгүй
        elif self.is_training_mode():
            lesson = self.current_training_lesson()  # current lesson
            info = f"{self.ui('lesson_short')}{self.training_lesson_index + 1}  {lesson['title']}"
        else:
            info = f"{self.ui('mission')}: {min(self.score.level, MAX_LEVEL)}/{MAX_LEVEL}"
        info_image = self.cache.render(self.font_tiny, self.fit_text(self.font_tiny, info, 200), MUTED)
        self.screen.blit(info_image, (676, STATUS_Y + 4))  # хичээл/mission нэр
        if self.calm_lesson():
            calm = self.cache.render(self.font_tiny, self.fit_text(self.font_tiny, self.ui("calm_lesson"), 200), GREEN)
            self.screen.blit(calm, (676, STATUS_Y + 22))  # тайван дасгалын сануулга
        else:
            hint_text = self.fit_text(self.font_tiny, self.ui("pause_game_hint2"), 200)
            hint = self.cache.render(self.font_tiny, hint_text, darken(MUTED, 0.9))
            self.screen.blit(hint, (676, STATUS_Y + 22))  # pause сануулга

    def draw_ship(self):  # spaceship зурна
        # Player ship нь дэлхийн border-ийг хамгаалж байгаа төв объект.
        accent = self.mode_color()  # ship accent
        pulse = (math.sin(pygame.time.get_ticks() * 0.016) + 1) / 2  # engine pulse
        if self.overdrive_active():
            accent = blend_color(accent, YELLOW, 0.35 + pulse * 0.35)  # x3 ship glow
        center_x = WIDTH // 2  # ship төв

        body = [
            (center_x, PLAYER_Y - 34),
            (center_x - 16, PLAYER_Y + 18),
            (center_x + 16, PLAYER_Y + 18),
        ]  # ship body
        left_wing = [
            (center_x - 12, PLAYER_Y - 2),
            (center_x - 44, PLAYER_Y + 24),
            (center_x - 18, PLAYER_Y + 18),
        ]  # left wing
        right_wing = [
            (center_x + 12, PLAYER_Y - 2),
            (center_x + 44, PLAYER_Y + 24),
            (center_x + 18, PLAYER_Y + 18),
        ]  # right wing
        flame = [
            (center_x - 8, PLAYER_Y + 18),
            (center_x, PLAYER_Y + 32 + int(pulse * 6) + (8 if self.overdrive_active() else 0)),
            (center_x + 8, PLAYER_Y + 18),
        ]  # flame
        pygame.draw.polygon(self.screen, darken(accent, 0.32), left_wing)  # left wing fill
        pygame.draw.polygon(self.screen, darken(accent, 0.32), right_wing)  # right wing fill
        pygame.draw.polygon(self.screen, ORANGE, flame)  # flame зурна
        pygame.draw.polygon(self.screen, (10, 32, 46), body)  # body fill
        pygame.draw.polygon(self.screen, accent, body, 2)  # body border
        pygame.draw.polygon(self.screen, accent, left_wing, 1)  # left outline
        pygame.draw.polygon(self.screen, accent, right_wing, 1)  # right outline
        pygame.draw.circle(self.screen, WHITE, (center_x, PLAYER_Y - 10), 5, 1)  # cockpit
        pygame.draw.line(self.screen, GREEN, (center_x, PLAYER_Y + 4), (center_x, PLAYER_Y + 18), 2)  # ship detail
        shield_width = 3 if self.overdrive_active() else 1  # x3 shield
        pygame.draw.arc(self.screen, darken(accent, 0.65), (center_x - 55, PLAYER_Y - 45, 110, 70), math.pi, math.tau, shield_width)  # shield
        if self.overdrive_active():
            pygame.draw.circle(self.screen, YELLOW, (center_x - 25, PLAYER_Y + 17), 3)  # left engine
            pygame.draw.circle(self.screen, YELLOW, (center_x + 25, PLAYER_Y + 17), 3)  # right engine

    def draw_laser(self):  # laser зурна
        # Зөв үсэг дарахад ship-ээс target руу богино laser line татна.
        if self.shot_timer <= 0:
            return
        multiplier = self.score.combo_multiplier()  # combo laser хүч
        accent = YELLOW if multiplier == 3 else self.mode_color()  # x3 laser өнгө
        start = (WIDTH // 2, PLAYER_Y - 24)  # эхлэх цэг
        fade = clamp(self.shot_timer / 0.12, 0.0, 1.0)  # fade
        width = 1 + int(3 * fade) + multiplier - 1  # multiplier-ээр зузаарна
        pygame.draw.line(self.screen, accent, start, self.shot_end, width)  # laser line
        if multiplier == 3:
            pygame.draw.line(self.screen, WHITE, start, self.shot_end, 1)  # overdrive гол гэрэл
        pygame.draw.circle(self.screen, accent, self.shot_end, 4, 1)  # hit circle

    def draw_coach_message(self):  # live coach зурна
        if self.coach_timer <= 0 or not self.coach_message:
            return
        font = self.font_small  # эхний font
        if font.size(self.coach_message)[0] > WIDTH - 100:
            font = self.font_tiny  # урт Монгол text-ийг багтаана
        message = self.cache.render(font, self.coach_message, self.coach_color)  # text
        rect = pygame.Rect(0, 0, message.get_width() + 34, 34)  # toast rect
        rect.center = (WIDTH // 2, DANGER_LINE - 46)  # Earth border-ийн дээр
        pygame.draw.rect(self.screen, (12, 18, 34), rect, border_radius=6)  # dark fill
        pygame.draw.rect(self.screen, self.coach_color, rect, 1, border_radius=6)  # border
        self.screen.blit(message, message.get_rect(center=rect.center))  # message байрлуулна

    def draw_game(self):  # тоглох дэлгэц
        # Gameplay screen-ийг background, ship, words, HUD гэсэн дарааллаар зурна.
        self.draw_background()  # background
        self.draw_ship()  # ship

        target_font = self.target_font()  # mode-д тохирох font
        space_marker = self.space_marker_on()  # зайг цэгээр харуулах эсэх
        for word in self.words:
            word.draw(
                self.screen, target_font, self.cache, self.mode_color(),
                space_marker, word.locked or len(self.words) == 1,
            )  # active үг
        for wave in self.shockwaves:
            wave.draw(self.screen)  # shockwave effect
        self.draw_laser()  # laser effect
        for particle in self.particles:
            particle.draw(self.screen)  # particles
        for star in self.reward_stars:
            star.draw(self.screen)  # reward stars
        for score_text in self.floating_scores:
            score_text.draw(self.screen, self.font_small, self.cache)  # bonus оноо

        if self.show_keyboard:
            self.draw_keyboard_panel()  # доод on-screen keyboard
        if self.show_hands:
            self.draw_hands(self.next_finger(), 640)  # хажуугийн гарын зураг
        bottom_hint = self.cache.render(self.font_tiny, self.ui("toggle_hint"), darken(MUTED, 0.85))
        self.screen.blit(bottom_hint, bottom_hint.get_rect(center=(WIDTH // 2, HEIGHT - 13)))  # F1/F2/F3

        self.draw_hud()  # HUD үгний дээрээс харагдана
        self.draw_status_panel()  # status panel
        self.draw_coach_message()  # typing feedback
        if self.layout_warning:
            self.draw_layout_warning()  # гарын хэл буруу байгааг том харуулна
        elif self.caps_warning:
            self.draw_caps_warning()  # Caps Lock асаалттай байгааг харуулна

        if self.level_message > 0:
            if self.is_training_mode():
                message = f"{self.ui('lesson').upper()} {self.training_lesson_index + 1}"
            else:
                message = f"{self.ui('level').upper()} {self.score.level}"
            msg = self.cache.render(self.font_big, message, YELLOW)  # level/lesson text
            self.screen.blit(msg, msg.get_rect(center=(WIDTH // 2, 295)))  # text байрлуулна

        if self.flash_timer > 0:
            alpha = int(110 * clamp(self.flash_timer / 0.25, 0.0, 1.0))  # alpha
            flash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # flash surface
            flash.fill((*self.flash_color, alpha))  # flash color
            self.screen.blit(flash, (0, 0))  # flash зурна

    def draw_layout_warning(self):  # гарын хэл буруу байгаа анхааруулга
        # Сурагч "би буруу дарлаа" гэж бодохоос сэргийлж, шалтгааныг тодорхой хэлнэ.
        box = pygame.Rect(WIDTH // 2 - 330, 150, 660, 150)
        pygame.draw.rect(self.screen, (36, 16, 20), box, border_radius=10)  # анхааруулгын дэвсгэр
        pygame.draw.rect(self.screen, ORANGE, box, 3, border_radius=10)  # хүрээ

        title = self.cache.render(self.font_mid, self.ui("layout_title"), ORANGE)
        self.screen.blit(title, title.get_rect(center=(box.centerx, box.y + 30)))
        wanted = self.ui(f"language_{self.language}")  # шаардлагатай хэл
        switch = self.cache.render(self.font_small, self.ui("layout_switch").format(language=wanted), WHITE)
        self.screen.blit(switch, switch.get_rect(center=(box.centerx, box.y + 66)))
        shortcut_text = self.ui("layout_shortcut").format(shortcut=layout_shortcut_text())
        shortcut = self.cache.render(self.font_small, shortcut_text, CYAN)
        self.screen.blit(shortcut, shortcut.get_rect(center=(box.centerx, box.y + 98)))
        safe = self.cache.render(self.font_tiny, self.ui("layout_safe"), GREEN)
        self.screen.blit(safe, safe.get_rect(center=(box.centerx, box.y + 128)))

    def draw_caps_warning(self):  # Caps Lock асаалттай байгаа анхааруулга
        # Гарын хэлний анхааруулгатай ижил зарчим: буруу нь сурагч биш, компьютер.
        box = pygame.Rect(WIDTH // 2 - 280, 150, 560, 110)
        pygame.draw.rect(self.screen, (36, 30, 14), box, border_radius=10)  # анхааруулгын дэвсгэр
        pygame.draw.rect(self.screen, YELLOW, box, 3, border_radius=10)  # хүрээ

        title = self.cache.render(self.font_mid, self.ui("caps_title"), YELLOW)
        self.screen.blit(title, title.get_rect(center=(box.centerx, box.y + 30)))
        hint = self.cache.render(self.font_small, self.ui("caps_hint"), WHITE)
        self.screen.blit(hint, hint.get_rect(center=(box.centerx, box.y + 66)))
        safe = self.cache.render(self.font_tiny, self.ui("caps_safe"), GREEN)
        self.screen.blit(safe, safe.get_rect(center=(box.centerx, box.y + 94)))

    def draw_countdown(self):  # тоглолтын өмнөх 3-2-1 дэлгэц
        # Доод keyboard болон гарын зургийг бүдгэрүүлэхгүй - сурагч хуруугаа байрлуулж байна.
        self.draw_game()  # HUD болон сонгосон mode-ийг ард нь харуулна
        overlay = pygame.Surface((WIDTH, STATUS_Y - 2), pygame.SRCALPHA)  # зөвхөн тоглох талбайг бүдгэрүүлнэ
        overlay.fill((0, 0, 0, 165))  # анхаарлыг төвлөрүүлнэ
        self.screen.blit(overlay, (0, 0))

        title = self.cache.render(self.font_mid, self.ui("get_ready_title"), WHITE)  # ready title
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 140)))
        ready = self.cache.render(self.font_small, self.ui("home_row_ready"), GREEN)  # хуруу байрлуулах заавар
        self.screen.blit(ready, ready.get_rect(center=(WIDTH // 2, 182)))
        home_left, home_right = HOME_KEYS[self.language]  # долоовор хурууны товч
        keys_hint = self.ui("home_keys_hint").format(left=home_left, right=home_right)
        keys_image = self.cache.render(self.font_tiny, keys_hint, CYAN)  # F ба J сануулга
        self.screen.blit(keys_image, keys_image.get_rect(center=(WIDTH // 2, 210)))

        if self.countdown_timer > 0.4:
            value = str(max(1, min(3, math.ceil(self.countdown_timer - 0.4))))  # 3, 2, 1
            color = self.mode_color()
        else:
            value = self.ui("go")  # эхлэх дохио
            color = GREEN
        number = self.cache.render(self.font_big, value, color)  # countdown number
        self.screen.blit(number, number.get_rect(center=(WIDTH // 2, 268)))

        tip_text = self.current_tip()  # хичээлийн эсвэл суудлын зөвлөгөө
        if tip_text:
            tip_image = self.cache.render(
                self.font_tiny, f"{self.ui('tip')}: {self.fit_text(self.font_tiny, tip_text, WIDTH - 120)}", YELLOW
            )
            self.screen.blit(tip_image, tip_image.get_rect(center=(WIDTH // 2, 330)))
        hint = self.cache.render(self.font_tiny, self.ui("countdown_skip"), MUTED)  # skip hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 362)))

    def draw_pause(self):  # pause дэлгэц
        # Pause үед тоглоомын ард dark overlay тавиад clickable buttons харуулна.
        self.draw_game()  # арын game
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # overlay
        overlay.fill((0, 0, 0, 150))  # dark layer
        self.screen.blit(overlay, (0, 0))  # overlay зурна
        text = self.cache.render(self.font_big, self.ui("paused"), YELLOW)  # pause title
        self.screen.blit(text, text.get_rect(center=(WIDTH // 2, 286)))  # title байрлуулна
        for index, (rect, _, label) in enumerate(self.pause_button_rects()):
            self.draw_action_button(rect, label, index == 0)  # button зурна
        hint = self.cache.render(self.font_tiny, self.ui("pause_shortcuts"), MUTED)  # shortcut hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 546)))  # hint байрлуулна

    def draw_game_over(self):  # result дэлгэц
        # Төгсгөлийн дэлгэц нь score, rank, weak area, restart/menu buttons харуулна.
        self.draw_background()  # background
        if self.is_training_mode():
            lesson = self.completed_lesson()  # хичээл эсвэл сул товчны дасгал
            title_text = self.ui("lesson_complete") if self.training_passed else self.ui("keep_practicing")
            title_color = GREEN if self.training_passed else ORANGE
        else:
            title_text = self.ui("mission_complete") if self.won else self.ui("game_over")
            title_color = GREEN if self.won else RED  # title өнгө
        if self.is_training_mode():
            # Сурагчийг дэмжсэн том гарчиг: тэнцсэн бол баяр хүргэж, тэнцээгүй бол урамшуулна.
            title_text = self.ui("great_job") if self.training_passed else self.ui("almost_there")
        title = self.cache.render(self.font_big, title_text, title_color)  # title render
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 92)))  # title байрлуулна

        if self.completed_is_boost():
            subtitle_text = f"{lesson['title']}: {lesson['focus']}"  # сул товчны дасгал
        elif self.is_training_mode():
            subtitle_text = (
                f"{self.ui('lesson')} {self.completed_training_index + 1}"
                f"/{len(TRAINING_LESSONS[self.language])} - {lesson['title']}"
            )  # дууссан хичээл
        else:
            subtitle_text = self.result_mode_text()  # challenge mode
        subtitle = self.cache.render(self.font_small, subtitle_text, MUTED)
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 136)))

        if self.is_training_mode():
            self.draw_stars_row(WIDTH // 2, 186, self.training_result_stars, 3, 22)  # том 3 од
            result_text = (
                self.ui("passed") if self.training_passed
                else self.ui("need_pass").format(value=self.training_pass_needed)
            )  # тэнцсэн эсвэл шаардлагатай хувь
            result_image = self.cache.render(self.font_small, result_text, GREEN if self.training_passed else ORANGE)
            self.screen.blit(result_image, result_image.get_rect(center=(WIDTH // 2, 232)))
            stats = [
                f"{self.ui('accuracy')}: {self.score.accuracy()}%",
                f"{self.ui('correct_letters')}: {self.score.correct}/{max(self.score.typed, 1)}",
                f"{self.ui('wpm')}: {self.score.wpm()}",
                f"{self.ui('best_combo')}: {self.score.best_combo}",
                f"{self.ui('mistakes')}: {self.score.mistakes}",
            ]  # training stats
            stats_top = 268  # stat эхлэх y
        else:
            stats = [
                f"{self.ui('rank')}: {self.result_rank()}",
                f"{self.ui('level_reached')}: {min(self.score.level, MAX_LEVEL)}/{MAX_LEVEL}",
                f"{self.ui('score')}: {self.score.score}",
                f"{self.ui('high_score')}: {self.score.highscore}",
                f"{self.ui('accuracy')}: {self.score.accuracy()}%",
                f"{self.ui('best_combo')}: {self.score.best_combo}",
                f"{self.ui('missed_letters')}: {self.score.mistakes}",
                f"{self.ui('cleared')}: {self.score.total_cleared}",
            ]  # challenge stats
            stats_top = 186  # stat эхлэх y
        for index, line in enumerate(stats):
            text = self.cache.render(self.font_small, line, WHITE)  # stat render
            self.screen.blit(text, text.get_rect(center=(WIDTH // 2, stats_top + index * 26)))  # stat байрлуулна

        if self.score.mistakes == 0:
            weak_line = self.ui("no_mistakes")  # алдаагүй бол урамшуулна
            weak_color = GREEN
        else:
            weak = self.weak_keys(4, letters_only=False)  # тухайн сурагчийн сул товчнууд
            if weak:
                keys_text = "  ".join(key_label(key, self.language).upper() for key in weak)
                weak_line = f"{self.ui('practice_keys')}: {keys_text}"  # яг ямар товч
            else:
                weak_line = f"{self.ui('practice_next')}: {self.score.weak_finger_area(self.language)}"  # хуруугаар
            weak_color = YELLOW
        weak_image = self.cache.render(self.font_small, self.fit_text(self.font_small, weak_line, WIDTH - 80), weak_color)
        self.screen.blit(weak_image, weak_image.get_rect(center=(WIDTH // 2, 442)))

        hands = self.uses_both_hands()  # хоёр гараар бичсэн эсэх
        if hands is None:
            hands_text, hands_color = self.ui("both_hands_unknown"), darken(MUTED, 0.95)
        elif hands:
            hands_text, hands_color = self.ui("both_hands_yes"), GREEN
        else:
            hands_text, hands_color = self.ui("both_hands_no"), ORANGE
        hands_image = self.cache.render(self.font_small, f"{self.ui('both_hands')}: {hands_text}", hands_color)
        self.screen.blit(hands_image, hands_image.get_rect(center=(WIDTH // 2, 468)))

        for index, (rect, _, label) in enumerate(self.game_over_button_rects()):
            self.draw_action_button(rect, label, index == 0)  # result button
        if self.is_training_mode() and self.training_passed and self.completed_training_index < len(TRAINING_LESSONS[self.language]) - 1:
            hint_text = self.ui("result_hint_next")
        else:
            hint_text = self.ui("result_hint_retry") if self.is_training_mode() else self.ui("result_hint_restart")
        hint = self.cache.render(self.font_tiny, hint_text, MUTED)  # shortcut hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 550)))  # hint байрлуулна

        if self.is_training_mode() and self.completed_runs:
            # Хичээлийг хэд дахин дасгалласныг харуулж, давтахыг зөвлөнө.
            unit = self.ui("times_one") if self.completed_runs == 1 else self.ui("times")
            runs_text = f"{self.ui('practiced')}: {self.completed_runs} {unit}"
            runs_color = GREEN if self.completed_runs >= RECOMMENDED_RUNS else MUTED
            runs_image = self.cache.render(self.font_tiny, runs_text, runs_color)
            self.screen.blit(runs_image, runs_image.get_rect(center=(WIDTH // 2, 570)))
            if self.completed_runs < RECOMMENDED_RUNS:
                advice = self.ui("repeat_advice").format(count=RECOMMENDED_RUNS)
                advice_image = self.cache.render(self.font_tiny, advice, YELLOW)
                self.screen.blit(advice_image, advice_image.get_rect(center=(WIDTH // 2, 588)))

        if self.break_due:
            # Мотор дадал нь урт нэг суултаас олон богино давтлагаар илүү сайн тогтдог.
            break_image = self.cache.render(self.font_small, self.ui("break_time"), CYAN)
            self.screen.blit(break_image, break_image.get_rect(center=(WIDTH // 2, 612)))
        else:
            tip_text = POSTURE_TIPS[self.language][self.tip_index % len(POSTURE_TIPS[self.language])]  # суух зөвлөгөө
            tip_image = self.cache.render(self.font_tiny, f"{self.ui('tip')}: {tip_text}", GREEN)
            self.screen.blit(tip_image, tip_image.get_rect(center=(WIDTH // 2, 612)))

        if self.is_training_mode():
            # Хичээлийн зураглал шиг жижиг od мөрөөр нийт явцыг сануулна.
            total = self.total_stars()  # нийт од
            progress_text = f"{self.ui('total_stars')}: {total}/{len(TRAINING_LESSONS[self.language]) * 3}"
            progress_image = self.cache.render(self.font_tiny, progress_text, YELLOW)
            self.screen.blit(progress_image, progress_image.get_rect(center=(WIDTH // 2, 636)))

    def draw(self):  # state-ээр зурна
        # Current state ямар байна, түүнд тохирох дэлгэцийг зурна.
        if self.state == "profile":
            self.draw_profile_screen()  # сурагч сонгох дэлгэц
        elif self.state == "rename":
            self.draw_rename_screen()  # нэр бичих дэлгэц
        elif self.state == "menu":
            self.draw_menu()  # menu screen
        elif self.state == "tutorial":
            self.draw_tutorial()  # tutorial screen
        elif self.state == "countdown":
            self.draw_countdown()  # 3-2-1 screen
        elif self.state == "playing":
            self.draw_game()  # тоглох screen
        elif self.state == "paused":
            self.draw_pause()  # pause overlay
        elif self.state == "game_over":
            self.draw_game_over()  # result screen
        pygame.display.flip()  # frame-ийг дэлгэцэнд гаргана

    def run(self):  # main loop
        # Үндсэн loop: frame time авах, input шалгах, update хийх, draw хийх.
        while True:
            dt = self.clock.tick(FPS) / 1000.0  # frame time секундээр
            self.handle_events()  # input шалгана
            self.update(dt)  # game state шинэчилнэ
            self.draw()  # дэлгэц зурна


def environment_report():  # компьютер тоглоомд бэлэн эсэхийг шалгана
    # Ангид тараахаас өмнө "python src/main.py --check" гэж ажиллуулж шалгана.
    lines = ["Neon Type Defender - environment check", "-" * 38]
    lines.append(f"Python      : {sys.version.split()[0]}")
    lines.append(f"pygame      : {pygame.version.ver}")
    lines.append(f"platform    : {sys.platform}")
    lines.append(f"switch key  : {layout_shortcut_text()}")

    pygame.font.init()  # font шалгахад хэрэгтэй
    path = find_font_path()  # ашиглах font
    try:
        font = pygame.font.Font(path, 20) if path else pygame.font.SysFont(None, 20)
        cyrillic = font_has_cyrillic(font)
    except (OSError, pygame.error):
        cyrillic = False
    lines.append(f"font        : {path or 'system default'}")
    lines.append(f"Cyrillic    : {'OK' if cyrillic else 'MISSING - Монгол хичээл дөрвөлжин болно'}")

    if FROZEN:
        where = "user folder (packaged build)"  # .exe нь өөрийн хажууд бичихгүй
    elif SAVE_DIR == PROJECT_DIR:
        where = "project folder"
    else:
        where = "user folder (project folder is not writable)"
    lines.append(f"save folder : {SAVE_DIR}")
    lines.append(f"              {where}")

    # Аль хэдийн ажиллаж байгаа mixer-ийг хаавал өмнө үүсгэсэн Sound объектууд
    # хүчингүй болж тоглоом хатуу унана. Тиймээс ажиллаж байвал зөвхөн уншиж хардана.
    if pygame.mixer.get_init():
        audio = True
    else:
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            audio = bool(pygame.mixer.get_init())
            pygame.mixer.quit()  # шалгахаас өмнөх төлөвт нь буцаана
        except (pygame.error, OSError):
            audio = False
    lines.append(f"sound       : {'OK' if audio else 'not available (тоглоом дуугүй ажиллана)'}")

    words = len(load_mongolian_words())  # Монгол үгийн сан
    lines.append(f"mn words    : {words}")
    lines.append("-" * 38)
    lines.append("OK - тоглох боломжтой" if cyrillic else "Анхаар: Кирилл дэмждэг font суулгана уу")
    return "\n".join(lines)


def print_report(text):  # шалгалтын тайланг аюулгүйгээр хэвлэнэ
    # Windows-ийн console нь ихэвчлэн cp1252 кодчлолтой тул Кирилл текст хэвлэхэд
    # UnicodeEncodeError өгдөг. Мөн PyInstaller-ийн --windowed build нь консольгүй
    # тул sys.stdout нь None байна. Хоёр тохиолдолд ч тоглоом унах ёсгүй.
    report_file = SAVE_DIR / "environment_check.txt"
    try:
        report_file.write_text(text + "\n", encoding="utf-8")  # үргэлж файлд үлдээнэ
    except OSError:
        report_file = None

    if sys.stdout is None:
        return report_file  # консольгүй build - зөвхөн файлд бичив
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Кирилл хэвлэх боломжтой болгоно
    except (AttributeError, OSError, ValueError):
        pass
    try:
        print(text)
        if report_file:
            print(f"\nSaved to: {report_file}")
    except (OSError, ValueError, UnicodeError):
        pass  # хэвлэж чадсангүй ч файл дээр байгаа
    return report_file


def main():  # entry point
    if "--check" in sys.argv:
        print_report(environment_report())  # зөвхөн шалгаад гарна
        return
    TypingGame().run()  # тоглоом ажиллуулна


if __name__ == "__main__":
    main()
