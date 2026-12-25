#!/usr/bin/python3 -B
"""dive.react and dive.still against a made-up app that speaks the same lines as Voyage Advance. Nothing real is started or pressed."""
import importlib.machinery, importlib.util, json, os, shutil, socket, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__)); L = importlib.machinery.SourceFileLoader('dive', os.path.dirname(HERE) + '/dive')
d = importlib.util.module_from_spec(importlib.util.spec_from_loader('dive', L)); L.exec_module(d)
folder = tempfile.mkdtemp(); d.HOME = folder + '/'; d.subprocess = None     # so that a missing app is never started either
got, bad = [], 0


def app(mode):
    """One caller, the way the app serves it."""
    path = folder + '/advance.sock'
    if os.path.exists(path): os.unlink(path)
    s = socket.socket(socket.AF_UNIX); s.bind(path); s.listen(4); got.clear()

    def serve():
        c, _ = s.accept(); c.settimeout(5); f = c.makefile('rwb'); say = lambda **k: (f.write(json.dumps(k).encode() + b'\n'), f.flush()); q = json.loads(f.readline()); got.append(q)
        try:
            if mode == 'no': say(error='FAILED', why='I only press things there', rule='app'); return
            if q['op'] == 'still': say(ok=True, changed=True, still=True, ms=212, seen=True); return
            say(ok=True, area=[0, 0, 100, 100]); n = 0
            if mode == 'gone': return
            c.settimeout(.04)
            for _ in range(8 if mode == 'time' else 200):
                n += 1; say(n=n, ms=90)
                try: line = f.readline()
                except OSError: f = c.makefile('rwb'); continue
                got.append(json.loads(line) if line else 'hung up'); say(end='Jarvis ended it', n=n, ms=90, seconds=1.0); return
            say(end='the time is over', n=n, ms=90, seconds=2.0)
        except OSError: got.append('hung up')
        finally:
            try: f.close()
            except OSError: pass
            c.close(); s.close()
    t = threading.Thread(target=serve, daemon=True); t.start(); return t


def check(what, ok, more=''):
    global bad
    bad += not ok; print(('ok  ' if ok else 'BAD ') + what + ('' if ok else f': {more}'))


t = app('time'); heard = []; r = d.react(10, 20, 'the blue square', 5, on=lambda n, ms: heard.append((n, ms)), most=8, area=(1, 2, 3, 4)); t.join(2); d.hands.drop()
check('react tells of the presses and gives back the end', r == {'end': 'the time is over', 'n': 8, 'ms': 90, 'seconds': 2.0} and heard == [(n, 90) for n in range(1, 9)], (r, heard))
check('react asks for what it was told', got[0] == {'op': 'react', 'x': 10, 'y': 20, 'what': 'the blue square', 'seconds': 5, 'most': 8, 'grace': 0, 'area': [1, 2, 3, 4]}, got)
t = app('long'); stop = threading.Event(); threading.Timer(.3, stop.set).start(); began = time.time(); r = d.react(10, 20, 'the blue square', 60, stop=stop); took = time.time() - began; t.join(2)
check('another thread can end it', r['end'] == 'Jarvis ended it' and got[1:] == [{'stop': 1}] and .25 < took < .6, (r, got, took))
t = app('long')
def fall(n, ms): raise ValueError
try: d.react(10, 20, 'the blue square', 60, on=fall); r = 'nothing'
except ValueError: r = 'raised'
t.join(2); check('when something breaks here the line is closed, so the app stops too', r == 'raised' and got[-1] == 'hung up', (r, got))
t = app('no')
try: d.react(10, 20, 'the Send button'); r = None
except d.Trouble as e: r = (e.kind, e.rule, str(e))
t.join(2); check('a refusal is trouble with its rule', r == ('FAILED', 'app', 'FAILED: I only press things there'), r)
t = app('gone')
try: d.react(10, 20, 'the blue square', 60); r = None
except d.Stop as e: r = str(e)
t.join(2); check('an app that goes away ends it', r == 'Voyage Advance hung up', r)
t = app('still'); now = d.clock(); r = d.still(now, first=300); t.join(2); d.hands.drop()
check('still passes on the moment of the step', r == {'ok': True, 'changed': True, 'still': True, 'ms': 212, 'seen': True} and got == [{'op': 'still', 'since': now, 'quiet': 150, 'first': 300, 'most': 2600}], (r, got))
t = app('still'); d.still(); t.join(2); d.hands.drop()
check('without a moment it is now, on the clock of the apps', abs(got[0]['since'] - time.clock_gettime(time.CLOCK_UPTIME_RAW)) < 1, got)
shutil.rmtree(folder); print('reflex: ' + ('ALL GOOD' if not bad else f'{bad} BAD')); sys.exit(bool(bad))
