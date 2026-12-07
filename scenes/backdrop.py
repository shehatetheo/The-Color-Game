# scenes/backdrop.py - the pixel art night valley behind every screen
#
# a dithered indigo sky, stars, a crescent moon, clouds drifting by, two
# ridges of mountains, a little town with blinking windows, and grass and
# trees along the bottom. the game screens draw on top of it.

import math
import random

import settings
from render.buffer import make_buffer, set_pixel, shimmer
from render.draw import draw_circle, draw_rect, draw_line, draw_big_text, text_width

W = settings.GRID_W
H = settings.GRID_H
SKY_BOTTOM = 62          # the sky dither stops here, the mountains start


def make_sky():
    # everything the backdrop has to remember between frames
    sky = {"stars": [], "clouds": [], "windows": [], "last_now": None, "blink": 0,
           "saved": {}}          # the parts that never move, drawn once and copied every frame
    for i in range(70):
        sky["stars"].append({
            "x": random.random() * W,
            "y": random.random() * 50,
            "glow": 0.3 + random.random() * 0.6,
            "phase": random.random() * 6.28,
            "twinkle": 1 + random.random() * 3,
            "sparkle": random.random() < 0.15,     # a few stars are little + shapes
        })
    for i in range(5):
        sky["clouds"].append({
            "x": random.random() * W,
            "y": 8 + random.random() * 30,
            "size": 4 + random.random() * 5,
            "speed": 0.8 + random.random() * 1.6,  # cells per second, to the right
        })
    # the town: each building is [x, width, height, its windows]
    x = 18
    while x < 70:
        width = random.choice([5, 7, 9])
        height = random.choice([6, 9, 12, 15])
        windows = []                     # each window is [x, y, lit or not]
        for wy in range(2, height - 1, 3):
            for wx in range(1, width - 1, 2):
                windows.append([wx, wy, random.random() < 0.6])
        sky["windows"].append([x, width, height, windows])
        x += width + random.choice([1, 2])
    return sky


def draw_valley(buffer, sky, now, alpha=1.0):
    # alpha is how bright the whole backdrop is, so the game can turn it down
    if sky["last_now"] is None:
        sky["last_now"] = now
    dt = now - sky["last_now"]
    sky["last_now"] = now

    # the sky dots, moon, mountains, grass and trees never change, so we draw them
    # once into a spare buffer and just copy those rows every frame
    if alpha not in sky["saved"]:
        spare = make_buffer(W, H)
        draw_sky(spare, alpha)
        draw_moon(spare, 132, 13, alpha)
        draw_mountains(spare, alpha)
        draw_ground(spare, alpha)
        sky["saved"][alpha] = spare
    spare = sky["saved"][alpha]
    for y in range(H):
        buffer["bright"][y] = spare["bright"][y][:]
        buffer["color"][y] = spare["color"][y][:]

    draw_stars(buffer, sky["stars"], now, alpha)
    for cloud in sky["clouds"]:
        cloud["x"] = (cloud["x"] + cloud["speed"] * dt) % (W + 30)
        draw_cloud(buffer, cloud["x"] - 15, cloud["y"], cloud["size"], alpha)
    draw_town(buffer, sky, now, alpha)


def draw_sky(buffer, alpha):
    # the sky gets lighter toward the horizon, in a dotted pixel art gradient
    for y in range(14, SKY_BOTTOM):
        density = (y - 14) / (SKY_BOTTOM - 14)          # 0 at the top, 1 near the mountains
        for x in range(W):
            if ((x * 7 + y * 13) % 11) / 11 < density * 0.7:
                set_pixel(buffer, x, y, 0.22 * alpha, "indigo")


def draw_stars(buffer, stars, now, alpha):
    # the stars only twinkle 8 times a second, which keeps redrawing cheap
    now = int(now * settings.STAR_FPS) / settings.STAR_FPS
    for star in stars:
        twinkle = 0.65 + 0.35 * math.sin(now * star["twinkle"] + star["phase"])
        glow = star["glow"] * twinkle * alpha
        set_pixel(buffer, star["x"], star["y"], glow, "cream")
        if star["sparkle"] and twinkle > 0.85:
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                set_pixel(buffer, star["x"] + dx, star["y"] + dy, glow * 0.5, "lilac")


def draw_moon(buffer, x, y, alpha):
    # a crescent: a bright circle with a sky colored circle cut out of it
    draw_circle(buffer, x, y, 6, 0.95 * alpha, "cream", filled=True)
    draw_circle(buffer, x + 3, y - 2, 5.5, 0.0, "cream", filled=True)


def draw_cloud(buffer, x, y, size, alpha):
    # a few overlapping circles. the lighter ones are drawn one row higher so
    # every cloud has a bright top edge, like the sun is behind it
    for dx, dy, r in [(0, 0, 1.0), (size, 1, 0.8), (-size * 0.9, 1, 0.75), (size * 0.4, -1.5, 0.7)]:
        draw_circle(buffer, x + dx, y + dy - 1, size * r, 0.6 * alpha, "lilac", filled=True)
    for dx, dy, r in [(0, 0, 1.0), (size, 1, 0.8), (-size * 0.9, 1, 0.75), (size * 0.4, -1.5, 0.7)]:
        draw_circle(buffer, x + dx, y + dy, size * r, 0.45 * alpha, "lavender", filled=True)


