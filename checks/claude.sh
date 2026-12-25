# The rehearsal with the real Claude Opus 5.6 on made-up screens, in seven parts at the same time.
cd "$(dirname "$0")"; O=${TMPDIR:-/tmp}/jarvis-checks; mkdir -p "$O"; [ -f board2.jpg ] || /usr/bin/python3 pictures.py; N=7
for k in $(seq 1 $N); do /usr/bin/python3 talk.py $k/$N > "$O/talk.$k" 2>&1 & done; wait; cat "$O"/talk.? | cut -c1-${1:-300}
