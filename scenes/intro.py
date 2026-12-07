# scenes/intro.py - the opening animation
#
# about 9 seconds, any key skips it:
#   1. a line of light wanders around in the dark   (scenes/trails.py)
#   2. it splits into a ribbon of 5 colors
#   3. the ribbon bursts into sparks that get pulled into a line across the middle
#   4. the line opens into an eye, with the sparks riding the eyelids
#   5. the eye blinks, looks left and right, and the iris cycles through the game colors
#   6. we fall into the pupil until everything is black
#   7. stars, comets and the title
#
# t is how many seconds the intro has been running. most things are figured out from t.

import math
import random

import settings
from render.buffer import set_pixel, bloom
from render.draw import draw_line, draw_circle, draw_text_centered
from render.easing import progress, smoothstep, ease_in_out
from scenes import backdrop, trails

CX = settings.GRID_W / 2      # the eye is in the middle of the screen
CY = settings.GRID_H / 2
FIBERS = 96                   # the iris is cut into this many thin slices

# when each part starts, in seconds
OPEN_AT = 3.9
BLINK_AT = 5.0
COLOR_AT = 5.2
GAZE_AT = 5.4
DIVE_AT = 6.7
TITLE_AT = 7.5
READY_AT = 8.8


def start(app):
    fibers = []
    for i in range(FIBERS):
        fibers.append(random.random())    # one random brightness per slice, so the iris looks stringy
    return {
        "t0": None,
        "last_now": None,
        "fibers": fibers,
        "ribbon": [],
        "sparks": trails.make_sparks(42),
        "burst_done": False,
        "comets": backdrop.make_comets(4),
    }


def on_key(scene, app, key, when):
    return "menu"       # any key skips the intro


def draw(scene, app, buffer, now):
    if scene["t0"] is None:
        scene["t0"] = now
        scene["last_now"] = now
    t = now - scene["t0"]
    dt = now - scene["last_now"]
    scene["last_now"] = now

    if t >= TITLE_AT:
        draw_title_part(scene, app, buffer, t, now)
        return None

    openness = ease_in_out(progress(t, OPEN_AT, 0.9))      # 4. how far the eyelids are apart
    if t >= OPEN_AT:
        draw_eye_part(scene, buffer, t, openness)

    # 1 and 2. the line, then the ribbon
    if t < trails.BURST_AT:
        trails.update_ribbon(scene["ribbon"], t)
    if t < trails.BURST_AT + 0.4:
        fade_in = smoothstep(progress(t, 0, 0.5))
        fade_out = 1 - progress(t, trails.BURST_AT, 0.4)
        trails.draw_ribbon(buffer, scene["ribbon"], t, fade_in * fade_out)

    # 3. the sparks, which fade away as the real eye fills in
    if t >= trails.BURST_AT and t < BLINK_AT:
        if not scene["burst_done"]:
            x, y = trails.wander(trails.BURST_AT)
            trails.burst(scene["sparks"], x, y)
            scene["burst_done"] = True
        trails.update_sparks(scene["sparks"], t, dt, openness)
        alpha = 1 - progress(t, OPEN_AT + 0.3, BLINK_AT - OPEN_AT - 0.3)
        trails.draw_sparks(buffer, scene["sparks"], alpha)
    bloom(buffer, 0.8, 0.3)
    return None


def draw_eye_part(scene, buffer, t, openness):
    fade = smoothstep(progress(t, OPEN_AT + 0.1, 0.7))      # the solid eye fades in

    blink = progress(t, BLINK_AT, 0.35)                     # 5. one quick blink
    if blink > 0 and blink < 1:
        openness *= 1 - math.sin(blink * math.pi)
    look = smoothstep(progress(t, GAZE_AT, 1.2))            # then look left, then right
    gaze = -9 * math.sin(look * 2 * math.pi)

    dive = progress(t, DIVE_AT, TITLE_AT - DIVE_AT)         # 6. zoom in until the pupil fills the screen
    zoom = 1 + 14 * dive ** 3

    draw_eye(buffer, scene["fibers"], fade, openness, gaze, zoom, t - COLOR_AT)
    lash_glow = 0.75 * progress(t, OPEN_AT + 0.3, 0.4)
    if lash_glow > 0:
        draw_lashes(buffer, lash_glow, openness, zoom)
    if openness > 0.6:
        # the little bright reflection, up and to the left on the iris
        iris = settings.IRIS * zoom
        draw_circle(buffer, CX + gaze * zoom - iris * 0.4, CY - iris * 0.4,
                    max(1, iris * 0.14), fade, "white", filled=True)


