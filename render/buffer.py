# render/buffer.py - the grid of pixels that everything gets drawn into
#
# the buffer is a dict with:
#   "bright"  a list of rows, each row is a list of numbers 0.0 (black) to 1.0 (brightest)
#   "color"   same shape, but the name of the color for each pixel ("red", "white", ...)
#   "labels"  small real text to put on top, for stuff like hints
# buffer_to_rows() at the bottom turns all that into lines of text for the window.

import settings

# ramp character number 0-9 -> is it drawn dim or bright
SHADE_OF_LEVEL = ["dim", "dim", "dim", "bright", "bright", "bright", "bright", "bright", "bright", "bright"]


def make_buffer(w, h):
    buffer = {"w": w, "h": h}
    clear(buffer)
    return buffer


def clear(buffer):
    # back to all black, this runs at the start of every frame
    buffer["bright"] = []
    buffer["color"] = []
    for y in range(buffer["h"]):
        buffer["bright"].append([0.0] * buffer["w"])
        buffer["color"].append(["white"] * buffer["w"])
    buffer["labels"] = []


def set_pixel(buffer, x, y, brightness, color="white"):
    x = int(x)
    y = int(y)
    # anything off the edge of the screen just gets ignored
    if 0 <= x < buffer["w"] and 0 <= y < buffer["h"]:
        buffer["bright"][y][x] = brightness
        buffer["color"][y][x] = color


def add_label(buffer, x, y, text, color="white"):
    # small print: real letters, one per cell
    buffer["labels"].append([int(x), int(y), text, color])


def buffer_to_rows(buffer):
    # turns the picture into text.
    # each row becomes a dict of "layers". a layer is one line of text in one color,
    # with spaces where the other colors go. so the row {"red bright": "  @@  ", "blue dim": "    ..  "}
    # means red @@ then blue .. and the window stacks them on top of each other.
    ramp = settings.RAMP
    w = buffer["w"]
    rows = []
    for y in range(buffer["h"]):
        layers = {}
        if max(buffer["bright"][y]) >= 0.1:      # skip rows that are all black
            for x in range(w):
                value = buffer["bright"][y][x]
                if value < 0.1:
                    continue
                if value > 1:
                    value = 1
                level = int(value * 9.99)         # 0 to 9, which character of the ramp
                layer = buffer["color"][y][x] + " " + SHADE_OF_LEVEL[level]
                if layer not in layers:
                    layers[layer] = [" "] * w
                layers[layer][x] = ramp[level]
        rows.append(layers)

    # labels go on top: wipe whatever was under each letter, then write the letter
    for x, y, text, color in buffer["labels"]:
        if y < 0 or y >= buffer["h"]:
            continue
        layers = rows[y]
        layer = color + " bright"
        if layer not in layers:
            layers[layer] = [" "] * w
        for i in range(len(text)):
            if 0 <= x + i < w:
                for other in layers.values():
                    other[x + i] = " "
                layers[layer][x + i] = text[i]

    # join the lists of characters into strings
    for layers in rows:
        for layer in layers:
            layers[layer] = "".join(layers[layer])
    return rows
