import csv
import os
import random
import time
from math import dist
import config

IGNORED = ("UNKNOWN", "NONE")

class Challenge:
    PENDING, PASSED, FAILED = "PENDING", "PASSED", "FAILED"

    def __init__(self, current, now=None):
        self.current = current
        self.target = random.choice(config.CHALLENGE_POOL)
        self.issued = time.time() if now is None else now
        self.state = self.PENDING
        self.reason = ""
        self.reaction = None
        self.duress = False           # True if answered with the duress pose
        self._count = 0
        self._dcount = 0
        self._first = None
        self._dfirst = None

    def update(self, gesture, now=None):
        now = time.time() if now is None else now
        if self.state != self.PENDING:
            return self.state

        if now - self.issued > config.CHALLENGE_TIMEOUT:
            return self._end(False, "timeout")

        if gesture == self.target:
            self._dcount = 0
            if self._count == 0:
                self._first = now
            self._count += 1
            if self._count >= config.STABLE_FRAMES:
                self.reaction = self._first - self.issued
                return self._finish_reaction()

        elif gesture == config.DURESS_GESTURE:
            self._count = 0
            if self._dcount == 0:
                self._dfirst = now
            self._dcount += 1
            if self._dcount >= config.STABLE_FRAMES:
                self.duress = True
                self.reaction = self._dfirst - self.issued
                return self._finish_reaction()
        else:
            self._count = 0
            self._dcount = 0
        return self.state

    def _finish_reaction(self):
        if self.reaction < config.MIN_REACTION:
            return self._end(False, "reaction too fast")
        return self._end(True, "")

    def _end(self, ok, reason):
        self.state = self.PASSED if ok else self.FAILED
        self.reason = reason
        return self.state

def micro_movement(trace):
    """Average landmark movement between consecutive frames while the SAME
    pose is held (hand size normalized). Frozen/synthetic input scores ~0."""
    moves = []
    prev = None
    for _, g, lm in trace:
        if lm is not None and g in config.SEQUENCE:
            if prev and prev[0] == g:
                size = dist(lm[0][:2], lm[9][:2]) or 1e-6
                d = sum(dist(a[:2], b[:2]) for a, b in zip(lm, prev[1])) / len(lm)
                moves.append(d / size)
            prev = (g, lm)
        else:
            prev = None
    return sum(moves) / len(moves) if moves else 0.0


def log_liveness(label, passed, challenge, jitter):
    os.makedirs(os.path.dirname(config.LIVENESS_LOG), exist_ok=True)
    new = not os.path.exists(config.LIVENESS_LOG)
    with open(config.LIVENESS_LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["label", "passed", "target", "reaction_s", "jitter", "reason"])
        r = "" if challenge.reaction is None else f"{challenge.reaction:.2f}"
        w.writerow([label, int(passed), challenge.target, r,
                    f"{jitter:.5f}", challenge.reason])