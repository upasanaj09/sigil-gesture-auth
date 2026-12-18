import getpass
import json
import os
import sys
import time

sys.path.insert(0, ".")
from security.event_log import EventLog

log = EventLog(getpass.getpass("SIGIL passphrase: "))
if not os.path.exists(log.path):
    raise SystemExit("No events logged yet.")

ok, n, bad = log.verify()
print(f"Chain intact ({n} entries verified)" if ok
      else f"CHAIN BROKEN at line {bad} ({n} entries verified before it)")
print()
for line in open(log.path):
    e = json.loads(line)
    when = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(e["ts"]))
    print(f"{when}  {e['event']:18} {e['detail']}")