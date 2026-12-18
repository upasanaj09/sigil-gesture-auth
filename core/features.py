import numpy as np
from math import dist

WRIST, MIDDLE_MCP = 0, 9
TIPS = [8, 12, 16, 20]
EPS = 1e-6

FEATURE_NAMES = [
    "hold_fist", "hold_victory",
    "trans_fist_victory", "trans_victory_palm",
    "total_time",
    "mean_speed", "peak_speed", "speed_variation",
    "mean_finger_rate", "peak_finger_rate",
    "palm_proportion",
]


# ---------- helpers ----------
def _hand_size(lm):
    return dist(lm[WRIST][:2], lm[MIDDLE_MCP][:2])


def _openness(lm):
    """Average fingertip distance from wrist, relative to palm size."""
    size = _hand_size(lm)
    return np.mean([dist(lm[t][:2], lm[WRIST][:2]) for t in TIPS]) / size


def _runs(trace):
    """Group consecutive identical gestures into (gesture, start, end) runs."""
    runs = []
    for t, g, _ in trace:
        if runs and runs[-1]["gesture"] == g:
            runs[-1]["end"] = t
        else:
            runs.append({"gesture": g, "start": t, "end": t})
    return runs


def _run_for(runs, step):
    for r in runs:
        if (r["gesture"] == step["gesture"]
                and r["start"] - EPS <= step["confirmed"] <= r["end"] + EPS):
            return r
    return None


def _smooth(x, k=3):
    return np.convolve(x, np.ones(k) / k, mode="valid")


# ---------- main entry ----------
def extract(result):
    """Return {feature_name: value} for a successful attempt, else None."""
    if not result or not result["success"]:
        return None

    steps, trace = result["steps"], result["trace"]
    runs = _runs(trace)
    r_fist, r_vic, r_palm = (_run_for(runs, s) for s in steps)
    if not (r_fist and r_vic and r_palm):
        return None

    # Timing features
    timing = {
        "hold_fist": r_fist["end"] - r_fist["start"],
        "hold_victory": r_vic["end"] - r_vic["start"],
        "trans_fist_victory": r_vic["start"] - r_fist["end"],
        "trans_victory_palm": r_palm["start"] - r_vic["end"],
        "total_time": r_palm["end"] - r_fist["start"],
    }

    # Per-frame motion data (only frames where a hand was visible)
    # Only the active window: from when the fist is released
    # until the palm is confirmed (ignores idle time before starting)
    active_start = r_fist["end"]
    active_end = steps[2]["confirmed"]
    frames = [(t, lm) for t, _, lm in trace
              if lm is not None and active_start <= t <= active_end]
    if len(frames) < 8:
        return None

    t = np.array([f[0] for f in frames])
    pos = np.array([f[1][MIDDLE_MCP][:2] for f in frames])
    size = np.array([_hand_size(f[1]) for f in frames])
    openness = np.array([_openness(f[1]) for f in frames])

    dt = np.diff(t)
    keep = dt > EPS
    dt = dt[keep]

    step_len = np.linalg.norm(np.diff(pos, axis=0), axis=1)[keep]
    avg_size = ((size[1:] + size[:-1]) / 2)[keep]
    speed = _smooth(step_len / avg_size / dt)

    finger_rate = _smooth(np.abs(np.diff(openness)[keep]) / dt)

    # Hand shape, measured while the open palm is shown
    palm = [_openness(lm) for ts, g, lm in trace
            if g == "PALM" and lm is not None]
    palm_proportion = float(np.mean(palm)) if palm else 0.0

    motion = {
        "mean_speed": float(np.mean(speed)),
        "peak_speed": float(np.max(speed)),
        "speed_variation": float(np.std(speed) / (np.mean(speed) + EPS)),
        "mean_finger_rate": float(np.mean(finger_rate)),
        "peak_finger_rate": float(np.max(finger_rate)),
        "palm_proportion": palm_proportion,
    }

    return {**timing, **motion}


def to_vector(features):
    """Features dict -> ordered list, always in FEATURE_NAMES order."""
    return [features[name] for name in FEATURE_NAMES]