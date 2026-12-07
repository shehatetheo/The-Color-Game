# scenes/hud.py - parts of the play screen that solo and head to head both use

import settings
from render.buffer import set_pixel, add_label
from render.draw import draw_big_text, text_width
import sound


def draw_progress(buffer, done, total):
    # a thin bar across the top
    left = 10
    right = buffer["w"] - 24
    filled = left + (right - left) * done / total
    for x in range(left, right):
        if x < filled:
            set_pixel(buffer, x, 2, 0.95, "gold")
        else:
            set_pixel(buffer, x, 2, 0.2, "lavender")
    add_label(buffer, right + 3, 2, f"{done}/{total}", "gold")


def draw_word(buffer, center_x, center_y, trial, scale):
    # the color word, in its ink color, with a dark pixel shadow
    text = trial["word"].upper()
    x = center_x - text_width(text, scale) / 2
    y = center_y - 7 * scale / 2
    draw_big_text(buffer, x + 1, y + 1, text, scale, 0.5, "indigo")
    draw_big_text(buffer, x, y, text, scale, 1.0, trial["ink_color"])


def draw_key_letters(buffer, center_x, y, keys, scale=2):
    # the keys you can press, each in the color it means
    step = 9 * scale                      # letter plus a gap
    x = center_x - (len(keys) * step - 4 * scale) / 2
    for letter in keys:
        draw_big_text(buffer, x + 1, y + 1, letter, scale, 0.5, "indigo")
        draw_big_text(buffer, x, y, letter, scale, 1.0, keys[letter])
        x += step


def draw_countdown(buffer, scene, elapsed, center_x):
    # 3, 2, 1. returns True when it's done
    if elapsed >= settings.COUNTDOWN_SECONDS:
        return True
    number = settings.COUNTDOWN_SECONDS - int(elapsed)
    if scene["last_tick"] != number:          # first frame of a new number
        scene["last_tick"] = number
        sound.play("click")
    text = str(number)
    x = center_x - text_width(text, 6) / 2
    draw_big_text(buffer, x + 1, 36 - 20, text, 6, 0.5, "indigo")
    draw_big_text(buffer, x, 36 - 21, text, 6, 1.0, "gold")
    return False
