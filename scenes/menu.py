# scenes/menu.py - the title, the list of modes and the name box
#
# up and down move through the list (or press the line's number), enter picks.
# letters go straight into your name so there's no separate name screen.

import settings
from scenes import backdrop
from render.draw import draw_big_text, draw_text_centered, draw_label_centered, text_width
import sound

# [where enter takes you, what the list says, the small print under the title]
ITEMS = [
    ["classic", "CLASSIC", "press the key for the INK color, not the word"],
    ["reverse", "REVERSE", "press the key for the WORD, ignore the ink"],
    ["speed", "SPEED", "like classic, but the word hides after 0.7 seconds"],
    ["head_to_head", "HEAD TO HEAD", "two players, one keyboard:  A S D F G  against  H J K L ;"],
    ["leaderboard", "LEADERBOARD", "the best runs so far"],
    ["intro", "REPLAY INTRO", "watch the opening again"],
]
CREDIT = "Made for CIS 1051 Rosen Final Project - Oliver, Theo, Issaka"
MAX_NAME = 10
CX = settings.GRID_W / 2


def start(app):
    return {"choice": app["menu_choice"], "comets": backdrop.make_comets(2)}


def on_key(scene, app, key, when):
    if key == "up":
        scene["choice"] = (scene["choice"] - 1) % len(ITEMS)
        app["menu_choice"] = scene["choice"]
        sound.play("click")
    elif key == "down":
        scene["choice"] = (scene["choice"] + 1) % len(ITEMS)
        app["menu_choice"] = scene["choice"]
        sound.play("click")
    elif key == "enter" or key in ["1", "2", "3", "4", "5", "6"]:
        if key != "enter":
            scene["choice"] = int(key) - 1          # the number keys jump straight to a line
            app["menu_choice"] = scene["choice"]
        target = ITEMS[scene["choice"]][0]
        if app["player"] == "":
            app["player"] = "PLAYER"
        if target == "leaderboard" or target == "intro":
            return target
        app["mode"] = target
        if target == "head_to_head":
            return "duel"
        return "game"
    elif key == "backspace":
        app["player"] = app["player"][:-1]
    elif len(key) == 1 and key.isalpha() and len(app["player"]) < MAX_NAME:
        app["player"] += key.upper()
    return None


def draw(scene, app, buffer, now):
    backdrop.draw_valley(buffer, app["sky"], now, 1.0)
    backdrop.draw_comets(buffer, scene["comets"], now, 1.0)
    backdrop.draw_rainbow_text(buffer, CX, 5, "THE COLOR GAME", 2, 1.0, now)
    draw_label_centered(buffer, CX, 22, ITEMS[scene["choice"]][2], "lilac")

    y = 27
    for number in range(len(ITEMS)):
        label = ITEMS[number][1]
        if number == scene["choice"]:
            backdrop.draw_fancy_text(buffer, CX, y, label, 1, "gold")
            draw_big_text(buffer, CX - text_width(label) / 2 - 10, y, ">", 1, 1.0, "gold")
        else:
            draw_text_centered(buffer, CX, y, label, 1, 0.75, "lavender")
        y += 8

    # the name with a blinking cursor
    name = "NAME " + app["player"]
    x = CX - text_width(name + "_") / 2
    draw_big_text(buffer, x + 1, 76, name, 1, 0.5, "indigo")
    draw_big_text(buffer, x, 75, name, 1, 1.0, "cream")
    if int(now * 2) % 2 == 0:
        draw_big_text(buffer, x + text_width(name) + 1, 75, "_", 1, 1.0, "gold")
    draw_label_centered(buffer, CX, 85, CREDIT, "gold")
    draw_label_centered(buffer, CX, 87, "UP / DOWN or 1-6  choose     ENTER  start     type your name     ESC  back on any screen", "cream")
    return None
