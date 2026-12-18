import getpass
import json
import os
from cryptography.fernet import InvalidToken
from security import crypto
import config


class WrongPassphrase(Exception):
    pass


class TemplateStore:
    def __init__(self, passphrase, path=config.PROFILE_PATH):
        self.passphrase = passphrase
        self.path = path

    def exists(self):
        return os.path.exists(self.path)

    def save(self, profile):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        blob = crypto.encrypt(json.dumps(profile).encode("utf-8"), self.passphrase)
        tmp = self.path + ".tmp"
        with open(tmp, "wb") as f:
            f.write(blob)
        os.replace(tmp, self.path)          # atomic swap

    def load(self):
        if not self.exists():
            return None
        with open(self.path, "rb") as f:
            blob = f.read()
        try:
            return json.loads(crypto.decrypt(blob, self.passphrase))
        except InvalidToken:
            raise WrongPassphrase("wrong passphrase, or the file was modified")


def ask_passphrase(creating):
    if not creating:
        return getpass.getpass("SIGIL passphrase: ")
    while True:
        p1 = getpass.getpass("Create a passphrase (min 8 characters): ")
        if len(p1) < 8:
            print("Too short.")
            continue
        if p1 != getpass.getpass("Confirm passphrase: "):
            print("Passphrases didn't match.")
            continue
        return p1


def open_store():
    """Unlock (or create) the template store. Returns (store, profile_or_None)."""
    if os.path.exists(config.PROFILE_PATH):
        for _ in range(3):
            store = TemplateStore(ask_passphrase(False))
            try:
                return store, store.load()
            except WrongPassphrase:
                print("Wrong passphrase, or the template file was modified.")
        raise SystemExit("Too many failed attempts.")

    store = TemplateStore(ask_passphrase(True))
    profile = None
    if os.path.exists(config.LEGACY_PROFILE_PATH):
        with open(config.LEGACY_PROFILE_PATH) as f:
            profile = json.load(f)
        store.save(profile)
        os.remove(config.LEGACY_PROFILE_PATH)
        print("Existing plaintext profile encrypted; plaintext copy deleted.")
    return store, profile