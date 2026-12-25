#!/bin/zsh
# tools/install.sh NUMBER: the new Voyage Advance out of the work copy takes the place of the installed one, and the jarvis.py with this process number starts anew with it.
# Only after its owner said yes to exactly this, and with them at the Mac: it clears the two Mac switches of the old build (Accessibility, Screen Recording), and only they can turn them on again.
# Run it from the main folder and leave it running: it waits until both switches are on and then starts the new jarvis.py (tools/begin.sh).
cd "$(dirname "$0")/.." || exit 1
OLD=$1; ps -o command= -p "$OLD" | grep -q "jarvis.py" || { echo "that is no jarvis.py"; exit 1 }
kill -TERM $OLD; for i in {1..40}; do kill -0 $OLD 2>/dev/null || break; sleep .1; done
/bin/sh tools/hands.sh || { echo "the old hands stay"; exec tools/begin.sh }
tccutil reset Accessibility in.voyage.advance; tccutil reset ScreenCapture in.voyage.advance
open "$PWD/Voyage Advance.app"; date; echo "waiting for the two switches"
until /usr/bin/python3 -I -c '
import json, os, socket, sys
try:
    s = socket.socket(socket.AF_UNIX); s.settimeout(3); s.connect(os.path.expanduser("~/Library/Application Support/VoyageDive/advance.sock")); s.sendall(b"{\"id\":1,\"op\":\"hello\"}\n"); r = json.loads(s.recv(65536).split(b"\n")[0])
    sys.exit(not (r["hands"] and r["eyes"] and r["allowed"]))
except (OSError, ValueError, KeyError): sys.exit(1)'; do sleep 1; done
date; echo "both are on"; exec tools/begin.sh
