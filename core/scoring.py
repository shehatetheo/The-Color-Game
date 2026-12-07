# core/scoring.py - turns a list of results into stats  (Issaka)
#
# every function here takes a list of results from record_answer().
# reaction time stats only count correct answers, because a wrong key
# doesn't tell us anything about how fast the player read the color.


def mean_rt(results):
    # average reaction time in ms over the correct answers (0 if there are none)
    times = []
    for r in results:
        if r["correct"]:
            times.append(r["reaction_ms"])
    if len(times) == 0:
        return 0
    return round(sum(times) / len(times))


def accuracy(results):
    # fraction correct, 0.0 to 1.0
    if len(results) == 0:
        return 0.0
    return round(score(results) / len(results), 3)


def congruent_rt(results):
    # mean reaction time on the trials where the word matched the ink
    matching = []
    for r in results:
        if r["congruent"]:
            matching.append(r)
    return mean_rt(matching)


def incongruent_rt(results):
    # mean reaction time on the trials where the word and the ink were different
    different = []
    for r in results:
        if not r["congruent"]:
            different.append(r)
    return mean_rt(different)


def stroop_effect_ms(results):
    # how much slower the mismatched trials were. bigger = stronger stroop effect
    return incongruent_rt(results) - congruent_rt(results)


def score(results):
    # one point per correct answer
    points = 0
    for r in results:
        if r["correct"]:
            points += 1
    return points


def summarize(results):
    # one dict with everything the results screen needs
    reaction_times = []
    correct_flags = []
    for r in results:
        reaction_times.append(r["reaction_ms"])
        correct_flags.append(r["correct"])
    return {
        "trials": len(results),
        "correct": score(results),
        "accuracy": accuracy(results),
        "mean_rt": mean_rt(results),
        "congruent_rt": congruent_rt(results),
        "incongruent_rt": incongruent_rt(results),
        "stroop_effect_ms": stroop_effect_ms(results),
        "reaction_times": reaction_times,
        "correct_flags": correct_flags,
    }

# TODO(Issaka): stroop_effect_ms reports 0 minus something when a player gets every congruent or every incongruent trial wrong, so return None in that case and let the results screen show a dash.
