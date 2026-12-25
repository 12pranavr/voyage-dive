# Every check without Claude, at the same time: understanding (exam2.py), speech (sim2.py), answers and added words (ask.py), closing apps (closing.py), the page of the overlay (page.js) and, after them, the steps on a page in an invisible Chrome (steps.py). Prints what went wrong and the sums.
[ "$CHECKS_ALONE" ] || CHECKS_ALONE=1 exec /usr/bin/lockf -k "${TMPDIR:-/tmp}/voyage-checks.lock" sh "$0" "$@"     # one at a time on this Mac, because the timing counts
cd "$(dirname "$0")"; O=$(mktemp -d "${TMPDIR:-/tmp}/jarvis-checks.XXXXXX") || exit 1; N=24; M=18; export CHECKS_WAIT="$O:$((N + M))"
/usr/bin/python3 exam2.py -all > "$O/exam" 2>&1 & /usr/bin/python3 closing.py > "$O/closing" 2>&1 &
/usr/bin/osascript -l JavaScript page.js > "$O/page" 2>&1 &
for k in $(seq 1 $N); do /usr/bin/python3 sim2.py $k/$N > "$O/speech.$k" 2>&1 & done; for k in $(seq 1 $M); do /usr/bin/python3 ask.py $k/$M > "$O/ask.$k" 2>&1 & done; wait
/usr/bin/python3 twice.py; for k in 1 2 3 4; do /usr/bin/python3 -B steps.py $k/4 > "$O/steps.$k" 2>&1 & done; wait; cat "$O/exam"; echo "== closing apps: $(grep -c "^ok " "$O/closing") good"; grep "^BAD\|Error" "$O/closing"; echo "== the page: $(grep -c "^ok " "$O/page") good"; grep -v "^ok \|ALL GOOD" "$O/page"; cat "$O"/speech.* "$O"/ask.* "$O"/steps.* | grep -v "^ok \|^    \|ALL GOOD"
for x in "speech $N" "ask $M" "steps 4"; do set -- $x; echo "== $1: $(cat "$O/$1".* | grep -c '^ok ') good, $(cat "$O/$1".* | grep -c '^BAD') bad, $(grep -l 'ALL GOOD\| BAD$' "$O/$1".* | wc -l | tr -d ' ') of $2 parts finished"; done
