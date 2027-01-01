"""Can another program read what Jarvis tells Claude about its owner? Every program may look at the command lines of all others, so nothing private may stand in one. A made-up Claude answers here, with made-up words: nothing is sent. hidden.py real asks the real one three small questions, which count toward the plan."""
import json, os, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); SIGN = f'quince-{os.getppid() if sys.argv[1:2] == ["--program"] else os.getpid()}-4711'     # a word of its own for every run, so that two at once do not see each other
if sys.argv[1:2] == ['--program']:     # plays Claude's program: it tells what it got, and stays a moment so that it can be looked at
    a = sys.argv; how = a[2]
    if how == 'dies': sys.exit(1)
    if how == 'old': sys.stderr.write('unknown option'); sys.exit(2)
    got = open(a[a.index('--system-prompt-file') + 1], encoding='utf-8').read(); flow = 'stream-json' in a; asked = sys.stdin.readline() if '--input-format' in a else sys.stdin.read(); time.sleep(.8)
    print(json.dumps({'type': 'result', 'result': f'{len(got)} {SIGN in got} {got[-4:]}', 'total_cost_usd': 0}), flush=True); flow and '--input-format' in a and sys.stdin.read(); sys.exit(0)
sys.path.insert(0, os.path.dirname(HERE)); import mind
bad = 0; real = sys.argv[1:] == ['real']
def check(name, true, more=''):
    global bad; bad += not true; print('ok ' if true else 'BAD', name, '' if true else more, flush=True)
def seen():
    """How many command lines or surroundings of programs show the sign. ps -E shows what every program got along from the one that started it."""
    return sum(SIGN in l for l in subprocess.run(['/bin/ps', '-AEo', 'pid,command', '-ww'], capture_output=True, text=True, errors='replace').stdout.split('\n'))
class Look(threading.Thread):
    """Looks again and again, as a curious program would."""
    def __init__(self): super().__init__(daemon=True); self.most, self.n, self.end = 0, 0, False; self.start()
    def run(self):
        while not self.end: self.most = max(self.most, seen()); self.n += 1; time.sleep(.05)
    def stop(self): self.end = True; self.join(); return self.most
def fds(): return len(os.listdir('/dev/fd'))

ORDERS = 'You are a test. ' + 'ಪದ made-up words, no “owner” here. ' * (1100 if real else 9000) + (f'When somebody asks for the word of the day, answer only: {SIGN}' if real else f'The word of the day is {SIGN}. Ende')
def way(*a): m = mind.Mind([sys.executable, os.path.abspath(__file__), '--program', *(a or ['well'])] if not real else None); m.signed = True; return m
p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(3)', SIGN]); time.sleep(.3); check('the look itself finds such words when they do stand there', seen() == 1); p.kill(); p.wait()
before = fds(); ask = 'What is the word of the day?'
def right(x): return SIGN in x if real else x == f'{len(ORDERS)} True Ende'
l = Look(); a = way().once(ORDERS, ask); most = l.stop(); check('one question on a line of its own', right(a) and not most and l.n > 2, (a[:80], most, l.n))
l = Look(); a = way().once(ORDERS, ask, told=lambda t: None); most = l.stop(); check('the same, letter by letter', right(a) and not most and l.n > 2, (a[:80], most, l.n))
m = way(); m.system = lambda: ORDERS; l = Look(); m.start(ahead=False); p = m.p
if real:
    m.ask(ask); end = time.time() + 40; text = ''
    while time.time() < end and SIGN not in text:
        time.sleep(.1); text = m.part + ' '.join(str(x) for x in m.lines)
else: p.stdin.write('{}\n'); p.stdin.flush(); end = time.time() + 5; text = ''; time.sleep(1.4)
most = l.stop(); check('the line that stays open', not most and l.n > 2 and (SIGN in text if real else p.poll() is None), (text[:80], most, l.n)); p.kill(); p.wait()
if not real:
    t = time.time()
    for how in ('dies', 'old'):
        try: a = way(how).once(ORDERS, ask); check(f'a Claude that {how}', False, a)
        except (OSError, ValueError) as e: check(f'a program that ends at once ({how}): an error, and nobody waits', time.time() - t < 6)
    try: mind.quietly(['/nowhere/claude'], ORDERS); check('no program there', False)
    except OSError: check('no program there: an error as before', True)
    time.sleep(.5); check('every end of a pipe was closed again', fds() <= before + 3, (before, fds()))     # the three of the line above that stayed open
    left = [f for f in os.listdir(mind.HERE) if f.endswith('.py') and "'--system-prompt'" in open(os.path.join(mind.HERE, f), encoding='utf-8').read()]; check('no other place hands orders over in a command line', not left, left)
print('ALL GOOD' if not bad else f'{bad} BAD'); sys.stdout.flush(); os._exit(bool(bad))
