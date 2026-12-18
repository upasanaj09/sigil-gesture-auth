import csv
import json
import numpy as np
import config

EARLY, RECENT = 15, 19   # Step 6 session rows vs. the latest session rows

rows = [r for r in csv.DictReader(open(config.SCORE_LOG)) if r["label"] == "genuine"]
profile = json.load(open(config.PROFILE_PATH))
early, recent = rows[:EARLY], rows[-RECENT:]


def avg(rs, key):
    return np.mean([float(r[key]) for r in rs])


print(f"{'feature':18}{'profile':>9}{'early':>9}{'recent':>9}{'z early':>9}{'z recent':>9}")
for name, pm in zip(profile["features"], profile["mean"]):
    print(f"{name:18}{pm:9.3f}{avg(early, 'raw_' + name):9.3f}"
          f"{avg(recent, 'raw_' + name):9.3f}"
          f"{avg(early, 'z_' + name):9.2f}{avg(recent, 'z_' + name):9.2f}")