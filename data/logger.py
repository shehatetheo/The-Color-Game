# data/logger.py - adds one row per trial to results/trials.csv  (Oliver)
#
# the game calls log_trial(result) right after every answer. the result dict has
# to have "player" in it plus everything from record_answer(). the timestamp is
# added here so every row gets its time the same way.

import csv
import os
from datetime import datetime

from settings import CSV_COLUMNS, RESULTS_DIR, TRIALS_CSV


def log_trial(result):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    is_new_file = not os.path.exists(TRIALS_CSV)

    row = {}
    for column in CSV_COLUMNS:
        if column in result:
            row[column] = result[column]
        else:
            row[column] = ""
    row["timestamp"] = datetime.now().isoformat(timespec="seconds")

    with open(TRIALS_CSV, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        if is_new_file:
            writer.writeheader()      # the first row of a new file is the column names
        writer.writerow(row)

# TODO(Oliver): decide whether to also log abandoned runs (player quits with Escape mid-game) or only complete ones.
