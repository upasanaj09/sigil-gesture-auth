import json
import os
from security import crypto
import config

# Placeholder demo content; replace with your own.
DEFAULT_ITEMS = [
    {"title": "Project keys (demo)", "text": "demo-key-0001 (placeholder)"},
    {"title": "Wi-Fi password (demo)", "text": "placeholder-password"},
    {"title": "Notes", "text": "Viva demo: this is the REAL vault"},
]


class RealVault:
    def __init__(self, passphrase, path=config.VAULT_PATH):
        self.passphrase = passphrase
        self.path = path

    def items(self):
        if not os.path.exists(self.path):
            self._save(DEFAULT_ITEMS)
        with open(self.path, "rb") as f:
            return json.loads(crypto.decrypt(f.read(), self.passphrase))

    def _save(self, items):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        blob = crypto.encrypt(json.dumps(items).encode("utf-8"), self.passphrase)
        with open(self.path, "wb") as f:
            f.write(blob)