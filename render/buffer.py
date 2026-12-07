# render/buffer.py - the grid of pixels that everything gets drawn into
#
# the buffer is a dict with:
#   "bright"  a list of rows, each row is a list of numbers 0.0 (black) to 1.0 (brightest)
#   "color"   same shape, but the name of the color for each pixel ("red", "white", ...)
#   "labels"  small real text to put on top, for stuff like hints
# buffer_to_rows() at the bottom turns all that into lines of text for the window.

import math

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


def blend(buffer, x, y, brightness, color="white"):
    # like set_pixel but it never makes a pixel darker
    x = int(x)
    y = int(y)
    if 0 <= x < buffer["w"] and 0 <= y < buffer["h"]:
        if brightness > buffer["bright"][y][x]:
            buffer["bright"][y][x] = brightness
            buffer["color"][y][x] = color


def bloom(buffer, threshold, amount):
    # a cheap glow. every bright pixel leaks a little light into the pixels around it
    w = buffer["w"]
    h = buffer["h"]
    bright = buffer["bright"]
    color = buffer["color"]

    # find the bright pixels first so the glow doesn't spread from itself
    bright_pixels = []
    for y in range(h):
        if max(bright[y]) < threshold:
            continue
        for x in range(w):
            if bright[y][x] >= threshold:
                bright_pixels.append([x, y, bright[y][x] * amount, color[y][x]])

    for x, y, glow, tag in bright_pixels:
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                share = 1
                if dx != 0 and dy != 0:
                    share = 0.6      # the corners get a bit less
                nx = x + dx
                ny = y + dy
                if 0 <= nx < w and 0 <= ny < h and bright[ny][nx] < glow * share:
                    bright[ny][nx] = glow * share
                    color[ny][nx] = tag


def shimmer(buffer, x0, y0, x1, y1, now):
    # a wave of light moves across the lit pixels in a box so big text isn't flat
    x0 = max(0, int(x0))
    x1 = min(buffer["w"], int(x1))
    for y in range(max(0, int(y0)), min(buffer["h"], int(y1))):
        for x in range(x0, x1):
            if buffer["bright"][y][x] > 0:
                buffer["bright"][y][x] *= 0.85 + 0.15 * math.sin(x * 0.3 + y * 0.25 - now * 5)


def dim(buffer, factor):
    # multiply every pixel's brightness, for fading a whole screen in or out
    for y in range(buffer["h"]):
        row = buffer["bright"][y]
        for x in range(buffer["w"]):
            if row[x] > 0:
                row[x] = row[x] * factor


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
