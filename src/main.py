# Neon Type Defender
# File: main.py
# Date: 2026-06-26
# Python: 3.10 or newer
# Tested with: Python 3.11.15
# Environment: Local Python interpreter with pygame
# Purpose: Typing game where the player destroys falling meteor words before they cross the Earth border.
# Input: Keyboard typing, mouse menu clicks, and words_mn.txt for Mongolian words.
# Output: Pygame game window, high score, and saved training progress.

import json  # JSON файлд ашиглана
import math  # өнцөг, arc тооцно
import random  # санамсаргүй сонголт
import sys  # program exit хийхэд
from pathlib import Path  # file path-д ашиглана

import pygame  # game window library


# *==================== ТОГЛООМЫН ҮНДСЭН ТОХИРГОО ====================*

WIDTH = 900  # цонхны өргөн
HEIGHT = 620  # цонхны өндөр
FPS = 60  # секундэд зурах frame
MAX_LEVEL = 5  # дуусах level

TOP_BAR = 82  # дээд panel өндөр
DANGER_LINE = 520  # амь хасах шугам
PLAYER_Y = 566  # ship-ийн y байрлал

PAUSE_KEY = pygame.K_SPACE  # pause товч
RESTART_TEXT_KEYS = {"r", "р", "к", "ж"}  # restart товчнууд
MENU_TEXT_KEYS = {"m", "м", "ь", "т"}  # menu товчнууд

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

BASE_DIR = Path(__file__).resolve().parent  # src path
PROJECT_DIR = BASE_DIR.parent  # project root
SAVE_FILE = PROJECT_DIR / "highscore.json"  # high score файл
PROGRESS_FILE = PROJECT_DIR / "progress.json"  # training progress файл
MN_WORDS_FILE = BASE_DIR / "words_mn.txt"  # Монгол үгс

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
        "menu_help_training": "ENTER: start   1/2: language   3/4/5: mode   UP/DOWN: lesson",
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
        "pause_game_hint": "SPACE: pause",
        "paused": "PAUSED",
        "continue": "Continue",
        "restart": "Restart",
        "main_menu": "Main menu",
        "quit": "Quit",
        "pause_shortcuts": "SPACE: continue   R: restart   M: menu",
        "lesson_complete": "LESSON COMPLETE",
        "keep_practicing": "KEEP PRACTICING",
        "mission_complete": "MISSION COMPLETE",
        "game_over": "GAME OVER",
        "result": "Result",
        "passed": "PASSED",
        "need_85": "85% needed to unlock the next lesson",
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
        "menu_help_training": "ENTER: эхлэх   1/2: хэл   3/4/5: горим   UP/DOWN: хичээл",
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
        "pause_game_hint": "ЗАЙ: түр зогсоох",
        "paused": "ТҮР ЗОГССОН",
        "continue": "Үргэлжлүүлэх",
        "restart": "Дахин эхлэх",
        "main_menu": "Үндсэн цэс",
        "quit": "Гарах",
        "pause_shortcuts": "ЗАЙ: үргэлжлүүлэх   R/Р: дахин эхлэх   M/М: цэс",
        "lesson_complete": "ХИЧЭЭЛ ДУУСЛАА",
        "keep_practicing": "ДАХИН ДАВТААРАЙ",
        "mission_complete": "ДААЛГАВАР БИЕЛЛЭЭ",
        "game_over": "ТОГЛОЛТ ДУУСЛАА",
        "result": "Үр дүн",
        "passed": "ТЭНЦСЭН",
        "need_85": "Дараагийн хичээлийг нээхэд 85% хэрэгтэй",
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

