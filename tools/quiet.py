# Waits until nobody speaks and Jarvis has nothing to do, then says so. It keeps no words: only whether somebody is speaking.
import json, os, socket, sys, time
B = os.path.expanduser('~/Library/Application Support/VoyageDive/')
def ask(name, q, wait=2):
    s = socket.socket(socket.AF_UNIX); s.settimeout(wait); s.connect(B + name); s.sendall((json.dumps(q) + '\n').encode()); b = b''
    while not b.endswith(b'\n'):
        c = s.recv(65536)
        if not c: break
        b += c
    s.close(); return json.loads(b.split(b'\n')[0] or b'{}')
ear = socket.socket(socket.AF_UNIX); ear.connect(B + 'jarvis.sock'); ear.sendall(b'{"id":1,"op":"listen"}\n'); ear.setblocking(False)
spoke, rest, end, first = time.time(), b'', time.time() + float(sys.argv[1]), True
while time.time() < end:
    time.sleep(.25)
    try:
        while True:
            c = ear.recv(65536)
            if not c: break
            rest += c
    except BlockingIOError: pass
    *lines, rest = rest.split(b'\n')
    for l in lines:
        try: e = json.loads(l)
        except ValueError: continue
        if e.get('ev') in ('voice', 'words'): spoke = time.time()
    try: last = open(B + 'jarvis.log', errors='replace').read().rstrip().split('\n')[-1][:8]; h, m, s = map(int, last.split(':'))
    except (OSError, ValueError): continue
    try:
        if time.time() - os.path.getmtime(B + 'along.on') < 60 and time.time() - spoke < 1800: continue     # it stays with a game or a render right now, and that would be lost
    except OSError: pass
    n = time.localtime(); age = n.tm_hour * 3600 + n.tm_min * 60 + n.tm_sec - (h * 3600 + m * 60 + s)
    if age < 7 or time.time() - spoke < 4: continue
    try: state = ask('stage.sock', {'id': 1, 'op': 'page', 'cmds': [{'a': 'state'}]})
    except OSError as e: print('no answer from the page:', e); continue
    if first: print('page:', json.dumps(state)[:500]); first = False
    if 'Just say what you want' in json.dumps(state) or age > 40:
        ear.close(); print('quiet: nothing said for %.0f s, last line %d s old' % (time.time() - spoke, age)); sys.exit(0)
ear.close(); print('no quiet moment'); sys.exit(1)
