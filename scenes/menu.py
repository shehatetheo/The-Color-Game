# scenes/menu.py - the title, the list of modes and the name box
#
# up and down move through the list, enter picks. letters and numbers go
# straight into your name so there's no separate name screen.

import settings
from render.draw import draw_text, draw_text_centered, draw_label_centered, text_width
import sound

# [where enter takes you, what the list says, the small print under the title]
ITEMS = [
    ["classic", "CLASSIC", "press the key for the INK color, not the word"],
    ["reverse", "REVERSE", "press the key for the WORD, ignore the ink"],
    ["speed", "SPEED", "like classic, but the word hides after 0.7 seconds"],
    ["head_to_head", "HEAD TO HEAD", "two players, one keyboard:  A S D F G  against  H J K L ;"],
    ["leaderboard", "LEADERBOARD", "the best runs so far"],
]
CREDIT = "Made for CIS 1051 Rosen Final Project - Oliver, Theo, Issaka"
MAX_NAME = 10
CX = settings.GRID_W / 2


def start(app):
    return {"choice": app["menu_choice"]}


def on_key(scene, app, key, when):
    if key == "up":
        scene["choice"] = (scene["choice"] - 1) % len(ITEMS)
        app["menu_choice"] = scene["choice"]
        sound.play("click")
    elif key == "down":
        scene["choice"] = (scene["choice"] + 1) % len(ITEMS)
        app["menu_choice"] = scene["choice"]
        sound.play("click")
    elif key == "enter":
        target = ITEMS[scene["choice"]][0]
        if app["player"] == "":
            app["player"] = "PLAYER"
        if target == "leaderboard":
            return "leaderboard"
        app["mode"] = target
        if target == "head_to_head":
            return "duel"
        return "game"
    elif key == "backspace":
        app["player"] = app["player"][:-1]
    elif len(key) == 1 and key.isalnum() and len(app["player"]) < MAX_NAME:
        app["player"] += key.upper()
    return None


def draw(scene, app, buffer, now):
    draw_text_centered(buffer, CX, 6, "THE COLOR GAME", 2, 1.0, "accent")
    draw_label_centered(buffer, CX, 23, ITEMS[scene["choice"]][2], "white")

    y = 30
    for number in range(len(ITEMS)):
        label = ITEMS[number][1]
        if number == scene["choice"]:
            x = CX - text_width(label) / 2
            draw_text(buffer, x, y, label, 1.0, "accent")
            draw_text(buffer, x - 10, y, ">", 1.0, "accent")
        else:
            draw_text_centered(buffer, CX, y, label, 1, 0.8, "gray")
        y += 9

    # the name with a blinking cursor
    name = "NAME " + app["player"]
    x = CX - text_width(name + "_") / 2
    draw_text(buffer, x, 77, name, 0.8)
    if int(now * 2) % 2 == 0:
        draw_text(buffer, x + text_width(name) + 1, 77, "_", 0.8, "accent")
    draw_label_centered(buffer, CX, 86, CREDIT, "accent")
    draw_label_centered(buffer, CX, 88, "UP / DOWN  choose      ENTER  start      type to change your name", "white")
    return None
