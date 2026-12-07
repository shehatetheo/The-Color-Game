# scenes/leaderboard.py - the 10 best finished games for each mode
#
# left and right switch modes. the rows come from results/trials.csv, read once when the screen opens.

import settings
from data.analyze import load_trials
from data.leaderboard import top_scores
from render.draw import draw_text_centered, draw_label_centered
from render.buffer import add_label
from scenes import backdrop

CX = settings.GRID_W / 2
TABLE_X = 48       # left edge of the table


def start(app):
    return {"trials": load_trials(), "mode_index": settings.MODES.index(app["mode"])}


def on_key(scene, app, key, when):
    if key == "left":
        scene["mode_index"] = (scene["mode_index"] - 1) % len(settings.MODES)
    elif key == "right":
        scene["mode_index"] = (scene["mode_index"] + 1) % len(settings.MODES)
    elif key == "m" or key == "escape" or key == "enter":
        return "menu"
    return None


def draw(scene, app, buffer, now):
    mode = settings.MODES[scene["mode_index"]]
    backdrop.draw_valley(buffer, app["sky"], now, 0.7)
    backdrop.draw_fancy_text(buffer, CX, 4, "LEADERBOARD", 2, "gold")
    draw_text_centered(buffer, CX, 22, "< " + mode.replace("_", " ") + " >", 1, 1.0, "cream")

    best = top_scores(scene["trials"], mode, 10)
    add_label(buffer, TABLE_X, 34, " #   PLAYER        CORRECT     MEAN TIME     STROOP EFFECT", "gold")
    if len(best) == 0:
        draw_label_centered(buffer, CX, 40, "no finished runs in this mode yet - go play one", "lilac")
    for place in range(len(best)):
        entry = best[place]
        line = f"{place + 1:2d}   {entry['player']:<10}    {entry['correct']:2d} / {settings.TRIALS_PER_RUN:<2d}     {entry['mean_rt']:5d} ms      {entry['stroop_effect_ms']:+6d} ms"
        if place == 0:
            color = "gold"
        else:
            color = "cream"
        add_label(buffer, TABLE_X, 38 + place * 4, line, color)

    draw_label_centered(buffer, CX, 87, "LEFT / RIGHT  change mode        ESC  back to the menu", "cream")
    return None
