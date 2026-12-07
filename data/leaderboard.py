# data/leaderboard.py - picks the best runs out of all the trial rows  (Oliver)
#
# a "run" is one player finishing one game. runs are ranked by how many they
# got right, and the faster mean reaction time breaks ties.

from settings import TRIALS_PER_RUN
from core.scoring import summarize
from data.analyze import split_runs


def rank(entry):
    # sort by most correct first, then by fastest
    return (-entry["correct"], entry["mean_rt"])


def top_scores(trials, mode="classic", n=10):
    # returns up to n dicts like
    #   {"player": "Theo", "mode": "classic", "correct": 28, "mean_rt": 612, "accuracy": 0.93, "stroop_effect_ms": 85}
    # best first. only finished runs of the given mode count.
    entries = []
    for rows in split_runs(trials):
        if rows[0]["mode"] != mode:
            continue
        if len(rows) < TRIALS_PER_RUN:
            continue        # they didn't finish this game
        s = summarize(rows)
        entries.append({
            "player": rows[0]["player"],
            "mode": mode,
            "correct": s["correct"],
            "mean_rt": s["mean_rt"],
            "accuracy": s["accuracy"],
            "stroop_effect_ms": s["stroop_effect_ms"],
        })

    entries.sort(key=rank)
    # keep only each player's best run (the list is already best first)
    best = []
    seen = []
    for e in entries:
        if e["player"] not in seen:
            seen.append(e["player"])
            best.append(e)
    return best[:n]
