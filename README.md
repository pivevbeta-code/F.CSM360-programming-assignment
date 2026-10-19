# Neon Type Defender

[![tests](https://github.com/pivevbeta-code/neon-type-defender/actions/workflows/tests.yml/badge.svg)](https://github.com/pivevbeta-code/neon-type-defender/actions/workflows/tests.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
[![python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)

A touch typing tutor for absolute beginners, in **English and Mongolian Cyrillic**.

Built for children around 10–12 years old who are meeting a keyboard for the first time. Guided
training introduces **two new keys per lesson**, shows an on-screen keyboard with the next key lit
and the correct finger highlighted, and gates progress on **accuracy rather than speed** — speed
is what you get *after* accuracy, and rewarding fast-but-sloppy typing teaches a habit you then
have to unlearn.

Proper Mongolian Cyrillic finger mapping is hard to find in typing tutors, which is the main
reason this exists. It runs offline, needs no account, and stores nothing outside your computer.

*Монгол хэл дээрх тайлбарыг [доор](#монголоор) үзнэ үү.*

![A calm first lesson: the word waits, the next key pulses on the on-screen keyboard, and the
finger to use is highlighted on the hands](docs/play_en_L1.png)

<table>
<tr>
<td width="50%"><img src="docs/menu_en_training.png" alt="Lesson map with locked lessons and earned stars"></td>
<td width="50%"><img src="docs/tutorial_en.png" alt="Keyboard tutorial showing which finger owns each key"></td>
</tr>
<tr>
<td><img src="docs/result_en_L1.png" alt="Result screen with stars, weak keys and a two-hand verdict"></td>
<td><img src="docs/layout_warning_mn.png" alt="Wrong keyboard layout detected during a Mongolian lesson"></td>
</tr>
</table>

## Why it works for beginners

- **On-screen keyboard while you type.** The next key pulses, keys in the current lesson glow in
  their finger colour, keys not yet taught stay dim. Looking down at your hands is the one habit
  that caps people at ~30 wpm for life, so the keyboard lives on the screen instead.
- **Hand diagrams** on both sides, with the finger you should use highlighted.
- **No time pressure while learning the keys.** In lessons 1–6 the word does not fall; it waits
  for you. Falling starts at lesson 7, slowly.
- **Two new keys per lesson**, from `F J` / `Ө Р` to the full alphabet in 12 steps.
- **The unlock bar rises gradually** — 70% for lessons 1–4, 80% for 5–8, 85% after that — so a
  first attempt is not punished.
- **Finger numbers printed on every key** (1 pinky … 4 index, T thumb), so the guidance does not
  depend on telling eight colours apart.
- **Adaptive weak-key practice.** Per-key hits and misses accumulate, and a generated drill
  concentrates repetition on *your* weakest keys, mixing synthetic reps with real words from
  lessons already passed.
- **One-finger typing is detected** — see [how the hand check works](#how-the-hand-check-works).
- **A reflex space after a word is accepted, not punished.** Experienced typists tap space after
  every word; that is correct habit, so it costs nothing. A space *inside* a word is still a
  mistake.
- **Wrong keyboard language is detected.** Latin letters during a Mongolian lesson mean the
  computer is set up wrong, not that the child pressed the wrong key — those presses are not
  counted, and the game shows which key switches layout.
- **Per-student profiles.** 12 slots picked with the mouse, because a child who cannot type yet
  cannot type their own name. Stars, unlocked lessons and weak-key data stay separate, so a shared
  classroom machine does not blend everyone's progress together.
- **Lessons run 3–4 minutes**, because motor memory needs hundreds of repetitions, and the result
  screen tracks how many times each lesson has been practised.
- **Break reminder** after 10 minutes — short daily sessions beat long ones.
- Encouraging feedback throughout, a live coach that names the next key and finger after a
  mistake, generated sound effects with no asset files, visible `·` for spaces in sentence
  lessons, a Shift hint on the opposite hand for capitals, and `F1`/`F2`/`F3` to hide the
  keyboard, sound or hands.
- `ESC` pauses instead of quitting, so nobody loses a lesson by accident.
- Every screen is fully translated between English and Mongolian.

## Lessons

| # | English keys | Mongolian keys | Focus |
|---|---|---|---|
| 1 | F J | Ө Р | Index fingers, home keys |
| 2 | D K | Б О | Middle fingers |
| 3 | S L | Ы Л | Ring fingers |
| 4 | A ; | Й Д | Little fingers — all eight fingers home |
| 5 | – | – | Real home-row words |
| 6 | G H | А Х | Index fingers stretching inward |
| 7 | E I | У Ш | Top row (words start moving) |
| 8 | R U T Y | Ж Г Э Н | Top row, index fingers |
| 9 | W O Q P | Ц Ү Ф З | Top row complete |
| 10 | V B N M | С М И Т | Bottom row, index fingers |
| 11 | C X Z , . | Ё Ь Ч В Я Ю | Bottom row — every letter learned |
| 12 | Shift, space, punctuation | Shift, зай, цэг | Sentences and capitals |

Stars: one for clearing the lesson's accuracy bar, two above the midpoint between that bar and
100%, three at 97%+. A 13th tile on the lesson map is the generated weak-key drill, which unlocks
after lesson 1 and never unlocks lessons itself — it is pure repetition.

## How the hand check works

The game cannot see which finger you use; a keyboard only reports the character. But it can infer
it from **timing**: someone using both hands correctly is markedly faster on alternating-hand
pairs (`F` → `J`) than on same-hand pairs, because the hands move in parallel. Someone moving one
finger to every key shows no such gap.

So the game buckets each keystroke interval by hand pair, compares the medians, and nudges once if
there is no alternation advantage. It discards intervals over 2s (thinking pauses) and under 20ms
(key repeat), and **refuses to guess** below 8 samples per bucket — the result screen says "not
enough typing to tell" rather than inventing a verdict.

Honest limitation: for a true beginner, keystroke intervals are dominated by *visual search time*,
which swamps the hand-movement signal. This check becomes reliable once the learner is past
hunting for keys.

## Download

Standalone builds are attached to each
[release](https://github.com/pivevbeta-code/neon-type-defender/releases) automatically, so a
teacher can download and run the game without installing Python.

| Your computer | File to download |
| --- | --- |
| Windows | `neon-type-defender-windows.exe` |
| Mac, 2020 or newer (Apple M1/M2/M3…) | `neon-type-defender-macos-apple-silicon` |
| Mac, older (Intel) | `neon-type-defender-macos-intel` |
| Linux | `neon-type-defender-linux` |

Not sure which Mac you have? Apple menu → *About This Mac*: if the chip line says "Apple", take the
Apple Silicon file; if it says "Intel", take the Intel one.

The binaries are **not code-signed**, so the operating system will warn about them the first time:

- **Windows** — SmartScreen shows "Windows protected your PC". Click *More info* → *Run anyway*.
- **macOS** — Gatekeeper refuses to open it. Right-click the file → *Open* → *Open*, or run
  `xattr -d com.apple.quarantine neon-type-defender-macos-*` once in Terminal.
- **Linux** — make it executable first: `chmod +x neon-type-defender-linux`.

To run from source instead, see below.

## Install and run

**macOS / Linux**

```bash
git clone https://github.com/pivevbeta-code/neon-type-defender.git
cd neon-type-defender
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/main.py
```

**Windows** — double-click `run_windows.bat`. The first run creates a virtual environment and
installs pygame; after that it opens straight away. If Python is missing, install 3.10+ from
python.org and tick **"Add Python to PATH"**.

**Check a machine before a class:**

```bash
python src/main.py --check     # macOS / Linux
run_windows.bat check          # Windows
```

This prints the Python and pygame versions, the chosen font and whether it can render Cyrillic,
the save folder, audio availability and the Mongolian word count. `Cyrillic : OK` means the
Mongolian lessons will display correctly.

**Package as a single executable** (handy for a computer lab):

```bash
python -m pip install pyinstaller

# macOS / Linux
pyinstaller --onefile --windowed --add-data "src/words_mn.txt:." src/main.py

# Windows (note the semicolon)
pyinstaller --onefile --windowed --add-data "src/words_mn.txt;." src/main.py
```

Releases are built this way automatically, so you normally do not need to run it yourself.

## Controls

Start screen: click your name, or pick it with the arrow keys and press `Enter`.

Main menu:

- `1` / `2` — English / Mongolian
- `3` / `4` / `5` — Training / Words / Sentences
- `←` `→` — choose lesson, `↑` `↓` — move a row on the lesson map
- `E` / `N` / `H` — Easy / Normal / Hard (challenge modes)
- `T` — keyboard tutorial
- `Enter` or the START button — begin
- Top right — `Change student` and `Rename`

While typing:

- `ESC` — pause (it does not quit). **Space is a typing key and never pauses.**
- `Enter` during the countdown — start immediately
- `F1` keyboard, `F2` sound, `F3` hands
- `R` restart, `M` main menu

Pause, result and lesson-map buttons all work with the mouse.

## Challenge modes

Easy gives 8 lives with one slow word at a time, Normal 5 lives, Hard 3 lives with faster words
and several on screen from level 2. Words and Sentences are available in both languages. A combo
system multiplies score at 10 and 25 correct keystrokes in a row, and clearing level 5 wins. High
scores are stored in `highscore.json`.

## Notes and limitations

- **Mongolian lessons need the OS keyboard set to Mongolian** (macOS: *Settings → Keyboard → Input
  Sources → Mongolian*; Windows: add the Mongolian language). If you forget, the game detects it
  and tells you which key to press instead of counting mistakes.
- **Windows and Linux are exercised by CI** on real runners, but the game has only been *played*
  by hand on macOS. Run `--check` on one machine before deploying to a lab.
- **The game cannot verify which finger you actually use.** It shows and infers, but a determined
  learner can finish every lesson with one finger. The timing check above is a heuristic.
- **The Mongolian word lists would benefit from a native speaker's review.** Short repetition
  drills are meaningless on purpose, but the items presented as words should all be real words.
- `progress.json` and `highscore.json` are created on first play and stay on that computer. They
  are in `.gitignore` and never uploaded. A corrupted or hand-edited file is sanitised rather than
  crashing the game. If the program folder is read-only, saves go to `%APPDATA%` on Windows or
  your home directory elsewhere.

## Tests

The game is covered by a headless end-to-end suite that drives the real game loop with synthetic
key events — no display or sound card needed:

```bash
python tests/test_game.py            # full run, a few minutes
python tests/test_game.py --quick    # fast subset
python tests/test_game.py --shots out/   # also write screenshots to out/
```

CI runs the suite and `--check` on Linux, macOS **and Windows** across Python 3.10 and 3.13 for
every push; the badge at the top of this page reports the current result.

It plays every lesson in both languages to completion, sweeps every practice mode and difficulty,
and asserts the behaviour that matters for beginners: a wrong keyboard layout or a reflex space is
never counted as a mistake, a mid-word space still is, each student's progress stays separate, the
adaptive drill targets keys the learner actually misses, the two-hand check stays silent when it
has too little data, and a corrupted save file is repaired rather than crashing the game. It also
verifies that every lesson item is typeable on that language's keyboard layout and only uses keys
the curriculum has already introduced.

## Project structure

```text
neon-type-defender/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── requirements.txt
├── run_windows.bat
├── .github/workflows/    # CI and release automation
├── docs/                 # screenshots used by this README
├── src/
│   ├── main.py
│   └── words_mn.txt
├── tests/
│   └── test_game.py
└── .gitignore
```

A single-file game in `src/main.py`, built on pygame with no other dependencies. It is organised
as a state machine (`profile → menu → countdown → playing → paused → result`), with `TypingGame`
owning the loop and small classes for the falling words, word bank, score keeping, generated
sounds and visual effects. Source comments are written in Mongolian.

## Contributing

New languages, native-speaker review of the word lists, and testing on hardware I do not have are
all genuinely useful — see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

MIT — see [LICENSE](LICENSE).

The release binaries bundle [pygame](https://github.com/pygame/pygame), which is licensed under
LGPL-2.1. To use a different pygame version, run the game from source instead.

---

## Монголоор

**Neon Type Defender** — Англи болон Монгол Кирилл дээр харахгүйгээр бичиж сурах тоглоом. 10-12
насны, keyboard-той анх танилцаж байгаа хүүхдэд зориулсан.

- **Хичээл тутам ердөө 2 шинэ товч** — `Ө Р`-ээс бүх үсэг хүртэл 12 шат
- **Дэлгэц дээр keyboard**: дараа дарах товч анивчиж, дарах хуруу тодорно. Гар доош харах
  шаардлагагүй тул зөв дадал эхнээсээ тогтоно
- **1-6 хичээлд үг унахгүй**, зогсож хүлээнэ. 7-оос аажмаар унаж эхэлнэ
- **Хурд биш зөв бичилтээр** давшина (1-4 хичээл 70%, 5-8 нь 80%, дараа нь 85%)
- **Товч бүр дээр хурууны дугаар** (1 чигчий … 4 долоовор, T эрхий) — өнгө ялгаж хардаггүй
  хүүхэд ч ойлгоно
- **Сул товчны адаптив дасгал** — хамгийн их алддаг товчнууд дээр давталтыг төвлөрүүлнэ
- **Нэг хуруугаар бичиж байгааг** цохилтын хугацаагаар мэдэж, зөөлөн сануулна
- **Гарын хэл буруу байхыг** мэдээд алдаа гэж тооцохгүй, `Win + Space` (Mac: `Ctrl + Space`)
  дарахыг заана
- **Сурагч тус бүрийн профайл** (12 нэр, хулганаар сонгоно) — нэг компьютерийг анги хуваан
  ашиглахад явц хоорондоо холилдохгүй
- **Хичээл 3-4 минут** давталттай, 3 дахин давтахыг зөвлөнө
- 10 минут дасгалласны дараа амралт санал болгоно
- `ESC` нь тоглоомыг хаахгүй, зөвхөн түр зогсооно

**Ажиллуулах:** Хамгийн хялбар нь [release](https://github.com/pivevbeta-code/neon-type-defender/releases)-ээс
өөрийн системд тохирох файлыг татах (Python суулгах шаардлагагүй): Windows бол
`...-windows.exe`, шинэ Mac (Apple M1/M2/M3) бол `...-macos-apple-silicon`, хуучин Mac бол
`...-macos-intel`, Linux бол `...-linux`. Файл гарын үсэггүй тул анх нээхэд Windows
"More info → Run anyway", macOS дээр баруун товч → *Open* гэж зөвшөөрөх хэрэгтэй.

Эсвэл эх кодоос: Windows дээр `run_windows.bat` дээр давхар дарна. Mac дээр:

```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements.txt
python src/main.py
```

**Ангид тараахаас өмнө** `python src/main.py --check` ажиллуулж, `Cyrillic : OK` гэж гарахыг
шалгаарай.

**Анхаарах:** Монгол хичээлд компьютерын гарын хэл Монгол байх шаардлагатай. Windows, Linux дээр
тестийг CI автоматаар ажиллуулдаг ч тоглоомыг гараар зөвхөн macOS дээр туршсан тул ангид
тараахаасаа өмнө нэг компьютер дээр `--check` ажиллуулаарай. Монгол үгсийг багш хүнээр хянуулах нь
зүйтэй. Хүүхдийн явц зөвхөн тухайн компьютер дээр хадгалагдаж, хаана ч илгээгддэггүй.
