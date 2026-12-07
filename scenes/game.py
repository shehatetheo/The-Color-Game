# scenes/game.py - one solo game: countdown, 30 words, then the results
#
# the scene goes through 3 phases over and over:
#   "countdown"  3, 2, 1
#   "word"       a word is on screen and we're waiting for a key
#   "feedback"   a short pause after the answer, then the next word
#
# reaction time uses time.perf_counter(). main.py writes scene["shown_at"] right after
# the frame with the new word is on screen, and key_down writes down when the key went down.

import settings
from core.trial import make_trials
from core.session import record_answer
from data.logger import log_trial
from render.draw import draw_label_centered, draw_text_centered
from scenes import backdrop, hud
import sound

CX = settings.GRID_W / 2
WORD_Y = 40
HINTS = {
    "classic": "press the key for the INK color",
    "reverse": "press the key for the WORD",
    "speed": "press the key for the INK color - the word hides fast",
}


def start(app):
    return {
        "mode": app["mode"],
        "trials": make_trials(app["mode"]),
        "index": 0,                   # which trial we're on
        "results": [],
        "phase": "countdown",
        "phase_start": None,
        "shown_at": None,             # when the current word showed up
        "stamp_after_paint": False,   # tells main.py to set shown_at after this frame
        "last_tick": None,
        "last_correct": None,         # True or False for the answer just given
    }


def on_key(scene, app, key, when):
    if key == "escape":
        return "menu"
    if scene["phase"] != "word" or scene["shown_at"] is None:
        return None               # no word on screen yet so the key doesn't count
    if key not in settings.KEYS:
        return None

    trial = scene["trials"][scene["index"]]
    reaction_ms = (when - scene["shown_at"]) * 1000
    result = record_answer(trial, key, reaction_ms)
    result["player"] = app["player"]
    log_trial(result)
    scene["results"].append(result)

    scene["last_correct"] = result["correct"]
    if result["correct"]:
        sound.play("correct")
    else:
        sound.play("wrong")
    scene["phase"] = "feedback"
    scene["phase_start"] = when
    return None


def draw(scene, app, buffer, now):
    if scene["phase_start"] is None:
        scene["phase_start"] = now
    elapsed = now - scene["phase_start"]
    backdrop.draw_valley(buffer, app["sky"], now, 0.45)

    if scene["phase"] == "countdown":
        if hud.draw_countdown(buffer, scene, elapsed, CX):
            scene["phase"] = "word"

    if scene["phase"] == "word":
        trial = scene["trials"][scene["index"]]
        hidden = False
        if scene["mode"] == "speed" and scene["shown_at"] is not None:
            if (now - scene["shown_at"]) * 1000 > settings.SPEED_HIDE_MS:
                hidden = True
        if not hidden:
            hud.draw_word(buffer, CX, WORD_Y, trial, 4)
        if scene["shown_at"] is None:
            scene["stamp_after_paint"] = True     # start the clock once this frame is on screen

    elif scene["phase"] == "feedback":
        if scene["last_correct"]:
            draw_text_centered(buffer, CX, WORD_Y - 7, "OK", 2, 1.0, "green")
        else:
            draw_text_centered(buffer, CX, WORD_Y - 7, "MISS", 2, 1.0, "red")
        if elapsed >= settings.FEEDBACK_MS / 1000:
            scene["index"] += 1
            scene["shown_at"] = None
            scene["phase"] = "word"
            if scene["index"] >= len(scene["trials"]):
                scene["phase"] = "done"          # the screen fades out from here
                app["last_run"] = {"mode": scene["mode"], "player": app["player"],
                                   "results": scene["results"]}
                return "results"

    hud.draw_progress(buffer, len(scene["results"]), len(scene["trials"]))
    hud.draw_key_letters(buffer, CX, 66, settings.KEYS)
    draw_label_centered(buffer, CX, 84, HINTS[scene["mode"]], "cream")
    draw_label_centered(buffer, CX, 87, "ESC  back to the menu", "gold")
    return None
