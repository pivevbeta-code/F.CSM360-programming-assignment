"""Headless end-to-end tests for Neon Type Defender.

Drives the real TypingGame with synthetic key events through every screen, both
languages, every lesson, every practice mode and difficulty, and asserts the
behaviour that matters for beginners: no wrong-layout or reflex-space press is
ever counted as a mistake, progress stays separate per student, the adaptive
weak-key drill targets keys the learner actually misses, and a corrupt save file
is repaired instead of crashing the game.

Runs headless (SDL dummy drivers) so it needs no display or sound card.

    python tests/test_game.py                 # full run, a few minutes
    python tests/test_game.py --quick         # fast subset
    python tests/test_game.py --shots out/    # also save screenshots to out/

Exits 0 when everything passes, 1 otherwise.
"""
import json
import os
import sys
import tempfile
import traceback
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

QUICK = "--quick" in sys.argv
SHOTS = None
if "--shots" in sys.argv:
    SHOTS = os.path.abspath(sys.argv[sys.argv.index("--shots") + 1])
    os.makedirs(SHOTS, exist_ok=True)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import main  # noqa: E402
import pygame  # noqa: E402

# Never touch a real player's saved progress: redirect saves to a temp folder.
TMP = Path(tempfile.mkdtemp(prefix="neon-type-defender-tests-"))
main.SAVE_FILE = TMP / "highscore.json"
main.PROGRESS_FILE = TMP / "progress.json"

CHALLENGE_LANGUAGES = () if QUICK else ("en", "mn")

failures = []
notes = []


def shot(game, name):
    game.draw()  # always exercise the draw path, even when not saving
    if SHOTS:
        pygame.image.save(game.screen, os.path.join(SHOTS, name + ".png"))


def press(game, unicode_char="", key=0, mod=0):
    event = pygame.event.Event(pygame.KEYDOWN, key=key, unicode=unicode_char, mod=mod)
    pygame.event.post(event)
    game.handle_events()


def type_char(game, ch):
    key = 0
    if ch == " ":
        key = pygame.K_SPACE
    elif ch.isascii():
        key = ord(ch.lower())
        if key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_TAB):
            key = 0
    press(game, ch, key)


def expected_char(game):
    if game.target is not None and game.target.remaining:
        return game.target.remaining[0]
    if game.words:
        word = max(game.words, key=lambda w: w.y)
        if word.remaining:
            return word.remaining[0]
    return None


def run_frames(game, count, dt=1 / 60):
    for _ in range(count):
        game.handle_events()
        game.update(dt)
        game.draw()


def play_until_done(game, label, max_steps=4000, mistakes=0, upfront_mistakes=0):
    """Type the correct next character until the lesson/level ends.

    `mistakes` deliberate wrong keys are made first (bounded, so the training
    retry queue must actually drain for the lesson to complete).
    """
    steps = 0
    typed = 0
    made = 0
    for _ in range(upfront_mistakes):
        # Bad keys before any correct one, so accuracy really drops.
        ch = expected_char(game) or "a"
        type_char(game, "q" if ch.lower() != "q" else "w")
        game.update(1 / 60)
    while game.state in ("countdown", "playing") and steps < max_steps:
        steps += 1
        if game.state == "countdown":
            game.update(0.2)
            game.draw()
            continue
        ch = expected_char(game)
        if ch is None:
            game.update(1 / 60)
            game.draw()
            continue
        if made < mistakes and typed and typed % 3 == 0:
            wrong = "q" if ch.lower() != "q" else "w"
            type_char(game, wrong)  # deliberate mistake to exercise coach + retry queue
            made += 1
        type_char(game, ch)
        typed += 1
        game.update(1 / 60)
        game.draw()
    if mistakes and game.training_retry_queue:
        failures.append(f"{label}: retry queue not drained: {game.training_retry_queue}")
    if game.state in ("countdown", "playing"):
        failures.append(f"{label}: did not finish in {max_steps} steps (state={game.state})")
    return steps


def check_no_horizontal_overflow(game, label):
    """Every rect the game reports should sit inside the window."""
    rect_groups = [
        game.menu_button_rects(), game.practice_button_rects(),
        game.training_lesson_button_rects(), game.difficulty_button_rects(),
    ]
    for group in rect_groups:
        for entry in group:
            rect = entry[0]
            if rect.left < 0 or rect.right > main.WIDTH or rect.bottom > main.HEIGHT:
                failures.append(f"{label}: rect {rect} outside window")
    for group in (game.start_button_rects(), game.tutorial_button_rects(),
                  game.back_button_rects(), game.pause_button_rects(),
                  game.game_over_button_rects()):
        for rect, _, _ in group:
            if rect.left < 0 or rect.right > main.WIDTH or rect.bottom > main.HEIGHT:
                failures.append(f"{label}: rect {rect} outside window")
    for row in game.keyboard_geometry():
        for rect, cap, finger in row:
            if rect.left < 0 or rect.right > main.WIDTH or rect.bottom > main.HEIGHT:
                failures.append(f"{label}: key {cap} rect {rect} outside window")
    for rect, index in game.training_lesson_button_rects():
        if rect.colliderect(game.training_lesson_rect()):
            failures.append(f"{label}: lesson {index + 1} overlaps the lesson description")
    space = game.space_key_rect()
    if space.bottom > main.HEIGHT:
        failures.append(f"{label}: space bar {space} below window")


