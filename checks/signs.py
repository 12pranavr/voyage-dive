#!/usr/bin/python3 -B
"""Do the signs, the cards and the J really leave this program? A small stand-in takes the place of Voyage Stage at the other end of a real line, in a folder of its own.
Nothing is drawn, heard or clicked. All other checks look at what Jarvis wants to draw, this one at what arrives. checks/signs.py"""
import json, os, re, shutil, socket, sys, tempfile, threading, time, types
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True
where = tempfile.mkdtemp(prefix='sg'); os.makedirs(where + '/kept'); os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=where + '/kept/', JARVIS_CLIENTS=where + '/clients/')
got, there, bad = [], {'seen': True}, 0     # what arrived at the other end, and whether the J can be seen there

def serve(c):
    rest = b''
    while True:
        try: new = c.recv(65536)
        except OSError: return
        if not new: return
        rest += new
        while b'\n' in rest:
            one, rest = rest.split(b'\n', 1); q = json.loads(one); got.extend(q.get('cmds', []) if q['op'] == 'page' else [{'a': 'op ' + q['op']}])
            c.sendall(json.dumps({'ok': True, 'out': None, 'seen': there['seen'], 'button': [1, 2]}).encode() + b'\n')
door = socket.socket(socket.AF_UNIX); door.bind(where + '/stage.sock'); door.listen(8)
def lets_in():
    while True: threading.Thread(target=serve, args=[door.accept()[0]], daemon=True).start()
threading.Thread(target=lets_in, daemon=True).start()

sys.path.insert(0, W); import jarvis as j
d = j.d; d.HOME = where + '/'
def forbidden(*a, **k): raise d.Stop('THE TEST TOUCHED THE REAL MAC')
d.subprocess = types.SimpleNamespace(Popen=forbidden, run=forbidden, DEVNULL=-3, PIPE=-1); d.hands.ask = d.hands.connect = forbidden

def check(what, ok, more=''):
    global bad
    print(('ok   ' if ok else 'BAD  ') + what + ('' if ok else f'\n       {more}')); bad += not ok
def arrives(what, does, want, wait=1.5):
    n = len(got); does(); end = time.time() + wait
    while time.time() < end and not any(want(c) for c in got[n:]): time.sleep(.02)
    check(what, any(want(c) for c in got[n:]), f'only this arrived: {got[n:][:4]}')

try:
    fresh = d.Wire('x.sock', 'X'); text = open(W + '/jarvis.py', encoding='utf-8').read()
    hidden = sorted({n for n in re.findall(r'\bfront\.(\w+)(?=[\w., ]*=[^=])', text) if hasattr(fresh, n)}); check('no field of mine takes a name that the line needs itself', not hidden, hidden)
    J = j.Jarvis(); J.off = 0; j.SIGNS.start()
    arrives('a sign', lambda: j.pill('hear', 'Rohan speaks'), lambda c: c['a'] == 'jarvis' and c['text'] == 'Rohan speaks')
    arrives('a card in a call', lambda: j.draw({'a': 'card', 'title': 'Call with Meera', 'text': '- Say | “Hello”', 'side': 'left'}), lambda c: c['a'] == 'card' and 'Hello' in c['text'])
    arrives('the J is orange when it wakes up', lambda: j.draw(J.mark()), lambda c: c['a'] == 'button' and c['awake'] is True)
    J.off = j.clock() - 5; J.j_at = -99
    arrives('asleep the J stands in the menu bar, by itself', J.turn, lambda c: c['a'] == 'button' and c['awake'] is False)
    check('and it knows that it can be seen', j.button(False) is True)
    there['seen'] = False; J.j_at = -99
    arrives('without room in the menu bar a small J stands at the notch', J.turn, lambda c: c['a'] == 'jarvis' and c['text'] == 'J' and c['dot'] is True)
    J.unshow(); there['seen'] = True
    arrives('after a card was closed the next sign still comes', lambda: j.pill('hear', 'Priya speaks'), lambda c: c['a'] == 'jarvis' and c['text'] == 'Priya speaks')
finally: shutil.rmtree(where, ignore_errors=True)
print('all fine' if not bad else f'{bad} BAD'); sys.stdout.flush(); os._exit(bool(bad))
