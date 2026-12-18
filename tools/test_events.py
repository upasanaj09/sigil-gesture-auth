import json
import os
import sys
import tempfile

sys.path.insert(0, ".")
from security.event_log import EventLog

path = os.path.join(tempfile.mkdtemp(), "events.log")
log = EventLog("correct horse", path)
for ev in ["LOGIN_GRANTED", "DURESS_ACTIVATED", "LOGIN_DENIED"]:
    log.record(ev, "test")
print("fresh chain intact:", EventLog("correct horse", path).verify()[0])

lines = open(path).read().splitlines()
e = json.loads(lines[1])
e["event"] = "LOGIN_GRANTED"                     # try to hide the duress event
lines[1] = json.dumps(e)
open(path, "w").write("\n".join(lines) + "\n")
print("edit detected:", not EventLog("correct horse", path).verify()[0])

del lines[1]                                     # try deleting it instead
open(path, "w").write("\n".join(lines) + "\n")
print("deletion detected:", not EventLog("correct horse", path).verify()[0])