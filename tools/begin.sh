#!/bin/zsh
# tools/begin.sh: starts Jarvis. When macOS looks after it (tools/at-login.sh) macOS starts it here too, so that it does not end together with the window or the session that runs this.
# Otherwise this becomes the new jarvis.py itself, and has to be left running.
cd "${0:A:h}/.." || exit 1
NAME=in.voyage.start; JOB="$HOME/Library/LaunchAgents/$NAME.plist"
[ -e "$JOB" ] || exec ./jarvis.py
launchctl print gui/$UID/$NAME >/dev/null 2>&1 || { launchctl bootstrap gui/$UID "$JOB" && exit; exec ./jarvis.py }
for i in {1..60}; do launchctl print gui/$UID/$NAME | grep -q "^	state = running" || break; sleep .1; done     # the one before may still be on its way out
launchctl kickstart gui/$UID/$NAME || exec ./jarvis.py
