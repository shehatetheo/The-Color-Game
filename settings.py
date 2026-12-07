# settings.py - every number and color the game uses, in one place

import os

# ---- the picture
GRID_W = 160                 # the pixel grid is this many cells wide
GRID_H = 90                  # and this many tall
FPS = 30
STAR_FPS = 8                 # the stars only twinkle this many times a second
FADE_SECONDS = 0.25          # how long a screen takes to fade out and the next to fade in
RAMP = " .:-=+*#%@"          # dark to bright: a pixel's brightness picks one of these
BACKGROUND = "#140F2E"           # the top of the night sky
WINDOW_SIZE = "1024x576"

# a pixel can have a color. these are the real colors behind the names
COLOR_HEX = {
    "white":    "#FFF6E5",
    "cream":    "#FFE9B0",
    "gold":     "#FFC94D",
    "gray":     "#8A84B8",
    "indigo":   "#3A2C7D",
    "stone":    "#5B4B9E",
    "lavender": "#9B8BD6",
    "lilac":    "#D4C8FF",
    "leaf":     "#3F9C5A",
    "mint":     "#8DE8A8",
    "salmon":   "#FF8C7A",
    "accent":   "#FFC94D",      # buttons and highlights are gold, like a wooden sign
    "red":      "#FF3B3B",
    "green":    "#2BFF7A",
    "blue":     "#3D8BFF",
    "yellow":   "#FFE94D",
    "purple":   "#C455FF",
}

# ---- the game
COLORS = ["red", "green", "blue", "yellow", "purple"]
MODES = ["classic", "reverse", "speed", "head_to_head"]

KEYS = {"r": "red", "g": "green", "b": "blue", "y": "yellow", "p": "purple"}
# head to head: two players share the keyboard, same color order for both
LEFT_KEYS = {"a": "red", "s": "green", "d": "blue", "f": "yellow", "g": "purple"}
RIGHT_KEYS = {"h": "red", "j": "green", "k": "blue", "l": "yellow", ";": "purple"}

TRIALS_PER_RUN = 30
CONGRUENT_RATIO = 0.5        # about half the words match their ink color
COUNTDOWN_SECONDS = 3
SPEED_HIDE_MS = 700          # speed mode: the word disappears after this long
FEEDBACK_MS = 250            # pause after an answer before the next word
DUEL_TIMEOUT_MS = 3000       # head to head: no answer in this long means no point

# ---- files
RESULTS_DIR = "results"
TRIALS_CSV = os.path.join(RESULTS_DIR, "trials.csv")
CSV_COLUMNS = ["timestamp", "player", "mode", "trial_num", "word", "ink_color",
               "congruent", "response", "correct", "reaction_ms"]
SOUNDS_DIR = "sounds"

# ---- the eye in the intro (scenes/intro.py and scenes/trails.py)
EYE_HALF_WIDTH = 58
LID_HEIGHT = 24              # how far the top lid lifts when the eye is fully open
IRIS = 19                    # radius
PUPIL = 7
