import json
import os
import time


def save_trace(label, tester, result, features):
    """Save one test attempt's hand movement for offline analysis."""
    steps = result["steps"]
    t0, t1 = steps[0]["first_seen"], steps[-1]["confirmed"]
    frames = [[round(t - t0, 3), g, [[round(p[0], 4), round(p[1], 4)] for p in lm]]
              for t, g, lm in result["trace"] if lm is not None and t0 <= t <= t1]
    os.makedirs("data/traces", exist_ok=True)
    name = f"{label}_{tester}_{int(time.time() * 1000)}.json"
    with open(os.path.join("data/traces", name), "w") as f:
        json.dump({"label": label, "tester": tester, "features": features,
                   "steps": [{"gesture": s["gesture"], "t": round(s["confirmed"] - t0, 3)}
                             for s in steps],
                   "frames": frames}, f)