# Neon Type Defender

Программчлалын дадлагын бие даалтын хүрээнд хийсэн Python + Pygame дээрх бичих хурдны тоглоом.

Тоглогч дэлгэцийн дээрээс доош унах үгсийг зөв дарааллаар шивж устгана. Оноо, комбо, түвшин, амь, түр зогсоох болон high score хадгалах боломжтой.

## Гол боломжууд

- Англи/Монгол хэл болон Training/Words/Sentences дасгал тус тусад нь сонгох үндсэн цэс
- Сонгосон хэлээр menu, HUD, tutorial, pause, result-ийн бүх text бүрэн солигдоно
- Том `START` button-той энгийн menu layout
- Guided Training: Home row-оос өгүүлбэр хүртэл 5 шаттай lesson
- Нээгдсэн Training lesson-уудаас mouse эсвэл `UP/DOWN` товчоор буцаж сонгох боломж
- Training lesson 1-4 нь 8 target, lesson 5 нь 5 өгүүлбэртэй
- Training дээр нэг target удаан унаж, буруу дарахад lives хасахгүй orange hint харуулна
- Алдсан training target хоёр өөр target-ийн дараа дахин давтагдана
- Training lesson 85% accuracy хүрвэл дараагийн lesson нээгдэнэ
- Lesson result дээр accuracy-аар 1-3 star өгч, progress-ийг хэл тус бүрээр хадгална
- Keyboard tutorial: number row болон үндсэн 3 мөрийн бүх printable key-г хурууны өнгөөр харуулна
- Монгол Cyrillic tutorial болон weak-area feedback нь physical keyboard-ийн хурууны бүсээр ажиллана
- Weak area feedback: тоглолтын дараа аль хурууны area дээр их алдсаныг харуулна
- Easy, Normal, Hard хүндрэл сонгох боломж
- Тоглолт бүрийн өмнө гараа байрлуулах хугацаатай `3-2-1` countdown гарна
- Easy mode нь анхан суралцагчдад зориулж удаан унаж, нэг дор нэг target гаргана
- Easy mode дээр буруу товч дарвал target доош татахгүй, зөвхөн orange hint харуулна
- Хүндрэлээс хамаарч тоглоомын accent өнгө өөрчлөгдөнө
- Унах үгсийг эхний үсгээр нь сонгож, дарааллаар нь шивж устгах mechanics
- Англи болон Монгол үг/өгүүлбэрийн санг олон keyboard area ашиглахаар баяжуулсан
- Sentence mode: Англи эсвэл Монгол богино өгүүлбэрүүд нэг мөрөөр удаан унаж, space хүртэл бичигдэнэ
- Sentence mode дээр space нь үгсийн зайгаар харагдаж, доод panel-д `Next key: SPACE` эсвэл `Дараагийн товч: ЗАЙ` гэж гарна
- Easy sentence: том үсэг, цэг таслалгүй анхан шатны өгүүлбэр ашиглана
- Normal/Hard sentence: эхний үсэг том, цэг таслалтай өгүүлбэр ашиглана
- Зөв үсэг бичвэл үг/өгүүлбэр border-оос бага зэрэг холдоно
- Normal/Hard дээр буруу үсэг бичвэл target difficulty-ээс хамаарч border руу ойртоно
- Үгс жижиг солир шиг харагдаж, зөв шивэхэд laser effect гарна
- Зөв бичихэд солир crack авч, жижиг хэлтэрхий effect гарна
- Үг эсвэл өгүүлбэр дуусгахад star reward effect гарна
- Хамгаалах шугамыг дэлхийн хил буюу Earth border байдлаар дүрсэлсэн
- Combo систем: 10 зөв дараалалд `x2`, 25 зөв дараалалд `x3` онооны үржүүлэгч ажиллана
- Live coach: алдахад дараагийн зөв товч, ашиглах хуруу болон combo/level feedback харуулна
- Result дээр тухайн тоглолтын хамгийн урт combo-г харуулна
- Level систем: үг устгах бүрд хурд нэмэгдэж, Normal/Hard дээр нэг дор гарах үгийн тоо нэмэгдэнэ
- Mission complete: 5-р түвшний шаардлагатай үгсийг дуусгавал тоглоом ялалтаар өндөрлөнө
- Lives систем: үг хамгаалах шугамд хүрвэл амь хасагдана
- Accuracy тооцоолол: буруу товч болон хамгаалах шугам давсан үгийн үлдсэн үсгүүдийг missed letters гэж тооцно
- WPM нь зөвхөн active gameplay хугацааг тооцож, pause хугацааг оруулахгүй
- Pause: `Space` товчоор түр зогсооно
- High score: тоглолтын дараа `highscore.json` файлд хадгална

