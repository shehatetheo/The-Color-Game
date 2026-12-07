# core/trial.py - makes the trials (a word plus an ink color) for one game  (Issaka)
#
# a trial is a dict like:
#   {"trial_num": 1, "word": "red", "ink_color": "blue", "congruent": False,
#    "mode": "classic", "answer": "blue"}
# "answer" is the color the player is supposed to press.

import random

from settings import COLORS, CONGRUENT_RATIO, TRIALS_PER_RUN


def make_trial(mode, trial_num=1):
    word = random.choice(COLORS)

    # about half the time the word and the ink match (that's called congruent)
    if random.random() < CONGRUENT_RATIO:
        ink_color = word
    else:
        other_colors = []
        for color in COLORS:
            if color != word:
                other_colors.append(color)
        ink_color = random.choice(other_colors)

    # reverse mode asks for the word, every other mode asks for the ink color
    if mode == "reverse":
        answer = word
    else:
        answer = ink_color

    return {
        "trial_num": trial_num,
        "word": word,
        "ink_color": ink_color,
        "congruent": word == ink_color,
        "mode": mode,
        "answer": answer,
    }


def make_trials(mode, n=TRIALS_PER_RUN):
    # a list of n trials. in head to head both players get the same list
    trials = []
    for i in range(n):
        trial = make_trial(mode, i + 1)
        # roll again if this word + ink pair is the same as the one right before it
        while len(trials) > 0 and trial["word"] == trials[-1]["word"] and trial["ink_color"] == trials[-1]["ink_color"]:
            trial = make_trial(mode, i + 1)
        trials.append(trial)
    return trials
