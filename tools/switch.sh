#!/bin/zsh
# tools/switch.sh NUMBER: what lies in this folder takes over from the running jarvis.py with this process number, as soon as nobody speaks and nothing is being done.
# Run it from the main folder. When macOS starts Jarvis (tools/at-login.sh) it does so here too, otherwise leave this running, because it becomes the new jarvis.py itself. One that its owner closed is changed at once, because it begins asleep.
cd "$(dirname "$0")/.." || exit 1
OLD=$1; ps -o command= -p $OLD | grep -q "jarvis.py" || { echo "that is no jarvis.py"; exit 1 }
while [ ! -e "$HOME/Library/Application Support/VoyageDive/jarvis.closed" ] && ! /usr/bin/python3 -I tools/quiet.py 300; do :; done
kill -TERM $OLD; for i in {1..40}; do kill -0 $OLD 2>/dev/null || break; sleep .1; done
date; NAME=in.voyage.start; JOB="$HOME/Library/LaunchAgents/$NAME.plist"
[ -e "$JOB" ] || exec ./jarvis.py
# macOS starts it (tools/at-login.sh), so that it does not end together with the window or the session that runs this.
if launchctl print gui/$UID/$NAME >/dev/null 2>&1; then
    for i in {1..60}; do launchctl print gui/$UID/$NAME | grep -q "state = running" || break; sleep .1; done
    launchctl kickstart gui/$UID/$NAME || exec ./jarvis.py
else launchctl bootstrap gui/$UID "$JOB" || exec ./jarvis.py; fi
