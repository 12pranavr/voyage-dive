# Every check without Claude. First what is about time, at the same moment as on a busy Mac: understanding (exam2.py), speech (sim2.py), answers and added words (ask.py), closing apps (closing.py) and the page of the overlay (page.js).
# Then the rest: what sentences mean (sense.py), the live eyes (reflex.py), the steps on a page in an invisible Chrome (steps.py), hours of rough use in seconds (soak.py), and what is drawn and written on the screen (drawing.py, moving.py, card.py, board.py, texts.py). Prints what went wrong and the sums.
[ "$CHECKS_ALONE" ] || CHECKS_ALONE=1 exec /usr/bin/lockf -k "${TMPDIR:-/tmp}/voyage-checks.lock" sh "$0" "$@"     # one at a time on this Mac, because the timing counts
cd "$(dirname "$0")"; O=$(mktemp -d "${TMPDIR:-/tmp}/jarvis-checks.XXXXXX") || exit 1; N=24; M=18; export CHECKS_WAIT="$O:$((N + M))"
/usr/bin/python3 exam2.py -all > "$O/exam" 2>&1 & /usr/bin/python3 closing.py > "$O/closing" 2>&1 &
/usr/bin/osascript -l JavaScript page.js > "$O/page" 2>&1 &
for k in $(seq 1 $N); do /usr/bin/python3 sim2.py $k/$N > "$O/speech.$k" 2>&1 & done; for k in $(seq 1 $M); do /usr/bin/python3 ask.py $k/$M > "$O/ask.$k" 2>&1 & done; wait
/usr/bin/python3 reflex.py > "$O/reflex" 2>&1 & /usr/bin/python3 remind.py > "$O/remind" 2>&1 & /usr/bin/python3 found.py > "$O/found" 2>&1 & for g in heard plain window critical after keys more; do /usr/bin/python3 sense.py $g > "$O/sense.$g" 2>&1 & done; for k in 1 2 3 4; do /usr/bin/python3 -B steps.py $k/4 > "$O/steps.$k" 2>&1 & done; wait
/usr/bin/python3 soak.py -j 10 1-40 > "$O/soak" 2>&1
/usr/bin/python3 drawing.py > "$O/show.drawing" 2>&1 & /usr/bin/python3 moving.py > "$O/show.moving" 2>&1 & /usr/bin/python3 card.py > "$O/show.card" 2>&1 & /usr/bin/python3 texts.py > "$O/show.texts" 2>&1 & /usr/bin/python3 fast.py > "$O/show.fast" 2>&1 & wait; /usr/bin/python3 board.py > "$O/show.board" 2>&1
/usr/bin/python3 -B names.py | grep -v GOOD; /usr/bin/python3 -B hidden.py | grep -v '^ok '; /usr/bin/python3 twice.py; /usr/bin/python3 -B newer.py | grep -v '^ok '; cat "$O/found" "$O/exam"; /usr/bin/python3 pauses.py | grep -v "^ok "; /usr/bin/python3 fresh3.py | grep "BAD\|GOOD"
for x in drawing moving card texts board fast; do echo "== $x: $(tail -1 "$O/show.$x")"; grep -A2 "^BAD" "$O/show.$x"; done
for x in closing page reflex; do echo "== $x: $(grep -c "^ok " "$O/$x") good"; grep -v "^ok \|ALL GOOD\|^ " "$O/$x"; done
cat "$O"/speech.* "$O"/ask.* "$O"/steps.* "$O"/sense.* | grep -v "^ok \|^    \|ALL GOOD"
ENDED='ALL GOOD|^[0-9]+ BAD( \([0-9]+ good\))?$|^[0-9]+ good, [0-9]+ bad'     # the last line of a part that ran to its end, also with something BAD in it
for x in "speech $N" "ask $M" "steps 4"; do set -- $x; echo "== $1: $(cat "$O/$1".* | grep -c '^ok ') good, $(cat "$O/$1".* | grep -c '^BAD') bad, $(grep -lE "$ENDED" "$O/$1".* | wc -l | tr -d ' ') of $2 parts finished"; done
echo "== sentences: $(cat "$O"/sense.* | sed -n 's/^\([0-9]*\) good.*/\1/p' | paste -sd+ - | bc) good, $(cat "$O"/sense.* | sed -n 's/^[0-9]* good, \([0-9]*\) bad.*/\1/p' | paste -sd+ - | bc) bad, $(grep -lE "$ENDED" "$O"/sense.* | wc -l | tr -d ' ') of 7 parts finished"; echo "== hours of use: $(tail -1 "$O/soak")"
