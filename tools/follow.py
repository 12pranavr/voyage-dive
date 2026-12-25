"""Follows Jarvis's own log on this Mac and ends when something went wrong, when it hangs, or after a while. The log cuts itself, so the last line is the bookmark."""
import os, sys, time, subprocess
LOG = os.path.expanduser('~/Library/Application Support/VoyageDive/jarvis.log'); most = float(sys.argv[1]) if len(sys.argv) > 1 else 300; mark = sys.argv[2] if len(sys.argv) > 2 else None
def lines(): return open(LOG, 'rb').read().decode('utf8', 'replace').splitlines()
def alive(): return subprocess.run(['pgrep', '-f', 'Python.*jarvis.py'], capture_output=True).returncode == 0
all_ = lines(); known = [l for l in all_ if not mark or l[:8] <= mark]; seen = known[-3:]; start = time.time(); bad = busy = 0; said = []; why = 'time is up'
while time.time() - start < most:
    now = lines(); k = len(now)
    for i in range(len(now) - 1, -1, -1):
        if now[i] == seen[-1] and now[max(0, i - 2):i + 1] == seen[-min(3, i + 1):]: k = i + 1; break
    for l in now[k:]:
        print(l[:360], flush=True); w = l.split('heard: ')[-1].split(' | ')[0].lower().strip()
        if 'NOT DONE' in l or 'not understood' in l: bad = bad or time.time()
        if ' steps:' not in l:
            if w in said[-4:] and 'click on' not in w and '(talk)' not in w: bad = bad or time.time()
            said.append(w); busy = time.time() if 'taken along' in l else 0
    if now[k:]: seen = now[-3:]
    if bad and time.time() - bad > 25: why = 'something went wrong or was said twice'; break
    if busy and time.time() - busy > 45: why = 'words were taken along and nothing followed for 45 s'; break
    if not alive(): why = 'jarvis.py is gone'; break
    time.sleep(.5)
print('-- ' + why, time.strftime('%H:%M:%S'))