def check_lesson_data():
    """Every lesson item must be typeable with keys the lesson has introduced."""
    for language, lessons in main.TRAINING_LESSONS.items():
        seen = set()
        for number, lesson in enumerate(lessons, start=1):
            for field in ("id", "title", "focus", "new_keys", "tip", "goal", "sentence", "fall", "items"):
                if field not in lesson:
                    failures.append(f"{language} lesson {number}: missing field {field}")
            if lesson["id"] in seen:
                failures.append(f"{language} lesson {number}: duplicate id {lesson['id']}")
            seen.add(lesson["id"])
            unique_items = set(lesson["items"])
            if len(unique_items) < lesson["goal"]:
                notes.append(
                    f"{language} L{number}: {len(unique_items)} unique items for goal {lesson['goal']} (will repeat)"
                )
            for item in lesson["items"]:
                for ch in item:
                    if ch == " ":
                        continue
                    if main.key_position(ch, language) is None:
                        failures.append(f"{language} L{number}: '{item}' char '{ch}' not on the keyboard layout")
                    if main.finger_for_letter(ch, language) is None:
                        failures.append(f"{language} L{number}: '{item}' char '{ch}' has no finger mapping")

        # Cumulative-key check: a drill lesson may only use letters already taught.
        taught = set()
        for number, lesson in enumerate(lessons, start=1):
            new_keys = [k for k in lesson["new_keys"].replace("-", " ").split() if len(k) == 1]
            taught.update(k.lower() for k in new_keys)
            if lesson["sentence"]:
                continue
            for item in lesson["items"]:
                for ch in item:
                    if ch.lower() not in taught and ch != " ":
                        failures.append(
                            f"{language} L{number} ('{lesson['title']}'): item '{item}' uses "
                            f"'{ch}' before it is introduced"
                        )

        layout_letters = {key.casefold() for keys, _ in main.KEYBOARD_ROWS[language]
                          for key in keys if key.isalpha()}
        practiced = {ch.casefold() for lesson in lessons for item in lesson["items"]
                     for ch in item if ch.isalpha()}
        for label, letters in (("introduced", taught), ("practiced", practiced)):
            missing = layout_letters - letters
            if missing:
                failures.append(f"{language}: letters never {label}: {' '.join(sorted(missing))}")
        notes.append(f"{language}: curriculum covers all {len(layout_letters)} keyboard letters")


def check_ui_text_parity():
    """Both languages must define exactly the same set of UI keys.

    CONTRIBUTING.md promises this to anyone adding a language, so it has to be
    enforced here rather than left to review.
    """
    languages = sorted(main.UI_TEXT)
    reference = languages[0]
    reference_keys = set(main.UI_TEXT[reference])
    for language in languages[1:]:
        keys = set(main.UI_TEXT[language])
        for missing in sorted(reference_keys - keys):
            failures.append(f"UI_TEXT['{language}'] is missing key '{missing}'")
        for extra in sorted(keys - reference_keys):
            failures.append(f"UI_TEXT['{language}'] has key '{extra}' that '{reference}' lacks")
    for language in languages:
        for key, value in main.UI_TEXT[language].items():
            if not isinstance(value, str) or not value.strip():
                failures.append(f"UI_TEXT['{language}']['{key}'] is empty")
    notes.append(f"UI_TEXT: {len(reference_keys)} keys x {len(languages)} languages")


def check_caps_lock():
    """Caps Lock must not turn a correct keypress into a mistake."""
    for language in ("en", "mn"):
        game = main.TypingGame()
        game.select_profile(0)
        game.select_language(language)
        game.training_lesson_index = 0
        game.start_game(language)
        game.state = "playing"
        for _ in range(400):
            game.update(1 / 60)
            if game.words:
                break
        if not game.words:
            failures.append(f"caps lock check ({language}): no word spawned")
            continue
        target = game.words[0].remaining
        for ch in target:
            key = ord(ch.lower()) if ch.isascii() else 0
            press(game, ch.upper(), key, pygame.KMOD_CAPS)
        if game.score.mistakes:
            failures.append(
                f"caps lock ({language}): typing '{target}' with Caps Lock on "
                f"scored {game.score.mistakes} mistakes, expected 0"
            )
        if game.score.correct != len(target):
            failures.append(
                f"caps lock ({language}): {game.score.correct}/{len(target)} letters accepted"
            )
        if not game.caps_warning:
            failures.append(f"caps lock ({language}): no warning shown to the learner")
        notes.append(
            f"caps lock ({language}): '{target}' typed with Caps Lock on -> "
            f"{game.score.correct} correct, {game.score.mistakes} mistakes, warning shown"
        )


def check_caps_lock_without_os_flag():
    """The fix must not depend on the OS reporting Caps Lock.

    A remapped keyboard, a platform that does not set KMOD_CAPS, or a child
    holding Shift all produce an uppercase character with no Caps Lock flag.
    Lessons 1-11 contain no capitals, so case must simply not matter there.
    """
    for language in ("en", "mn"):
        game = main.TypingGame()
        game.select_profile(0)
        game.select_language(language)
        game.training_lesson_index = 0
        game.start_game(language)
        game.state = "playing"
        for _ in range(400):
            game.update(1 / 60)
            if game.words:
                break
        if not game.words:
            failures.append(f"caps (no flag, {language}): no word spawned")
            continue
        if game.needs_exact_case():
            failures.append(
                f"caps (no flag, {language}): lesson 1 should not require exact case"
            )
        target = game.words[0].remaining
        for ch in target:
            key = ord(ch.lower()) if ch.isascii() else 0
            press(game, ch.upper(), key, 0)  # mod=0: OS reports nothing
        if game.score.mistakes or game.score.correct != len(target):
            failures.append(
                f"caps (no flag, {language}): '{target}' typed uppercase gave "
                f"{game.score.correct} correct / {game.score.mistakes} mistakes"
            )
        else:
            notes.append(
                f"caps lock ({language}): uppercase accepted even with no OS flag"
            )


def check_capitals_lesson_still_strict():
    """Lesson 12 teaches Shift, so there case must still be enforced."""
    for language in ("en", "mn"):
        game = main.TypingGame()
        game.select_profile(0)
        game.select_language(language)
        lessons = main.TRAINING_LESSONS[language]
        game.progress[language]["unlocked"] = len(lessons)
        game.training_lesson_index = next(index for index, lesson in enumerate(lessons) if lesson["sentence"])
        game.start_game(language)
        if not game.needs_exact_case():
            failures.append(
                f"{language} sentence lesson teaches capitals but does not require exact case"
            )
        else:
            notes.append(f"{language} sentence lesson: capitals still require Shift")