## Ашигласан ойлголтууд

- **Class/Object:** `TypingGame`, `FallingWord`, `WordBank`, `ScoreKeeper`, `TextCache`, `Particle`
- **List:** дэлгэц дээрх үгс болон particle effect хадгалах
- **Set:** нэг түвшинд давхардах үгийг багасгах
- **Dictionary:** текст render cache болон high score JSON
- **Linear search:** дарагдсан үсэгтэй таарах үгийг active үгсээс хайх
- **File I/O:** Монгол үгийн сан болон high score унших/бичих

## Суулгах ба ажиллуулах

Mac дээр Terminal нээгээд дараах алхмуудыг ажиллуулна.

```bash
git clone <your-repository-url>
cd neon-type-defender
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/main.py
```

Хэрэв аль хэдийн татсан folder дээр ажиллуулж байгаа бол зөвхөн:

```bash
cd neon-type-defender
source .venv/bin/activate
python src/main.py
```

## Удирдлага

- `1`: Англи хэл сонгох
- `2`: Монгол хэл сонгох
- `3`: Training дасгал сонгох
- `UP` / `DOWN`: нээгдсэн Training lesson-уудаас сонгох
- `4`: Words дасгал сонгох
- `5`: Sentences дасгал сонгох
- `E` / `N` / `H`: Easy, Normal, Hard хүндрэл сонгох
- `T`: хурууны байрлалын tutorial харах
- `Enter` эсвэл Start mouse click: сонгосон тохиргоогоор тоглох
- Countdown үед `Enter`: шууд эхлэх
- `Space`: түр зогсоох / үргэлжлүүлэх
- `R` / `Р`: pause эсвэл game over үед дахин эхлэх
- `M` / `М`: pause эсвэл game over үед үндсэн цэс рүү буцах
- `Esc`: гарах

Pause болон game over дэлгэц дээрх товчлууруудыг mouse-аар дарж болно.

Хүндрэл сонголт:
- Easy: 8 амь, удаан хурд, нэг дор нэг target гарна
- Normal: 5 амь, үндсэн хурд
- Hard: 3 амь, хурдан үг, spawn interval богино, 2-р түвшнээс олон үг зэрэг гарах боломжтой

Training сонголт:
- Difficulty ашиглахгүй, lesson бүр beginner speed-ээр явна
- Нээгдээгүй lesson сонгогдохгүй; 1-5 дугаартай lesson button-уудыг mouse-аар дарж болно
- 85-89% accuracy: 1 star
- 90-96% accuracy: 2 stars
- 97-100% accuracy: 3 stars

## Файлын бүтэц

```text
neon-type-defender/
├── README.md
├── requirements.txt
├── src/
│   ├── main.py
│   └── words_mn.txt
└── .gitignore
```

## Тэмдэглэл

`highscore.json` болон `progress.json` файлууд тоглосны дараа автоматаар үүснэ. Эдгээр нь тухайн төхөөрөмжийн local record тул GitHub руу орох шаардлагагүй, `.gitignore`-д орсон.
