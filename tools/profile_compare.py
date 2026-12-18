import csv
import getpass
import sys
import numpy as np

sys.path.insert(0, ".")
import config
from security.template_store import TemplateStore

SPLIT = int(sys.argv[1]) if len(sys.argv) > 1 else 15   # samples in your first session

profile = TemplateStore(getpass.getpass("SIGIL passphrase: ")).load()
raw = np.array(profile["raw"])
names = profile["features"]
w = np.array([config.FEATURE_WEIGHTS.get(n, 1.0) for n in names])
print(f"Profile has {len(raw)} samples; first {SPLIT} treated as session A\n")

rows = list(csv.DictReader(open(config.SCORE_LOG)))
attempts = {}
for r in rows:
    attempts.setdefault(r["label"], []).append(
        np.array([float(r["raw_" + n]) for n in names]))


def build(samples):
    mean = samples.mean(axis=0)
    std = np.maximum(samples.std(axis=0, ddof=1), config.MIN_STD_RATIO * np.abs(mean))
    return mean, std


def score(x, mean, std):
    z = np.minimum(np.abs(x - mean) / std, config.Z_CAP)
    return (z * w).sum() / w.sum()


variants = {f"session A only ({SPLIT})": raw[:SPLIT],
            f"all sessions ({len(raw)})": raw}
for title, samples in variants.items():
    mean, std = build(samples)
    print(f"=== Profile: {title} ===")
    print("  std/mean per feature:",
          " ".join(f"{s / abs(m) * 100:.0f}%" for s, m in zip(std, mean)))
    for label in ("genuine", "friend"):
        if label in attempts:
            s = np.array([score(x, mean, std) for x in attempts[label]])
            print(f"  {label:8} n={len(s):2}  mean={s.mean():.2f}  min={s.min():.2f}  "
                  f"max={s.max():.2f}  accepted at {config.ACCEPT_THRESHOLD}: "
                  f"{(s <= config.ACCEPT_THRESHOLD).mean() * 100:.0f}%")
    print()