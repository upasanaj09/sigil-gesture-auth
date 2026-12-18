import csv
import numpy as np

rows = list(csv.DictReader(open("data/logs/scores.csv")))
groups = {}
for r in rows:
    groups.setdefault(r["label"], []).append(float(r["score"]))

print("=== Score distributions (lower = more like the owner) ===")
for label, s in groups.items():
    s = np.array(s)
    print(f"{label:10} n={len(s):2}  mean={s.mean():.2f}  min={s.min():.2f}  max={s.max():.2f}")

print(f"\n{'threshold':>9}{'owner rejected':>16}", end="")
impostors = [l for l in groups if l != "genuine"]
for l in impostors:
    print(f"{l + ' accepted':>20}", end="")
print()

for t in np.arange(0.6, 2.6, 0.2):
    out = f"{t:9.1f}"
    g = np.array(groups.get("genuine", [np.nan]))
    out += f"{(g > t).mean() * 100:15.0f}%"
    for l in impostors:
        out += f"{(np.array(groups[l]) <= t).mean() * 100:19.0f}%"
    print(out)