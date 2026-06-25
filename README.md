# Neon Type Defender

Программчлалын дадлагын бие даалтын хүрээнд хийсэн Python + Pygame дээрх бичих хурдны тоглоом.

Тоглогч дэлгэцийн дээрээс доош унах үгсийг зөв дарааллаар шивж устгана. Оноо, комбо, түвшин, амь, түр зогсоох болон high score хадгалах боломжтой.

## Гол боломжууд

- Англи болон Монгол үгийн сан сонгох үндсэн цэс
- Keyboard tutorial: хуруу бүрийн хариуцах keyboard area-г өнгөөр харуулна
- Weak area feedback: тоглолтын дараа аль хурууны area дээр их алдсаныг харуулна
- Easy, Normal, Hard хүндрэл сонгох боломж
- Хүндрэлээс хамаарч тоглоомын accent өнгө өөрчлөгдөнө
- Унах үгсийг эхний үсгээр нь сонгож, дарааллаар нь шивж устгах mechanics
- Үгс жижиг солир шиг харагдаж, зөв шивэхэд laser effect гарна
- Хамгаалах шугамыг дэлхийн хил буюу Earth border байдлаар дүрсэлсэн
- Combo систем: алдаагүй дараалбал оноо нэмэгдэнэ
- Level систем: тодорхой тооны үг устгах бүрд үгийн хурд нэмэгдэж, spawn interval багасаж, өндөр түвшинд нэг дор гарах үгийн тоо нэмэгдэнэ
- Mission complete: 5-р түвшний шаардлагатай үгсийг дуусгавал тоглоом ялалтаар өндөрлөнө
- Lives систем: үг хамгаалах шугамд хүрвэл амь хасагдана
- Accuracy тооцоолол: буруу товч болон хамгаалах шугам давсан үгийн үлдсэн үсгүүдийг missed letters гэж тооцно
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
git clone https://github.com/pivevbeta-code/F.CSM360-programming-assignment.git
cd F.CSM360-programming-assignment
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/main.py
```

Хэрэв аль хэдийн татсан folder дээр ажиллуулж байгаа бол зөвхөн:

```bash
source .venv/bin/activate
python src/main.py
```

## Удирдлага

- `1`: Англи үгийн сангаар эхлэх
- `2`: Монгол үгийн сангаар эхлэх
- `E` / `N` / `H`: Easy, Normal, Hard хүндрэл сонгох
- `T`: хурууны байрлалын tutorial харах
- `Enter` эсвэл mouse click: сонгосон хэлээр тоглох
- `Space`: түр зогсоох / үргэлжлүүлэх
- `R` / `Р`: pause эсвэл game over үед дахин эхлэх
- `M` / `М`: pause эсвэл game over үед үндсэн цэс рүү буцах
- `Esc`: гарах

Pause болон game over дэлгэц дээрх товчлууруудыг mouse-аар дарж болно.

Хүндрэл сонголт:
- Easy: 7 амь, удаан хурд, үг арай цөөн гарна
- Normal: 5 амь, үндсэн хурд
- Hard: 3 амь, хурдан үг, spawn interval богино, 2-р түвшнээс олон үг зэрэг гарах боломжтой

## Файлын бүтэц

```text
F.CSM360-programming-assignment/
├── README.md
├── requirements.txt
├── src/
│   ├── main.py
│   └── words_mn.txt
└── .gitignore
```

## Тэмдэглэл

`highscore.json` файл нь тоглоом тоглосны дараа автоматаар үүснэ. Энэ файл GitHub руу орох шаардлагагүй тул `.gitignore`-д нэмсэн.