TRAINING_LESSONS = {  # хэл тус бүрийн шаталсан lesson
    "en": [
        {
            "id": "home", "title": "Home row", "focus": "A S D F | J K L ;",
            "goal": 8, "sentence": False,
            "items": ["asdf", "jkl;", "fdsa", ";lkj", "sad", "ask", "fall", "flask"],
        },
        {
            "id": "top", "title": "Top row + home row", "focus": "Q W E R T Y U I O P",
            "goal": 8, "sentence": False,
            "items": ["type", "write", "quiet", "power", "story", "ready", "proper", "steady"],
        },
        {
            "id": "bottom", "title": "Bottom row + learned keys", "focus": "Z X C V B N M",
            "goal": 8, "sentence": False,
            "items": ["zone", "exam", "move", "basic", "calm", "number", "mix", "value"],
        },
        {
            "id": "words", "title": "Balanced words", "focus": "All letter areas",
            "goal": 8, "sentence": False,
            "items": ["keyboard", "practice", "finger", "rhythm", "screen", "target", "lesson", "quick"],
        },
        {
            "id": "sentences", "title": "Sentences + punctuation", "focus": "Shift, space, punctuation",
            "goal": 5, "sentence": True,
            "items": [
                "Keep both hands on the home row.",
                "Type slowly, then build speed.",
                "Look at the screen, not the keys.",
                "Press space with your thumbs.",
                "Accuracy first; speed comes next.",
                "Stay calm, and keep a steady rhythm.",
            ],
        },
    ],
    "mn": [
        {
            "id": "home", "title": "Үндсэн мөр", "focus": "Й Ы Б Ө А | Х Р О Л Д",
            "goal": 8, "sentence": False,
            "items": ["йыбө", "ахро", "лдп", "өбый", "бол", "ор", "хол", "алх"],
        },
        {
            "id": "top", "title": "Дээд мөр + үндсэн мөр", "focus": "Ф Ц У Ж Э Н Г Ш Ү З",
            "goal": 8, "sentence": False,
            "items": ["үг", "хүн", "гар", "өнгө", "дэлгэц", "хуруу", "анхаарал", "дараалал"],
        },
        {
            "id": "bottom", "title": "Доод мөр + сурсан үсэг", "focus": "Я Ч Ё С М И Т Ь В Ю",
            "goal": 8, "sentence": False,
            "items": ["зөв", "бич", "мөр", "сур", "тайван", "чимээ", "хэмнэл", "оролдлого"],
        },
        {
            "id": "words", "title": "Тэнцвэртэй үгс", "focus": "Бүх үсгийн бүс",
            "goal": 8, "sentence": False,
            "items": ["дасгал", "товч", "шивэх", "байрлал", "суралцах", "анхаарал", "хичээл", "амжилт"],
        },
        {
            "id": "sentences", "title": "Өгүүлбэр ба тэмдэг", "focus": "Том үсэг, зай, цэг таслал",
            "goal": 5, "sentence": True,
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
        language: {"unlocked": 1, "best": {}}
        for language in TRAINING_LESSONS
    }


def load_progress():  # training progress уншина
    progress = default_progress()  # алдаа гарвал ашиглах утга
    try:
        with PROGRESS_FILE.open("r", encoding="utf-8") as file:
            saved = json.load(file)  # JSON уншина
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return progress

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
    return progress


def save_progress(progress):  # training progress хадгална
    try:
        with PROGRESS_FILE.open("w", encoding="utf-8") as file:
            json.dump(progress, file, ensure_ascii=False, indent=2)  # JSON бичнэ
    except OSError:
        return  # хадгалалтгүй байсан ч game зогсохгүй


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


def find_font_path():  # тохирох font хайна
    candidates = [  # боломжит font-ууд
        "arial",
        "arialunicode",
        "notosans",
        "dejavusans",
        "menlo",
    ]
    for name in candidates:  # font нэрсийг дарааллаар шалгана
        path = pygame.font.match_font(name)  # системээс хайна
        if path:
            return path  # эхний олдсон font-ийн path-ийг ашиглана
    return None


def clamp(value, low, high):  # утга хязгаарлана
    return max(low, min(high, value))  # min/max барина


def darken(color, amount=0.35):  # өнгө бараан болгоно
    return tuple(int(channel * amount) for channel in color)  # RGB багасгана


def ui_text(language, name):  # сонгосон хэлний UI text авна
    return UI_TEXT[language][name]  # English эсвэл Монгол утга


def key_text(event):  # keyboard text авна
    return getattr(event, "unicode", "").casefold()  # unicode text


def visible_spaces(text):  # sentence space-г өөрчлөхгүй
    return text  # space нь үгсийн зайгаар харагдана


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


def training_stars(accuracy):  # accuracy-гаар lesson star тооцно
    if accuracy < TRAINING_PASS_ACCURACY:
        return 0
    if accuracy < 90:
        return 1
    if accuracy < 97:
        return 2
    return 3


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
    def __init__(self, text, x, y, speed, drift=0, entry_speed=None, settle_y=None):  # унах үг үүсгэнэ
        self.text = text  # бүтэн үг
        self.remaining = text  # бичих үлдсэн хэсэг
        self.x = float(x)  # x байрлал
        self.y = float(y)  # y байрлал
        self.speed = float(speed)  # унах хурд
        self.drift = float(drift)  # хажуугийн хөдөлгөөн
        self.entry_speed = float(entry_speed or speed)  # эхэнд орох хурд
        self.settle_y = settle_y  # энэ y-ээс хойш хэвийн хурд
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
        current_speed = self.speed  # үндсэн хурд
        if self.settle_y is not None and self.y < self.settle_y:
            current_speed = self.entry_speed  # эхэндээ арай хурдан орж ирнэ
        self.y += current_speed * dt  # доош хөдөлгөнө
        self.x += self.drift * dt  # хажуу тийш хөдөлгөнө
        if self.x < 45 or self.x > WIDTH - 45:
            self.drift *= -1  # чиглэл буцаана
        self.hit_flash = max(0.0, self.hit_flash - dt)  # timer багасгана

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

    def draw(self, surface, font, cache, accent):  # үгийг зурна
        # Бичсэн хэсэг болон үлдсэн хэсгийг тусдаа өнгөөр харуулна.
        typed_count = len(self.text) - len(self.remaining)  # бичсэн тоо
        typed_text = visible_spaces(self.text[:typed_count])  # бичсэн хэсэг
        remaining_text = visible_spaces(self.remaining)  # үлдсэн хэсэг
        left = cache.render(font, typed_text, GREEN if self.locked else MUTED)  # бичсэн text
        right_color = YELLOW if self.locked else WHITE  # үлдсэн өнгө
        right = cache.render(font, remaining_text, right_color)  # үлдсэн text

        total_width = left.get_width() + right.get_width()  # нийт өргөн
        x0 = int(self.x - total_width / 2)  # эхлэх x
        y0 = int(self.y)  # y байрлал

        rect = pygame.Rect(x0 - 22, y0 - 7, total_width + 44, right.get_height() + 14)  # meteor body
        self.draw_meteor_piece(surface, rect, accent, self.locked, typed_count)  # word meteor
        if self.locked:
            box = pygame.Rect(x0 - 12, y0 - 7, total_width + 24, right.get_height() + 14)  # target box
            pygame.draw.rect(surface, (20, 42, 62), box, border_radius=6)  # box background
            pygame.draw.rect(surface, accent, box, 1, border_radius=6)  # box border

        if self.hit_flash > 0:
            pygame.draw.circle(surface, accent, (int(self.x), y0 + 12), int(24 * self.hit_flash), 1)  # hit circle
            for index in range(5):
                angle = index * math.tau / 5  # fragment angle
                dist = int(8 + 30 * self.hit_flash)  # fragment зай
                fx = int(rect.centerx + math.cos(angle) * dist)  # fragment x
                fy = int(rect.centery + math.sin(angle) * dist)  # fragment y
                pygame.draw.circle(surface, YELLOW if self.locked else accent, (fx, fy), 2)  # бутарсан хэлтэрхий

        surface.blit(left, (x0, y0))  # бичсэн хэсэг
        surface.blit(right, (x0 + left.get_width(), y0))  # үлдсэн хэсэг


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
        self.score += bonus * self.combo_multiplier()  # combo-той bonus нэмнэ
        self.words_cleared += 1  # progress нэмнэ
        self.total_cleared += 1  # total нэмнэ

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
        self.font_mid = self.make_font(26)  # үндсэн text
        self.font_small = self.make_font(18)  # жижиг text
        self.font_tiny = self.make_font(14)  # маш жижиг text

        self.state = "menu"  # current state
        self.menu_index = 0  # language index
        self.difficulty = "normal"  # default difficulty
        self.language = "en"  # эхний хэлний сонголтыг English гэж тавьсан
        self.practice_mode = "training"  # training, words эсвэл sentences
        self.word_bank = WordBank(ENGLISH_WORDS)  # default үгс
        self.score = ScoreKeeper()  # score object
        self.won = False  # ялсан эсэх

        self.progress = load_progress()  # хадгалсан training progress
        self.training_lesson_index = 0  # current lesson index
        self.training_passed = False  # lesson босго давсан эсэх
        self.training_result_stars = 0  # lesson-ийн star
        self.training_retry_queue = []  # алдсан target-ууд
        self.completed_training_index = 0  # result дээр харуулах lesson
        self.sync_training_lesson()  # unlocked lesson сонгоно

        self.words = []  # active үгс
        self.particles = []  # effect цэгүүд
        self.reward_stars = []  # дуусгасан үгийн star effect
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

    def select_language(self, language):  # menu-ийн хэл сонгоно
        self.language = language  # current хэл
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
        self.target = None  # target reset
        self.spawn_timer = 0.0  # spawn reset
        self.flash_timer = 0.0  # flash reset
        self.flash_color = RED  # flash reset
        self.countdown_timer = 3.4  # 3, 2, 1, эхэл
        self.coach_message = ""  # coach text reset
        self.coach_color = WHITE  # coach color reset
        self.coach_timer = 0.0  # coach timer reset
        self.shot_timer = 0.0  # laser reset
        self.shot_end = (WIDTH // 2, TOP_BAR)  # laser reset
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

    def current_training_lesson(self):  # current lesson data
        lessons = TRAINING_LESSONS[self.language]  # хэлний lesson-үүд
        index = max(0, min(self.training_lesson_index, len(lessons) - 1))
        return lessons[index]

    def sync_training_lesson(self):  # unlocked lesson-ийг current болгоно
        unlocked = self.progress[self.language]["unlocked"]  # 1-based дугаар
        self.training_lesson_index = max(0, min(unlocked - 1, len(TRAINING_LESSONS[self.language]) - 1))

    def set_training_lesson(self, index):  # нээгдсэн lesson сонгоно
        unlocked = self.progress[self.language]["unlocked"]  # нээгдсэн тоо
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

    def uses_exact_text(self):  # том үсэг, тэмдэг ялгах эсэх
        return self.is_sentence_mode() or self.is_training_mode()

    def uses_centered_text(self):  # нэг мөрөөр төвд унах mode
        return self.is_sentence_mode() or self.is_training_mode()

    def mode_color(self):  # mode өнгө
        if self.is_training_mode():
            return GREEN  # training тогтмол ногоон accent
        return self.difficulty_setting()["accent"]  # accent өнгө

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
        width, _ = self.font_mid.size(text)  # text өргөн
        margin = max(55, width // 2 + 20)  # захын зай
        centered = self.uses_centered_text()  # нэг мөрөөр унах эсэх
        x = WIDTH // 2 if centered else random.randint(margin, WIDTH - margin)  # x сонгоно
        if start_visible:
            y = TOP_BAR + 16  # countdown-ийн дараах эхний target шууд харагдана
        else:
            y = TOP_BAR - self.font_mid.get_height() - 12 if centered else random.randint(-70, -24)  # эхлэх y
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
        self.training_passed = accuracy >= TRAINING_PASS_ACCURACY  # pass шалгана
        self.training_result_stars = training_stars(accuracy)  # star тооцно

        language_progress = self.progress[self.language]  # хэлний progress
        old_best = language_progress["best"].get(lesson["id"], {})  # өмнөх record
        language_progress["best"][lesson["id"]] = {
            "accuracy": max(int(old_best.get("accuracy", 0)), accuracy),
            "wpm": max(int(old_best.get("wpm", 0)), self.score.wpm()),
            "stars": max(int(old_best.get("stars", 0)), self.training_result_stars),
        }  # best утгуудыг хадгална
        if self.training_passed:
            next_number = min(self.training_lesson_index + 2, len(TRAINING_LESSONS[self.language]))
            language_progress["unlocked"] = max(language_progress["unlocked"], next_number)
        save_progress(self.progress)  # progress JSON шинэчилнэ
        self.finish_game(self.training_passed)  # training result screen

    def finish_game(self, won=False):  # тоглоом дуусгана
        # Тоглоом дуусах үед result screen рүү шилжиж high score хадгална.
        self.won = won  # result төрөл
        self.state = "game_over"  # result screen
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

    def result_mode_text(self):  # mode text
        language = self.ui(f"language_{self.language}")  # хэлний нэр
        if self.is_training_mode():
            lesson = TRAINING_LESSONS[self.language][self.completed_training_index]
            return f"{language} {self.ui('training')} / {lesson['title']}"
        practice = self.ui("sentences") if self.is_sentence_mode() else self.ui("words")
        difficulty = self.ui(self.difficulty)  # difficulty
        return f"{language} {practice} / {difficulty}"

    def menu_button_rects(self):  # хэлний button rect
        left = WIDTH // 2 - 220  # хоёр товчийг голлуулна
        return [
            (pygame.Rect(left + index * 240, 270, 200, 46), mode)
            for index, (_, mode) in enumerate(LANGUAGE_CHOICES)
        ]  # language buttons

    def practice_button_rects(self):  # practice button rect
        left = WIDTH // 2 - 270  # гурван товчийг голлуулна
        return [
            (pygame.Rect(left + index * 185, 190, 170, 50), mode)
            for index, (_, mode) in enumerate(PRACTICE_CHOICES)
        ]  # practice buttons

    def training_lesson_rect(self):  # menu lesson card
        return pygame.Rect(WIDTH // 2 - 252, 367, 504, 50)

    def training_lesson_button_rects(self):  # lesson number button-ууд
        width = 44  # нэг button-ийн өргөн
        gap = 10  # button хоорондын зай
        count = len(TRAINING_LESSONS[self.language])  # нийт lesson
        row_width = count * width + (count - 1) * gap  # мөрийн өргөн
        left = WIDTH // 2 - row_width // 2  # мөрийг голлуулна
        return [
            (pygame.Rect(left + index * (width + gap), 333, width, 26), index)
            for index in range(count)
        ]

    def difficulty_button_rects(self):  # difficulty button rect
        labels = ["easy", "normal", "hard"]
        return [
            (pygame.Rect(198 + index * 170, 350, 155, 40), key)
            for index, key in enumerate(labels)
        ]  # difficulty buttons

    def start_button_rects(self):  # start button rect
        return [
            (pygame.Rect(WIDTH // 2 - 150, 430, 300, 52), "start", self.ui("start").upper()),
        ]  # start button

    def tutorial_button_rects(self):  # tutorial button rect
        return [
            (pygame.Rect(WIDTH // 2 - 105, 490, 210, 28), "tutorial", self.ui("tutorial_button")),
        ]  # menu tutorial button

    def back_button_rects(self):  # back button rect
        return [
            (pygame.Rect(WIDTH // 2 - 85, 548, 170, 38), "menu", self.ui("back")),
        ]  # буцах button

    def handle_menu_mouse(self, event):  # menu mouse event
        # Hover highlight, click нь сонголтыг батална.
        if event.type == pygame.MOUSEMOTION:
            return  # hover нь сонголт солихгүй
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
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
        # Keyboard-оор хэл, difficulty, tutorial, start сонгох хэсэг.
        if event.key == pygame.K_LEFT:
            self.menu_index = (self.menu_index - 1) % len(LANGUAGE_CHOICES)  # зүүн тийш сонгоно
            self.select_language(LANGUAGE_CHOICES[self.menu_index][1])  # хэл солино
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
            self.set_training_lesson(self.training_lesson_index - 1)  # өмнөх lesson
        elif event.key == pygame.K_DOWN and self.is_training_mode():
            self.set_training_lesson(self.training_lesson_index + 1)  # дараагийн unlocked lesson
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
            if word.first_letter_matches(letter, self.uses_exact_text())
        ]  # таарах үгс
        if not matches:
            return None
        return max(matches, key=lambda word: word.y)  # хамгийн ойр үг

    def handle_play_key(self, event):  # тоглох үеийн key
        # Тоглох үед бүх keyboard input энд орж target, score, effect-ийг шинэчилнэ.
        if event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()
        if event.key == PAUSE_KEY:
            if not (self.target and self.target.remaining.startswith(" ")):
                self.state = "paused"  # pause болно
                return

        letter = event.unicode if self.uses_exact_text() else event.unicode.casefold()  # unicode үсэг
        allowed_marks = " .,!?;:-"  # sentence punctuation
        if len(letter) != 1:
            return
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
        if not self.target or not self.target.type_letter(letter, self.uses_exact_text()):
            self.score.add_mistake()  # алдаа нэмнэ
            self.score.add_finger_mistake(expected_letter, self.language)  # finger area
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
            self.score.finish_word(self.target)  # үг дуусгана
            self.burst(self.target.x, self.target.y + 10, 16)  # дэлбэрэлт
            self.reward_burst(self.target.x, self.target.y + 6)  # star reward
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
            (pygame.Rect(left, 318, 260, 36), "continue", self.ui("continue")),
            (pygame.Rect(left, 364, 260, 36), "restart", self.ui("restart")),
            (pygame.Rect(left, 410, 260, 36), "menu", self.ui("main_menu")),
            (pygame.Rect(left, 456, 260, 36), "quit", self.ui("quit")),
        ]

    def game_over_button_rects(self):  # result button rect
        y = 438  # button y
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

            # Keyboard input-ийг current state-ээр нь тус тусад нь боловсруулна.
            if self.state == "menu":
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
                    pygame.quit()
                    sys.exit()
            elif self.state == "paused":
                text = key_text(event)  # pause shortcut-ийн text
                if event.key == PAUSE_KEY:
                    self.run_action("continue")  # Space дахин дарвал үргэлжилнэ
                elif event.key == pygame.K_r or text in RESTART_TEXT_KEYS:
                    self.run_action("restart")  # restart shortcut
                elif event.key == pygame.K_m or text in MENU_TEXT_KEYS:
                    self.run_action("menu")  # menu shortcut
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            elif self.state == "game_over":
                self.handle_game_over_key(event)  # result key

    def update(self, dt):  # game update
        # Frame бүр дээр timer, particle, үгний хөдөлгөөн шинэчлэгдэнэ.
        self.flash_timer = max(0.0, self.flash_timer - dt)  # flash timer
        self.level_message = max(0.0, self.level_message - dt)  # level timer
        self.shot_timer = max(0.0, self.shot_timer - dt)  # laser timer
        self.coach_timer = max(0.0, self.coach_timer - dt)  # coach timer

        for particle in self.particles:
            particle.update(dt)  # particle update
        self.particles = [particle for particle in self.particles if particle.life > 0]  # expired устгана
        for star in self.reward_stars:
            star.update(dt)  # reward star update
        self.reward_stars = [star for star in self.reward_stars if star.life > 0]  # star устгана

        if self.state == "countdown":
            self.countdown_timer = max(0.0, self.countdown_timer - dt)  # 3-2-1 timer
            if self.countdown_timer <= 0:
                self.state = "playing"  # active game эхэлнэ
                self.spawn_word(start_visible=True)  # эхний target шууд харагдана
            return

        if self.state != "playing":
            return

        self.score.update_time(dt)  # pause оруулахгүй active time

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
                self.show_coach(self.ui("coach_miss"), self.flash_color, 2.0)  # дараагийн target hint
                self.spawn_timer = 0.0  # дараагийн target-ийн delay
                if not self.is_training_mode() and self.score.lives <= 0:
                    self.finish_game(False)  # game over
                    break

    # *==================== ДЭЛГЭЦ ДЭЭР ЗУРАХ ХЭСЭГ ====================*

    def draw_background(self):  # background зурна
        accent = self.mode_color()  # accent өнгө
        self.screen.fill(BLACK)  # дэлгэц цэвэрлэнэ

        for star in self.stars:
            x, y, size = star
            pygame.draw.circle(self.screen, darken(accent, 0.55), (x, y), size)  # од зурна

        for y in range(TOP_BAR, HEIGHT, 36):
            color = darken(accent, 0.17) if y % 72 else darken(accent, 0.26)  # grid өнгө
            pygame.draw.line(self.screen, color, (0, y), (WIDTH, y))  # хэвтээ line
        for x in range(0, WIDTH, 48):
            pygame.draw.line(self.screen, darken(accent, 0.18), (x, TOP_BAR), (WIDTH // 2, HEIGHT))  # perspective line

        earth_rect = pygame.Rect(-120, DANGER_LINE - 32, WIDTH + 240, 180)  # earth arc rect
        pygame.draw.arc(self.screen, darken(GREEN, 0.55), earth_rect, math.pi, math.tau, 4)  # earth arc
        pygame.draw.line(self.screen, accent, (0, DANGER_LINE), (WIDTH, DANGER_LINE), 2)  # border line
        for x in range(20, WIDTH, 70):
            pygame.draw.line(self.screen, darken(GREEN, 0.6), (x, DANGER_LINE + 5), (x + 28, DANGER_LINE + 5), 1)  # border detail
        danger = self.cache.render(self.font_tiny, self.ui("earth_border"), accent)  # label render
        label_y = DANGER_LINE - danger.get_height() - 7  # progress text-ээс тусад нь шугамын дээр байрлуулна
        self.screen.blit(danger, (WIDTH - danger.get_width() - 18, label_y))  # label байрлуулна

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

    def draw_menu(self):  # menu зурна
        # Эхлэх дэлгэц: хэл, difficulty, tutorial сонголтуудыг харуулна.
        self.draw_background()  # background
        accent = self.mode_color()  # accent өнгө
        title = self.cache.render(self.font_big, self.ui("game_title"), accent)  # title render
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 98)))  # title байрлуулна

        subtitle_name = "subtitle_training" if self.is_training_mode() else "subtitle_challenge"
        subtitle_text = self.ui(subtitle_name)  # mode-д тохирох тайлбар
        subtitle = self.cache.render(self.font_small, subtitle_text, MUTED)  # subtitle
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 145)))  # subtitle байрлуулна

        # Language buttons: hover нь зөвхөн харагдах байдлыг өөрчилнө.
        mouse = pygame.mouse.get_pos()  # mouse байрлал
        lang_label = self.cache.render(self.font_tiny, self.ui("language"), MUTED)  # language label
        self.screen.blit(lang_label, lang_label.get_rect(center=(WIDTH // 2, 256)))  # label байрлуулна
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
        self.screen.blit(practice_label, practice_label.get_rect(center=(WIDTH // 2, 176)))  # label байрлуулна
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
            # Training сонгосон үед difficulty-ийн оронд lesson selector харуулна.
            lesson = self.current_training_lesson()  # menu lesson
            lesson_number = self.training_lesson_index + 1  # 1-based дугаар
            lessons = TRAINING_LESSONS[self.language]  # бүх lesson
            unlocked = self.progress[self.language]["unlocked"]  # unlocked тоо
            selector_text = f"{self.ui('choose_lesson')}: {unlocked}/{len(lessons)} {self.ui('unlocked')}"
            selector = self.cache.render(self.font_tiny, selector_text, MUTED)  # selector label
            self.screen.blit(selector, selector.get_rect(center=(WIDTH // 2, 325)))
            for rect, lesson_index in self.training_lesson_button_rects():
                hovered = rect.collidepoint(mouse)  # hover
                selected = lesson_index == self.training_lesson_index  # current lesson
                locked = lesson_index >= unlocked  # нээгдээгүй lesson
                fill = (18, 58, 78) if selected else (14, 24, 38)  # button fill
                border = GREEN if selected or (hovered and not locked) else darken(MUTED, 0.55)
                color = WHITE if selected else MUTED if not locked else darken(MUTED, 0.55)
                pygame.draw.rect(self.screen, fill, rect, border_radius=6)  # lesson fill
                pygame.draw.rect(self.screen, border, rect, 2 if selected else 1, border_radius=6)  # border
                number = self.cache.render(self.font_tiny, str(lesson_index + 1), color)  # lesson дугаар
                self.screen.blit(number, number.get_rect(center=rect.center))
            card = self.training_lesson_rect()  # lesson card
            pygame.draw.rect(self.screen, (14, 32, 42), card, border_radius=7)  # card fill
            pygame.draw.rect(self.screen, GREEN, card, 2, border_radius=7)  # card border
            title_text = f"{self.ui('lesson').upper()} {lesson_number}/{len(TRAINING_LESSONS[self.language])}   {lesson['title']}"
            title = self.cache.render(self.font_small, title_text, WHITE)  # lesson title
            self.screen.blit(title, title.get_rect(center=(card.centerx, card.y + 18)))
            best = self.progress[self.language]["best"].get(lesson["id"], {})  # best record
            best_text = f"{self.ui('focus')}: {lesson['focus']}"
            if best:
                best_text += f"   {self.ui('best')}: {best.get('accuracy', 0)}% / {best.get('stars', 0)} {self.ui('stars')}"
            detail = self.cache.render(self.font_tiny, best_text, MUTED)  # focus ба record
            self.screen.blit(detail, detail.get_rect(center=(card.centerx, card.y + 39)))
        else:
            # Challenge үед Easy/Normal/Hard сонголтыг харуулна.
            diff_label = self.cache.render(self.font_tiny, self.ui("difficulty"), MUTED)  # difficulty label
            self.screen.blit(diff_label, diff_label.get_rect(center=(WIDTH // 2, 336)))  # label байрлуулна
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

        help_name = "menu_help_training" if self.is_training_mode() else "menu_help_challenge"
        help_text = self.cache.render(self.font_tiny, self.ui(help_name), MUTED)  # shortcut help
        self.screen.blit(help_text, help_text.get_rect(center=(WIDTH // 2, 550)))  # help байрлуулна

        for rect, _, label in self.start_button_rects():
            self.draw_action_button(rect, label, True)  # start button

        for rect, _, label in self.tutorial_button_rects():
            self.draw_action_button(rect, f"T  {label}")  # tutorial button

    def draw_tutorial(self):  # tutorial зурна
        # Tutorial screen нь keyboard area-г өнгөөр ялгаж, хурууны байрлалыг заана.
        self.draw_background()  # background
        accent = self.mode_color()  # accent
        title = self.cache.render(self.font_big, self.ui("tutorial_title"), accent)  # title
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 110)))  # title байрлуулна

        intro = self.cache.render(self.font_small, self.ui("tutorial_intro"), WHITE)  # intro
        self.screen.blit(intro, intro.get_rect(center=(WIDTH // 2, 155)))  # intro байрлуулна

        # MacBook-ийн бүх printable typing key-г physical мөрөөр нь байрлуулна.
        finger_colors = FINGER_COLORS  # finger colors
        finger_rows = [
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
        ]  # мөр бүрийн physical finger area
        if self.language == "mn":
            rows = [
                (["=", "№", "-", '"', "₮", ":", ".", "_", ",", "%", "?", "Е", "Щ"], 174, 0),
                (list("ФЦУЖЭНГШҮЗКЪ") + ["¥"], 213, 3),
                (list("ЙЫБӨАХРОЛДП"), 252, 12),
                (list("ЯЧЁСМИТЬВЮ"), 291, 25),
            ]
            home_keys = ("Ө", "Р")  # F/J physical keys
        else:
            rows = [
                (["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "="], 174, 0),
                (list("QWERTYUIOP") + ["[", "]", "\\"], 213, 3),
                (list("ASDFGHJKL") + [";", "'"], 252, 12),
                (list("ZXCVBNM") + [",", ".", "/"], 291, 25),
            ]
            home_keys = ("F", "J")
        key_w = 36  # key өргөн
        key_h = 31  # key өндөр
        gap = 5  # key зай
        for (row_keys, y, offset), row_fingers in zip(rows, finger_rows):
            row_width = len(row_keys) * key_w + (len(row_keys) - 1) * gap  # тухайн мөрийн өргөн
            row_x = WIDTH // 2 - row_width // 2 + offset  # мөрийг тусад нь голлуулна
            for index, key in enumerate(row_keys):
                area = row_fingers[index]  # physical finger area
                color = finger_colors[area]  # key color
                x = row_x + index * (key_w + gap)  # key x
                rect = pygame.Rect(x, y, key_w, key_h)  # key rect
                pygame.draw.rect(self.screen, darken(color, 0.22), rect, border_radius=6)  # key fill
                pygame.draw.rect(self.screen, color, rect, 2, border_radius=6)  # key border
                text = self.cache.render(self.font_small, key, WHITE)  # key text
                self.screen.blit(text, text.get_rect(center=rect.center))  # key байрлуулна
                if key in home_keys:
                    pygame.draw.circle(self.screen, color, (rect.centerx, rect.bottom - 6), 2)  # home dot

        # Space товчийг эрхий хуруунуудын хэсэг гэж тусад нь харуулна.
        space = pygame.Rect(WIDTH // 2 - 115, 332, 230, 28)  # space rect
        pygame.draw.rect(self.screen, darken(YELLOW, 0.22), space, border_radius=7)  # space fill
        pygame.draw.rect(self.screen, YELLOW, space, 2, border_radius=7)  # space border
        space_text = self.cache.render(self.font_small, self.ui("space_thumbs"), WHITE)  # space text
        self.screen.blit(space_text, space_text.get_rect(center=space.center))  # text байрлуулна

        # Доорх legend нь өнгө бүр ямар хуруунд хамаарахыг тайлбарлана.
        left_hand = self.cache.render(self.font_small, self.ui("left_hand"), GREEN)  # left title
        right_hand = self.cache.render(self.font_small, self.ui("right_hand"), CYAN)  # right title
        self.screen.blit(left_hand, (138, 382))  # left байрлуулна
        self.screen.blit(right_hand, (625, 382))  # right байрлуулна

        display_keys = MN_FINGER_KEYS if self.language == "mn" else FINGER_KEYS  # legend үсгүүд
        guides = [
            (self.ui("pinky"), display_keys["Left pinky"], finger_colors["Left pinky"], 138, 415),
            (self.ui("ring"), display_keys["Left ring"], finger_colors["Left ring"], 138, 438),
            (self.ui("middle"), display_keys["Left middle"], finger_colors["Left middle"], 138, 461),
            (self.ui("index"), display_keys["Left index"], finger_colors["Left index"], 138, 484),
            (self.ui("index"), display_keys["Right index"], finger_colors["Right index"], 625, 415),
            (self.ui("middle"), display_keys["Right middle"], finger_colors["Right middle"], 625, 438),
            (self.ui("ring"), display_keys["Right ring"], finger_colors["Right ring"], 625, 461),
            (self.ui("pinky"), display_keys["Right pinky"], finger_colors["Right pinky"], 625, 484),
        ]  # finger guides
        for name, keys, color, x, y in guides:
            pygame.draw.circle(self.screen, color, (x - 13, y + 8), 5)  # color dot
            text = self.cache.render(self.font_tiny, f"{name}: {keys}", WHITE)  # guide text
            self.screen.blit(text, (x, y))  # guide байрлуулна

        hint = self.cache.render(self.font_tiny, self.ui("tutorial_back_hint"), MUTED)  # hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 508)))  # hint байрлуулна
        for rect, _, label in self.back_button_rects():
            self.draw_action_button(rect, label, True)  # back button

    def draw_hud(self):  # HUD зурна
        # Дээд HUD нь гол хэмжүүрүүдийг харуулна.
        accent = self.mode_color()  # HUD accent
        pygame.draw.rect(self.screen, PANEL, (0, 0, WIDTH, TOP_BAR))  # top panel
        pygame.draw.line(self.screen, accent, (0, TOP_BAR - 2), (WIDTH, TOP_BAR - 2), 2)  # салгах line

        if self.is_training_mode():
            mode = self.ui("training_short")
            level_label = self.ui("lesson").upper()
            level_value = f"{self.training_lesson_index + 1:02d}"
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
        combo_value = f"{self.score.combo} x{self.score.combo_multiplier()}"  # combo ба multiplier
        self.draw_label_value(pygame.Rect(424, 11, 92, 55), self.ui("combo").upper(), combo_value, PINK)  # combo
        self.draw_label_value(pygame.Rect(526, 11, 84, 55), self.ui("wpm").upper(), str(self.score.wpm()), PURPLE)  # typing speed
        self.draw_label_value(pygame.Rect(620, 11, 86, 55), self.ui("accuracy_short").upper(), f"{self.score.accuracy()}%", ORANGE)  # accuracy
        self.draw_label_value(pygame.Rect(716, 11, 116, 55), self.ui("mode").upper(), mode, accent)  # mode

    def draw_status_panel(self):  # доод panel зурна
        # Доод panel нь current target, level progress, mission progress харуулна.
        accent = self.mode_color()  # accent
        rect = pygame.Rect(18, HEIGHT - 82, 260, 56)  # target panel
        pygame.draw.rect(self.screen, (12, 18, 34), rect, border_radius=7)  # panel fill
        pygame.draw.rect(self.screen, accent, rect, 1, border_radius=7)  # panel border

        label = self.cache.render(self.font_tiny, self.ui("current_target"), MUTED)  # label render
        self.screen.blit(label, (rect.x + 12, rect.y + 8))  # label байрлуулна
        if self.target:
            if self.is_training_mode() and self.target.remaining:
                next_letter = self.target.remaining[0]  # дараагийн key
                finger = finger_for_letter(next_letter, self.language)  # internal finger area
                finger_name = self.ui(FINGER_TEXT_KEYS[finger]) if finger else self.ui("unknown_area")
                value = f"{key_label(next_letter, self.language)}  |  {finger_name}"
                color = FINGER_COLORS.get(finger, YELLOW)  # finger өнгө
            elif self.is_sentence_mode() and self.target.remaining:
                next_label = key_label(self.target.remaining[0], self.language)  # товчны нэр
                value = f"{self.ui('next_key')}: {next_label}"  # дарах дараагийн товч
                color = YELLOW  # target өнгө
            else:
                value = self.target.remaining or self.target.text  # үлдсэн text
                color = YELLOW  # target өнгө
        else:
            value = self.ui("get_ready") if self.is_training_mode() else self.ui("type_first_letter")
            color = WHITE  # энгийн өнгө
        if len(value) > 24:
            value = value[:24] + "..."  # урт өгүүлбэрийг богино харуулна
        target_font = self.font_tiny if self.is_sentence_mode() or self.is_training_mode() else self.font_small  # font сонгоно
        target = self.cache.render(target_font, value, color)  # target render
        self.screen.blit(target, (rect.x + 12, rect.y + 29))  # target байрлуулна

        needed = self.training_goal() if self.is_training_mode() else max(self.score.needed_words_for_level(), 1)  # goal
        cleared_count = self.score.total_cleared if self.is_training_mode() else self.score.words_cleared
        progress = clamp(cleared_count / needed, 0.0, 1.0)  # progress
        bar = pygame.Rect(WIDTH - 300, HEIGHT - 65, 260, 16)  # progress bar
        if self.is_training_mode():
            unit = self.ui("targets")
        elif self.is_sentence_mode():
            unit = self.ui("sentences").lower()
        else:
            unit = self.ui("words").lower()

        pygame.draw.rect(self.screen, (22, 28, 46), bar, border_radius=8)  # bar background
        pygame.draw.rect(self.screen, accent, (bar.x, bar.y, int(bar.width * progress), bar.height), border_radius=8)  # bar fill
        pygame.draw.rect(self.screen, MUTED, bar, 1, border_radius=8)  # bar border

        if self.is_training_mode():
            line = f"{self.ui('lesson_progress')}: {cleared_count}/{needed} {unit}"
        elif self.score.level >= MAX_LEVEL:
            line = f"{self.ui('final_level')}: {self.score.words_cleared}/{needed} {unit}"  # final progress
        else:
            line = f"{self.ui('next_level')}: {self.score.words_cleared}/{needed} {unit}"  # next progress
        text = self.cache.render(self.font_tiny, line, WHITE)  # progress text-ийг render хийнэ
        self.screen.blit(text, (bar.x, bar.y - 22))  # progress text

        if self.is_training_mode():
            lesson = self.current_training_lesson()
            info = f"{self.ui('lesson')} {self.training_lesson_index + 1}/{len(TRAINING_LESSONS[self.language])}: {lesson['title']}"
        else:
            info = f"{self.ui('mission')}: {min(self.score.level, MAX_LEVEL)}/{MAX_LEVEL}   {self.ui('cleared')}: {self.score.total_cleared}"
        cleared = self.cache.render(self.font_tiny, info, MUTED)  # mission/lesson text
        self.screen.blit(cleared, (bar.x, bar.y + 24))  # total text

        pause_hint = self.cache.render(self.font_tiny, self.ui("pause_game_hint"), MUTED)  # pause hint
        self.screen.blit(pause_hint, (WIDTH - pause_hint.get_width() - 18, HEIGHT - 26))  # hint байрлуулна

    def draw_ship(self):  # spaceship зурна
        # Player ship нь дэлхийн border-ийг хамгаалж байгаа төв объект.
        accent = self.mode_color()  # ship accent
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
            (center_x, PLAYER_Y + 34),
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
        pygame.draw.arc(self.screen, darken(accent, 0.65), (center_x - 55, PLAYER_Y - 45, 110, 70), math.pi, math.tau, 1)  # shield

    def draw_laser(self):  # laser зурна
        # Зөв үсэг дарахад ship-ээс target руу богино laser line татна.
        if self.shot_timer <= 0:
            return
        accent = self.mode_color()  # laser өнгө
        start = (WIDTH // 2, PLAYER_Y - 24)  # эхлэх цэг
        fade = clamp(self.shot_timer / 0.12, 0.0, 1.0)  # fade
        width = 1 + int(3 * fade)  # line өргөн
        pygame.draw.line(self.screen, accent, start, self.shot_end, width)  # laser line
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

        for word in self.words:
            word.draw(self.screen, self.font_mid, self.cache, self.mode_color())  # active үг
        self.draw_laser()  # laser effect
        for particle in self.particles:
            particle.draw(self.screen)  # particles
        for star in self.reward_stars:
            star.draw(self.screen)  # reward stars

        self.draw_hud()  # HUD үгний дээрээс харагдана
        self.draw_status_panel()  # status panel
        self.draw_coach_message()  # typing feedback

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

    def draw_countdown(self):  # тоглолтын өмнөх 3-2-1 дэлгэц
        self.draw_game()  # HUD болон сонгосон mode-ийг ард нь харуулна
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # dark overlay
        overlay.fill((0, 0, 0, 150))  # target эхлэхээс өмнө анхаарал төвлөрүүлнэ
        self.screen.blit(overlay, (0, 0))

        title = self.cache.render(self.font_mid, self.ui("get_ready_title"), WHITE)  # ready title
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 255)))
        if self.countdown_timer > 0.4:
            value = str(max(1, min(3, math.ceil(self.countdown_timer - 0.4))))  # 3, 2, 1
            color = self.mode_color()
        else:
            value = self.ui("go")  # эхлэх дохио
            color = GREEN
        number = self.cache.render(self.font_big, value, color)  # countdown number
        self.screen.blit(number, number.get_rect(center=(WIDTH // 2, 325)))
        hint = self.cache.render(self.font_tiny, self.ui("countdown_skip"), MUTED)  # skip hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 385)))

    def draw_pause(self):  # pause дэлгэц
        # Pause үед тоглоомын ард dark overlay тавиад clickable buttons харуулна.
        self.draw_game()  # арын game
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # overlay
        overlay.fill((0, 0, 0, 150))  # dark layer
        self.screen.blit(overlay, (0, 0))  # overlay зурна
        text = self.cache.render(self.font_big, self.ui("paused"), YELLOW)  # pause title
        self.screen.blit(text, text.get_rect(center=(WIDTH // 2, 275)))  # title байрлуулна
        for index, (rect, _, label) in enumerate(self.pause_button_rects()):
            self.draw_action_button(rect, label, index == 0)  # button зурна
        hint = self.cache.render(self.font_tiny, self.ui("pause_shortcuts"), MUTED)  # shortcut hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 512)))  # hint байрлуулна

    def draw_game_over(self):  # result дэлгэц
        # Төгсгөлийн дэлгэц нь score, rank, weak area, restart/menu buttons харуулна.
        self.draw_background()  # background
        if self.is_training_mode():
            lesson = TRAINING_LESSONS[self.language][self.completed_training_index]
            title_text = self.ui("lesson_complete") if self.training_passed else self.ui("keep_practicing")
            title_color = GREEN if self.training_passed else ORANGE
        else:
            title_text = self.ui("mission_complete") if self.won else self.ui("game_over")
            title_color = GREEN if self.won else RED  # title өнгө
        title = self.cache.render(self.font_big, title_text, title_color)  # title render
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 145)))  # title байрлуулна

        if self.is_training_mode():
            star_bar = " ".join("[*]" if index < self.training_result_stars else "[-]" for index in range(3))
            result_text = self.ui("passed") if self.training_passed else self.ui("need_85")
            stats = [
                f"{self.ui('mode')}: {self.result_mode_text()}",
                f"{self.ui('lesson')}: {self.completed_training_index + 1}/{len(TRAINING_LESSONS[self.language])} - {lesson['title']}",
                f"{self.ui('result')}: {result_text}",
                f"{self.ui('stars').capitalize()}: {star_bar}  ({self.training_result_stars}/3)",
                f"{self.ui('accuracy')}: {self.score.accuracy()}%",
                f"{self.ui('wpm')}: {self.score.wpm()}",
                f"{self.ui('best_combo')}: {self.score.best_combo}",
                f"{self.ui('weak_area')}: {self.score.weak_finger_area(self.language)}",
                f"{self.ui('mistakes')}: {self.score.mistakes}",
            ]
        else:
            stats = [
                f"{self.ui('mode')}: {self.result_mode_text()}",
                f"{self.ui('rank')}: {self.result_rank()}",
                f"{self.ui('weak_area')}: {self.score.weak_finger_area(self.language)}",
                f"{self.ui('level_reached')}: {min(self.score.level, MAX_LEVEL)}/{MAX_LEVEL}",
                f"{self.ui('score')}: {self.score.score}",
                f"{self.ui('high_score')}: {self.score.highscore}",
                f"{self.ui('accuracy')}: {self.score.accuracy()}%",
                f"{self.ui('best_combo')}: {self.score.best_combo}",
                f"{self.ui('missed_letters')}: {self.score.mistakes}",
                f"{self.ui('cleared')}: {self.score.total_cleared}",
            ]  # challenge stats
        for index, line in enumerate(stats):
            text = self.cache.render(self.font_small, line, WHITE)  # stat render
            self.screen.blit(text, text.get_rect(center=(WIDTH // 2, 194 + index * 23)))  # stat байрлуулна

        for index, (rect, _, label) in enumerate(self.game_over_button_rects()):
            self.draw_action_button(rect, label, index == 0)  # result button
        if self.is_training_mode() and self.training_passed and self.completed_training_index < len(TRAINING_LESSONS[self.language]) - 1:
            hint_text = self.ui("result_hint_next")
        else:
            hint_text = self.ui("result_hint_retry") if self.is_training_mode() else self.ui("result_hint_restart")
        hint = self.cache.render(self.font_tiny, hint_text, MUTED)  # shortcut hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 500)))  # hint байрлуулна

    def draw(self):  # state-ээр зурна
        # Current state ямар байна, түүнд тохирох дэлгэцийг зурна.
        if self.state == "menu":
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


def main():  # entry point
    TypingGame().run()  # тоглоом ажиллуулна


if __name__ == "__main__":
    main()
