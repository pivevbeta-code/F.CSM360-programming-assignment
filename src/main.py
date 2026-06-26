# Neon Type Defender
# File: main.py
# Date: 2026-06-26
# Python: 3.10 or newer
# Tested with: Python 3.11.15
# Environment: Local Python interpreter with pygame
# Purpose: Typing game where the player destroys falling meteor words before they cross the Earth border.
# Input: Keyboard typing, mouse menu clicks, and words_mn.txt for Mongolian words.
# Output: Pygame game window and high score saved in highscore.json.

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
    ("Left pinky", "Q A Z", GREEN),
    ("Left ring", "W S X", YELLOW),
    ("Left middle", "E D C", PINK),
    ("Left index", "R T F G V B", ORANGE),
    ("Right index", "Y U H J N M", CYAN),
    ("Right middle", "I K", PURPLE),
    ("Right ring", "O L", (80, 210, 255)),
    ("Right pinky", "P ;", RED),
]
FINGER_KEYS = {name: keys for name, keys, _ in FINGER_AREAS}  # area text
KEY_TO_FINGER = {
    key.casefold(): name
    for name, keys, _ in FINGER_AREAS
    for key in keys.split()
}  # key -> finger

BASE_DIR = Path(__file__).resolve().parent  # src path
PROJECT_DIR = BASE_DIR.parent  # project root
SAVE_FILE = PROJECT_DIR / "highscore.json"  # high score файл
MN_WORDS_FILE = BASE_DIR / "words_mn.txt"  # Монгол үгс

DIFFICULTY_SETTINGS = {  # difficulty тохиргоо
    "easy": {  # амархан mode
        "label": "Easy", "lives": 7, "speed": 0.85, "spawn": 1.20,
        "min_interval": 0.60, "accent": GREEN,
    },
    "normal": {  # үндсэн mode
        "label": "Normal", "lives": 5, "speed": 1.00, "spawn": 1.00,
        "min_interval": 0.45, "accent": CYAN,
    },
    "hard": {  # хэцүү mode
        "label": "Hard", "lives": 3, "speed": 1.35, "spawn": 0.72,
        "min_interval": 0.32, "accent": RED,
    },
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
]

MONGOLIAN_FALLBACK = [  # нөөц Монгол үгс
    "алгоритм", "өгөгдөл", "класс", "объект", "метод", "функц", "хайлт",
    "тоглоом", "оноо", "түвшин", "комбо", "амь", "шивэх", "хурд",
    "нарийвчлал", "тайлан", "зохиомж", "диаграм", "пайтон", "пигейм",
]


def load_highscore():  # high score уншина
    try:
        with SAVE_FILE.open("r", encoding="utf-8") as file:  # хадгалсан JSON файлыг нээнэ
            data = json.load(file)  # JSON уншина
            return int(data.get("highscore", 0))  # default 0
    except Exception:
        return 0  # алдаа бол 0


def save_highscore(score):  # high score хадгална
    if score <= load_highscore():  # шинэ record биш
        return
    try:
        with SAVE_FILE.open("w", encoding="utf-8") as file:  # JSON файл руу бичнэ
            json.dump({"highscore": int(score)}, file, ensure_ascii=False, indent=2)  # score хадгална
    except Exception:
        pass  # хадгалалт унавал өнгөрнө


def load_mongolian_words():  # Монгол үг уншина
    if not MN_WORDS_FILE.exists():  # файл байхгүй
        return MONGOLIAN_FALLBACK[:]

    words = []  # уншсан үгс
    with MN_WORDS_FILE.open("r", encoding="utf-8") as file:  # words_mn.txt файлыг уншина
        for line in file:  # мөр бүрийг шалгана
            word = line.strip().casefold()  # мөр цэвэрлэнэ
            if word and not word.startswith("#"):  # хоосон/comment биш
                words.append(word)  # үг нэмнэ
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


