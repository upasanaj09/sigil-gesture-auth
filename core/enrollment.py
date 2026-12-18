import json
import os
import numpy as np
import config

class Enrollment:
    def __init__(self, existing=None, target=None):
        self.samples = [list(s) for s in (existing or [])]
        self.target = target or config.ENROLL_SAMPLES
        self.new = 0

    def add(self, features):
        self.samples.append([features[n] for n in config.TRUSTED_FEATURES])
        self.new += 1
        return len(self.samples)

    @property
    def done(self):
        return self.new >= self.target

    def build_profile(self):
        data = np.array(self.samples)
        mean = data.mean(axis=0)
        std = data.std(axis=0, ddof=1)
        std = np.maximum(std, config.MIN_STD_RATIO * np.abs(mean))
        return {
            "features": config.TRUSTED_FEATURES,
            "mean": mean.tolist(),
            "std": std.tolist(),
            "samples": len(self.samples),
            "raw": data.tolist(),     # kept so later sessions can be added
        }


def save_profile(profile, path=config.PROFILE_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)


def load_profile(path=config.PROFILE_PATH):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)