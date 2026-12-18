import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"SIGIL1"       # file marker + format version
SALT_LEN = 16


def _derive_key(passphrase, salt):
    kdf = Scrypt(salt=salt, length=32, n=2**15, r=8, p=1)
    return base64.urlsafe_b64encode(kdf.derive(passphrase.encode("utf-8")))


def encrypt(data, passphrase):
    salt = os.urandom(SALT_LEN)
    token = Fernet(_derive_key(passphrase, salt)).encrypt(data)
    return MAGIC + salt + token


def decrypt(blob, passphrase):
    """Raises cryptography.fernet.InvalidToken on a wrong passphrase or tampering."""
    if not blob.startswith(MAGIC):
        raise ValueError("Not a SIGIL template file")
    salt = blob[len(MAGIC):len(MAGIC) + SALT_LEN]
    token = blob[len(MAGIC) + SALT_LEN:]
    return Fernet(_derive_key(passphrase, salt)).decrypt(token)