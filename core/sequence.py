import time
from collections import deque
import config

IGNORED = ("UNKNOWN", "NONE","POINT","THREE","ROCK")   # transition frames never count as a mistake


class SequenceTracker:
    WAITING = "WAITING"
    IN_PROGRESS = "IN_PROGRESS"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"

    def __init__(self):
        self.last_result = None          # kept after reset, used by Step 4
        self._reset()

    def _reset(self):
        self.state = self.WAITING
        self.index = 0                   # which step we expect next
        self.steps = []                  # confirmed steps with timestamps
        self.trace = []                  # (time, gesture, landmarks) per frame
        self.fail_reason = ""
        self._buffer = deque(maxlen=config.PRE_BUFFER_FRAMES)
        self._candidate = None
        self._count = 0
        self._candidate_start = 0.0
        self._stable = None
        self._last_step_time = None
        self._finished_at = None

    # ---------- public ----------
    def update(self, gesture, landmarks=None, now=None):
        now = time.time() if now is None else now

        if self.state in (self.SUCCESS, self.FAILED):
            if now - self._finished_at > config.RESULT_HOLD_SECONDS:
                self._reset()
            return self.state

        frame = (now, gesture, landmarks)
        if self.state == self.WAITING:
            self._buffer.append(frame)
        else:
            self.trace.append(frame)
            if now - self._last_step_time > config.STEP_TIMEOUT:
                self._finish(False, "timeout", now)
                return self.state

        newly_stable = self._debounce(gesture, now)
        if newly_stable:
            self._handle(newly_stable, now)
        return self.state

    @property
    def hold_progress(self):
        """0.0 - 1.0: how close the current gesture is to being confirmed."""
        if self._candidate in IGNORED or self._candidate is None:
            return 0.0
        return min(self._count / config.STABLE_FRAMES, 1.0)

    # ---------- internal ----------
    def _debounce(self, gesture, now):
        if gesture == self._candidate:
            self._count += 1
        else:
            self._candidate = gesture
            self._count = 1
            self._candidate_start = now

        if self._count == config.STABLE_FRAMES and gesture != self._stable:
            self._stable = gesture
            return gesture
        return None

    def _handle(self, gesture, now):
        if gesture in IGNORED:
            return
        if self.steps and gesture == self.steps[-1]["gesture"]:
            return                                   # same gesture re-confirmed

        if gesture == config.SEQUENCE[self.index]:
            self.steps.append({
                "gesture": gesture,
                "first_seen": self._candidate_start,
                "confirmed": now,
            })
            self._last_step_time = now
            self.index += 1
            if self.index == 1:
                self.state = self.IN_PROGRESS
                self.trace = list(self._buffer)
            if self.index == len(config.SEQUENCE):
                self._finish(True, "", now)
        elif self.index > 0:
            self._finish(False, f"wrong gesture: {gesture}", now)

    def _finish(self, success, reason, now):
        self.state = self.SUCCESS if success else self.FAILED
        self.fail_reason = reason
        self._finished_at = now
        self.last_result = {
            "success": success,
            "reason": reason,
            "steps": list(self.steps),
            "trace": list(self.trace),
        }