# core/session.py - checks one answer against one trial  (Issaka)
#
# the game scene measures the reaction time and gives it to us. we just decide
# if the key was right and build the result dict that gets saved to the csv.

from settings import KEYS


def record_answer(trial, key, reaction_ms, keys=KEYS):
    # key is the key the player pressed, or None if they ran out of time.
    # keys says which key means which color (head to head passes its own).
    if key is None:
        key = ""
    key = key.lower()
    if key in keys:
        response = keys[key]
    else:
        response = "none"       # an unknown key or a timeout
    correct = response == trial["answer"]
    # nobody can read a color in under 150 ms, so a faster answer is a held or mashed key
    if reaction_ms < 150:
        correct = False

    return {
        "trial_num": trial["trial_num"],
        "mode": trial["mode"],
        "word": trial["word"],
        "ink_color": trial["ink_color"],
        "congruent": trial["congruent"],
        "response": response,
        "correct": correct,
        "reaction_ms": int(round(reaction_ms)),
    }


# a little demo you can run in the terminal:   python -m core.session
# plays 5 classic trials using terminal colors for the ink
if __name__ == "__main__":
    import time

    from core.trial import make_trials
    from core.scoring import summarize

    ANSI = {"red": "\033[91m", "green": "\033[92m", "blue": "\033[94m",
            "yellow": "\033[93m", "purple": "\033[95m"}
    RESET = "\033[0m"

    print("Stroop demo - type the first letter of the INK color (r g b y p) and press Enter.\n")
    results = []
    for trial in make_trials("classic", 5):
        colored_word = ANSI[trial["ink_color"]] + trial["word"].upper() + RESET
        started = time.perf_counter()
        typed = input(f"Trial {trial['trial_num']}:  {colored_word}  > ")
        reaction_ms = (time.perf_counter() - started) * 1000
        result = record_answer(trial, typed.strip()[:1], reaction_ms)
        results.append(result)
        if result["correct"]:
            print(f"   correct  ({result['reaction_ms']} ms)\n")
        else:
            print(f"   wrong  ({result['reaction_ms']} ms)\n")

    print("Summary:", summarize(results))