def draw_eye(buffer, fibers, fade, openness, gaze, zoom, color_clock):
    # fills in every pixel between the two eyelids
    half_width = settings.EYE_HALF_WIDTH * zoom
    top_height = settings.LID_HEIGHT * openness * zoom
    bottom_height = top_height * 0.75
    iris = settings.IRIS * zoom
    pupil = settings.PUPIL * zoom
    iris_x = CX + gaze * zoom
    lid_glow = (0.4 + 0.5 * openness) * fade

    for x in range(max(0, int(CX - half_width)), min(buffer["w"], int(CX + half_width) + 1)):
        across = (x - CX) / half_width        # -1 at the left corner, +1 at the right corner
        arch = 1 - across * across            # the lids are tallest in the middle
        y_top = CY - top_height * arch
        y_bottom = CY + bottom_height * arch

        for y in range(max(0, int(y_top) + 1), min(buffer["h"], int(y_bottom))):
            dx = x - iris_x
            dy = y - CY
            distance = math.sqrt(dx * dx + dy * dy)    # from the middle of the iris
            if distance < pupil:
                continue                              # the pupil stays black
            if distance < iris:
                rim = distance / iris                 # 0 in the middle, 1 at the edge
                # which slice of the iris this pixel is in, from its angle
                slice_number = int((math.atan2(dy, dx) / math.pi + 1) * FIBERS / 2) % FIBERS
                ring = int(distance / zoom * 2)
                glow = 0.3 + 0.4 * fibers[slice_number] + 0.25 * fibers[(slice_number * 5 + ring) % FIBERS]
                if rim > 0.88:
                    glow = glow * 0.5                 # dark ring around the edge
                # the colors spread out from the pupil one after another
                wave = color_clock * 2.2 - rim * 0.9
                if wave >= 0:
                    buffer["color"][y][x] = settings.COLORS[int(wave) % len(settings.COLORS)]
            else:
                glow = 0.3 - 0.15 * abs(across)       # the white of the eye, darker in the corners
                if y - y_top < 3 * zoom:
                    glow = glow * 0.6                 # shadow under the top lid
            buffer["bright"][y][x] = glow * fade

        set_pixel(buffer, x, y_top, lid_glow)
        set_pixel(buffer, x, y_bottom, lid_glow * 0.8)


def draw_lashes(buffer, glow, openness, zoom):
    # short strokes along the lids. they lean outward and droop when the eye is shut
    half_width = settings.EYE_HALF_WIDTH * zoom
    top_height = settings.LID_HEIGHT * openness * zoom
    for step in range(-9, 10):
        across = step / 10
        arch = 1 - across * across
        x = CX + across * half_width
        y = CY - top_height * arch
        rise = (6 * openness - 2 * (1 - openness)) * (0.6 + 0.4 * arch) * zoom
        draw_line(buffer, x, y, x + across * 5 * zoom, y - rise, glow, "white", glow * 0.4)
    for step in range(-6, 7, 2):          # fewer, shorter ones underneath
        across = step / 8
        x = CX + across * half_width
        y = CY + top_height * 0.75 * (1 - across * across)
        draw_line(buffer, x, y, x + across * 2 * zoom, y + 2.5 * openness * zoom, glow * 0.7)


def draw_title_part(scene, app, buffer, t, now):
    # 7. out of the black: stars, comets and the name of the game
    sky = smoothstep(progress(t, TITLE_AT, 1.0))
    backdrop.draw_valley(buffer, app["sky"], now, sky)
    backdrop.draw_comets(buffer, scene["comets"], now, sky)

    title = smoothstep(progress(t, TITLE_AT + 0.3, 1.0))
    if title > 0:
        backdrop.draw_rainbow_text(buffer, CX, 19, "THE COLOR", 3, title, now)
        backdrop.draw_rainbow_text(buffer, CX, 45, "GAME", 3, title, now)
        bloom(buffer, 0.6, 0.28 * title)

    if t > READY_AT:
        pulse = 0.86 + 0.14 * math.sin(now * 5)
        draw_text_centered(buffer, CX, 77, "PRESS ANY KEY", 1, pulse, "cream")
