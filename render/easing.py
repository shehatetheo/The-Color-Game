# render/easing.py - little math helpers that make animation look smooth
#
# most of these take t, a number from 0 (start) to 1 (end), and bend it so
# things speed up and slow down instead of moving at one constant speed.


def clamp(t):
    # keep t between 0 and 1
    if t < 0:
        return 0.0
    if t > 1:
        return 1.0
    return t


def lerp(a, b, t):
    # the number that's t of the way from a to b. lerp(10, 20, 0.5) is 15
    return a + (b - a) * t


def progress(now, start, duration):
    # how far along an animation is, from 0 to 1
    return clamp((now - start) / duration)


def smoothstep(t):
    # starts slow, ends slow. good for fades
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_in_out(t):
    # like smoothstep but faster in the middle. good for things moving around
    t = clamp(t)
    if t < 0.5:
        return 4 * t * t * t
    return 1 - (-2 * t + 2) ** 3 / 2


def ease_out(t):
    # starts fast then settles. good for things popping in
    t = clamp(t)
    return 1 - (1 - t) ** 3
