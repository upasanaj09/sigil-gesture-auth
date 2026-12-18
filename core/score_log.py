import csv
import os
import config


def log_attempt(label, score, accepted, z, features):
    os.makedirs(os.path.dirname(config.SCORE_LOG), exist_ok=True)
    new = not os.path.exists(config.SCORE_LOG)
    with open(config.SCORE_LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["label", "score", "accepted"]
                       + [f"z_{k}" for k in z] + [f"raw_{k}" for k in z])
        w.writerow([label, f"{score:.3f}", int(accepted)]
                   + list(z.values()) + [f"{features[k]:.4f}" for k in z])