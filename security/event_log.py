import hashlib
import hmac
import json
import os
import time
import config

GENESIS = "0" * 64


class EventLog:
    def __init__(self, passphrase, path=config.EVENT_LOG):
        self.path = path
        self._key = hashlib.pbkdf2_hmac(
            "sha256", passphrase.encode("utf-8"), b"sigil-eventlog-v1", 100_000)
        self._last = self._read_last()

    def _mac(self, prev, body):
        return hmac.new(self._key, (prev + body).encode("utf-8"),
                        hashlib.sha256).hexdigest()

    @staticmethod
    def _body(e):
        return json.dumps({"ts": e.get("ts"), "event": e.get("event"),
                           "detail": e.get("detail")}, sort_keys=True)

    def _read_last(self):
        last = GENESIS
        if os.path.exists(self.path):
            with open(self.path) as f:
                for line in f:
                    if line.strip():
                        last = json.loads(line)["mac"]
        return last

    def record(self, event, detail=""):
        entry = {"ts": round(time.time(), 3), "event": event, "detail": detail}
        mac = self._mac(self._last, self._body(entry))
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "a") as f:
            f.write(json.dumps({**entry, "prev": self._last, "mac": mac}) + "\n")
        self._last = mac

    def verify(self):
        """Return (intact, verified_entries, first_bad_line_or_None)."""
        if not os.path.exists(self.path):
            return True, 0, None
        prev, n = GENESIS, 0
        with open(self.path) as f:
            for i, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    e = json.loads(line)
                except ValueError:
                    return False, n, i
                good = self._mac(prev, self._body(e))
                if e.get("prev") != prev or not hmac.compare_digest(
                        str(e.get("mac", "")), good):
                    return False, n, i
                prev, n = e["mac"], n + 1
        return True, n, None