def draw_mountains(buffer, alpha):
    for x in range(W):
        # a far ridge and a nearer one, both just wobbly sine waves
        far = 64 - 9 * math.sin(x / 17) - 5 * math.sin(x / 6 + 2)
        near = 72 - 7 * math.sin(x / 11 + 1) - 3 * math.sin(x / 4.5)
        for y in range(int(far), 80):
            set_pixel(buffer, x, y, 0.35 * alpha, "indigo")
        for y in range(int(near), 80):
            if y - int(near) < 2:
                set_pixel(buffer, x, y, 0.7 * alpha, "lilac")      # snow on the ridge line
            else:
                set_pixel(buffer, x, y, 0.45 * alpha, "stone")


def draw_town(buffer, sky, now, alpha):
    # dark buildings with little gold windows. twice a second one window flips on or off
    blink = int(now * 2)
    if blink != sky["blink"]:
        sky["blink"] = blink
        building = random.choice(sky["windows"])
        if len(building[3]) > 0:
            window = random.choice(building[3])
            window[2] = not window[2]
    for x, width, height, windows in sky["windows"]:
        draw_rect(buffer, x, 79 - height, width, height, 0.3 * alpha, "indigo", filled=True)
        for wx, wy, on in windows:
            if on:
                set_pixel(buffer, x + wx, 79 - height + wy, 0.9 * alpha, "gold")
            else:
                set_pixel(buffer, x + wx, 79 - height + wy, 0.3 * alpha, "gold")


def draw_ground(buffer, alpha):
    # a band of grass with brighter tufts, and a row of little pine trees
    for y in range(79, H):
        for x in range(W):
            if (x * 5 + y * 3) % 7 == 0:
                set_pixel(buffer, x, y, 0.6 * alpha, "mint")
            else:
                set_pixel(buffer, x, y, 0.35 * alpha, "leaf")
    for x in [6, 12, 90, 104, 118, 140, 150]:
        draw_tree(buffer, x, 79, 7 + (x % 3) * 2, alpha)


def draw_tree(buffer, x, base, height, alpha):
    # a triangle of leaves on a stubby trunk
    for i in range(height):
        half = i * 0.4 + 0.5
        y = base - height + i
        for dx in range(-int(half), int(half) + 1):
            if dx == -int(half) or i % 3 == 0:
                set_pixel(buffer, x + dx, y, 0.7 * alpha, "mint")
            else:
                set_pixel(buffer, x + dx, y, 0.5 * alpha, "leaf")
    set_pixel(buffer, x, base, 0.4 * alpha, "stone")
    set_pixel(buffer, x, base + 1, 0.4 * alpha, "stone")


def make_comets(count):
    comets = []
    for i in range(count):
        comets.append({"flying": False, "next_launch": None, "last_now": None,
                       "x": 0, "y": 0, "vx": 0, "vy": 0, "age": 0, "color": "cream"})
    return comets


def draw_comets(buffer, comets, now, alpha):
    # shooting stars across the top of the sky
    for comet in comets:
        if comet["last_now"] is None:
            comet["last_now"] = now
            comet["next_launch"] = now + random.random() * 4
        dt = now - comet["last_now"]
        comet["last_now"] = now
        if not comet["flying"]:
            if now >= comet["next_launch"]:
                comet["x"] = random.random() * W
                comet["y"] = random.random() * 25
                comet["vx"] = random.choice([-80, 80])
                comet["vy"] = 20
                comet["age"] = 0
                comet["flying"] = True
            else:
                continue
        comet["x"] += comet["vx"] * dt
        comet["y"] += comet["vy"] * dt
        comet["age"] += dt
        if comet["age"] > 1.2:
            comet["flying"] = False
            comet["next_launch"] = now + 3 + random.random() * 5
            continue
        fade = alpha * (1 - comet["age"] / 1.2)
        draw_line(buffer, comet["x"], comet["y"], comet["x"] - comet["vx"] * 0.14,
                  comet["y"] - comet["vy"] * 0.14, fade, "cream", 0.0)
        set_pixel(buffer, comet["x"], comet["y"], fade, "white")


def draw_fancy_text(buffer, center_x, y, string, scale, color="cream", shadow="indigo"):
    # big text with a dark pixel shadow down and to the right, like a game title
    x = center_x - text_width(string, scale) / 2
    draw_big_text(buffer, x + 1, y + 1, string, scale, 0.5, shadow)
    draw_big_text(buffer, x, y, string, scale, 1.0, color)


def draw_rainbow_text(buffer, center_x, y, string, scale, brightness, now):
    # the big title: every letter a different game color, with a shadow and a shimmer
    x = center_x - text_width(string, scale) / 2
    draw_big_text(buffer, x + 1, y + 1, string, scale, 0.5 * brightness, "indigo")
    count = 0
    left = x
    for letter in string:
        if letter != " ":
            color = settings.COLORS[(count - int(now * 2)) % len(settings.COLORS)]
            draw_big_text(buffer, x, y, letter, scale, brightness, color)
            count += 1
        if letter == " ":
            x += 3 * scale
        else:
            x += 6 * scale
    shimmer(buffer, left, y, x, y + 7 * scale, now)