def check_key_stats_cleared_after_merge():
    """Merging session stats must empty the counters, so nothing double-counts."""
    game = main.TypingGame()
    game.select_profile(0)
    game.select_language("en")
    game.score.key_hits = {"f": 4}
    game.score.key_misses = {"j": 2}
    game.merge_key_stats()
    if game.score.key_hits or game.score.key_misses:
        failures.append("merge_key_stats left session counters in place")
    game.merge_key_stats()  # a second merge must be a no-op
    stored = game.progress["en"]["keys"]
    if stored.get("f", {}).get("hits") != 4 or stored.get("j", {}).get("misses") != 2:
        failures.append(f"merging twice double-counted: {stored}")
    else:
        notes.append("merging session stats twice does not double-count")


def check_language_detection():
    """A Mongolian system should open in Mongolian."""
    saved = {name: os.environ.get(name) for name in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE")}
    try:
        for name in saved:
            os.environ.pop(name, None)
        os.environ["LANG"] = "mn_MN.UTF-8"
        if main.detect_language() != "mn":
            failures.append("a mn_MN system should default to Mongolian")
        os.environ["LANG"] = "en_US.UTF-8"
        if main.detect_language() != "en":
            failures.append("an en_US system should default to English")
        notes.append("startup language follows the OS locale, overridable on the profile screen")
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def check_profile_language():
    """Each student keeps their own language, and it survives a reload."""
    game = main.TypingGame()
    game.select_profile(0)
    game.select_language("mn")
    game.select_profile(1)
    game.select_language("en")
    game.persist_progress()

    reloaded = main.TypingGame()
    reloaded.select_profile(0)
    if reloaded.language != "mn":
        failures.append(f"student 1 should reopen in Mongolian, got {reloaded.language}")
    reloaded.select_profile(1)
    if reloaded.language != "en":
        failures.append(f"student 2 should reopen in English, got {reloaded.language}")

    # The profile screen must expose the choice before a name is picked.
    if len(reloaded.profile_language_rects()) != 2:
        failures.append("profile screen should offer both languages")
    notes.append("each student reopens in their own language, chosen on the profile screen")


def check_profile_key_stats_isolated():
    """Switching student must not carry the previous child's mistakes over."""
    game = main.TypingGame()
    game.select_profile(0)
    game.score.key_misses = {"j": 12}
    game.score.key_hits = {"f": 3}
    game.select_profile(1)
    if game.score.key_misses or game.score.key_hits:
        failures.append(
            f"switching student kept session key stats: "
            f"hits={game.score.key_hits} misses={game.score.key_misses}"
        )
    notes.append("switching student clears the previous child's session key stats")


def check_sentence_knockback():
    """Slow correct typing must not keep a sentence safe indefinitely."""
    game = main.TypingGame()
    game.select_profile(0)
    for language in ("en", "mn"):
        for difficulty in ("easy", "normal", "hard"):
            game.practice_mode = "sentences"
            game.difficulty = difficulty
            game.start_game(language)
            press(game, "", pygame.K_RETURN)
            run_frames(game, 3)
            word = game.words[0]
            label = f"{language} sentences {difficulty}"
            word.y = main.DANGER_LINE - 150
            start_y = word.y
            type_char(game, word.remaining[0])
            expected_push = 2 if difficulty == "hard" else 3
            if abs(word.y - (start_y - expected_push)) > 0.001:
                failures.append(f"{label}: correct-key knockback is not visible")
            start_y = word.y
            wrong = "as" if language == "en" else "ас"
            type_char(game, next(ch for ch in wrong if ch != word.remaining[0].lower()))
            expected_pull = {"easy": 0, "normal": 7, "hard": 12}[difficulty]
            if abs(word.y - (start_y + expected_pull)) > 0.001:
                failures.append(f"{label}: mistake pull is too strong")
            word.y = main.DANGER_LINE - word.speed * 4
            lives = game.score.lives
            for _ in range(8):
                type_char(game, word.remaining[0])
                run_frames(game, 60)
                if word not in game.words:
                    break
            if game.score.lives != lives - 1:
                failures.append(f"{label}: slow correct typing prevented losing a life")
            else:
                notes.append(f"{label}: slow correct typing can still lose a life")


def check_course_extension():
    """Old Mongolian completions must keep their records and reach the new keys."""
    for stars, expected in ((3, 13), (0, 12), ("bad", 12)):
        record = {"accuracy": 100, "stars": stars, "runs": 2}
        keys = {"ө": {"hits": 12, "misses": 2}}
        saved = {
            "en": {"unlocked": 12, "best": {"l12": record}},
            "mn": {"unlocked": 12, "best": {"l12": record}, "keys": keys},
        }
        progress = main.sanitize_progress(saved)
        if progress["mn"]["unlocked"] != expected or progress["en"]["unlocked"] != 12:
            failures.append(f"old completion unlock changed incorrectly: {progress}")
        if progress["mn"]["best"]["l12"] != record or progress["mn"]["keys"] != keys:
            failures.append("extending the course lost old stars, runs or key statistics")
    notes.append("old Mongolian completions keep their records and unlock lesson 13")


def check_curriculum_export():
    """data/curriculum.json must still match the Python curriculum definitions.

    The JSON is a mirror for other front-ends, so a lesson edit that forgets to
    re-run tools/export_curriculum.py has to fail here rather than ship a stale
    copy.
    """
    exported = ROOT / "data" / "curriculum.json"
    if not exported.exists():
        failures.append("data/curriculum.json is missing - run tools/export_curriculum.py")
        return
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import export_curriculum
    except ImportError as error:
        failures.append(f"cannot import the curriculum exporter: {error}")
        return
    expected = export_curriculum.serialise(export_curriculum.build())
    if exported.read_text(encoding="utf-8") != expected:
        failures.append(
            "data/curriculum.json is out of date - run tools/export_curriculum.py"
        )
        return
    data = json.loads(expected)
    for language, lessons in main.TRAINING_LESSONS.items():
        if len(data["lessons"][language]) != len(lessons):
            failures.append(f"exported {language} lesson count does not match main.py")
        for exported_lesson, lesson in zip(data["lessons"][language], lessons):
            if exported_lesson["items"] != list(lesson["items"]):
                failures.append(f"exported {language} {lesson['id']} items differ from main.py")
    notes.append(
        f"curriculum.json in sync: {sum(len(v) for v in data['lessons'].values())} lessons, "
        f"{len(data['ui_text']['mn'])} UI strings per language"
    )


def main_test():
    check_lesson_data()
    check_curriculum_export()
    check_ui_text_parity()
    check_caps_lock()
    check_caps_lock_without_os_flag()
    check_capitals_lesson_still_strict()
    check_key_stats_cleared_after_merge()
    check_language_detection()
    check_profile_language()
    check_profile_key_stats_isolated()
    check_sentence_knockback()
    check_course_extension()

    game = main.TypingGame()
    notes.append(f"sound enabled={game.sound.enabled}")
    if game.state != "profile":
        failures.append(f"game should start on the profile screen, got {game.state}")
    game.select_profile(0)
    if game.state != "menu":
        failures.append("selecting a student should open the menu")

    # ---- menus, tutorial ----
    for language in ("en", "mn"):
        game.select_language(language)
        for practice in ("training", "words", "sentences"):
            game.practice_mode = practice
            if practice == "training":
                game.sync_training_lesson()
            game.state = "menu"
            shot(game, f"menu_{language}_{practice}")
            check_no_horizontal_overflow(game, f"menu_{language}_{practice}")
        game.practice_mode = "training"
        game.progress[language]["unlocked"] = len(main.TRAINING_LESSONS[language])
        game.set_training_lesson(0)
        press(game, "", pygame.K_DOWN)
        rects = dict((index, rect) for rect, index in game.training_lesson_button_rects())
        selected = rects[game.training_lesson_index]
        if selected.left != rects[0].left or selected.top <= rects[0].top:
            failures.append(f"{language}: DOWN did not select the tile below")
        press(game, "", pygame.K_UP)
        if game.training_lesson_index != 0:
            failures.append(f"{language}: UP did not return to the first tile")
        game.state = "tutorial"
        shot(game, f"tutorial_{language}")

    # ---- every training lesson, both languages ----
    for language in ("en", "mn"):
        game.select_language(language)
        game.practice_mode = "training"
        lessons = main.TRAINING_LESSONS[language]
        indices = [0, 6] + list(range(11, len(lessons))) if QUICK else range(len(lessons))
        for index in indices:
            game.progress[language]["unlocked"] = len(lessons)  # unlock for testing
            ok = game.set_training_lesson(index)
            if not ok:
                failures.append(f"{language}: could not select lesson {index + 1}")
                continue
            game.start_game(language)
            if game.state != "countdown":
                failures.append(f"{language} L{index + 1}: state {game.state} after start")
            run_frames(game, 3)
            if index in (0, 7):
                shot(game, f"countdown_{language}_L{index + 1}")
            press(game, "", pygame.K_RETURN)  # skip countdown
            run_frames(game, 3)
            if index in (0, 4, 7, 11) or index >= 12:
                shot(game, f"play_{language}_L{index + 1}")
            calm = game.calm_lesson()
            expect_hover = not lessons[index].get("fall", True)
            if game.words and game.words[0].hover != expect_hover:
                failures.append(f"{language} L{index + 1}: hover={game.words[0].hover}, expected {expect_hover}")
            if calm != expect_hover:
                failures.append(f"{language} L{index + 1}: calm_lesson mismatch")
            play_until_done(game, f"{language} L{index + 1}", mistakes=4 if index == 0 else 0)
            if game.state != "game_over":
                failures.append(f"{language} L{index + 1}: ended in state {game.state}")
            if index in (0, 11) or index >= 12:
                shot(game, f"result_{language}_L{index + 1}")
            # pause screen render
            saved = game.state
            game.state = "paused"
            if index == 0:
                shot(game, f"pause_{language}")
            game.state = saved

    # ---- challenge modes ----
    for language in CHALLENGE_LANGUAGES:
        game.select_language(language)
        for practice in ("words", "sentences"):
            for difficulty in ("easy", "normal", "hard"):
                game.practice_mode = practice
                game.difficulty = difficulty
                game.start_game(language)
                press(game, "", pygame.K_RETURN)
                run_frames(game, 5)
                if language == "en" and difficulty == "normal":
                    shot(game, f"play_{language}_{practice}_{difficulty}")
                steps = play_until_done(game, f"{language} {practice} {difficulty}", max_steps=25000)
                notes.append(f"{language} {practice} {difficulty}: finished in {steps} steps, state={game.state}")
                if language == "en" and practice == "words" and difficulty == "normal":
                    shot(game, f"result_{language}_{practice}")

    # ---- losing a life / game over path ----
    game.select_language("en")
    game.practice_mode = "words"
    game.difficulty = "hard"
    game.start_game("en")
    press(game, "", pygame.K_RETURN)
    for _ in range(3000):
        game.update(1 / 30)
        game.draw()
        if game.state == "game_over":
            break
    if game.state != "game_over":
        failures.append("idle hard run never reached game over")
    else:
        notes.append("idle run reached game over (lives lost) as expected")
        shot(game, "result_gameover")

    # ---- toggles ----
    game.state = "menu"
    for key in (pygame.K_F1, pygame.K_F2, pygame.K_F3):
        press(game, "", key)
    if game.show_keyboard or game.show_hands:
        failures.append("F1/F3 toggles did not turn the helpers off")
    game.draw()
    for key in (pygame.K_F1, pygame.K_F2, pygame.K_F3):
        press(game, "", key)
    if not (game.show_keyboard and game.show_hands):
        failures.append("F1/F3 toggles did not turn the helpers back on")

    # ---- keyboard-hidden render path ----
    game.practice_mode = "training"
    game.set_training_lesson(0)
    game.start_game("en")
    press(game, "", pygame.K_RETURN)
    run_frames(game, 2)
    game.show_keyboard = False
    game.show_hands = False
    shot(game, "play_no_helpers")
    game.show_keyboard = True
    game.show_hands = True

    # ---- cross-platform readiness ----
    report = main.environment_report()
    for field in ("Python", "pygame", "platform", "font", "Cyrillic", "save folder", "sound", "mn words"):
        if field not in report:
            failures.append(f"environment report missing '{field}'")
    if "Cyrillic    : OK" not in report:
        failures.append("chosen font cannot render Cyrillic on this machine")
    else:
        notes.append("environment check reports a Cyrillic-capable font")

    # The font picker must reject a Latin-only font in favour of a Cyrillic one.
    if not main.font_has_cyrillic(pygame.font.Font(main.find_font_path(), 20)):
        failures.append("find_font_path returned a font without Cyrillic")
    # A font that definitely lacks Cyrillic must be detected as such.
    latin_only = pygame.font.match_font("applesymbols") or pygame.font.match_font("zapfdingbats")
    if latin_only:
        if main.font_has_cyrillic(pygame.font.Font(latin_only, 20)):
            notes.append(f"note: {os.path.basename(latin_only)} reported as Cyrillic-capable (may be true)")
        else:
            notes.append("font_has_cyrillic correctly rejects a symbol-only font")

    # The layout shortcut must match the running OS, not be hard-coded.
    shortcut = main.layout_shortcut_text()
    expected = {"win32": "Win + Space", "darwin": "Ctrl + Space"}.get(sys.platform, "Super + Space")
    if shortcut != expected:
        failures.append(f"layout shortcut '{shortcut}' wrong for {sys.platform}")
    if "Ctrl + Space" in main.UI_TEXT["en"]["layout_shortcut"]:
        failures.append("layout shortcut string is still hard-coded")
    else:
        notes.append(f"layout shortcut is OS-aware: '{shortcut}' on {sys.platform}")

    if not main.SAVE_DIR.exists():
        failures.append(f"save dir does not exist: {main.SAVE_DIR}")
    if (main.PROJECT_DIR / ".ntd_write_test").exists():
        failures.append("write-probe file was left behind")

    # ---- practice volume ----
    for language, lessons in main.TRAINING_LESSONS.items():
        for number, lesson in enumerate(lessons, start=1):
            keystrokes = lesson["goal"] * (sum(len(i) for i in lesson["items"]) / len(lesson["items"]))
            if keystrokes < 60:
                failures.append(f"{language} L{number}: only ~{keystrokes:.0f} keystrokes, too short to build memory")
    sample = main.TRAINING_LESSONS["en"][0]
    strokes = sample["goal"] * (sum(len(i) for i in sample["items"]) / len(sample["items"]))
    notes.append(f"lesson 1 is now {sample['goal']} targets (~{strokes:.0f} keystrokes)")

    # ---- wrong keyboard layout must never be counted as the child's mistake ----
    for language, wrong_char, right_char in (("mn", "f", "ө"), ("en", "ф", "f")):
        game.select_language(language)
        game.practice_mode = "training"
        game.progress[language]["unlocked"] = 12
        game.set_training_lesson(0)
        game.start_game(language)
        press(game, "", pygame.K_RETURN)
        run_frames(game, 2)
        before = (game.score.typed, game.score.mistakes, game.score.correct)
        for _ in range(main.LAYOUT_WARNING_STREAK):
            type_char(game, wrong_char)
        if (game.score.typed, game.score.mistakes, game.score.correct) != before:
            failures.append(f"{language}: wrong-layout keys counted as mistakes")
        if not game.layout_warning:
            failures.append(f"{language}: no layout warning after {main.LAYOUT_WARNING_STREAK} wrong-script keys")
        if game.state != "playing":
            failures.append(f"{language}: wrong-layout keys changed state to {game.state}")
        shot(game, f"layout_warning_{language}")
        # one correct-script key clears it
        type_char(game, right_char)
        if game.layout_warning or game.wrong_layout_streak:
            failures.append(f"{language}: layout warning did not clear after a correct key")
    notes.append("wrong-layout keys are ignored, warned about, and cleared on a correct key")

    if main.wrong_keyboard_layout(".", "mn") or main.wrong_keyboard_layout(" ", "en"):
        failures.append("punctuation wrongly treated as a layout problem")
    if not main.is_cyrillic("ө") or not main.is_cyrillic("ү") or main.is_cyrillic("f"):
        failures.append("is_cyrillic wrong")

    # ---- student profiles ----
    game.state = "profile"
    shot(game, "profile_screen")
    if len(game.profiles) != main.PROFILE_COUNT:
        failures.append(f"expected {main.PROFILE_COUNT} profile slots, got {len(game.profiles)}")
    if game.profile_label(3) != f"{game.ui('student')} 4":
        failures.append(f"default profile label wrong: {game.profile_label(3)}")

    # give profile 0 some progress, then switch to profile 1: it must be untouched
    game.select_profile(0)
    game.progress["en"]["unlocked"] = 5
    game.progress["en"]["keys"] = {"f": {"hits": 10, "misses": 4}}
    game.persist_progress()
    game.select_profile(1)
    if game.progress["en"]["unlocked"] != 1 or game.progress["en"]["keys"]:
        failures.append(f"profile 2 inherited profile 1 data: {game.progress['en']}")
    else:
        notes.append("each student's progress is separate")
    game.progress["en"]["unlocked"] = 3
    game.persist_progress()

    reloaded, last = main.load_profiles()
    if reloaded[0]["data"]["en"]["unlocked"] != 5 or reloaded[1]["data"]["en"]["unlocked"] != 3:
        failures.append(f"profiles not persisted: {[p['data']['en']['unlocked'] for p in reloaded[:2]]}")
    if last != 1:
        failures.append(f"last-used profile not remembered: {last}")
    if reloaded[0]["data"]["en"]["keys"].get("f", {}).get("hits") != 10:
        failures.append("per-key stats not stored per profile")
    else:
        notes.append(f"profiles persisted separately, last used = slot {last + 1}")

    # renaming
    game.select_profile(2)
    game.start_rename()
    if game.state != "rename":
        failures.append("rename did not open")
    for ch in "Болд":
        press(game, ch, 0)
    press(game, "", pygame.K_BACKSPACE)
    for ch in "д":
        press(game, ch, 0)
    shot(game, "rename_screen")
    press(game, "", pygame.K_RETURN)
    if game.state != "menu":
        failures.append("rename did not close on ENTER")
    if game.profiles[2]["name"] != "Болд":
        failures.append(f"rename stored '{game.profiles[2]['name']}' instead of 'Болд'")
    else:
        notes.append("renaming works with Cyrillic and backspace")
    if main.load_profiles()[0][2]["name"] != "Болд":
        failures.append("renamed profile not persisted")
    # cancel must not save
    game.start_rename()
    for ch in "XYZ":
        press(game, ch, 0)
    press(game, "", pygame.K_ESCAPE)
    if game.profiles[2]["name"] != "Болд":
        failures.append("ESC during rename still saved the name")
    # name length is capped
    game.start_rename()
    for ch in "A" * 40:
        press(game, ch, 0)
    press(game, "", pygame.K_RETURN)
    if len(game.profiles[2]["name"]) > main.NAME_MAX_LENGTH:
        failures.append(f"name not capped: {len(game.profiles[2]['name'])}")
    game.profiles[2]["name"] = ""

    # old single-student progress.json must migrate into slot 1
    main.PROGRESS_FILE.write_text(
        '{"en": {"unlocked": 7, "best": {}, "keys": {"j": {"hits": 3, "misses": 9}}}, "mn": {"unlocked": 2}}',
        encoding="utf-8")
    migrated, _ = main.load_profiles()
    if migrated[0]["data"]["en"]["unlocked"] != 7 or migrated[0]["data"]["mn"]["unlocked"] != 2:
        failures.append(f"old progress file not migrated: {migrated[0]['data']}")
    elif migrated[1]["data"]["en"]["unlocked"] != 1:
        failures.append("migration leaked into other profiles")
    else:
        notes.append("old single-student progress.json migrates into student 1")

    # reset for the rest of the suite
    main.PROGRESS_FILE.unlink(missing_ok=True)
    game.profiles, game.profile_index = main.load_profiles()
    game.select_profile(0)

    # ---- per-key stats, weak keys, adaptive boost lesson ----
    game.select_language("en")
    game.practice_mode = "training"
    game.progress["en"] = {"unlocked": 1, "best": {}, "keys": {}}
    game.boost_lesson = None
    game.set_training_lesson(0)
    if game.boost_available():
        failures.append("boost unlocked before finishing lesson 1")
    if game.set_training_lesson(game.boost_index()):
        failures.append("boost lesson selectable while locked")

    game.start_game("en")
    press(game, "", pygame.K_RETURN)
    run_frames(game, 2)
    # Miss 'j' repeatedly so it becomes the measurable weak key.
    guard = 0
    forced_misses = 0
    while game.state == "playing" and guard < 4000:  # lessons are ~1200 steps now
        guard += 1
        ch = expected_char(game)
        if ch is None:
            game.update(1 / 60)
            continue
        if ch == "j" and forced_misses < 12:
            type_char(game, "f")  # wrong finger on purpose
            forced_misses += 1
        type_char(game, ch)
        game.update(1 / 60)
    merged = game.key_stats()  # session тоолуур finish дээр profile руу нийлдэг
    if merged.get("j", {}).get("misses", 0) < 10:
        failures.append(f"per-key misses not recorded: {merged.get('j')}")
    if merged.get("f", {}).get("hits", 0) < 1:
        failures.append(f"per-key hits not recorded: {merged.get('f')}")
    weak = game.weak_keys(4)
    if "j" not in weak:
        failures.append(f"weak key detection missed 'j': {weak} from {game.key_stats()}")
    else:
        notes.append(f"weak keys detected: {weak}")

    if game.completed_runs != 1:
        failures.append(f"first run of a lesson should count as run 1, got {game.completed_runs}")
    replay_before = game.completed_runs
    game.start_game("en")
    press(game, "", pygame.K_RETURN)
    run_frames(game, 2)
    play_until_done(game, "en L1 second run")
    if game.completed_runs != replay_before + 1:
        failures.append(f"repeat count did not increase: {game.completed_runs}")
    else:
        notes.append(f"repeat tracking works (run {game.completed_runs} recorded)")
    stored_runs = main.load_profiles()[0][game.profile_index]["data"]["en"]["best"].get("l01", {}).get("runs")
    if stored_runs != game.completed_runs:
        failures.append(f"repeat count not persisted: stored={stored_runs}, live={game.completed_runs}")

    saved_keys = main.load_profiles()[0][game.profile_index]["data"]["en"].get("keys", {})
    if saved_keys.get("j", {}).get("misses", 0) < 10:
        failures.append(f"per-key stats not persisted: {saved_keys}")
    else:
        notes.append(f"per-key stats persisted for {len(saved_keys)} keys")

    if not game.boost_available():
        failures.append("boost still locked after passing lesson 1")
    if not game.set_training_lesson(game.boost_index()):
        failures.append("boost lesson not selectable after unlock")
    boost = game.current_training_lesson()
    if boost["id"] != main.BOOST_LESSON_ID:
        failures.append(f"boost lesson not returned: {boost['id']}")
    if not any("j" in item for item in boost["items"]):
        failures.append(f"boost drills ignore the weak key: {boost['items']}")
    else:
        notes.append(f"boost drills: {boost['items'][:6]} (goal {boost['goal']})")
    for item in boost["items"]:
        for ch in item:
            if ch != " " and main.key_position(ch, "en") is None:
                failures.append(f"boost drill '{item}' has untypeable char '{ch}'")
    if not game.calm_lesson():
        failures.append("boost lesson should be calm (no falling)")

    unlocked_before = game.progress["en"]["unlocked"]
    game.start_game("en")
    press(game, "", pygame.K_RETURN)
    run_frames(game, 2)
    if not game.is_boost_lesson():
        failures.append("is_boost_lesson false after starting boost")
    shot(game, "play_boost")
    play_until_done(game, "boost lesson")
    if game.state != "game_over":
        failures.append(f"boost lesson did not finish (state={game.state})")
    if game.progress["en"]["unlocked"] != unlocked_before:
        failures.append("boost lesson changed the unlock count")
    else:
        notes.append("boost lesson does not unlock new lessons (correct)")
    shot(game, "result_boost")

    # boost with a clean slate must still produce a usable lesson
    game.progress["mn"] = {"unlocked": 2, "best": {}, "keys": {}}
    game.select_language("mn")
    game.practice_mode = "training"
    if not game.set_training_lesson(game.boost_index()):
        failures.append("boost not selectable for mn")
    empty_boost = game.current_training_lesson()
    if not empty_boost["items"] or empty_boost["goal"] < 1:
        failures.append(f"boost fallback lesson unusable: {empty_boost}")
    else:
        notes.append(f"boost fallback (no stats) items: {empty_boost['items']}")
    game.start_game("mn")
    press(game, "", pygame.K_RETURN)
    run_frames(game, 2)
    play_until_done(game, "mn boost fallback")
    if game.state != "game_over":
        failures.append("mn boost fallback did not finish")

    # ---- hand timing comparison ----
    if main.median([]) != 0.0 or main.median([5]) != 5.0 or main.median([1, 3]) != 2.0:
        failures.append("median helper wrong")
    game.select_language("en")
    game.practice_mode = "training"
    game.progress["en"]["unlocked"] = 12
    game.set_training_lesson(0)
    game.start_game("en")
    if game.uses_both_hands() is not None:
        failures.append("uses_both_hands should be None with no samples")
    # Alternating-key intervals are faster than same-hand-key intervals.
    game.hand_intervals = {"alt": [90] * 10, "same": [200] * 10}
    if game.uses_both_hands() is not True:
        failures.append("hand timing missed an alternation advantage")
    # Uniform intervals provide no alternation advantage.
    game.hand_intervals = {"alt": [400] * 10, "same": [410] * 10}
    if game.uses_both_hands() is not False:
        failures.append("hand timing reported an advantage for uniform intervals")
    # Not enough samples must stay undecided.
    game.hand_intervals = {"alt": [90] * 3, "same": [200] * 3}
    if game.uses_both_hands() is not None:
        failures.append("hand timing decided on too few samples")
    notes.append("hand timing: advantage=True, uniform=False, sparse=None")
    # the nudge fires at most once
    game.hand_intervals = {"alt": [400] * 10, "same": [410] * 10}
    game.two_hand_nudged = False
    game.maybe_nudge_two_hands()
    first = game.two_hand_nudged
    game.coach_message = ""
    game.maybe_nudge_two_hands()
    if not first or game.coach_message:
        failures.append("two-hand nudge should fire exactly once")

    # End-to-end through real keystrokes, with a controllable clock so the intervals
    # are human-scale (the test loop itself types far faster than 20ms/key).
    real_get_ticks = pygame.time.get_ticks
    clock_ms = [1000]
    pygame.time.get_ticks = lambda: clock_ms[0]
    try:
        game.progress["en"]["unlocked"] = 12
        game.set_training_lesson(11)  # sentence lesson: enough volume for both buckets
        game.start_game("en")
        press(game, "", pygame.K_RETURN)
        run_frames(game, 2)
        prev_hand = [None]

        def hand_of(ch):
            finger = main.finger_for_letter(ch, "en")
            return finger.split()[0] if finger and finger != "Thumbs" else None

        for _ in range(160):
            ch = expected_char(game)
            if ch is None:
                game.update(1 / 60)
                continue
            hand = hand_of(ch)
            # Simulate faster intervals between keys assigned to opposite hands.
            if hand and prev_hand[0]:
                clock_ms[0] += 80 if hand != prev_hand[0] else 220
            else:
                clock_ms[0] += 150
            prev_hand[0] = hand
            type_char(game, ch)
            game.update(1 / 60)
        alt_n, same_n = len(game.hand_intervals["alt"]), len(game.hand_intervals["same"])
        if alt_n == 0 or same_n == 0:
            failures.append(f"real typing produced no timing samples (alt={alt_n}, same={same_n})")
        elif game.uses_both_hands() is not True:
            failures.append(f"end-to-end hand timing comparison wrong: verdict={game.uses_both_hands()} "
                            f"alt={alt_n}@{main.median(game.hand_intervals['alt'])}ms "
                            f"same={same_n}@{main.median(game.hand_intervals['same'])}ms")
        else:
            notes.append(f"end-to-end timing from simulated keystrokes: alt={alt_n} samples "
                         f"@{main.median(game.hand_intervals['alt'])}ms, same={same_n} "
                         f"@{main.median(game.hand_intervals['same'])}ms -> alternation advantage")

        # The same path with uniform intervals must show no advantage.
        game.start_game("en")
        press(game, "", pygame.K_RETURN)
        run_frames(game, 2)
        for _ in range(160):
            ch = expected_char(game)
            if ch is None:
                game.update(1 / 60)
                continue
            clock_ms[0] += 500  # uniformly slow intervals
            type_char(game, ch)
            game.update(1 / 60)
        if game.uses_both_hands() is not False:
            failures.append("uniform timing incorrectly showed an alternation advantage")
        else:
            notes.append("uniform timing showed no alternation advantage")
    finally:
        pygame.time.get_ticks = real_get_ticks

    # ---- break reminder ----
    game.session_seconds = main.BREAK_SECONDS + 1
    game.finish_game(True)
    if not game.break_due:
        failures.append("break reminder did not trigger after 10 minutes")
    if game.session_seconds != 0.0:
        failures.append("break timer not reset after firing")
    shot(game, "result_break")
    notes.append("break reminder fires after 10 minutes of practice")

    # ---- corrupt progress file must not crash ----
    main.PROGRESS_FILE.write_text('{"en": {"unlocked": "x", "keys": {"f": {"hits": "bad"}, "toolong": 3}}}',
                                 encoding="utf-8")
    recovered = main.load_progress()
    if recovered["en"]["unlocked"] != 1 or recovered["en"]["keys"] != {}:
        failures.append(f"corrupt progress not sanitised: {recovered['en']}")
    else:
        notes.append("corrupt progress.json sanitised safely")

    # ---- reflex space bar: must never pause, never count as a mistake ----
    def space_scenarios():
        for language in ("en", "mn"):
            game.select_language(language)
            for practice, lesson_index in (("training", 0), ("training", 11), ("words", None), ("sentences", None)):
                game.practice_mode = practice
                game.difficulty = "normal"
                if practice == "training":
                    game.progress[language]["unlocked"] = 12
                    game.set_training_lesson(lesson_index)
                game.start_game(language)
                press(game, "", pygame.K_RETURN)
                run_frames(game, 3)
                label = f"{language}/{practice}/{lesson_index}"

                # (a) space before typing anything: absorbed, no pause, no stats change
                before = (game.score.typed, game.score.mistakes, game.score.correct)
                type_char(game, " ")
                if game.state != "playing":
                    failures.append(f"reflex space {label}: paused the game (state={game.state})")
                if (game.score.typed, game.score.mistakes, game.score.correct) != before:
                    failures.append(f"reflex space {label}: changed stats {before} -> "
                                    f"{(game.score.typed, game.score.mistakes, game.score.correct)}")
                if game.space_flash <= 0:
                    failures.append(f"reflex space {label}: no visual acknowledgement")

                # (b) finish one whole word, then reflex space: same guarantees
                guard = 0
                while game.state == "playing" and guard < 400:
                    guard += 1
                    ch = expected_char(game)
                    if ch is None:
                        game.update(1 / 60)
                        continue
                    type_char(game, ch)
                    game.update(1 / 60)
                    if game.target is None:  # word completed and cleared
                        break
                before = (game.score.typed, game.score.mistakes, game.score.correct)
                type_char(game, " ")
                if game.state != "playing":
                    failures.append(f"post-word space {label}: paused the game")
                if (game.score.typed, game.score.mistakes, game.score.correct) != before:
                    failures.append(f"post-word space {label}: counted as a keystroke")
                game.draw()

    space_scenarios()

    # (c) a genuine mid-word space MUST still count as a mistake (exact-text modes)
    game.select_language("en")
    game.practice_mode = "sentences"
    game.difficulty = "normal"
    game.start_game("en")
    press(game, "", pygame.K_RETURN)
    run_frames(game, 3)
    guard = 0
    while game.state == "playing" and guard < 200:
        guard += 1
        ch = expected_char(game)
        if ch is None or ch == " ":
            game.update(1 / 60)
            continue
        type_char(game, ch)  # one real letter, so we are mid-word
        game.update(1 / 60)
        break
    if game.target is not None and not game.target.remaining.startswith(" "):
        mistakes_before = game.score.mistakes
        type_char(game, " ")
        if game.score.mistakes != mistakes_before + 1:
            failures.append("mid-word space was forgiven but should be a mistake")
        else:
            notes.append("mid-word space still counts as a mistake (correct)")
        if game.state != "playing":
            failures.append("mid-word space paused the game")

    # (d) ESC must be the thing that pauses
    game.select_language("en")
    game.practice_mode = "training"
    game.set_training_lesson(0)
    game.start_game("en")
    press(game, "", pygame.K_RETURN)
    run_frames(game, 2)
    press(game, "", pygame.K_ESCAPE)
    if game.state != "paused":
        failures.append(f"ESC did not pause (state={game.state})")
    press(game, " ", pygame.K_SPACE)
    if game.state != "playing":
        failures.append(f"SPACE did not resume from pause (state={game.state})")
    else:
        notes.append("ESC pauses, SPACE resumes from the pause screen")

    # ---- unlock gating: a sloppy run must NOT unlock the next lesson ----
    if main.training_stars(69, 70) != 0 or main.training_stars(70, 70) != 1:
        failures.append("training_stars: pass boundary wrong")
    if main.training_stars(85, 70) != 2 or main.training_stars(98, 70) != 3:
        failures.append("training_stars: star tiers wrong")
    if [main.lesson_pass_accuracy(n) for n in (1, 4, 5, 8, 9, 12)] != [70, 70, 80, 80, 85, 85]:
        failures.append("lesson_pass_accuracy ramp wrong")

    game.select_language("en")
    game.practice_mode = "training"
    game.progress["en"] = {"unlocked": 1, "best": {}}
    game.set_training_lesson(0)
    game.start_game("en")
    press(game, "", pygame.K_RETURN)
    run_frames(game, 2)
    play_until_done(game, "en L1 sloppy", upfront_mistakes=80)
    if game.training_passed:
        failures.append(f"sloppy run passed (accuracy={game.score.accuracy()}%)")
    if game.progress["en"]["unlocked"] != 1:
        failures.append(f"sloppy run unlocked lesson 2 (unlocked={game.progress['en']['unlocked']})")
    else:
        notes.append(f"sloppy run correctly blocked at {game.score.accuracy()}% (needed {game.training_pass_needed}%)")
    shot(game, "result_en_L1_failed")

    game.start_game("en")
    press(game, "", pygame.K_RETURN)
    run_frames(game, 2)
    play_until_done(game, "en L1 clean")
    if not game.training_passed or game.progress["en"]["unlocked"] != 2:
        failures.append(f"clean run did not unlock lesson 2 (unlocked={game.progress['en']['unlocked']})")
    else:
        notes.append(f"clean run unlocked lesson 2 with {game.training_result_stars} stars")

    # ---- progress persistence ----
    saved = main.load_profiles()[0][game.profile_index]["data"]
    if saved["en"]["unlocked"] < 2:
        failures.append(f"progress not saved: {saved}")
    else:
        notes.append(f"progress saved: en unlocked={saved['en']['unlocked']}, mn unlocked={saved['mn']['unlocked']}")

    # ---- key_position sanity ----
    for language, samples in (("en", "fjdksla;ghei rutywoqpvbnmcxz,./"), ("mn", "өрбоылйдахушжгэнцүфзсмитёьчвяю")):
        for ch in samples:
            if main.key_position(ch, language) is None:
                failures.append(f"key_position missing for {language} '{ch}'")
    for ch in "AZ!?:.":
        if main.key_position(ch, "en") is None:
            failures.append(f"key_position missing for en '{ch}'")


try:
    main_test()
except Exception:
    failures.append("EXCEPTION:\n" + traceback.format_exc())

# The notes below contain Cyrillic; Windows consoles default to cp1252 and would
# raise UnicodeEncodeError while printing them.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError, ValueError):
    pass

print("=== NOTES ===")
for note in notes:
    print(" -", note)
print("=== FAILURES ===", len(failures))
for failure in failures:
    print(" *", failure)
if SHOTS:
    print("=== SHOTS ===", len(os.listdir(SHOTS)), "->", SHOTS)
sys.exit(1 if failures else 0)
