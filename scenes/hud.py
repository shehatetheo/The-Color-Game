# scenes/hud.py - parts of the play screen that solo and head to head both use

import settings
from render.buffer import set_pixel, add_label
from render.draw import draw_big_text, draw_text, draw_rect, text_width
import sound


def draw_progress(buffer, done, total):
    # a thin bar across the top
    left = 10
    right = buffer["w"] - 24
    filled = left + (right - left) * done / total
    for x in range(left, right):
        if x < filled:
            set_pixel(buffer, x, 2, 0.95, "accent")
        else:
            set_pixel(buffer, x, 2, 0.15, "white")
    add_label(buffer, right + 3, 2, f"{done}/{total}", "accent")


def draw_word(buffer, center_x, center_y, trial, scale):
    # the color word, in its ink color, centered on a point
    text = trial["word"].upper()
    x = center_x - text_width(text, scale) / 2
    y = center_y - 7 * scale / 2
    draw_big_text(buffer, x, y, text, scale, 1.0, trial["ink_color"])


def draw_key_boxes(buffer, center_x, y, keys):
    # a little box for each key, in the color that key means
    x = center_x - (len(keys) * 14 - 3) / 2
    for letter in keys:
        color = keys[letter]
        draw_rect(buffer, x, y, 11, 11, 0.55, color)
        draw_text(buffer, x + 3, y + 2, letter, 1.0, color)
        x += 14


def draw_countdown(buffer, scene, elapsed, center_x):
    # 3, 2, 1. returns True when it's done
    if elapsed >= settings.COUNTDOWN_SECONDS:
        return True
    number = settings.COUNTDOWN_SECONDS - int(elapsed)
    if scene["last_tick"] != number:          # first frame of a new number
        scene["last_tick"] = number
        sound.play("click")
    text = str(number)
    draw_big_text(buffer, center_x - text_width(text, 6) / 2, 36 - 21, text, 6, 1.0, "accent")
    return False
