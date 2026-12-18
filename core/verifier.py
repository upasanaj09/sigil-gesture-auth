import numpy as np
import config


def score(features, profile):
    """Return (score, per-feature z-values). Lower score = closer to the owner."""
    names = profile["features"]
    mean = np.array(profile["mean"])
    std = np.array(profile["std"])
    x = np.array([features[n] for n in names])

    z = np.minimum(np.abs(x - mean) / std, config.Z_CAP)
    w = np.array([config.FEATURE_WEIGHTS.get(n, 1.0) for n in names])

    total = float((z * w).sum() / w.sum())
    return total, dict(zip(names, np.round(z, 2).tolist()))


def verify(features, profile):
    """Return (accepted, score, z-values)."""
    s, z = score(features, profile)
    return s <= config.ACCEPT_THRESHOLD, s, z