#!/bin/zsh
# tools/switch.sh NUMBER: what lies in this folder takes over from the running jarvis.py with this process number, as soon as nobody speaks and nothing is being done.
# Run it from the main folder and leave it running, because it becomes the new jarvis.py itself. What its owner closed stays closed.
cd "$(dirname "$0")/.." || exit 1
OLD=$1; ps -o command= -p $OLD | grep -q "jarvis.py" || { echo "that is no jarvis.py"; exit 1 }
while ! /usr/bin/python3 -I tools/quiet.py 300; do :; done
[ -e "$HOME/Library/Application Support/VoyageDive/jarvis.closed" ] && { echo "its owner closed it, so it stays closed"; exit 0 }
kill -TERM $OLD; for i in {1..40}; do kill -0 $OLD 2>/dev/null || break; sleep .1; done
date; exec ./jarvis.py
