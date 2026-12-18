import os
import sys
import tempfile

sys.path.insert(0, ".")
from security.template_store import TemplateStore, WrongPassphrase

profile = {"features": ["a"], "mean": [1.0], "std": [0.1], "samples": 3}
path = os.path.join(tempfile.mkdtemp(), "t.enc")

TemplateStore("correct horse", path).save(profile)
blob = open(path, "rb").read()
print("plaintext visible in file:", b"mean" in blob)
print("round trip ok:", TemplateStore("correct horse", path).load() == profile)

try:
    TemplateStore("wrong passphrase", path).load()
    print("wrong passphrase rejected: False  <-- PROBLEM")
except WrongPassphrase:
    print("wrong passphrase rejected: True")

tampered = bytearray(blob)
tampered[-5] ^= 1                              # flip one bit
open(path, "wb").write(tampered)
try:
    TemplateStore("correct horse", path).load()
    print("tampering detected: False  <-- PROBLEM")
except WrongPassphrase:
    print("tampering detected: True")