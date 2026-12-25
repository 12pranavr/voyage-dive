# The rehearsal with the real Claude Opus 5.6 on made-up screens, in fourteen parts at the same time: about a minute. Below each scene stands what Claude wrote, and when. "claude.sh 900" shows more of every line.
cd "$(dirname "$0")"; O=${TMPDIR:-/tmp}/jarvis-checks; mkdir -p "$O"; rm -f "$O"/talk.*; [ -f things.json ] || /usr/bin/python3 pictures.py; N=14
for k in $(seq 1 $N); do /usr/bin/python3 talk.py $k/$N > "$O/talk.$k" 2>&1 & done; wait
for k in $(seq 1 $N); do cat "$O/talk.$k"; done | cut -c1-${1:-300}
cat "$O"/talk.* | /usr/bin/python3 -c "
import re, sys; t = sys.stdin.read(); r = re.findall(r'^(ok |BAD) (.*?) \| looks (\d+) \| first (\S+) \| end (\S+)', t, re.M); mean = lambda n: sum(x := [float(a[n]) for a in r if a[n] != '-']) / max(1, len(x))
print(f'{len(re.findall(\"^ok \", t, re.M))} right, {len(re.findall(\"^BAD\", t, re.M))} wrong | looks {mean(2):.2f} | first step after {mean(3):.1f} s, end after {mean(4):.1f} s | API value', round(sum(map(float, re.findall(r'^cost (\S+)', t, re.M))), 2), 'dollars |', 'ended early: ' + str($N - len(re.findall('^cost ', t, re.M))) if len(re.findall('^cost ', t, re.M)) < $N else 'every part came to its end'); print(*[f'WRONG: {b[:70]}' for a, b, *_ in r if a == 'BAD'], sep='\n')"
