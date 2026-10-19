# Contributing

Thanks for looking. This project teaches children to touch type, so the bar for changes is
"does this help a beginner learn", not "is this a neat feature".

## Getting set up

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python src/main.py
```

Before opening a pull request:

```bash
python src/main.py --check         # verify your machine can run it
python tests/test_game.py          # full suite, a few minutes
python tests/test_game.py --quick  # fast subset while iterating
```

CI runs the suite on Linux, macOS and Windows across Python 3.10 and 3.13. A pull request needs a
green run.

## The most useful contributions

**A new language.** This is the highest-value change. A language needs four things:

1. An entry in `UI_TEXT` in `src/ui_text.py` with every key translated — the tests assert that both languages define
   exactly the same set of keys, so a missing string fails CI.
2. A keyboard layout in `KEYBOARD_ROWS` in `src/main.py` describing the physical rows, plus the two home keys in
   `HOME_KEYS`.
3. A finger map so every letter resolves to a finger (see `MN_KEY_TO_FINGER` for the pattern).
4. A course in `TRAINING_LESSONS` in `src/curriculum.py` that adds small groups of keys and
   practices every letter. Keep existing lesson IDs stable when extending a course.

After changing any of those, run `python tools/export_curriculum.py` to refresh
`data/curriculum.json`. That file mirrors the curriculum for front-ends that cannot import
pygame; the tests fail if it drifts from the Python definitions.

The tests check that every lesson item is typeable on that layout, that every character maps to a
finger, that every alphabet letter is introduced and practiced, and that no drill uses a key
the course has not introduced yet. Please have a native
speaker check any word lists.

**Reviewing the Mongolian word lists.** The lessons were written without a native speaker's
review. Short repetition drills (`өө`, `ббоо`) are meaningless on purpose, but anything presented
as a word should be a real word. Corrections are very welcome.

**Testing on hardware we do not have.** Different keyboard layouts, Linux desktops, small screens
and low-DPI displays. Bug reports with a screenshot and the output of `python src/main.py --check`
are genuinely useful.

**Accessibility.** The game already prints finger numbers on keys so it does not depend on colour
vision. Larger text, keyboard-only navigation and screen-reader considerations are open ground.

## What to keep in mind

- **Space is a typing key.** It must never trigger a menu action. A reflex space after a finished
  word is deliberately not counted as a mistake.
- **Do not punish the learner for the computer's configuration.** A wrong OS keyboard layout is
  detected and explained, not scored as mistakes.
- **Accuracy gates progress, not speed.** Please do not add speed requirements to the guided
  course.
- **Nothing leaves the machine.** No telemetry, no network calls, no accounts. Progress lives in a
  local JSON file that is sanitised on load rather than trusted.
- Source comments are written in Mongolian; matching the surrounding style is appreciated but not
  required.

## Reporting a bug

Include what you expected, what happened, your OS, and the output of `python src/main.py --check`.
If it is a visual problem, a screenshot saves a lot of guessing.
