import csv
import numpy as np

rows = list(csv.DictReader(open("data/logs/scores.csv")))
feats = [k[4:] for k in rows[0] if k.startswith("raw_")]
g = [r for r in rows if r["label"] == "genuine"]
f = [r for r in rows if r["label"] == "friend"]

print(f"{'feature':18}{'you':>9}{'sd':>8}{'friend':>9}{'sd':>8}{'separation':>12}")
for n in feats:
    a = np.array([float(r["raw_" + n]) for r in g])
    b = np.array([float(r["raw_" + n]) for r in f])
    pooled = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    sep = abs(a.mean() - b.mean()) / pooled
    print(f"{n:18}{a.mean():9.3f}{a.std(ddof=1):8.3f}"
          f"{b.mean():9.3f}{b.std(ddof=1):8.3f}{sep:12.2f}")