def key_text(event):  # keyboard text авна
    return getattr(event, "unicode", "").casefold()  # unicode text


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
    def __init__(self, words):  # үгийн сан бэлдэнэ
        self.words = sorted(set(words), key=len)  # давхардал арилгана
        self.used_this_level = set()  # энэ level-д гарсан үгс

    def reset_level(self):  # level reset
        self.used_this_level.clear()  # used list цэвэрлэнэ

    def next_word(self, level):  # дараагийн үг сонгоно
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
    def __init__(self, text, x, y, speed, drift=0):  # унах үг үүсгэнэ
        self.text = text  # бүтэн үг
        self.remaining = text  # бичих үлдсэн хэсэг
        self.x = float(x)  # x байрлал
        self.y = float(y)  # y байрлал
        self.speed = float(speed)  # унах хурд
        self.drift = float(drift)  # хажуугийн хөдөлгөөн
        self.locked = False  # target болсон эсэх
        self.hit_flash = 0.0  # онох animation timer

    def first_letter_matches(self, letter):  # эхний үсэг шалгана
        return self.remaining.casefold().startswith(letter.casefold())  # үсэг таарсан эсэх

    def type_letter(self, letter):  # нэг үсэг бичнэ
        # Дараагийн зөв үсэг орж ирвэл remaining text-ээс нэг үсэг хасна.
        if not self.first_letter_matches(letter):
            return False
        self.remaining = self.remaining[1:]  # эхний үсэг хасна
        self.hit_flash = 0.12  # hit timer
        return True  # зөв

    def completed(self):  # үг дууссан эсэх
        return len(self.remaining) == 0  # үлдсэн үсэггүй

    def update(self, dt):  # байрлал шинэчилнэ
        # Үг доош унаж, бага зэрэг хажуу тийш drift хөдөлгөөнтэй байна.
        self.y += self.speed * dt  # доош хөдөлгөнө
        self.x += self.drift * dt  # хажуу тийш хөдөлгөнө
        if self.x < 45 or self.x > WIDTH - 45:
            self.drift *= -1  # чиглэл буцаана
        self.hit_flash = max(0.0, self.hit_flash - dt)  # timer багасгана

    def draw(self, surface, font, cache, accent):  # үгийг зурна
        # Бичсэн хэсэг болон үлдсэн хэсгийг тусдаа өнгөөр харуулна.
        typed_count = len(self.text) - len(self.remaining)  # бичсэн тоо
        typed_text = self.text[:typed_count]  # бичсэн хэсэг
        left = cache.render(font, typed_text, GREEN if self.locked else MUTED)  # бичсэн text
        right_color = YELLOW if self.locked else WHITE  # үлдсэн өнгө
        right = cache.render(font, self.remaining, right_color)  # үлдсэн text

        total_width = left.get_width() + right.get_width()  # нийт өргөн
        x0 = int(self.x - total_width / 2)  # эхлэх x
        y0 = int(self.y)  # y байрлал

        meteor_color = YELLOW if self.locked else accent  # солирын өнгө
        # Үгийн урд жижиг солир зурж, унаж байгаа мэдрэмж өгнө.
        meteor_x = max(10, x0 - 16)  # солирын x
        meteor_y = y0 + 14  # солирын y
        flame = [
            (meteor_x - 18, meteor_y - 9),
            (meteor_x - 5, meteor_y - 4),
            (meteor_x - 4, meteor_y + 6),
        ]  # flame shape
        pygame.draw.polygon(surface, darken(meteor_color, 0.55), flame)  # flame зурна
        pygame.draw.circle(surface, darken(meteor_color, 0.85), (meteor_x, meteor_y), 7)  # солир зурна
        pygame.draw.circle(surface, WHITE, (meteor_x - 2, meteor_y - 2), 2)  # highlight

        if self.locked:
            rect = pygame.Rect(x0 - 12, y0 - 7, total_width + 24, right.get_height() + 14)  # target box
            pygame.draw.rect(surface, (20, 42, 62), rect, border_radius=6)  # box background
            pygame.draw.rect(surface, accent, rect, 1, border_radius=6)  # box border

        if self.hit_flash > 0:
            pygame.draw.circle(surface, accent, (int(self.x), y0 + 12), int(24 * self.hit_flash), 1)  # hit circle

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


