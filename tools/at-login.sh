#!/bin/zsh
# tools/at-login.sh on     Jarvis starts together with this Mac: asleep, as its small J. Should it break down, it comes back by itself.
#                          The first time macOS asks for Downloads, Documents and Desktop in the name of "Jarvis Start". Only its owner answers that.
# tools/at-login.sh off    not any more. The one that runs now goes on.
# tools/at-login.sh        how it stands
# After "on", tools/switch.sh NUMBER-OF-JARVIS.PY hands the running one over to macOS in a quiet moment.
cd "${0:A:h}/.." || exit 1
KEPT="$HOME/Library/Application Support/VoyageDive"; APP="$KEPT/Jarvis Start.app"; NAME=in.voyage.start; JOB="$HOME/Library/LaunchAgents/$NAME.plist"
case "$1" in
on) [ -d "$APP" ] || ./build-app start || exit 1
    open -g -n -W "$APP" --args ask; grep " start: I may" "$KEPT/jarvis.out" | tail -3
    mkdir -p "${JOB:h}"; /usr/bin/python3 -I - "$JOB" "$APP/Contents/MacOS/JarvisStart" "$KEPT/jarvis.out" $NAME <<'END'
import plistlib, sys
job, program, out, name = sys.argv[1:]
with open(job, 'wb') as o:
    plistlib.dump({'Label': name, 'ProgramArguments': [program], 'AssociatedBundleIdentifiers': name, 'RunAtLoad': True, 'KeepAlive': {'SuccessfulExit': False},     # it leaves with 0 when somebody told it to, and then it stays away
                   'ProcessType': 'Interactive', 'LimitLoadToSessionType': 'Aqua', 'StandardOutPath': out, 'StandardErrorPath': out}, o)     # Interactive: otherwise macOS slows down what it takes for work in the background
END
    plutil -lint "$JOB";;
off) rm -f "$JOB"; echo "Jarvis does not start by itself any more";;
*) [ -e "$JOB" ] && echo "it starts together with the Mac" || echo "it does not start by itself"; launchctl print gui/$UID/$NAME 2>/dev/null | grep -E "^	(state|pid|runs|last exit code) =";;
esac
