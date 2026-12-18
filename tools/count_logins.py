import getpass
import json
import sys
from collections import Counter

sys.path.insert(0, ".")
from security.event_log import EventLog

log = EventLog(getpass.getpass("SIGIL passphrase: "))
c = Counter()
for line in open(log.path):
    e = json.loads(line)
    if e["detail"].startswith("login") or e["event"] in ("DURESS_ACTIVATED",):
        c[e["event"]] += 1
print(dict(c))