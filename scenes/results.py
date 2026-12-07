# scenes/results.py - how the game went: 3 boxes of numbers and a bar chart
#
# R plays the same mode again, M goes back to the menu.

import settings
from core import scoring
from render.buffer import set_pixel
from render.draw import draw_rect, draw_text_centered, draw_label_centered, text_width
from scenes import backdrop

CX = settings.GRID_W / 2
TILE_W = 48
TILE_H = 24
TILE_Y = 26
BARS_BOTTOM = 74


def start(app):
    return {"summary": scoring.summarize(app["last_run"]["results"]), "comets": backdrop.make_comets(2)}


def on_key(scene, app, key, when):
    if key == "r":
        return "game"
    if key == "m" or key == "escape" or key == "enter":
        return "menu"
    return None


def draw(scene, app, buffer, now):
    summary = scene["summary"]
    run = app["last_run"]

    backdrop.draw_valley(buffer, app["sky"], now, 0.7)
    backdrop.draw_comets(buffer, scene["comets"], now, 1.0)
    backdrop.draw_fancy_text(buffer, CX, 4, "RESULTS", 2, "gold")
    mode = run["mode"].replace("_", " ")
    draw_label_centered(buffer, CX, 21, f"{run['player']}   -   {mode}   -   {summary['correct']} / {summary['trials']} correct", "lilac")

    draw_tile(buffer, 4, str(summary["mean_rt"]), "MEAN REACTION TIME (MS)")
    draw_tile(buffer, 56, str(int(summary["accuracy"] * 100)), "ACCURACY (%)")
    stroop = summary["stroop_effect_ms"]
    if stroop >= 0:
        draw_tile(buffer, 108, "+" + str(stroop), "STROOP EFFECT (MS)")
    else:
        draw_tile(buffer, 108, str(stroop), "STROOP EFFECT (MS)")
    draw_label_centered(buffer, CX, 52,
                        "the Stroop effect is how much slower you were when the word and the ink didn't match", "lilac")

    draw_bars(buffer, summary["reaction_times"], summary["correct_flags"])
    draw_label_centered(buffer, CX, 77, "reaction time for each word, first to last (red = wrong)", "lilac")
    draw_text_centered(buffer, CX, 81, "R AGAIN    M MENU", 1, 1.0, "gold")
    return None


def draw_tile(buffer, x, number, label):
    # a box with a big number in it and small print under it
    draw_rect(buffer, x, TILE_Y, TILE_W, TILE_H, 0.6, "lavender")
    scale = 2
    if text_width(number, 2) > TILE_W - 4:      # too long for the box, use smaller digits
        scale = 1
    draw_text_centered(buffer, x + TILE_W / 2, TILE_Y + 11 - 3.5 * scale, number, scale, 1.0, "cream")
    draw_label_centered(buffer, x + TILE_W / 2, TILE_Y + TILE_H - 4, label, "lilac")


def draw_bars(buffer, times, correct_flags):
    # one bar per word, taller = slower
    if len(times) == 0:
        return
    slowest = max(max(times), 1)
    step = min(4, 150 // len(times))        # 3 pixels of bar and 1 of gap if they fit
    left = CX - len(times) * step / 2
    for i in range(len(times)):
        height = int(2 + 15 * times[i] / slowest)
        if correct_flags[i]:
            color = "gold"
        else:
            color = "red"
        for dy in range(height):
            for dx in range(max(1, step - 1)):
                set_pixel(buffer, left + i * step + dx, BARS_BOTTOM - dy, 0.9, color)
