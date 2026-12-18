import csv
import numpy as np
import config

rows = list(csv.DictReader(open(config.SCORE_LOG)))
feats = [k[2:] for k in rows[0] if k.startswith("z_")]


def rescore(r, drop):
    use = [f for f in feats if f not in drop]
    w = np.array([config.FEATURE_WEIGHTS.get(f, 1.0) for f in use])
    z = np.array([float(r["z_" + f]) for f in use])
    return (z * w).sum() / w.sum()


for title, drop in [("ALL FEATURES", []),
                    ("BEHAVIOR ONLY (no palm_proportion)", ["palm_proportion"])]:
    print(f"\n=== {title} ===")
    groups = {}
    for r in rows:
        groups.setdefault(r["label"], []).append(rescore(r, drop))
    for label, s in groups.items():
        s = np.array(s)
        print(f"{label:10} n={len(s):2}  mean={s.mean():.2f}  "
              f"min={s.min():.2f}  max={s.max():.2f}")