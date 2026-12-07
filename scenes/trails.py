# scenes/trails.py - the lines of light at the start of the intro
#
# one line wanders around in the dark, splits into a ribbon of the 5 game
# colors, then bursts into a bunch of sparks that get pulled onto the outline
# of an eye and keep flowing around it.
#
# a trail is just a list of where something was the last few frames,
# drawn dimmer the older the spot is.

import math
import random

import settings
from render.buffer import blend
from render.easing import progress, smoothstep, ease_in_out

CX = settings.GRID_W / 2
CY = settings.GRID_H / 2
RIBBON_AT = 1.4         # when the single line starts splitting into colors
BURST_AT = 2.7          # when the ribbon explodes into sparks
TRAIL_SECONDS = 0.75    # how long the ribbon's tail is
SPARK_TRAIL = 10        # how many old spots a spark remembers


def wander(t):
    # where the line of light is at time t: big lazy loops around the screen
    x = CX + 54 * math.sin(t * 2.1 + 0.6) * math.cos(t * 0.7)
    y = CY + 27 * math.sin(t * 3.3 + 0.4)
    return x, y


def update_ribbon(trail, t):
    # add where the line is right now and forget spots that are too old
    x, y = wander(t)
    trail.append([x, y, t])
    while trail[0][2] < t - TRAIL_SECONDS:
        trail.pop(0)


def draw_ribbon(buffer, trail, t, alpha):
    for i in range(len(trail)):
        x, y, when = trail[i]
        age = t - when
        left = 1 - age / TRAIL_SECONDS         # 1 for a brand new spot, 0 for one that's about to go
        if left <= 0:
            continue
        glow = alpha * left ** 1.5
        unfold = smoothstep(progress(when, RIBBON_AT, 0.7))     # 0 = one line, 1 = full ribbon
        if unfold < 0.05:
            blend(buffer, x, y, glow, "white")
            continue

        # the strands sit side by side across the direction the line was moving.
        # the sin makes them cross over each other so the ribbon twists.
        if i + 1 < len(trail):
            next_x = trail[i + 1][0]
            next_y = trail[i + 1][1]
        else:
            next_x, next_y = wander(when + 0.01)
        length = math.hypot(next_x - x, next_y - y)
        if length == 0:
            length = 1
        side_x = -(next_y - y) / length
        side_y = (next_x - x) / length
        spread = 3.4 * unfold * math.sin(when * 4.2)
        for number in range(len(settings.COLORS)):
            offset = (number - 2) * spread
            blend(buffer, x + side_x * offset, y + side_y * offset, glow, settings.COLORS[number])


def make_sparks(count):
    sparks = []
    for i in range(count):
        sparks.append({
            "color": settings.COLORS[i % len(settings.COLORS)],
            "x": CX, "y": CY, "vx": 0, "vy": 0,
            "trail": [],
            "spin": random.choice([-1, 1]) * (2 + random.random() * 3),   # how hard it curves
            "place": random.random(),                 # where on the eye outline it ends up, 0 to 1
            "flow": random.choice([-1, 1]) * (0.05 + random.random() * 0.1),
            "on_iris": i % 3 == 0,                    # a third of them circle the iris
        })
    return sparks


def burst(sparks, x, y):
    # all the sparks shoot out from one spot in random directions
    for spark in sparks:
        angle = random.random() * 2 * math.pi
        speed = 30 + random.random() * 70
        spark["x"] = x
        spark["y"] = y
        spark["vx"] = math.cos(angle) * speed * 1.6
        spark["vy"] = math.sin(angle) * speed * 0.8
        spark["trail"] = []


def eye_point(spark, t, openness):
    # a spot on the outline of the eye that moves steadily around it
    along = (spark["place"] + spark["flow"] * t) % 1
    if spark["on_iris"]:
        angle = along * 2 * math.pi
        return CX + math.cos(angle) * settings.IRIS, CY + math.sin(angle) * settings.IRIS * openness
    if along < 0.5:
        across = -1 + 4 * along                       # left to right along the top lid
        height = -settings.LID_HEIGHT * openness
    else:
        across = 3 - 4 * along                        # and back along the bottom lid
        height = settings.LID_HEIGHT * 0.75 * openness
    return CX + across * settings.EYE_HALF_WIDTH, CY + height * (1 - across * across)


def update_sparks(sparks, t, dt, openness):
    since = t - BURST_AT
    pull = ease_in_out(progress(since, 0.35, 0.9))    # 0 = flying free, 1 = stuck to the eye
    for spark in sparks:
        # curve the direction a little every frame and slow down
        turn = spark["spin"] * dt
        vx = spark["vx"] * math.cos(turn) - spark["vy"] * math.sin(turn)
        vy = spark["vx"] * math.sin(turn) + spark["vy"] * math.cos(turn)
        spark["vx"] = vx * 0.98
        spark["vy"] = vy * 0.98
        spark["x"] += spark["vx"] * dt
        spark["y"] += spark["vy"] * dt
        # and get pulled toward its spot on the eye
        target_x, target_y = eye_point(spark, t, openness)
        spark["x"] += (target_x - spark["x"]) * pull * 6 * dt
        spark["y"] += (target_y - spark["y"]) * pull * 6 * dt

        spark["trail"].append([spark["x"], spark["y"]])
        if len(spark["trail"]) > SPARK_TRAIL:
            spark["trail"].pop(0)


def draw_sparks(buffer, sparks, alpha):
    for spark in sparks:
        count = len(spark["trail"])
        for i in range(count):
            x, y = spark["trail"][i]
            blend(buffer, x, y, alpha * (i + 1) / count, spark["color"])