class ScoreKeeper:  # score stats
    def __init__(self):  # score object эхлүүлнэ
        self.highscore = load_highscore()  # өмнөх high score
        self.reset()  # шинэ score утгууд

    def reset(self, lives=5):  # score reset
        self.score = 0  # оноо
        self.level = 1  # level
        self.combo = 0  # combo
        self.words_cleared = 0  # level progress
        self.lives = lives  # difficulty-ээс ирсэн амийн тоог онооно
        self.typed = 0  # нийт үсэг
        self.correct = 0  # зөв үсэг
        self.mistakes = 0  # алдаа
        self.total_cleared = 0  # нийт устгасан
        self.started_ms = pygame.time.get_ticks()  # эхэлсэн цаг
        self.finger_mistakes = {name: 0 for name, _, _ in FINGER_AREAS}  # finger mistakes

    def add_hit(self):  # зөв даралт нэмнэ
        # Зөв үсэг бүр дээр combo өсөж, оноо бага багаар нэмэгдэнэ.
        self.typed += 1  # typed нэмнэ
        self.correct += 1  # correct нэмнэ
        self.combo += 1  # combo нэмнэ
        self.score += 5 + min(self.combo, 20)  # оноо нэмнэ

    def add_mistake(self):  # алдаа нэмнэ
        # Буруу товч дарахад accuracy буурч, combo тасарна.
        self.typed += 1  # typed нэмнэ
        self.mistakes += 1  # mistake нэмнэ
        self.combo = 0  # combo reset

    def add_finger_mistake(self, letter):  # finger алдаа
        finger = KEY_TO_FINGER.get(letter.casefold())  # finger хайна
        if finger:
            self.finger_mistakes[finger] += 1  # area mistake

    def add_finger_mistakes(self, text):  # олон үсэг
        for letter in text:
            self.add_finger_mistake(letter)  # үсэг бүрийг тоолно

    def weak_finger_area(self):  # хамгийн сул area
        # Тоглолтын дараа хамгийн их алдсан хурууны бүсийг буцаана.
        finger, count = max(self.finger_mistakes.items(), key=lambda item: item[1])  # их алдаа
        if count == 0:
            return "None"
        return f"{finger} ({FINGER_KEYS[finger]})"

    def finish_word(self, word):  # үг дуусгана
        # Үг бүрэн бичигдсэн үед bonus оноо болон level progress нэмнэ.
        bonus = len(word.text) * 8 + self.combo * 2  # bonus оноо
        self.score += bonus  # bonus нэмнэ
        self.words_cleared += 1  # progress нэмнэ
        self.total_cleared += 1  # total нэмнэ

    def lose_life(self, word=None):  # амь хасна
        # Үг Earth border давбал амь хасаж, үлдсэн үсгийг missed гэж тооцно.
        self.lives -= 1  # нэг амь хасна
        self.combo = 0  # combo reset
        if word is not None:
            missed_letters = max(1, len(word.remaining))  # алдсан үсэг
            self.typed += missed_letters  # typed-д нэмнэ
            self.mistakes += missed_letters  # mistake-д нэмнэ

    def accuracy(self):  # accuracy тооцно
        if self.typed == 0:
            return 100
        return int((self.correct / self.typed) * 100)  # хувь гаргана

    def wpm(self):  # WPM тооцно
        minutes = max((pygame.time.get_ticks() - self.started_ms) / 60000.0, 0.01)  # минут
        return int((self.correct / 5) / minutes)  # WPM

    def needed_words_for_level(self):  # level goal
        return self.level * 8  # хэрэгтэй үг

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
        pygame.display.set_caption("Neon Type Defender")  # window title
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
        self.word_bank = WordBank(ENGLISH_WORDS)  # default үгс
        self.score = ScoreKeeper()  # score object
        self.won = False  # ялсан эсэх

        self.words = []  # active үгс
        self.particles = []  # effect цэгүүд
        self.target = None  # active target

        self.spawn_timer = 0.0  # spawn timer
        self.flash_timer = 0.0  # flash timer
        self.level_message = 0.0  # level text timer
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

    def start_game(self, language):  # шинэ тоглолт эхэлнэ
        # Сонгосон хэл/difficulty-ээр шинэ тоглолт эхлүүлнэ.
        self.language = language  # сонгосон хэл
        words = ENGLISH_WORDS if language == "en" else load_mongolian_words()  # үгийн сан
        self.word_bank = WordBank(words)  # word bank
        self.score.reset(self.difficulty_setting()["lives"])  # score reset
        self.won = False  # win reset
        self.words.clear()  # үгс цэвэрлэнэ
        self.particles.clear()  # effect цэвэрлэнэ
        self.target = None  # target reset
        self.spawn_timer = 0.0  # spawn reset
        self.flash_timer = 0.0  # flash reset
        self.shot_timer = 0.0  # laser reset
        self.shot_end = (WIDTH // 2, TOP_BAR)  # laser reset
        self.level_message = 1.3  # level text
        self.state = "playing"  # тоглож эхэлнэ

    def difficulty_setting(self):  # difficulty тохиргоо
        return DIFFICULTY_SETTINGS[self.difficulty]  # current setting

    def mode_color(self):  # mode өнгө
        return self.difficulty_setting()["accent"]  # accent өнгө

    def spawn_interval(self):  # spawn delay
        # Level өсөх тусам шинэ үг гарах хугацаа багасна.
        setting = self.difficulty_setting()  # setting авна
        base = 1.95 - self.score.level * 0.16  # level-ээр багасна
        return max(setting["min_interval"], base * setting["spawn"])  # min delay

    def word_speed(self):  # үгийн хурд
        # Үгийн унах хурд level болон difficulty-ээс хамаарна.
        return int((50 + self.score.level * 10) * self.difficulty_setting()["speed"])  # speed тооцно

    def spawn_count(self):  # хэдэн үг гарах
        # Difficulty болон level өсөхөд нэг дор гарах үгийн тоо нэмэгдэнэ.
        if self.difficulty == "hard":  # hard logic
            if self.score.level >= 5 and random.random() < 0.35:
                return 3  # hard өндөр level дээр 3 үг
            if self.score.level >= 2 and random.random() < 0.55:
                return 2  # hard level 2-оос 2 үг
            return 1  # hard эхэндээ 1 үг
        if self.difficulty == "easy":  # easy logic
            if self.score.level >= 9 and random.random() < 0.15:
                return 3  # easy дээр хожуу 3 үг
            if self.score.level >= 5 and random.random() < 0.25:
                return 2  # easy дээр хожуу 2 үг
            return 1  # easy ихэвчлэн 1 үг
        if self.score.level >= 7 and random.random() < 0.35:
            return 3  # normal өндөр level дээр 3 үг
        if self.score.level >= 4 and random.random() < 0.45:
            return 2  # normal level 4-өөс 2 үг
        return 1  # normal эхэндээ 1 үг

    def spawn_word(self):  # шинэ үг гаргана
        # Random үг сонгоод дэлгэцийн дээд хэсгээс унагаж эхлүүлнэ.
        text = self.word_bank.next_word(self.score.level)  # үг сонгоно
        width, _ = self.font_mid.size(text)  # text өргөн
        margin = max(55, width // 2 + 20)  # захын зай
        x = random.randint(margin, WIDTH - margin)  # x сонгоно
        y = random.randint(-70, -24)  # дээрээс эхэлнэ
        speed = self.word_speed() + random.uniform(-8, 12)  # бага random хурд
        drift = random.uniform(-14, 14) * self.difficulty_setting()["speed"]  # drift
        self.words.append(FallingWord(text, x, y, speed, drift))  # үг нэмнэ

    def burst(self, x, y, count=12):  # particle effect
        for _ in range(count):
            self.particles.append(Particle(x, y, random.choice([self.mode_color(), GREEN, YELLOW, PINK])))  # particle нэмнэ

    def fire_at(self, x, y):  # laser effect
        self.shot_timer = 0.12  # laser timer
        self.shot_end = (int(x), int(y))  # target цэг

    def mission_complete(self):  # ялалт шалгана
        # MAX_LEVEL goal хүрвэл mission complete болно.
        needed = self.score.needed_words_for_level()  # goal
        return self.score.level >= MAX_LEVEL and self.score.words_cleared >= needed  # goal биелсэн

    def finish_game(self, won=False):  # тоглоом дуусгана
        # Тоглоом дуусах үед result screen рүү шилжиж high score хадгална.
        self.won = won  # result төрөл
        self.state = "game_over"  # result screen
        save_highscore(self.score.score)  # high score хадгална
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
        language = "English" if self.language == "en" else "Mongolian"  # хэл
        difficulty = self.difficulty_setting()["label"]  # difficulty
        return f"{language} / {difficulty}"

    def menu_button_rects(self):  # хэлний button rect
        return [
            (pygame.Rect(215, 265, 220, 70), "en"),
            (pygame.Rect(465, 265, 220, 70), "mn"),
        ]  # language buttons

    def difficulty_button_rects(self):  # difficulty button rect
        labels = ["easy", "normal", "hard"]
        return [
            (pygame.Rect(218 + index * 158, 365, 145, 42), key)
            for index, key in enumerate(labels)
        ]  # difficulty buttons

    def tutorial_button_rects(self):  # tutorial button rect
        return [
            (pygame.Rect(WIDTH // 2 - 90, 482, 180, 32), "tutorial", "Tutorial"),
        ]  # menu tutorial button

    def back_button_rects(self):  # back button rect
        return [
            (pygame.Rect(WIDTH // 2 - 85, 548, 170, 38), "menu", "Back"),
        ]  # буцах button

    def handle_menu_mouse(self, event):  # menu mouse event
        # Hover highlight, click нь сонголтыг батална.
        if event.type == pygame.MOUSEMOTION:
            for index, (rect, _) in enumerate(self.menu_button_rects()):
                if rect.collidepoint(event.pos):
                    self.menu_index = index  # highlight
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action, _ in self.tutorial_button_rects():
                if rect.collidepoint(event.pos):
                    self.run_action(action)  # tutorial нээнэ
                    return
            for rect, difficulty in self.difficulty_button_rects():
                if rect.collidepoint(event.pos):
                    self.difficulty = difficulty  # difficulty сонгоно
                    return
            for index, (rect, language) in enumerate(self.menu_button_rects()):
                if rect.collidepoint(event.pos):
                    self.menu_index = index  # language сонгоно
                    self.start_game(language)  # тоглоом эхэлнэ

    def handle_menu_key(self, event):  # menu keyboard event
        # Keyboard-оор хэл, difficulty, tutorial, start сонгох хэсэг.
        if event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_TAB):
            self.menu_index = 1 - self.menu_index  # хэл солино
        elif event.key == pygame.K_1:
            self.start_game("en")  # English эхэлнэ
        elif event.key == pygame.K_2:
            self.start_game("mn")  # Mongolian эхэлнэ
        elif event.key == pygame.K_e:
            self.difficulty = "easy"  # E товчоор Easy mode сонгоно
        elif event.key == pygame.K_n:
            self.difficulty = "normal"  # N товчоор Normal mode сонгоно
        elif event.key == pygame.K_h:
            self.difficulty = "hard"  # H товчоор Hard mode сонгоно
        elif event.key == pygame.K_t:
            self.state = "tutorial"  # tutorial нээнэ
        elif event.key == pygame.K_RETURN:
            self.start_game("en" if self.menu_index == 0 else "mn")  # selected хэлээр эхэлнэ
        elif event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()

    def find_target(self, letter):  # target үг хайна
        # Эхний үсгээр таарсан үгсээс хамгийн доорхыг онилно.
        matches = [word for word in self.words if word.first_letter_matches(letter)]  # таарах үгс
        if not matches:
            return None
        return max(matches, key=lambda word: word.y)  # хамгийн ойр үг

    def handle_play_key(self, event):  # тоглох үеийн key
        # Тоглох үед бүх keyboard input энд орж target, score, effect-ийг шинэчилнэ.
        if event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()
        if event.key == PAUSE_KEY:
            self.state = "paused"  # pause болно
            return

        letter = event.unicode.casefold()  # unicode үсэг
        if len(letter) != 1 or not letter.isalpha():
            return

        # Target байхгүй үед эхний үсгээр active үг сонгож lock хийнэ.
        if self.target is None or self.target.completed():
            self.target = self.find_target(letter)  # target хайна
            if self.target:
                self.target.locked = True  # target lock

        # Буруу үсэг бол mistake, weak finger area, red flash нэмэгдэнэ.
        expected_letter = letter  # default key
        if self.target and self.target.remaining:
            expected_letter = self.target.remaining[0]  # бичих ёстой key
        if not self.target or not self.target.type_letter(letter):
            self.score.add_mistake()  # алдаа нэмнэ
            self.score.add_finger_mistake(expected_letter)  # finger area
            self.flash_timer = 0.22  # flash асаана
            return

        # Зөв үсэг бол score нэмээд laser болон жижиг particle effect гаргана.
        self.score.add_hit()  # зөв үсэг дарсан тул оноо болон combo нэмэгдэнэ
        self.fire_at(self.target.x, self.target.y + 10)  # laser
        self.burst(self.target.x, self.target.y + 10, 4)  # жижиг effect

        if self.target.completed():
            # Үг дуусвал list-ээс хасаад mission эсвэл level-up шалгана.
            self.score.finish_word(self.target)  # үг дуусгана
            self.burst(self.target.x, self.target.y + 10, 16)  # дэлбэрэлт
            if self.target in self.words:
                self.words.remove(self.target)  # list-ээс хасна
            self.target = None  # target reset
            if self.mission_complete():
                self.finish_game(True)  # ялалт
                return
            if self.score.maybe_level_up():
                self.word_bank.reset_level()  # used reset
                self.level_message = 1.5  # level text

    def handle_game_over_key(self, event):  # result key event
        text = key_text(event)  # key text
        if event.key == pygame.K_r or text in RESTART_TEXT_KEYS:
            self.start_game(self.language)  # дахин эхлүүлнэ
        elif event.key == pygame.K_m or text in MENU_TEXT_KEYS:
            self.state = "menu"  # menu рүү буцна
        elif event.key == pygame.K_ESCAPE:
            pygame.quit()
            sys.exit()

    def pause_button_rects(self):  # pause button rect
        left = WIDTH // 2 - 130  # голлуулах x
        return [
            (pygame.Rect(left, 318, 260, 36), "continue", "Continue"),
            (pygame.Rect(left, 364, 260, 36), "restart", "Restart"),
            (pygame.Rect(left, 410, 260, 36), "menu", "Main menu"),
            (pygame.Rect(left, 456, 260, 36), "quit", "Quit"),
        ]

    def game_over_button_rects(self):  # result button rect
        y = 438  # button y
        return [
            (pygame.Rect(210, y, 150, 40), "restart", "Restart"),
            (pygame.Rect(375, y, 150, 40), "menu", "Menu"),
            (pygame.Rect(540, y, 150, 40), "quit", "Quit"),
        ]

    def run_action(self, action):  # button action
        # Pause, result, tutorial button-ууд нэг action нэрээр энд ажиллана.
        if action == "continue":
            self.state = "playing"  # үргэлжлүүлнэ
        elif action == "restart":
            self.start_game(self.language)  # restart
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

        for particle in self.particles:
            particle.update(dt)  # particle update
        self.particles = [particle for particle in self.particles if particle.life > 0]  # expired устгана

        if self.state != "playing":
            return

        # Spawn timer хүрэхэд difficulty/level-ээр тохирох тооны шинэ үг гаргана.
        self.spawn_timer += dt  # spawn timer
        if self.spawn_timer >= self.spawn_interval():
            self.spawn_timer = 0.0  # timer reset
            for _ in range(self.spawn_count()):
                self.spawn_word()  # үг гаргана

        # Үг бүрийг хөдөлгөж, Earth border давсан эсэхийг шалгана.
        for word in list(self.words):
            word.update(dt)  # үг хөдөлгөнө
            if word.y >= DANGER_LINE:
                if word is self.target:
                    self.target = None  # target reset
                self.words.remove(word)  # үг устгана
                self.score.lose_life(word)  # амь хасна
                self.score.add_finger_mistakes(word.remaining)  # missed area
                self.flash_timer = 0.25  # warning flash
                if self.score.lives <= 0:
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
        danger = self.cache.render(self.font_tiny, "EARTH BORDER", accent)  # label render
        self.screen.blit(danger, (WIDTH - danger.get_width() - 18, DANGER_LINE + 6))  # label байрлуулна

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
        text = self.cache.render(self.font_small, label, WHITE if primary or hovered else MUTED)  # text render
        self.screen.blit(text, text.get_rect(center=rect.center))  # голлуулна

    def draw_menu(self):  # menu зурна
        # Эхлэх дэлгэц: хэл, difficulty, tutorial сонголтуудыг харуулна.
        self.draw_background()  # background
        accent = self.mode_color()  # accent өнгө
        title = self.cache.render(self.font_big, "NEON TYPE DEFENDER", accent)  # title render
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 155)))  # title байрлуулна

        subtitle = self.cache.render(self.font_small, "Choose language / Тоглох хэлээ сонгоно уу", MUTED)  # subtitle
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 212)))  # subtitle байрлуулна

        # Language buttons: hover нь зөвхөн харагдах байдлыг өөрчилнө.
        buttons = [("1  ENGLISH", "en"), ("2  МОНГОЛ", "mn")]  # language labels
        mouse = pygame.mouse.get_pos()  # mouse байрлал
        self.menu_buttons = self.menu_button_rects()  # button rects
        for i, (label, _) in enumerate(buttons):
            rect, _ = self.menu_buttons[i]  # button rect
            hovered = rect.collidepoint(mouse)  # hover
            selected = i == self.menu_index or hovered  # selected
            fill = (18, 58, 78) if selected else PANEL  # fill
            border = accent if selected else MUTED  # border
            pygame.draw.rect(self.screen, fill, rect, border_radius=7)  # button fill
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=7)  # button border
            if hovered:
                pygame.draw.rect(self.screen, (35, 95, 120), rect.inflate(8, 8), 1, border_radius=9)  # hover outline
            text = self.cache.render(self.font_mid, label, WHITE if selected else MUTED)  # text render
            self.screen.blit(text, text.get_rect(center=rect.center))  # text голлуулна

        # Difficulty buttons: Easy/Normal/Hard-ийн сонгосон өнгийг харуулна.
        diff_label = self.cache.render(self.font_tiny, "Difficulty", MUTED)  # difficulty label
        self.screen.blit(diff_label, diff_label.get_rect(center=(WIDTH // 2, 350)))  # label байрлуулна
        for rect, difficulty in self.difficulty_button_rects():
            option_color = DIFFICULTY_SETTINGS[difficulty]["accent"]  # option өнгө
            hovered = rect.collidepoint(mouse)  # hover
            selected = self.difficulty == difficulty  # selected
            label = DIFFICULTY_SETTINGS[difficulty]["label"]  # label
            fill = (18, 58, 78) if selected else (14, 20, 38)  # fill
            border = option_color if selected or hovered else MUTED  # border
            pygame.draw.rect(self.screen, fill, rect, border_radius=7)  # button fill
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=7)  # button border
            text = self.cache.render(self.font_small, label, WHITE if selected or hovered else MUTED)  # text render
            self.screen.blit(text, text.get_rect(center=rect.center))  # text голлуулна

        lines = [
            "ENTER or mouse click - start",
            "E / N / H - difficulty",
            "Type the falling words before they cross the Earth border",
        ]
        for row, line in enumerate(lines):
            text = self.cache.render(self.font_small, line, accent if row == 0 else MUTED)  # help text
            self.screen.blit(text, text.get_rect(center=(WIDTH // 2, 422 + row * 22)))  # мөр байрлуулна

        for rect, _, label in self.tutorial_button_rects():
            self.draw_action_button(rect, f"T  {label}")  # tutorial button

    def draw_tutorial(self):  # tutorial зурна
        # Tutorial screen нь keyboard area-г өнгөөр ялгаж, хурууны байрлалыг заана.
        self.draw_background()  # background
        accent = self.mode_color()  # accent
        title = self.cache.render(self.font_big, "KEYBOARD TUTORIAL", accent)  # title
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 110)))  # title байрлуулна

        intro = self.cache.render(self.font_small, "Colors show which finger controls each key area.", WHITE)  # intro
        self.screen.blit(intro, intro.get_rect(center=(WIDTH // 2, 155)))  # intro байрлуулна

        # Keyboard rows-ийг QWERTY layout шиг шаталж байрлуулна.
        finger_colors = {name: color for name, _, color in FINGER_AREAS}  # finger colors
        rows = [
            ("QWERTYUIOP", 190, 0),
            ("ASDFGHJKL;", 236, 18),
            ("ZXCVBNM", 282, 66),
        ]  # keyboard rows
        key_w = 43  # key өргөн
        key_h = 34  # key өндөр
        gap = 8  # key зай
        full_w = 10 * key_w + 9 * gap  # full row width
        base_x = WIDTH // 2 - full_w // 2  # keyboard x
        for row_keys, y, offset in rows:
            for index, key in enumerate(row_keys):
                area = KEY_TO_FINGER.get(key.casefold(), "Left index")  # finger area
                color = finger_colors[area]  # key color
                x = base_x + offset + index * (key_w + gap)  # key x
                rect = pygame.Rect(x, y, key_w, key_h)  # key rect
                pygame.draw.rect(self.screen, darken(color, 0.22), rect, border_radius=6)  # key fill
                pygame.draw.rect(self.screen, color, rect, 2, border_radius=6)  # key border
                text = self.cache.render(self.font_small, key, WHITE)  # key text
                self.screen.blit(text, text.get_rect(center=rect.center))  # key байрлуулна
                if key in ("F", "J"):
                    pygame.draw.circle(self.screen, color, (rect.centerx, rect.bottom - 6), 2)  # home dot

        # Space товчийг эрхий хуруунуудын хэсэг гэж тусад нь харуулна.
        space = pygame.Rect(WIDTH // 2 - 115, 333, 230, 28)  # space rect
        pygame.draw.rect(self.screen, darken(YELLOW, 0.22), space, border_radius=7)  # space fill
        pygame.draw.rect(self.screen, YELLOW, space, 2, border_radius=7)  # space border
        space_text = self.cache.render(self.font_small, "SPACE - thumbs", WHITE)  # space text
        self.screen.blit(space_text, space_text.get_rect(center=space.center))  # text байрлуулна

        # Доорх legend нь өнгө бүр ямар хуруунд хамаарахыг тайлбарлана.
        left_hand = self.cache.render(self.font_small, "Left hand", GREEN)  # left title
        right_hand = self.cache.render(self.font_small, "Right hand", CYAN)  # right title
        self.screen.blit(left_hand, (138, 382))  # left байрлуулна
        self.screen.blit(right_hand, (625, 382))  # right байрлуулна

        guides = [
            ("Pinky", FINGER_KEYS["Left pinky"], finger_colors["Left pinky"], 138, 415),
            ("Ring", FINGER_KEYS["Left ring"], finger_colors["Left ring"], 138, 438),
            ("Middle", FINGER_KEYS["Left middle"], finger_colors["Left middle"], 138, 461),
            ("Index", FINGER_KEYS["Left index"], finger_colors["Left index"], 138, 484),
            ("Index", FINGER_KEYS["Right index"], finger_colors["Right index"], 625, 415),
            ("Middle", FINGER_KEYS["Right middle"], finger_colors["Right middle"], 625, 438),
            ("Ring", FINGER_KEYS["Right ring"], finger_colors["Right ring"], 625, 461),
            ("Pinky", FINGER_KEYS["Right pinky"], finger_colors["Right pinky"], 625, 484),
        ]  # finger guides
        for name, keys, color, x, y in guides:
            pygame.draw.circle(self.screen, color, (x - 13, y + 8), 5)  # color dot
            text = self.cache.render(self.font_tiny, f"{name}: {keys}", WHITE)  # guide text
            self.screen.blit(text, (x, y))  # guide байрлуулна

        hint = self.cache.render(self.font_tiny, "ESC / T / M - back to menu", MUTED)  # hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 508)))  # hint байрлуулна
        for rect, _, label in self.back_button_rects():
            self.draw_action_button(rect, label, True)  # back button

    def draw_hud(self):  # HUD зурна
        # Дээд HUD нь гол хэмжүүрүүдийг харуулна.
        accent = self.mode_color()  # HUD accent
        pygame.draw.rect(self.screen, PANEL, (0, 0, WIDTH, TOP_BAR))  # top panel
        pygame.draw.line(self.screen, accent, (0, TOP_BAR - 2), (WIDTH, TOP_BAR - 2), 2)  # салгах line

        mode = DIFFICULTY_SETTINGS[self.difficulty]["label"].upper()  # mode label
        self.draw_label_value(pygame.Rect(16, 11, 106, 55), "SCORE", f"{self.score.score:05d}", CYAN)  # score
        self.draw_label_value(pygame.Rect(132, 11, 102, 55), "HIGH", f"{self.score.highscore:05d}", YELLOW)  # high score
        self.draw_label_value(pygame.Rect(244, 11, 78, 55), "LEVEL", f"{self.score.level:02d}", GREEN)  # level
        self.draw_label_value(pygame.Rect(332, 11, 82, 55), "LIVES", str(self.score.lives), RED)  # lives
        self.draw_label_value(pygame.Rect(424, 11, 92, 55), "COMBO", str(self.score.combo), PINK)  # combo
        self.draw_label_value(pygame.Rect(526, 11, 84, 55), "WPM", str(self.score.wpm()), PURPLE)  # typing speed буюу WPM
        self.draw_label_value(pygame.Rect(620, 11, 86, 55), "ACC", f"{self.score.accuracy()}%", ORANGE)  # accuracy
        self.draw_label_value(pygame.Rect(716, 11, 116, 55), "MODE", mode, accent)  # mode

    def draw_status_panel(self):  # доод panel зурна
        # Доод panel нь current target, level progress, mission progress харуулна.
        accent = self.mode_color()  # accent
        rect = pygame.Rect(18, HEIGHT - 82, 260, 56)  # target panel
        pygame.draw.rect(self.screen, (12, 18, 34), rect, border_radius=7)  # panel fill
        pygame.draw.rect(self.screen, accent, rect, 1, border_radius=7)  # panel border

        label = self.cache.render(self.font_tiny, "CURRENT TARGET", MUTED)  # label render
        self.screen.blit(label, (rect.x + 12, rect.y + 8))  # label байрлуулна
        if self.target:
            value = self.target.remaining or self.target.text  # үлдсэн text
            color = YELLOW  # target өнгө
        else:
            value = "type first letter"  # сануулах text
            color = WHITE  # энгийн өнгө
        target = self.cache.render(self.font_small, value, color)  # target render
        self.screen.blit(target, (rect.x + 12, rect.y + 29))  # target байрлуулна

        needed = max(self.score.needed_words_for_level(), 1)  # goal
        progress = clamp(self.score.words_cleared / needed, 0.0, 1.0)  # progress
        bar = pygame.Rect(WIDTH - 300, HEIGHT - 65, 260, 16)  # progress bar

        pygame.draw.rect(self.screen, (22, 28, 46), bar, border_radius=8)  # bar background
        pygame.draw.rect(self.screen, accent, (bar.x, bar.y, int(bar.width * progress), bar.height), border_radius=8)  # bar fill
        pygame.draw.rect(self.screen, MUTED, bar, 1, border_radius=8)  # bar border

        if self.score.level >= MAX_LEVEL:
            line = f"Final level: {self.score.words_cleared}/{needed} words"  # final progress
        else:
            line = f"Next level: {self.score.words_cleared}/{needed} words"  # next progress
        text = self.cache.render(self.font_tiny, line, WHITE)  # progress text-ийг render хийнэ
        self.screen.blit(text, (bar.x, bar.y - 22))  # progress text

        cleared = self.cache.render(self.font_tiny, f"Mission: {min(self.score.level, MAX_LEVEL)}/{MAX_LEVEL}   Cleared: {self.score.total_cleared}", MUTED)  # mission text
        self.screen.blit(cleared, (bar.x, bar.y + 24))  # total text

        pause_hint = self.cache.render(self.font_tiny, "SPACE: pause", MUTED)  # pause hint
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

    def draw_game(self):  # тоглох дэлгэц
        # Gameplay screen-ийг background, HUD, ship, words, effects гэсэн дарааллаар зурна.
        self.draw_background()  # background
        self.draw_hud()  # HUD

        self.draw_ship()  # ship

        for word in self.words:
            word.draw(self.screen, self.font_mid, self.cache, self.mode_color())  # active үг
        self.draw_laser()  # laser effect
        for particle in self.particles:
            particle.draw(self.screen)  # particles

        self.draw_status_panel()  # status panel

        if self.level_message > 0:
            msg = self.cache.render(self.font_big, f"LEVEL {self.score.level}", YELLOW)  # level text
            self.screen.blit(msg, msg.get_rect(center=(WIDTH // 2, 295)))  # text байрлуулна

        if self.flash_timer > 0:
            alpha = int(150 * self.flash_timer / 0.25)  # alpha
            flash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # flash surface
            flash.fill((255, 50, 80, alpha))  # red flash
            self.screen.blit(flash, (0, 0))  # flash зурна

    def draw_pause(self):  # pause дэлгэц
        # Pause үед тоглоомын ард dark overlay тавиад clickable buttons харуулна.
        self.draw_game()  # арын game
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)  # overlay
        overlay.fill((0, 0, 0, 150))  # dark layer
        self.screen.blit(overlay, (0, 0))  # overlay зурна
        text = self.cache.render(self.font_big, "PAUSED", YELLOW)  # pause title
        self.screen.blit(text, text.get_rect(center=(WIDTH // 2, 275)))  # title байрлуулна
        buttons = [
            ("Continue", True),
            ("Restart", False),
            ("Main menu", False),
            ("Quit", False),
        ]
        for (rect, _, _), (label, primary) in zip(self.pause_button_rects(), buttons):
            self.draw_action_button(rect, label, primary)  # button зурна
        hint = self.cache.render(self.font_tiny, "SPACE: continue   R/Р: restart   M/М: menu", MUTED)  # shortcut hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 512)))  # hint байрлуулна

    def draw_game_over(self):  # result дэлгэц
        # Төгсгөлийн дэлгэц нь score, rank, weak area, restart/menu buttons харуулна.
        self.draw_background()  # background
        title_text = "MISSION COMPLETE" if self.won else "GAME OVER"  # title text
        title_color = GREEN if self.won else RED  # title өнгө
        title = self.cache.render(self.font_big, title_text, title_color)  # title render
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 145)))  # title байрлуулна

        stats = [
            f"Mode: {self.result_mode_text()}",
            f"Rank: {self.result_rank()}",
            f"Weak area: {self.score.weak_finger_area()}",
            f"Level reached: {min(self.score.level, MAX_LEVEL)}/{MAX_LEVEL}",
            f"Score: {self.score.score}",
            f"High score: {self.score.highscore}",
            f"Accuracy: {self.score.accuracy()}%",
            f"Missed letters: {self.score.mistakes}",
            f"Words cleared: {self.score.total_cleared}",
        ]  # result stats
        for index, line in enumerate(stats):
            text = self.cache.render(self.font_mid, line, WHITE)  # stat render
            self.screen.blit(text, text.get_rect(center=(WIDTH // 2, 210 + index * 24)))  # stat байрлуулна

        labels = [("Restart", True), ("Menu", False), ("Quit", False)]
        for (rect, _, _), (label, primary) in zip(self.game_over_button_rects(), labels):
            self.draw_action_button(rect, label, primary)  # result button
        hint = self.cache.render(self.font_tiny, "R/Р: restart   M/М: menu   ESC: quit", MUTED)  # shortcut hint
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 500)))  # hint байрлуулна

    def draw(self):  # state-ээр зурна
        # Current state ямар байна, түүнд тохирох дэлгэцийг зурна.
        if self.state == "menu":
            self.draw_menu()  # menu screen
        elif self.state == "tutorial":
            self.draw_tutorial()  # tutorial screen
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
