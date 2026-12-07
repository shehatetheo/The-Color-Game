# data/analyze.py - reads results/trials.csv and makes stats and charts  (Oliver)
#
# run it from the project folder:   python -m data.analyze
# the charts go in results/charts/. matplotlib is imported inside make_charts
# so the game itself never has to load it.

import csv
import os

from settings import TRIALS_CSV, RESULTS_DIR
from core import scoring


def load_trials(path=TRIALS_CSV):
    # every csv row as a dict, with the numbers turned back into numbers
    if not os.path.exists(path):
        return []
    trials = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            row["trial_num"] = int(row["trial_num"])
            row["reaction_ms"] = int(row["reaction_ms"])
            row["congruent"] = row["congruent"] == "True"
            row["correct"] = row["correct"] == "True"
            trials.append(row)
    return trials


def split_runs(trials):
    # splits the rows into runs (one player playing one game).
    # the rows are in the order they were played, so a player's new run starts
    # every time their trial_num goes back to 1.
    current = {}        # (player, mode) -> the run that player is in the middle of
    runs = []
    for t in trials:
        key = (t["player"], t["mode"])
        if t["trial_num"] == 1 or key not in current:
            current[key] = []
            runs.append(current[key])
        current[key].append(t)
    return runs


def summarize(trials):
    # stats per player over all their runs, as {player: summary_dict}
    by_player = {}
    for t in trials:
        if t["player"] not in by_player:
            by_player[t["player"]] = []
        by_player[t["player"]].append(t)
    stats = {}
    for name in by_player:
        stats[name] = scoring.summarize(by_player[name])
    return stats


def make_charts(trials, out_dir=os.path.join(RESULTS_DIR, "charts")):
    # saves two dark style charts and returns their file paths
    import matplotlib
    matplotlib.use("Agg")          # draw to files, no window
    import matplotlib.pyplot as plt

    stats = summarize(trials)
    if len(stats) == 0:
        return []
    os.makedirs(out_dir, exist_ok=True)
    plt.style.use("dark_background")
    paths = []

    # 1. congruent vs incongruent mean reaction time, a pair of bars per player
    names = list(stats.keys())
    congruent = []
    incongruent = []
    for n in names:
        congruent.append(stats[n]["congruent_rt"])
        incongruent.append(stats[n]["incongruent_rt"])
    x = range(len(names))
    plt.figure(figsize=(8, 4))
    plt.bar([i - 0.2 for i in x], congruent, width=0.4, label="word matches ink", color="#1FFF6B")
    plt.bar([i + 0.2 for i in x], incongruent, width=0.4, label="word differs from ink", color="#FF2A2A")
    plt.xticks(list(x), names)
    plt.ylabel("mean reaction time (ms)")
    plt.title("Stroop effect per player")
    plt.legend()
    path = os.path.join(out_dir, "stroop_by_player.png")
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    paths.append(path)

    # 2. how spread out the correct reaction times are
    same = []
    different = []
    for t in trials:
        if t["correct"] and t["congruent"]:
            same.append(t["reaction_ms"])
        elif t["correct"]:
            different.append(t["reaction_ms"])
    plt.figure(figsize=(8, 4))
    plt.hist([same, different], bins=20, label=["word matches ink", "word differs from ink"],
             color=["#1FFF6B", "#FF2A2A"])
    plt.xlabel("reaction time (ms)")
    plt.ylabel("number of answers")
    plt.title("Reaction times, correct answers only")
    plt.legend()
    path = os.path.join(out_dir, "reaction_times.png")
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    paths.append(path)
    # 3. average reaction time at each trial number, to see if players speed up or get tired
    totals = {}
    counts = {}
    for t in trials:
        if t["correct"]:
            num = t["trial_num"]
            totals[num] = totals.get(num, 0) + t["reaction_ms"]
            counts[num] = counts.get(num, 0) + 1
    nums = sorted(totals)
    averages = []
    for num in nums:
        averages.append(totals[num] / counts[num])
    plt.figure(figsize=(8, 4))
    plt.plot(nums, averages, marker="o", color="#8C3DFF")
    plt.xlabel("trial number")
    plt.ylabel("mean reaction time (ms)")
    plt.title("Reaction time over a run")
    path = os.path.join(out_dir, "rt_over_run.png")
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    paths.append(path)
    return paths


if __name__ == "__main__":
    rows = load_trials()
    print(f"Loaded {len(rows)} trial rows in {len(split_runs(rows))} runs")
    stats = summarize(rows)
    for name in stats:
        s = stats[name]
        print(f"{name:<12} mean RT {s['mean_rt']:4d} ms   accuracy {round(s['accuracy'] * 100):3d}%   stroop {s['stroop_effect_ms']:+d} ms")
    for path in make_charts(rows):
        print("Chart saved to", path)
