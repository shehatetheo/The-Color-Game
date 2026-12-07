# sound.py - plays the sound effects
#
# pygame is only used for sound. if pygame isn't installed or a wav file is
# missing, the game just plays without sound instead of crashing.

import os

import settings

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"   # stops pygame printing its hello message
try:
    import pygame
except ImportError:
    pygame = None

sounds = {}     # name -> loaded pygame sound, like sounds["click"]


def load_sounds():
    if pygame is None:
        return
    try:
        pygame.mixer.init()
    except pygame.error:
        return      # no speakers or audio is broken, so just stay quiet
    for name in ["click", "correct", "wrong"]:
        path = os.path.join(settings.SOUNDS_DIR, name + ".wav")
        if os.path.exists(path):
            sounds[name] = pygame.mixer.Sound(path)


def play(name):
    if name in sounds:
        sounds[name].play()
