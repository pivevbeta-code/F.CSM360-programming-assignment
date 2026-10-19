# Үгийн сан, хичээлүүд, давталтын хэмжээ, тэнцэх босго.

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
# цөөн шинэ товч нэмдэг дараалал болгов. Эхний 6 хичээлд үг унахгүй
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
            "tip": "Ядам ба чигчий хуруугаар дээд мөрийн нийтлэг үсгүүдийг дасгалжуул.",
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
            "tip": "Ядам, дунд, чигчий хуруугаар доод мөрийн үсгүүдийг дар.",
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
        {
            "id": "l13", "title": "Үлдсэн товч: П ба К", "focus": "П К", "new_keys": "П К",
            "tip": "Баруун чигчийгээ П, К руу сунгаад Д дээр буцаа.",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["пп", "кк", "пк", "кп", "парк", "карт", "кино", "код", "пүүз", "полк"],
        },
        {
            "id": "l14", "title": "Үлдсэн товч: Е Щ Ъ", "focus": "Е Щ Ъ", "new_keys": "Е Щ Ъ",
            "tip": "Баруун чигчий Е, Щ, Ъ товчийг дараад Д дээр буцаж ирнэ.",
            "goal": 10, "sentence": False, "fall": True,
            "items": ["ее", "щщ", "ъъ", "ещ", "ще", "къ", "есөн", "ерөнхий", "борщ", "явъя", "суръя"],
        },
    ],
}

# *==================== ДАВТАЛТЫН ХЭМЖЭЭ ====================*
# Хуруунд тогтоход олон зуун давталт хэрэгтэй. Эхний хувилбарт нэг хичээл ~30
# даралт байсан нь ердөө 1 минут болж, мотор дадал тогтох хугацаа хүрэлцэхгүй байв.
# Тиймээс target-ийн тоог нэг хичээл 3-4 минут болтол нэмэв. Хичээлийн үгс дуусвал
# WordBank дахин холиод давтдаг тул шинэ үг нэмэх шаардлагагүй.
DRILL_GOAL_FIRST = 28  # 1-4 хичээл: 2-4 үсэгтэй хуурай дасгал
DRILL_GOAL_LATER = 24  # дараагийн товчны дасгалууд: үгтэй давталт
SENTENCE_GOAL = 6  # өгүүлбэрийн хичээл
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

