# settings.py - every number and color the game uses, in one place

import os

# ---- the picture
GRID_W = 160                 # the pixel grid is this many cells wide
GRID_H = 90                  # and this many tall
FPS = 30
RAMP = " .:-=+*#%@"          # dark to bright: a pixel's brightness picks one of these
BACKGROUND = "#0A0C16"
WINDOW_SIZE = "1024x576"

# a pixel can have a color. these are the real colors behind the names
COLOR_HEX = {
    "white":  "#EEF0FF",
    "gray":   "#8A91B8",
    "accent": "#8C3DFF",
    "red":    "#FF2A2A",
    "green":  "#1FFF6B",
    "blue":   "#2D7BFF",
    "yellow": "#FFE600",
    "purple": "#B22BFF",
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
