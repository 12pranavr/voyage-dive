"""Hours of use in a few seconds, with everything that can happen in them, to prove that Jarvis never stops listening.
The real program runs in a made-up world: its clock, its threads, its lines to the apps and every program it starts are played from here.
Nothing is heard, shown, opened or sent, and the same number always brings the same day again.

 soak.py 7          day 7, up to the first fault     soak.py -j 8 1-160    these days in eight parts at once
 soak.py 7 -v       tells the whole day              soak.py 7 -v 1200     only what comes after that second
 soak.py 7 -h 5     five hours of it instead of two  soak.py 7 -a          goes on after a fault"""
import _thread, collections, heapq, importlib.util, io, json, os, random, re, shutil, sys, tempfile, traceback, types, zlib
import time as real
import subprocess as true_subprocess
if os.environ.get('PYTHONHASHSEED') != '0': os.execve(sys.executable, [sys.executable] + sys.argv, {**os.environ, 'PYTHONHASHSEED': '0'})     # otherwise the order of names in a set would differ from run to run
import numpy as np
from PIL import Image
try: import cv2     # it is loaded in the middle of the day otherwise
except ImportError: pass
sys.dont_write_bytecode = True; ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); STDOUT = sys.stdout


class Over(BaseException):
    """The day ends. Every thread stops where it stands."""


# ---- time and threads
class Task:
    def __init__(self, name): self.name, self.gate, self.until, self.ready, self.since = name, _thread.allocate_lock(), None, None, 0; self.gate.acquire()


class World:
    """One thread runs at a time. When all of them wait, the clock jumps to whatever comes next. Which one goes on first is chance, and so is where one is held up for a moment."""
    def __init__(self, seed, say=False):
        self.rng, self.now, self.wall, self.tasks, self.cur, self.todo, self.n, self.over, self.alive = random.Random(seed), 50000.0, 1766600000.0, [], None, [], 0, False, 0
        self.start, self.slips, self.notes, self.say, self.faults, self.stalls, self.main, self.apps, self.count = self.now, .004, collections.deque(maxlen=700), say, [], collections.Counter(), None, {}, collections.Counter()

    def at(self, wait, do, *a): self.n += 1; heapq.heappush(self.todo, (self.now + wait, self.n, do, a))
    def chance(self, p): return self.rng.random() < p
    def between(self, a, b): return self.rng.uniform(a, b)

    def note(self, kind, text=''):
        self.notes.append((self.now - self.start, kind, text))
        if self.say is not False and self.now - self.start >= self.say: print(f'{self.now - self.start:9.2f} {kind:8} {text}', file=STDOUT, flush=True)

    def fault(self, what, more=''):
        """Something that must never happen."""
        self.faults.append((self.now - self.start, what, more)); self.note('FAULT', what + (' | ' + more if more else ''))

    def pick(self):
        while True:
            run = [t for t in self.tasks if t.until is not None and t.until <= self.now or t.ready is not None and t.ready()]
            if run: return run[0] if len(run) == 1 else run[self.rng.randrange(len(run))]
            self.now = max(self.now, min([t.until for t in self.tasks if t.until is not None] + [self.todo[0][0]] * bool(self.todo)))
            while self.todo and self.todo[0][0] <= self.now: _, _, do, a = heapq.heappop(self.todo); do(*a)

    def block(self, until=None, ready=None):
        if self.over: raise Over
        me, began = self.cur, self.now; me.until, me.ready, me.since = until, ready, began; other = self.pick()
        if other is not me: self.cur = other; other.gate.release(); me.gate.acquire()
        me.until = me.ready = None
        if self.over: raise Over
        if me is self.main and self.now - began > .35 and not began < self.jumped <= self.now: self.stalled(self.now - began)

    def stalled(self, t):
        """The program itself stood still: nothing is heard, shown or stopped in that time."""
        where = [f.name for f in traceback.extract_stack() if f.filename.endswith(('jarvis.py', '/dive', 'mind.py')) and f.name not in ('live', 'turn', '<lambda>')]
        if self.J and where: self.stalls[' > '.join(where)] += t; self.note('stands', f'{t:.1f} s in {" > ".join(where)}'); self.stood.append((self.now, t, ' > '.join(where)))
    J, stood, jumped, garbled, hung, heavy = None, collections.deque(maxlen=50), 0, -9, -99, (0, 0)

    def slip(self):
        if not self.over and self.rng.random() < self.slips: self.block(self.now + self.rng.choice((0, .001, .004, .02, .08)))

    def sleep(self, s): self.block(self.now + max(0, s))

    def spawn(self, run, name):
        t = Task(name); self.alive += 1; self.tasks.append(t); t.until = self.now
        def body():
            t.gate.acquire()
            try:
                if not self.over: t.until = None; run()
            except Over: pass
            except BaseException as e: self.fault(f'{type(e).__name__} ended the thread {name}: {e}', ' < '.join(f'{f.name}:{f.lineno}' for f in reversed(traceback.extract_tb(e.__traceback__)[-4:])))
            self.alive -= 1
            if t in self.tasks: self.tasks.remove(t)
            if not self.over: self.cur = self.pick(); self.cur.gate.release()
        _thread.start_new_thread(body, ()); return t

    def end(self):
        self.over = True
        for t in list(self.tasks): t.gate.locked() and t.gate.release()

    # the modules that the program believes to be the real ones
    def modules(w):
        time, threading, select, socket, subprocess = (types.ModuleType(n) for n in ('time', 'threading', 'select', 'socket', 'subprocess'))
        time.sleep, time.monotonic, time.time, time.CLOCK_UPTIME_RAW = w.sleep, lambda: w.now, lambda: w.now + w.wall, 8
        time.clock_gettime = lambda k: (w.slip(), w.now)[1]; time.localtime = lambda t=None: real.localtime(w.now + w.wall if t is None else t); time.strftime = lambda f, t=None: real.strftime(f, t or real.localtime(w.now + w.wall))

        class Thread:
            def __init__(self, group=None, target=None, name=None, args=(), kwargs=None, *, daemon=None): self._what, self._task, self.daemon, self.name = (target, args, kwargs or {}), None, daemon, name or getattr(target, '__qualname__', type(self).__name__).split('.')[-1]
            def run(self): f, a, k = self._what; f and f(*a, **k)
            def start(self): self._task = w.spawn(self.run, self.name or type(self).__name__)
            def is_alive(self): return self._task in w.tasks
            def join(self, timeout=None): w.block(None if timeout is None else w.now + timeout, lambda: not self.is_alive())

        class Timer(Thread):
            def __init__(self, wait, do, args=None, kwargs=None): super().__init__(name='Timer'); self._wait, self._do, self._off = wait, (do, args or (), kwargs or {}), False
            def cancel(self): self._off = True
            def run(self): w.sleep(self._wait); f, a, k = self._do; self._off or f(*a, **k)

        class Lock:
            again = False
            def __init__(self): self.owner, self.times = None, 0
            def acquire(self, blocking=True, timeout=-1):
                w.slip(); end = None if timeout is None or timeout < 0 else w.now + timeout
                if not (self.owner is None or self.again and self.owner is w.cur):
                    if not blocking: return False
                    w.block(end, lambda: self.owner is None)
                    while self.owner is not None:
                        if end is not None and w.now >= end: return False
                        w.block(end, lambda: self.owner is None)
                self.owner = w.cur; self.times += 1; return True
            def release(self):
                if not self.times: raise RuntimeError('release unlocked lock')
                self.times -= 1
                if not self.times: self.owner = None
            def locked(self): return self.times > 0
            __enter__ = acquire
            def __exit__(self, *_): self.release()

        class RLock(Lock): again = True

        class Event:
            def __init__(self): self.flag = False
            def set(self): self.flag = True
            def clear(self): self.flag = False
            def is_set(self): return self.flag
            def wait(self, timeout=None): self.flag or w.block(None if timeout is None else w.now + timeout, lambda: self.flag); return self.flag

        class Condition(RLock):
            told = 0
            def notify_all(self): self.told += 1
            notify = notify_all
            def wait(self, timeout=None):
                n, times, self.owner, self.times = self.told, self.times, None, 0
                try: w.block(None if timeout is None else w.now + timeout, lambda: self.told != n and self.owner is None)
                finally:
                    while self.owner is not None and not w.over: w.block(None, lambda: self.owner is None)
                    self.owner, self.times = w.cur, times
                return self.told != n
            def wait_for(self, good, timeout=None):
                end = None if timeout is None else w.now + timeout
                while not good():
                    if end is not None and w.now >= end: return False
                    self.wait(None if end is None else end - w.now)
                return True

        for c in (Thread, Timer, Lock, RLock, Event, Condition): setattr(threading, c.__name__, c)
        threading.local, threading.current_thread, threading.get_ident = _thread._local, lambda: w.cur, _thread.get_ident

        def choose(r, _w, _x, wait=None):
            for s in r:
                if not isinstance(s, Sock): raise TypeError('argument must be an int, or have a fileno() method.')
                if s.closed: raise ValueError('file descriptor cannot be a negative integer (-1)')
            if not any(s.there() for s in r) and (wait is None or wait > 0):
                if wait == .02 and w.cur is w.main and w.calm(): wait = .25     # nothing goes on, so the day may pass in bigger steps
                w.block(None if wait is None else w.now + wait, lambda: any(s.there() for s in r))
            else: w.slip()
            return [s for s in r if s.there()], [], []
        select.select = choose

        class Sock:
            """The program's end of a line to one of the apps."""
            def __init__(self, *_): self.app, self.got, self.eof, self.closed, self.limit, self.mute = None, bytearray(), False, False, None, False
            def there(self): return bool(self.got or self.eof) and not self.closed
            def fileno(self): return -1 if self.closed else 7
            def settimeout(self, t): self.limit = t
            def setblocking(self, on): self.limit = None if on else 0
            def connect(self, path):
                a = w.apps.get(os.path.basename(path))
                if self.closed: raise OSError(9, 'Bad file descriptor')
                if not a or not a.up: raise ConnectionRefusedError(61, 'Connection refused')
                self.app = a; a.lines.append(self); w.slip()
            def sendall(self, data):
                if self.closed: raise OSError(9, 'Bad file descriptor')
                if self.eof or not self.app or self not in self.app.lines: raise BrokenPipeError(32, 'Broken pipe')
                if self.app.frozen > w.now and sum(len(x) for l, x in self.app.kept if l is self) + len(data) > 16000:     # nobody reads, and the pipe is full
                    end = self.app.frozen if self.limit is None else w.now + self.limit; w.block(min(end, self.app.frozen), lambda: self.eof or self.closed)
                    if self.eof or self.closed: raise BrokenPipeError(32, 'Broken pipe')
                    if self.app.frozen > w.now: raise socket.timeout('timed out')
                for one in data.split(b'\n'): one and w.at(.0005, self.app.take, self, one)
                w.slip()
            def recv(self, n):
                if self.closed: raise OSError(9, 'Bad file descriptor')
                if not self.got and not self.eof: w.block(None if self.limit is None else w.now + self.limit, lambda: self.got or self.eof or self.closed)
                if not self.got: return b''
                out = bytes(self.got[:n]); del self.got[:n]; return out
            def shutdown(self, how):
                if self.closed: raise OSError(9, 'Bad file descriptor')
                if self.eof: raise OSError(57, 'Socket is not connected')
                self.eof = True; self.app and self.app.leaves(self)
            def close(self): self.closed = True; self.app and self.app.leaves(self)
        socket.socket, socket.AF_UNIX, socket.SHUT_RDWR, socket.SOCK_STREAM, socket.timeout, socket.error = Sock, 1, 2, 1, true_timeout, OSError; w.Sock = Sock
        for n in ('PIPE', 'DEVNULL', 'STDOUT', 'SubprocessError', 'TimeoutExpired', 'CalledProcessError'): setattr(subprocess, n, getattr(true_subprocess, n))
        subprocess.run, subprocess.Popen = w.runs, w.opens
        return {m.__name__: m for m in (time, threading, select, socket, subprocess)}

    def calm(self):
        """Nothing was said, shown or done for a while."""
        J = self.J; return bool(J and self.now - self.stir > 6 and not (J.full or J.hand.job or J.hand.waiting or J.offer or J.asking or J.answer['on'] or J.held or J.let))
    stir = 0

    # ---- the programs that it starts
    def runs(self, a, capture_output=False, text=False, timeout=None, check=False, input=None, **k):
        """subprocess.run, with nothing behind it."""
        name = os.path.basename(a[0]); took, code, out = self.between(.02, .12), 0, ''; self.stir = self.now
        if name == 'open':
            app = next((x for x in self.apps.values() if a[-1].endswith(f'/{x.name}.app')), None)
            if app: app.wanted()
            else: self.note('opens', a[-1]); self.opened.append((self.now, a[-1]))
            if self.stuck_open > self.now: took = self.between(3, 60)
        elif name == 'claude': out, took = json.dumps({'loggedIn': self.signed}), self.between(.3, 1) if self.now >= self.lost else 30
        elif name == 'pgrep': code = 0
        elif name == 'pmset': out = 'Battery 81%'
        elif name == 'ps': out = ''
        elif name == 'sysctl': out = f'{{ sec = {int(self.start + self.wall) - 3600}, usec = 0 }}'     # the Mac was started an hour before the day begins
        if timeout is not None and took > timeout: self.sleep(timeout); raise true_subprocess.TimeoutExpired(a, timeout)
        self.sleep(took)
        if check and code: raise true_subprocess.CalledProcessError(code, a)
        return true_subprocess.CompletedProcess(a, code, out if text else out.encode(), '' if text else b'')

    def opens(self, a, **k):
        """subprocess.Popen."""
        name = os.path.basename(a[0]); self.stir = self.now
        if name == 'claude': return Claude(self)
        if name == 'brain': return Brain(self)
        if name == 'log': return Watchers(self)
        if name == 'afplay': self.at(.25, self.heard_itself, os.path.basename(a[-1]).split('.')[0]); self.note('speaks', a[-1].split('/')[-1])
        if name == 'open': app = next((x for x in self.apps.values() if a[-1].endswith(f'/{x.name}.app')), None); app and app.wanted()
        return types.SimpleNamespace(poll=lambda: 0, wait=lambda timeout=None: 0, kill=lambda: None, returncode=0, pid=1)
    signed, lost, stuck_open, echoed = True, 0, 0, -99

    def heard_itself(self, word):
        """Now and then the ears hear its own voice after all."""
        if self.chance(.3): self.echoed = self.now; self.ears.words_at_once({'understood': 'understood', 'okay': 'okay', 'here': 'I am here'}.get(word, word))


true_timeout = __import__('socket').timeout


# ---- the apps at the other end of the lines
class App:
    """One of the three apps: it runs or not, it answers or hangs, and every line to it can break."""
    name = sock = ''; starts_after = (.4, 1.6)
    def __init__(self, w): self.w, self.up, self.frozen, self.lines, self.listeners, self.kept, self.never, self.well, self.coming, self.missing = w, True, 0, [], [], [], 0, w.now, False, 0; w.apps[self.sock] = self
    def take(self, line, data):
        if not self.up or line not in self.lines: return
        if self.frozen > self.w.now: self.kept.append((line, data)); return
        q = json.loads(data); self.answer(line, q)

    def send(self, line, a): self.up and line in self.lines and not line.eof and not line.closed and self.frozen <= self.w.now and line.got.extend(json.dumps(a).encode() + b'\n')
    def reply(self, line, after, **a): self.w.at(after, self.send, line, a)
    def tell(self, **e):
        for l in list(self.listeners): self.send(l, e)

    def leaves(self, line):
        if line in self.lines: self.lines.remove(line)
        if line in self.listeners: self.listeners.remove(line); self.alone()
    def alone(self): pass
    def forget(self): pass
    def listen(self, line): self.reply(line, .001, ok=True); self.w.at(.0015, lambda: line in self.lines and line not in self.listeners and (self.listeners.append(line), self.first(line)))
    def first(self, line): pass

    def broken(self): return self.w.now < self.well
    def ill(self, s): self.well = max(self.well, self.w.now + s)     # until then nobody may expect anything of it
    def breaks(self, listeners=False):
        """The lines break, the app goes on."""
        self.ill(.1); self.w.note('trouble', f'the lines to {self.name} break')
        for l in list(self.listeners if listeners else self.lines): l.eof = True; self.leaves(l)
    def dies(self, never=0):
        """The app is gone. Whoever wants it may start it, though it may not start at once."""
        self.w.note('trouble', f'{self.name} is gone, for {never:.0f} s at least'); self.up, self.never, self.frozen, self.kept = False, self.w.now + never, 0, []; self.ill(never + 3); self.missing = self.w.now
        for l in list(self.lines): l.eof = True; self.leaves(l)
        self.forget()
    def wanted(self):
        if self.up or self.coming: return
        if self.w.now < self.never: return
        self.coming = True; self.w.at(self.w.between(*self.starts_after), self.comes)
    def comes(self):
        if self.coming: self.coming, self.up = False, True; self.ill(1.5); self.w.note('app', f'{self.name} is there again')
    def freezes(self, s):
        self.w.note('trouble', f'{self.name} hangs for {s:.1f} s'); self.frozen = self.w.now + s; self.ill(s + 1); self.w.at(s + .0001, self.thaws)
    def thaws(self):
        if self.frozen > self.w.now or not self.up: return
        kept, self.kept = self.kept, []
        for l, x in kept: self.take(l, x)
    def garbage(self):
        """Something that nobody expects."""
        self.w.garbled = self.w.now
        for l in list(self.listeners): l.got.extend(self.w.rng.choice((b'{"ev": \n', b'[1, 2]\n', b'"x"\n', b'null\n', b'{"ev": "voice"}\n', b'{"ev": "words"}\n', b'{"ev": "nobody knows this", "on": 1}\n', b'\n', b'{"error": "FAILED", "why": ""}\n', b'{"ok": true}\n')))


class Ears(App):
    name, sock = 'Jarvis', 'jarvis.sock'
    def __init__(self, w): super().__init__(w); self.mic, self.on, self.busy, self.bad, self.trouble, self.zero, self.text, self.a, self.b, self.voice_on, self.last, self.silent, self.opened = True, False, False, 0, '', 0, [], 0, 0, False, 0, 0, 0; self.pulse(); self.loud()
    def answer(self, l, q):
        op = q.get('op')
        if op == 'hello': self.reply(l, .002, ok=True, mic=self.mic, asked=True, on=self.on, trouble=self.trouble)
        elif op == 'tune': self.again(); self.reply(l, .001, ok=True)
        elif op == 'listen': self.listen(l)
        elif op in ('names', 'ask', 'hear', 'quit'): self.reply(l, .001, ok=True, mic=self.mic)
        else: self.reply(l, .001, error='FAILED', why='I do not know that request')
    def first(self, line): self.begin()
    def begin(self):
        if self.up and self.mic and not self.on and not self.busy and self.listeners: self.busy = True; self.w.at(self.w.between(.12, .5), self.begun)
    def begun(self):
        self.busy = False
        if not self.up or self.on: return
        if self.bad > self.w.now: self.trouble = 'the microphone is in use'; return self.tell(ev='ears', on=False, why=self.trouble)
        self.on, self.trouble, self.zero, self.text, self.a, self.b, self.voice_on, self.opened = True, '', self.w.now, [], 0, 0, False, self.w.now; self.w.note('ears', 'on'); self.tell(ev='ears', on=True, rate=48000, channels=1)
        if not self.listeners: self.stop()
    def stop(self):
        if self.on: self.on = False; self.w.note('ears', 'off'); self.tell(ev='ears', on=False)
    def again(self):
        if self.on: self.stop(); self.w.at(.3, self.begin)
    def alone(self):
        if not self.listeners: self.stop()
    def forget(self): self.on = self.busy = False
    def pulse(self): self.begin(); self.w.at(1.5, self.pulse)
    def loud(self, v=.02):
        if self.on: self.tell(ev='loud', v=self.w.between(.2, .9) if self.voice_on else self.w.between(.005, .03))
        self.w.at(.3 if self.voice_on else 1, self.loud)
    def send(self, line, a):
        if self.silent > self.w.now and 'ev' in a: return     # the line is there, and nothing comes through it
        super().send(line, a)

    # what is spoken in the room
    def voice(self, on, last=None):
        if not self.on: return
        self.voice_on = on; self.w.stir = self.w.now; self.tell(ev='voice', on=on, t=self.w.now if on else self.last or self.w.now)
    def grow(self, word):
        """One more word. What comes over the line is always everything since the last final words."""
        if not self.on: return None
        x = [word, self.w.now - self.zero]
        if not self.text: self.a = max(self.b, x[1] - .4)
        self.text.append(x); self.tells(); return x
    def mend(self, x, word):
        if self.on and any(x is y for y in self.text): x[0] = word; self.tells()
    def tells(self, words=None, final=False, a=None, b=None):
        words = [x[0] for x in self.text] if words is None else words; self.w.stir = self.w.now; self.w.count['words'] += 1; self.b = b if b is not None else max(self.a, self.w.now - self.zero)
        e = {'ev': 'words', 'text': ' '.join(words), 'final': final, 'from': round(self.a if a is None else a, 3), 'to': round(self.b, 3), 't': self.w.now}; self.w.note('hears', e['text'] + (' .' if final else ' …')); self.tell(**e); return e
    def close(self, last, change=None):
        """Final words, up to this one. What was said since then goes on as a new breath."""
        n = next((k + 1 for k, x in enumerate(self.text) if x is last), 0)
        if not self.on or not n: return None
        words, a = [x[0] for x in self.text[:n]], self.a; self.text = self.text[n:]; e = self.tells(change(words) if change else words, True, a, last[1]); self.a = self.b; self.text and self.w.at(.05, lambda: self.text and self.tells()); return e
    def drops(self, last):
        """These words never get final."""
        n = next((k + 1 for k, x in enumerate(self.text) if x is last), 0); self.text = self.text[n:]; self.a = max(self.a, last[1]) if n else self.a
    def words_at_once(self, text): self.voice(True); x = [self.grow(t) for t in text.split()][-1]; self.w.at(.4, self.voice, False); self.w.at(.7, self.close, x)


SCREENS = {'Notes': ['New Note', 'Search', 'Shopping list', 'Ideas for the film', 'Share'], 'WhatsApp': ['Rohan', 'Priya', 'Compose message', 'Send', 'Search', 'Video call with Rohan'], 'Google Chrome': ['Back', 'Reload', 'Address and search bar', 'The red car', 'The blue car', 'Subscribe', 'Post', 'Delete'],
           'Finder': ['MoonCar final.mp4', 'Pictures', 'Downloads', 'Setup.pkg', 'Trash'], 'Claude': ['Reply to Claude'], 'Milanote': ['Note', 'Board', 'Image', 'Column', 'Publish']}
ASKED = re.compile(r'\b(?:Send|Post|Publish|Delete|Subscribe|Setup|Trash)\b|key (?:return|delete)|tap .*Send', re.I)     # Voyage Advance asks before these


class Hands(App):
    name, sock = 'Voyage Advance', 'advance.sock'
    def __init__(self, w): super().__init__(w); self.front, self.behind, self.did, self.open, self.mood, self.paused, self.ready, self.tries = 'Finder', 'Notes', [], None, None, 0, True, collections.Counter()
    def answer(self, l, q):
        op, w = q.get('op'), self.w; quick = w.between(.002, .02); w.count[op] += 1
        if op == 'hello': return self.reply(l, .002, ok=True, name=self.name, version=5, hands=self.ready, eyes=self.ready, allowed=self.ready, paused=self.paused > w.now)
        if op == 'listen': return self.listen(l)
        if op == 'note': return self.reply(l, quick, ok=True)
        if self.paused > w.now: return self.reply(l, quick, error='PAUSED', why='the owner paused Jarvis from the menu bar')
        if op == 'do': return self.do(l, q)
        if q.get('window') is not True and self.front == 'Claude' and op in ('scan', 'words') and not q.get('app'): return self.reply(l, quick, error='FAILED', why='I do not touch Claude, that is the window of its owner', rule='app')
        name = q.get('app') or self.front; things = [{'n': k + 1, 'label': x, 'role': 'field' if x in ('Compose message', 'Search', 'Address and search bar') else 'button', 'rect': [40 + 60 * k, 90, 50, 24]} for k, x in enumerate(SCREENS.get(name, ['Close', 'Settings', 'Help']))]
        if op == 'scan': self.reply(l, w.between(.02, .16) if w.chance(.97) else w.between(1, 14), app=name, bundle='com.example.' + name.lower(), title=name + ' window', window=[0, 25, 1400, 850], url='', items=things, ms=30, complete=True)
        elif op == 'words': self.reply(l, w.between(.01, .1), app=name, window=name + ' window', words=['Some words in', name] + [t['label'] for t in things])
        elif op == 'windows': self.reply(l, quick, front=self.front, windows=[{'app': a, 'title': a + ' window', 'rect': [0, 25, 1400, 850]} for a in dict.fromkeys((self.front, self.behind, 'Finder'))], screens=[[0, 0, 1440, 900]])
        elif op == 'see': self.reply(l, w.between(.05, .3), file=w.picture, area=[0, 25, 1400, 850], scale=.1, pointer=[300, 300], front=self.front, ms=40, texts=[{'text': 'Some words', 'rect': [10, 40, 80, 20]}] if q.get('texts') else [])
        elif op == 'find':
            t = next((t for t in things if t['label'].lower() == q['name'].lower()), None); self.reply(l, quick, **(t or {'error': 'FAILED', 'why': f'nothing named "{q["name"]}" is here'}))
        elif op == 'focus': self.reply(l, quick, label='Compose message', role='field')
        elif op == 'rects': self.reply(l, quick, n=[], rects=[], front=True)
        else: self.reply(l, quick, error='FAILED', why='I do not know that request')

    def do(self, l, q):
        w, step = self.w, q['step']; m = re.match(r'menu (.*)"zqxjkv"$', step)
        if m:
            path = re.findall(r'"([^"]*)"', m[1]); rows = ['Apple', self.front, 'File', 'Edit', 'View'] if path == ['Zqxjkv'] else ['New', 'Open…', 'Save'] if len(path) == 1 else None
            return self.reply(l, w.between(.01, .06), error='FAILED', why=(f'no menu item "{"Zqxjkv" if path == ["Zqxjkv"] else "zqxjkv"}". There is: ' if rows else 'greyed out: ') + ', '.join(f'"{r}"' for r in rows or []))
        if step.startswith('menu') and not re.search('Quit|Close Window|Save', step): return self.reply(l, .03, error='FAILED', why='no menu item like that. There is: "Apple", "File"')
        job = w.J.hand.job or {}; row = {'step': step, 'at': w.now, 'line': l, 'said': job.get('said', ''), 'code': job['p'].code if job else '', 'sure': job['p'].sure if job else 0, 'done': False, 'critical': bool(ASKED.search(step)), 'asked': False}
        self.did.append(row); w.life.step(row); w.note('step', f'{step}   (for: {row["said"]!r})'); w.stir = w.now
        x = w.rng.random(); mood, self.mood = self.mood or ('fails' if x < .03 else 'hangs' if x < .045 else 'slow' if x < .07 else 'mouse' if x < .08 else 'empty' if x < .085 else 'dies' if x < .088 else 'well'), None; row['mood'] = mood
        if mood == 'dies': return self.dies(w.rng.choice((0, 0, 5)))
        if mood == 'hangs': w.note('trouble', 'this step hangs'); w.hung = w.now; return
        if mood in ('fails', 'mouse', 'empty'): return self.reply(l, w.between(.02, .4), error={'mouse': 'STOPPED'}.get(mood, 'FAILED'), why={'mouse': 'the owner moved the mouse', 'empty': '', 'fails': 'that did not work'}[mood])
        if row['critical']: return self.ask(l, row)
        w.at(w.between(8, 200) if mood == 'slow' else w.between(.05, .35), self.finish, l, row)

    def finish(self, l, row):
        if not self.up or l not in self.lines or row['done']: return     # the line was cut: a step that was called off never happens
        if self.frozen > self.w.now: return self.w.at(self.frozen - self.w.now + .01, self.finish, l, row)
        row['done'] = True; m = re.match(r'open (.+)', row['step']); self.w.stir = self.w.now
        if m: self.behind, self.front = self.front, m[1].strip('"')
        self.send(l, {'did': row['step'], 'rect': None})

    # the question under the notch
    def ask(self, l, row):
        if self.open: return self.reply(l, .01, error='FAILED', why='another question is open')
        spoken = self.w.chance(.75); self.open = row; row['asked'] = True; words = f'Do “{row["step"]}”?'; self.w.note('asks', words); self.tell(ev='question', words=words, **({'voice': True, 'say': self.w.rng.choice(('', 'yes, send it'))} if spoken else {})); row['spoken'] = spoken; self.w.at(60, self.reply_to, row, False, 'click')
        self.w.life.question(row)
    def reply_to(self, row, yes, by):
        if self.open is not row: return
        self.open = None; l = row['line']; self.w.note('answer', f'{yes} by {by}'); self.tell(ev='answered', yes=yes, by=by)
        if yes: row['yes'] = True; self.w.at(.15, self.finish, l, row)
        else: self.reply(l, .02, error='STOPPED', why='the owner said no to: ' + row['step'])
    def leaves(self, line):
        super().leaves(line)
        if self.open and self.open['line'] is line: self.open = None; self.w.chance(.85) and self.tell(ev='answered', yes=False, by='cut')
    def forget(self): self.open = None


class Stage(App):
    name, sock = 'Voyage Stage', 'stage.sock'
    def __init__(self, w): super().__init__(w); self.sign, self.card, self.fails, self.signs = None, None, 0, collections.deque(maxlen=400)
    def answer(self, l, q):
        op = q.get('op')
        if op == 'page':
            if self.fails > self.w.now: return self.reply(l, .003, error='FAILED', why='the page is gone')
            for c in q['cmds']: self.shows(c)
            self.reply(l, self.w.between(.001, .012), ok=True, out=None)
        elif op == 'listen': self.listen(l)
        elif op == 'reload': self.sign = self.card = None; self.fails = min(self.fails, self.w.now); self.reply(l, .05, ok=True)
        else: self.reply(l, .002, ok=True, size=[1440, 900], bar=25)
    def shows(self, c):
        if c['a'] == 'jarvis':
            self.sign = c; self.signs.append((self.w.now, c['state'], c['text'], c['small'])); self.w.note('sign', f'{c["state"]}: {c["text"]}' + (f' | {c["small"]}' if c['small'] else '') + (' (dot)' if c['dot'] else ''))
        elif c['a'] == 'card': self.card = (self.w.now, c); self.w.note('card', f'{c["text"][:70]!r} {c.get("rows") or ""}')
        elif c['a'] == 'clear' and c.get('what', 'all') in ('all', 'card'): self.card = None
    def forget(self): self.sign = self.card = None


# ---- the two that think
class Process:
    """A program with a line in and a line out."""
    def __init__(self, w): self.w, self.code, self.rows, self.stdin, self.stdout, self.hung = w, None, collections.deque(), self, self, 0
    def write(self, text):
        if self.code is not None: raise BrokenPipeError(32, 'Broken pipe')
        self.took(json.loads(text)); return len(text)
    def flush(self):
        if self.code is not None: raise BrokenPipeError(32, 'Broken pipe')
    def close(self): pass
    def out(self, m): self.code is None and self.rows.append(json.dumps(m) + '\n')
    def poll(self): return self.code
    def wait(self, timeout=None): self.w.block(None if timeout is None else self.w.now + timeout, lambda: self.code is not None); return self.code
    def kill(self): self.code = -9
    terminate = kill
    def readline(self): return next(self, '')
    def __iter__(self): return self
    def __next__(self):
        if not self.rows: self.w.block(None, lambda: self.rows or self.code is not None)
        if not self.rows: raise StopIteration
        return self.rows.popleft()


class Claude(Process):
    """Claude Opus 5.6, as far as it can be played: it takes its time, is stopped in the middle, dies, talks nonsense, or has reached its limit."""
    def __init__(self, w): super().__init__(w); self.n = self.open = 0; w.claude = self; w.note('claude', 'a new talk')
    def took(self, m):
        w = self.w
        if m.get('type') == 'control_request':
            if self.open: self.ends(self.open, True)
            return
        self.n += 1; n = self.open = self.n; words = m['message']['content'][-1]['text']; test = 'only a test of the line' in words
        x = w.rng.random(); mood = 'well' if test and w.lost < w.now else 'limit' if w.limit > w.now else 'mute' if w.lost > w.now else w.moody or ('mute' if x < .02 else 'dies' if x < .035 else 'nonsense' if x < .06 else 'slow' if x < .08 else 'error' if x < .085 else 'well'); w.moody = None
        if not test: w.count['claude'] += 1; w.asked.append((w.now, words)); w.note('claude', f'is asked ({mood}): {words.splitlines()[0][:150]!r}')
        if mood == 'mute': return
        if mood == 'limit': return w.at(.8, self.ends, n, True, "You've hit your limit · resets 7pm")
        if mood == 'error': return w.at(.8, self.ends, n, True, 'API Error: 529 overloaded')
        rows = ['skip'] if test else w.life.thinks(words) if mood != 'nonsense' else w.rng.choice((['```', '{"action": "click"}', '```'], ['Sure! I will do that for you.', 'click', 'click 99999', 'tap here', 'drag 1'], [''], ['\u0000\ufffd', 'type', 'key', 'front x', 'url ://'], ['wait abc', 'ring', 'note', 'open'], ['say'] * 40))
        w.note('claude', f'writes {rows}'[:200]); t = w.between(9, 24) if mood == 'slow' else w.between(.9, 2.6)
        for k, r in enumerate(rows):
            for part in (r[:len(r) // 2], r[len(r) // 2:] + '\n'): w.at(t, self.says, n, part); t += w.between(.02, .25)
            if mood == 'dies' and k == len(rows) // 2: w.at(t, self.dies, n); return
        w.at(t + .05, self.ends, n)
    def says(self, n, text): self.open == n and self.out({'type': 'stream_event', 'event': {'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': text}}})
    def ends(self, n, bad=False, why=''):
        if self.open == n: self.open = 0; self.out({'type': 'result', 'is_error': bad, 'result': why, 'total_cost_usd': .001 * self.n})
    def dies(self, n): self.w.note('trouble', 'Claude dies in the middle'); self.kill()


class Watchers(Process):
    """The list of macOS of who takes the picture of this screen. Here nobody does, and now and then the list breaks off."""
    def __init__(self, w): super().__init__(w); w.at(.2, self.rows.append, 'Sorted active attributions from SystemStatus update: []\n'); w.chance(.3) and w.at(w.between(5, 4000), self.kill)


WORDS = {}
def meaning(word):
    if word not in WORDS: WORDS[word] = np.random.RandomState(zlib.crc32(word.encode()) & 0x7fffffff).randn(48)
    return WORDS[word]


class Brain(Process):
    """The small model of macOS. Here words that are alike are close, and nothing more."""
    def __init__(self, w): super().__init__(w); w.brain = self; self.ready = 0; self.out({'answers': True})
    def took(self, m):
        if self.hung > self.w.now: return
        if 'near' in m:
            v = [[round(float(x), 3) for x in sum((meaning(t) for t in re.findall(r"[a-z']+", s.lower())), np.zeros(48))] for s in m['near']]; now = self.w.now
            self.ready = max(now, self.ready) + (self.w.heavy[1] * self.w.rng.uniform(.5, 1.6) if self.w.heavy[0] > now else .004); self.w.at(self.ready - now, self.out, {'id': m['id'], 'near': [[a, a] for a in v]})     # one after the other
        elif 'ask' in m:
            for k in range(1, 5): self.w.at(.3 * k, self.out, {'id': m['id'], 'text': 'This is a page about cars.'[:7 * k], 'end': k == 4})
    def flush(self):
        super().flush()


# ---- the owner, the others in the room, and everything that goes wrong
STAY = collections.Counter('main life writes read read Hand Painter Painter tend tend tend Eyes Room Onlookers Call Far Desk Live Keeper Pupil warm'.split())     # the threads that are there all the time
NAMES = 'Notes Safari Calendar Photos Reminders Calculator Preview Keynote Blender Spotify Slack Telegram Podcasts Freeform Milanote Shazam Figma Audacity Inkscape Zotero Skitch Todoist Evernote Bear Obsidian Raycast Cyberduck Kindle'.split()
PLAIN = ['scroll down', 'scroll up', 'go to the top', 'make it louder', 'mute', 'open a new tab', 'go back', 'undo', 'put this on the left', 'show my desktop', 'copy that', 'next song', 'make it full screen']
WISHES = ['can you move the picture to the left side', 'make this a bit nicer please', 'what is written in the second mail', 'reply that I am on my way', 'arrange all the images in a row', 'summarize this page for me', 'click on the blue car', 'can you find the latest mooncar video', 'show me the red one', 'write something nice under it', 'I want the background to be darker', 'tell him that I will be late today']
SENDS = ['send it to Rohan', 'post it now', 'delete that one', 'send this picture to Priya']
TALK = ['so I told him we will do it tomorrow', 'did you have lunch today', 'he said he will come at five', 'yeah very nice man', 'we are at the office now', 'how much did you pay for it', 'they have not paid yet', 'I think it is fine like that', 'see you tomorrow then', 'the client wants it by Friday', 'it is very hot today', 'no no not like that', 'okay okay', 'she is not picking up the phone', 'kal shoot hai yaar']
CLAUDES = ['Hey Claude can you fix the build', 'Claude please look at the new branch', 'okay Claude what is the update', 'Hey Claude now make the video longer']
HELLOS = ['hello', 'hello Jarvis', 'Jarvis are you there', 'can you hear me', 'good morning', 'hey Jarvis', 'Jarvis']
HELLO = re.compile(r'Hi!|Hello!|Hey!|Good (?:morning|afternoon|evening)|I hear you|Loud and clear|👂|Sorry!|Yes\?')
CLOSES = re.compile(r'\b(?:close|quit|exit|shut|remove|take|away|don.t need)\b', re.I)


class Life:
    """What happens on this day. Every scene leaves the world the way it can be in real life, also in the middle of something."""
    def __init__(self, w):
        self.w, self.rng, self.said, self.may, self.times, self.waits, self.closed, self.asked_close, self.scene, self.turn, self.deaf, self.shut_since, self.unlocked, self.quiet, self.talks = w, w.rng, collections.deque(maxlen=60), collections.Counter(), [], [], False, -99, '', 0, 0, 0, w.now, 0, 0
        self.held_up, self.hello_at, self.good, self.lost = 0, 0, collections.Counter(), collections.Counter(); w.life = self; self.names = NAMES[:]; self.rng.shuffle(self.names)

    def able(self, since=0):
        """Nothing is in the way: whatever is said now has to be heard and done."""
        w, now = self.w, self.w.now; e, h = w.ears, w.hands
        return not (w.locked or self.closed) and now - self.unlocked > 3 and all(a.up and a.frozen <= now and now - a.well > 5 for a in (e, h)) and e.mic and now - e.bad > 5 and h.paused < now - 1 and h.ready and e.silent < now - 8 and w.stuck_open < now - 16

    # speaking
    def say(self, text, mood=None, gap=None, ends=True, name=True):
        """Somebody speaks, one word after the other, the way it arrives from the ears. Gives back when the last word was there."""
        w, e, words, r = self.w, self.w.ears, text.split(), self.rng; gap = gap or r.uniform(.14, .32); lag = r.uniform(.06, .22); self.said.append((w.now, text)); self.good[self.scene.split()[0] if self.scene else ''] += 0
        mood = mood or r.choices(('well', 'grows', 'drops', 'twice', 'late', 'empty', 'other', 'novoice', 'nooff'), (60, 8, 5, 5, 6, 4, 6, 3, 3))[0]
        m = re.search(r'\bopen (\w+)', text); m and m[1] in NAMES and self.may.update([m[1]])
        if mood != 'novoice': w.at(.02, e.voice, True)
        wrong = r.randrange(1, len(words) - 1) if len(words) > 2 and r.random() < .15 else -1; got = []
        def speaks(k):
            x = e.grow(r.choice(('the', 'a', 'uh', words[k][:2])) if k == wrong else words[k]); got.append(x)
            if k == wrong and x: w.at(gap * .5, e.mend, x, words[k])     # heard wrong at first
        for k in range(len(words)): w.sleep(gap * r.uniform(.6, 1.4)); w.at(lag, speaks, k); self.speaks = w.now
        w.sleep(gap * .3); e.last = w.now; w.sleep(lag); last = w.now; fin = max(0, .2 - lag) + r.uniform(.1, .7)
        if ends and mood != 'nooff': w.at(max(0, .2 - lag), e.voice, False)
        if mood == 'nooff': w.at(r.uniform(4, 40), e.voice, False)
        def final(change=None): return got and got[-1] and e.close(got[-1], change)
        def twice(): x = final(); x and w.at(.3, lambda: e.on and w.note('hears', x['text'] + ' . (once more)') or e.on and e.tell(**x))
        if mood in ('well', 'novoice', 'nooff'): w.at(fin, final)
        elif mood == 'twice': w.at(fin, twice)
        elif mood == 'late': w.at(r.uniform(2, 5), final)
        elif mood == 'empty': w.at(fin, final, lambda x: [])
        elif mood == 'other': w.at(fin, final, lambda x: [x[0].capitalize() + ','] + x[1:-1] + [x[-1] + '.'] if len(x) > 1 else x)
        elif mood == 'drops': w.at(fin + .4, lambda: got and got[-1] and e.drops(got[-1]))
        return last

    # what has to hold
    def probe(self, why, limit=1.25, ends=True, gap=None, most=4):
        """Called by its name, a plain command is done about a second after its last word."""
        w = self.w
        if not self.able(): self.lost['not able'] += 1; return
        app = self.names.pop(0); self.names.append(app); n = len(w.hands.did); busy = bool(w.J.hand.job or w.J.hand.waiting); began, on = w.now, w.ears.opened
        for x in [app]: self.may[x] = max(0, self.may[x])
        w.hands.mood = w.hands.mood if busy else 'well'; last = self.say(f'Jarvis open {app}', ends=ends, gap=gap); row = None
        while w.now < last + most and not row: w.sleep(.02); row = next((x for x in w.hands.did[n:] if x['step'] == f'open {app}'), None)
        if not self.able() or w.ears.opened != on or not w.ears.on: self.lost['trouble began meanwhile'] += 1; return     # the ears started over in the middle of it: nobody can have heard that
        if not row and w.echoed > began and self.told_claude(f'open {app}', began): self.lost['its own voice fell into it'] += 1; return     # "Jarvis I am here open Bear": then Claude sees what was meant
        t = row['at'] - last if row else 99; self.times.append((t, why, busy)); self.good['probe'] += 1
        limit += sum(t for at, t, _ in w.stood if at > began) + 5 * (busy and w.now - w.hung < 9)     # another app hangs, and what was wished before has to end first
        if not row: w.fault(f'not done: "Jarvis open {app}", {why}', self.state())
        elif t > limit + (1.6 if busy else 0): w.fault(f'done only after {t:.1f} s: "Jarvis open {app}", {why}' + (', while it worked' if busy else ''), self.state())

    def told_claude(self, words, since):
        """When Claude got a sentence with these words in it."""
        return next((at for at, x in self.w.asked if at > since and words in x), None)

    def hello(self, why):
        w = self.w
        if not self.able() or w.stage.broken() or w.stage.frozen or not w.stage.up or w.now < w.stage.fails + 5: return
        t0 = w.now; on = w.ears.opened; free = not (w.J.hand.busy() or w.J.answer['on']); text = self.rng.choice(HELLOS[1:3] + HELLOS[5:]); last = self.say(text)
        while w.now < last + 2.2 and not self.greeted(t0, free): w.sleep(.05)
        if self.able() and w.ears.opened == on and not w.stage.broken() and not self.greeted(t0, free): w.fault(f'no sign after "{text}", {why}', self.state())
        self.good['hello'] += 1
    def greeted(self, since, free):
        """Something on the screen says that it was heard: an answer, the words themselves, or what it made of them. A name right after a sentence is its end, so the answer to that sentence counts, also that Claude cannot be asked. And a "Yes?" that still stands there needs no second one."""
        return any(t > since and (HELLO.search(a + ' ' + b) or s in ('do', 'think') or s == 'done' and free or s == 'no' and re.search('did not get|Claude', a) or s == 'hear' and re.search(r'jarvis|hello|hear me|there|morning', a + ' ' + b * b.startswith('I hear: '), re.I)) for t, s, a, b in self.w.stage.signs) or any(s == 'hear' and a == 'Yes?' for _, s, a, _ in list(self.w.stage.signs)[-1:]) or bool(self.w.stage.card and self.w.stage.card[0] > since)

    def state(self):
        J, w = self.w.J, self.w; keep = {k: (round(v - w.now, 1) if isinstance(v, float) and abs(v - w.now) < 1e5 else v) for k, v in vars(J).items() if k in ('full', 'awake', 'near', 'other', 'hold', 'held', 'let', 'asking', 'always', 'crowd', 'shy', 'speaking', 'off', 'away', 'over', 'guest', 'alone') and v}
        return f'{keep} hand {(J.hand.job or {}).get("said")!r} waiting {len(J.hand.waiting)} offer {len(J.offer)} line {"there" if J.mine and J.mine.s else "none"} listeners {len(w.ears.listeners)} ears {"on" if w.ears.on else "off"}'

    def rests(self, wait=100):
        """When nothing goes on any more, nothing may be left over."""
        w, J = self.w, self.w.J; w.sleep(wait); left = {k: v for k, v in (('full', J.full), ('heard', J.heard), ('offer', J.offer), ('asking', J.asking), ('answer', J.answer['on']), ('job', J.hand.job), ('waiting', len(J.hand.waiting)), ('done', len(J.hand.done)), ('held', J.held), ('let', J.let)) if v}
        if left and not self.quiet_broken(): w.fault('it does not come to rest', str(left)[:300])
        names = collections.Counter(t.name for t in w.tasks); many = {k: v for k, v in names.items() if v > (3 if k in ('tend', 'read') else 2)}; gone = STAY - names - collections.Counter({'Hand': names['run']})     # a hand that hung is left behind, and another one goes on
        if many or sum((names - STAY).values()) > 5: w.fault('threads pile up', str(dict(names)))
        if set(gone) - {'read'}: w.fault('a thread is gone', str(dict(gone)))     # only the readers come and go with their programs
        for k in ('finals', 'old', 'starts', 'free', 'hunts', 'owner', 'skips', 'lately'):
            if len(getattr(J, k, ())) > 90: w.fault(f'{k} grows', str(len(getattr(J, k))))
        for k, x in (('lines of Claude', J.mind.lines), ('open turns', J.mind.open), ('answers', J.quick.answers), ('vectors', J.quick.got)):
            if len(x) > 60: w.fault(f'{k} pile up', str(len(x)))
        if self.able() and not w.stage.broken() and w.stage.up and w.now > w.stage.fails + 8 and w.stage.frozen < w.now - 5 and (not w.stage.sign or w.stage.sign['state'] not in ('awake', 'idle')): w.fault('no sign that it listens', f'{w.stage.sign} but it believes {w.j.shown}')
        self.good['rest'] += 1
    def quiet_broken(self): return self.w.hands.frozen > self.w.now or any(t > self.w.now - 70 for t, _ in self.said)

    def step(self, row):
        """Every step on the screen passes here before it happens."""
        m = re.match(r'open (\w+)$', row['step']); w = self.w
        now_ = w.j and w.J.eyes.now or {}; forth = m and now_.get('behind') and now_.get('name') == m[1]     # the watched window only comes back to the front (bring)
        if m and m[1] in NAMES and not forth and not (row['code'] == 'claude' and m[1] not in self.wrote):     # what Claude did not write only brings the window forward that it works in
            self.may[m[1]] -= 1
            if self.may[m[1]] < 0: w.fault(f'done twice: {row["step"]}', f'for {row["said"]!r}'); self.may[m[1]] = 0
        if w.locked and w.now - self.locked_at > 1.3: w.fault(f'a step while the Mac is locked: {row["step"]}')
        if w.J.off and w.now - w.J.off > 1: w.fault(f'a step while it is closed: {row["step"]}')
        if row['code'] != 'claude' and re.search(r'Quit|Close|key cmd [wq]|^type|key (?:return|delete)', row['step']) and not (CLOSES.search(row['said']) or re.search(r'\b(?:type|write|enter|return|delete)\b', row['said'], re.I)): w.fault(f'a guess did something critical: {row["step"]}', f'for {row["said"]!r}')
        if w.now - self.stopped < 60 and row['said'] in self.stopped_said and not any(at > self.stopped and t.endswith(row['said']) for at, t in self.said): w.fault(f'goes on after stop: {row["step"]}', f'for {row["said"]!r}')
    stopped, stopped_said, locked_at, speaks = -99, (), 0, -9     # speaks: when somebody last said a word

    def question(self, row):
        """The hands ask. Mostly somebody answers, sometimes the right way."""
        w, r = self.w, self.rng; x = r.random(); wait = r.uniform(1.5, 9)
        if x < .35: w.at(wait, self.answers, row, True)
        elif x < .6: w.at(wait, self.answers, row, False)
    def answers(self, row, yes):
        w = self.w
        if w.hands.open is not row or w.locked: return
        if row['spoken'] and w.now - max(self.speaks, w.ears.last) > 1.5 and self.rng.random() < .7: w.ears.words_at_once('yes send it' if yes else 'no'); w.at(.7, w.hands.reply_to, row, yes, 'voice')
        else: w.hands.reply_to(row, yes, 'click')

    wrote = collections.deque(maxlen=4)
    def thinks(self, words):
        """What Claude would write for these words."""
        r = self.rng; said = re.findall(r'"([^"]*)"', words); self.turn += 1; text = said[0] if said else ''
        if words.startswith('After your last lines') or 'After your last lines:' in words[:400]: return r.choice((['skip'], ['say Done, have a look'], ['click 2', 'say There you go'], ['skip']))
        if 'do not answer with skip' not in words.lower() and any(t in text for t in TALK): return ['skip']
        if any(s in text for s in SENDS): return r.choice((['click 4'], ['type - On my way', 'click 4'], ['key return'], ['click 3', 'key delete', 'say Gone']))
        app = r.choice(NAMES); rows = r.choice((['click 1', 'click 2', 'click 3', 'look'], ['say It is a page about two cars, a red one and a blue one'], ['scroll down 12', 'look'], [f'open {app}', 'look'], ['drag 20 20 80 60 the picture'] * 7, ['type - Something nice', 'say Written'], ['wait 6', 'look'], ['note 2 this one', 'note 3 and this one'], ['choose Which one? | The red one | The blue one'],
                                                          ['window left', 'say There'], ['files mooncar final', 'look'], ['media louder'], ['say ' + 'a long answer ' * 20, '- one', '- two', '- three'], ['url https://example.com'], ['remember they like dark backgrounds'], ['skip']))
        for x in rows:
            m = re.match(r'open (\w+)$', x); m and self.may.update([m[1]]); m and self.wrote.append(m[1])
        return rows

    # every second somebody looks whether it can hear at all
    def watch(self):
        w, J, now = self.w, self.w.J, self.w.now; w.at(1, self.watch); mine = [l for l in w.ears.listeners]
        if J.off and now - self.asked_close > 50 and not self.closed: w.fault('it closed itself', self.state()); self.closed = True
        if J.off and not self.closed: self.closed = True; self.shut_since = now
        if not J.off and self.closed and now - self.clicked > 2.5: self.closed = False
        if self.closed and J.off and now - J.off > 2 or w.locked and now - self.locked_at > 2.5:
            if mine: w.fault('it hears although it ' + ('is closed' if self.closed else 'should rest, because the Mac is locked'), self.state())
        heard = bool(mine) and w.ears.on; self.deaf = 0 if heard or not self.able() or now - w.ears.well < 7 else self.deaf + 1
        if self.deaf == 4: w.fault('nobody hears, although nothing is in the way', self.state())
        for a, what in ((w.hands, 'Escape'), (w.stage, 'a click on the sign')):
            gone = not a.listeners and a.up and a.frozen <= now and now - a.well > 9 and (a is w.stage or not (w.locked or self.closed)); n = self.missing[a.name] = self.missing.get(a.name, 0) + 1 if gone else 0
            if n == 4: w.fault(f'{what} would not arrive any more', self.state())
        if now - w.started > 5:     # asleep it hears nothing, so there it may wait for its J until the app of the signs is there again, which connect() gives 7.2 s
            while w.stood and w.stood[0][0] < now - 1.01: w.stood.popleft()
            long = max((x for x in w.stood if x[1] > (9 if 'leave_j' in x[2] else .8)), key=lambda x: x[1], default=None)
            if long: w.fault(f'it stood still for {long[1]:.1f} s', long[2]); w.stood.clear()
        if len(J.hand.waiting) > 3: w.fault('too much waits', str(len(J.hand.waiting)))
    missing, clicked = {}, -99

    # ---- the scenes
    def click(self, what='open'): self.w.note('click', what); self.w.stage.tell(ev='jarvis', what=what); self.clicked = self.w.now
    def pause(self, a=.3, b=3): self.w.sleep(self.rng.uniform(a, b))

    def plain(self): self.say(self.rng.choice(('', 'Jarvis ')) + self.rng.choice(PLAIN)); self.pause()
    def several(self):
        """Several sentences without a pause."""
        for _ in range(self.rng.randint(2, 4)): self.say(self.rng.choice(PLAIN + WISHES + TALK + [f'open {self.rng.choice(NAMES)}', f'Jarvis open {self.rng.choice(NAMES)}']), mood=self.rng.choice(('grows', 'well', 'late'))); self.w.sleep(self.rng.uniform(0, .5))
    def wish(self): self.say(self.rng.choice(('', 'Jarvis ')) + self.rng.choice(WISHES)); self.pause(.2, 6)
    def sends(self): self.say('Jarvis ' + self.rng.choice(SENDS)); self.pause(.5, 9)
    def talk(self):
        for _ in range(self.rng.randint(1, 5)): self.say(self.rng.choice(TALK)); self.pause(.1, 4)
    def claude(self):
        self.w.mics = self.w.mics | {'com.anthropic.claudefordesktop'} if self.w.mics is not None and self.rng.random() < .5 else self.w.mics; self.say(self.rng.choice(CLAUDES))
        for _ in range(self.rng.randint(0, 6)): self.pause(.4, 6); self.say(self.rng.choice(TALK + CLAUDES + WISHES))
        if self.w.mics: self.w.mics = self.w.mics - {'com.anthropic.claudefordesktop'}
    def greets(self): self.say(self.rng.choice(HELLOS)); self.pause(.2, 4)
    def answers_nothing(self): self.say(self.rng.choice(('yes', 'no', 'yes send it', 'cancel', 'wait', 'okay', 'not now', 'the second one', 'two', 'go on'))); self.pause(.1, 2)
    def stop(self):
        J, w = self.w.J, self.w; had = J.hand.job; self.say(self.rng.choice(('stop', 'Jarvis stop', 'wait wait', 'stop stop'))); w.sleep(.8)
        if had and self.able() and J.hand.job is had and not had.get('off'): self.lost['stop'] += 1
        elif had and not J.hand.job: self.stopped, self.stopped_said = w.now, (had['said'],)
        self.pause(.1, 2)
    def escape(self):
        w, had = self.w, self.w.J.hand.job; w.note('escape'); there = bool(w.hands.listeners) and w.hands.frozen <= w.now; w.hands.tell(ev='esc'); w.hands.open and w.hands.reply_to(w.hands.open, False, 'esc'); w.sleep(1)
        if had and there and w.J.hand.job is had: w.fault('Escape did not end it', self.state())
        elif had and there: self.stopped, self.stopped_said = w.now, (had['said'],)
    def voices(self):
        """A voice without words, one that never ends, one that ends without having begun."""
        w, x = self.w, self.rng.random()
        if x < .3: w.ears.voice(True); self.pause(.3, 3); w.ears.last = w.now; w.ears.voice(False)
        elif x < .5: w.ears.last = w.now; w.ears.voice(False)
        elif x < .8: w.ears.voice(True); w.sleep(self.rng.uniform(5, 90)); w.ears.voice(False) if self.rng.random() < .7 else None
        elif w.ears.on: w.ears.tells([]); w.ears.tells([], True); w.ears.words_at_once('uh')
    def crowd(self):
        """Others talk all the time, and in the middle of it somebody wants something. After a short pause it is done at once. When the others go on without one it is one sentence, and Claude gets all of it. Without Claude it is done all the same."""
        w, e, r = self.w, self.w.ears, self.rng; e.voice(True); end, k, at = w.now + r.uniform(15, 150), 0, r.randint(8, 60); words, own = [], ''
        while w.now < end:
            if not words: words = r.choice(TALK).split()
            w.sleep(r.uniform(.16, .5)); before = words.pop(0); x = e.grow(before); k += 1; self.said.append((w.now, '(talk)'))
            if r.random() < .06 and x: w.at(r.uniform(.2, 1.5), e.close, x)
            if k == at and re.fullmatch(r'like|say|said|tell|told|ask|asked|for|if|with|about|when|is|was|in|to|the|my|at|by|that|okay', before): at += 1     # "he said Jarvis open Notes" only tells about it
            elif k == at and self.able():
                w.J.hand.job or setattr(w.hands, 'mood', 'well'); on = e.opened; app = self.names.pop(0); self.names.append(app); own = f'Jarvis open {app}'; self.may[app] += 1; n = len(w.hands.did); busy = w.J.hand.job; self.said.append((w.now, own))
                for x in own.split(): w.sleep(r.uniform(.15, .35)); e.grow(x)
                last = w.now; pause = r.random() < .5; w.sleep(r.uniform(.6, 1) if pause else r.uniform(0, .3)); most = 8.6 if w.J.smart() and not pause else 3.6; words = r.choice([t for t in TALK if not re.match(r'(?:the|it|that|please)\b', t)]).split(); row = None     # "open Notes the client ..." may still go on
                while w.now < last + most + 1.4 + 1.6 * bool(busy) and not row:
                    w.sleep(r.uniform(.2, .4)); words = words or r.choice(TALK).split(); e.grow(words.pop(0)); row = next((x for x in w.hands.did[n:] if x['step'] == f'open {app}'), None); told = most > 5 and not row and self.told_claude(f'open {app}', last); row = {'at': told} if told else row
                if self.able() and e.opened == on and e.on:
                    t = row['at'] - last if row else 99; self.waits.append(t); self.good['crowd'] += 1
                    if t > most + (1.6 if busy else 0): w.fault(('not done' if t == 99 else f'done only after {t:.1f} s') + f': "{own}" while others talk', self.state())
        e.last = w.now; e.voice(False); w.sleep(.4); e.text and e.close(e.text[-1]); self.pause(.8, 2)     # "he said Jarvis open Notes" in one breath only tells about it
    def room(self):
        """Another program takes the microphone, and gives it back."""
        w, r = self.w, self.rng; who = r.choice(('com.electron.wispr-flow', 'us.zoom.xos', 'net.whatsapp.WhatsApp', 'com.apple.QuickTimePlayerX', 'com.openai.chat', 'com.anthropic.claudefordesktop', 'com.google.Chrome.helper')); w.note('room', who + ' has the microphone')
        w.mics = (w.mics or set()) | {who}; w.at(r.choice((3, 20, 90, 900, 4000)), lambda: setattr(w, 'mics', (w.mics or set()) - {who}))
        if r.random() < .2: w.mics = None
        for _ in range(r.randint(0, 3)): self.say(r.choice(TALK + PLAIN + WISHES)); self.pause(.4, 4)
    def held(self):
        """Control and Space. Sometimes nobody tells that they were let go."""
        w, r = self.w, self.rng; w.note('keys', 'held'); w.stage.tell(ev='talk', on=True); w.sleep(.3); app = r.choice(NAMES); self.say(r.choice((f'open {app}', 'scroll down', 'make this a bit nicer please')))
        if r.random() < .75: w.sleep(r.uniform(0, 1)); w.note('keys', 'let go'); w.stage.tell(ev='talk', on=False)
        else: self.held_up = w.now; w.note('trouble', 'nobody tells that the keys were let go')
        self.pause(.5, 4)
    def cards(self):
        w, r = self.w, self.rng; x = r.random()
        if x < .5 and w.J.offer: w.stage.tell(ev='choice', i=r.randrange(4), text='x')
        elif x < .7: w.stage.tell(ev='close')
        elif x < .85: w.stage.tell(ev='pick', n=r.randint(1, 9), label='x')
        elif x < .93: self.click('open')
        else:     # with nothing there to end it closes at once
            self.asked_close = w.now; self.click('stop'); w.sleep(r.uniform(.5, 20))
            if w.J.off: self.closed = True; self.opens()
        self.pause(.1, 3)
    def close(self):
        """Its owner closes it. Then it stays closed, whatever happens, until they open it again."""
        w, r = self.w, self.rng
        if not self.able() or w.stage.broken(): return
        self.asked_close = w.now; x = r.random(); w.hands.mood = 'well'
        if x < .5: self.say('Jarvis close yourself', mood='well'); w.sleep(3)
        elif x < .75:     # one click closes it, unless it has just done something: then it takes a second one
            self.click('sleep'); w.sleep(.8)
            if not w.J.off: self.click('sleep')
            w.sleep(3)
        else: self.say('Jarvis shut down', mood='well'); w.sleep(2.5); self.asked_close = w.now; self.say('yes', mood='well'); w.sleep(3)
        self.asked_close = w.now
        if not w.J.off: self.lost['close'] += 1; return
        self.closed = True
        for _ in range(r.randint(0, 5)): r.choice((self.trouble, self.locks, self.sleeps, lambda: w.sleep(r.uniform(1, 60)), lambda: self.say(r.choice(PLAIN + TALK)), self.room))()
        w.sleep(r.choice((3, 30, 2000)))
        if not w.J.off: w.fault('it opened itself', self.state())
        self.opens()
    def opens(self):
        """A click on the sign, as soon as there is one again."""
        w = self.w
        while w.locked: w.sleep(1)
        there = 0
        while there < 20 and not (w.stage.up and w.stage.frozen <= w.now and w.stage.listeners): there += w.stage.up and w.stage.frozen <= w.now; w.sleep(1)     # while the screen part itself hangs or is gone nobody can click, and that is not the fault of Jarvis
        if there >= 20: w.fault('closed, and no click can open it any more', self.state())
        self.click(); w.sleep(3)
        if w.J.off and not w.stage.broken(): w.fault('a click does not open it', self.state())
        self.closed = bool(w.J.off); self.unlocked = max(self.unlocked, w.now - 2)
    def naps(self):
        self.say('Jarvis wait for your name'); w = self.w; w.sleep(self.rng.uniform(1, 40)); self.say(self.rng.choice(TALK + PLAIN)); self.pause(); self.probe('while it waits for its name'); self.say('Jarvis wake up'); w.sleep(1.5)
    def locks(self):
        """The Mac is locked for a while. Meanwhile things go on, and break."""
        w, r = self.w, self.rng
        if w.locked: return
        w.locked = True; self.locked_at = w.now; w.note('mac', 'locked'); long = r.choice((2, 8, 60, 3000))
        if r.random() < .3: self.trouble()
        if r.random() < .3: self.say(r.choice(PLAIN + TALK))
        w.sleep(long); w.locked = False; self.unlocked = w.now; w.note('mac', 'unlocked')
    def sleeps(self):
        """The Mac sleeps: hours go by for everybody but its own clock. Sometimes that clock jumps as well, because all programs stood still."""
        w, r = self.w, self.rng; h = r.choice((60, 3600, 30000)); w.wall += h; w.note('mac', f'slept for {h / 3600:.1f} h')
        if r.random() < .4: jump = r.choice((1, 6, 40, 400)); w.note('mac', f'everything stands still for {jump} s'); w.now += jump; w.jumped = w.now; self.unlocked = max(self.unlocked, w.now - 1)
        if r.random() < .4: r.choice((w.ears, w.stage, w.hands)).breaks()
        if r.random() < .3 and w.claude: w.claude.kill()
    def trouble(self):
        """Something breaks, for a moment or for a while."""
        w, r = self.w, self.rng; a = r.choice((w.ears, w.ears, w.hands, w.stage)); x = r.random()
        if x < .22: a.breaks(r.random() < .5)
        elif x < .42: a.dies(r.choice((0, 0, 0, 3, 12, 60)))
        elif x < .6: a.freezes(r.choice((.4, 2, 7, 30, 120)))
        elif x < .7: a.garbage()
        elif a is w.ears: r.choice((lambda: a.again(), lambda: (setattr(a, 'bad', w.now + r.choice((2, 10, 90))), a.stop(), w.note('trouble', 'the microphone does not start')), lambda: (setattr(a, 'silent', w.now + r.choice((8, 60))), w.note('trouble', 'no sound comes through')), lambda: (setattr(a, 'mic', False), a.stop(), w.note('trouble', 'the microphone is switched off'), w.at(r.choice((5, 60)), lambda: (setattr(a, 'mic', True), a.ill(3))))))()
        elif a is w.stage: a.fails = w.now + r.choice((1, 9, 90)); a.sign = a.card = None; w.note('trouble', 'the page of the signs is gone')
        else: r.choice((lambda: (setattr(a, 'paused', w.now + r.choice((3, 40))), w.note('trouble', 'the hands are paused')), lambda: setattr(a, 'mood', r.choice(('hangs', 'fails', 'slow', 'dies', 'empty'))), lambda: a.breaks()))()
        self.pause(0, 3)
    def thinking(self):
        """Trouble with the two that think."""
        w, r = self.w, self.rng; x = r.random()
        if x < .3: w.moody = r.choice(('mute', 'dies', 'nonsense', 'slow', 'error')); self.wish()
        elif x < .4: w.limit = w.now + r.choice((20, 1500)); self.wish()
        elif x < .5: w.lost = w.now + r.choice((20, 200)); w.claude and w.claude.kill(); self.wish()
        elif x < .55: w.signed = False; w.claude and w.claude.kill(); w.at(r.choice((40, 400)), lambda: setattr(w, 'signed', True)); self.wish()
        elif x < .7: w.claude and w.claude.kill()
        elif x < .8: w.brain.kill(); w.note('trouble', 'the small model died')
        elif x < .92: w.heavy = w.now + r.choice((30, 300, 3000)), r.choice((.2, .6, 1.2, 2.5)); w.note('trouble', f'the Mac renders, so the small model takes {w.heavy[1]} s'); self.wish()
        else: w.brain.hung = w.now + r.choice((2, 20, 200)); w.note('trouble', 'the small model hangs')
        self.pause(0, 4)
    def disk(self): self.w.full = self.w.now + self.rng.choice((5, 60)); self.w.note('trouble', 'the disk is full'); self.plain()
    def slow_open(self): self.w.stuck_open = self.w.now + self.rng.choice((2, 20)); self.w.note('trouble', 'opening things hangs'); self.say('Jarvis open youtube'); self.pause()
    def desk(self): self.w.hands.behind, self.w.hands.front = self.w.hands.front, self.rng.choice(list(SCREENS)); self.w.mouse = (self.rng.randrange(1400), 400); self.w.touched = self.w.now

    def run(self):
        w, r = self.w, self.rng
        while not (w.J and w.J.eyes._task): w.sleep(.1)
        w.started = w.now; w.at(1, self.watch); w.sleep(3)
        if self.closed: self.opens()
        self.probe('right after the start'); end = w.now + self.hours * 3600
        scenes = [(self.plain, 9), (self.several, 6), (self.wish, 12), (self.sends, 5), (self.talk, 8), (self.claude, 3), (self.greets, 3), (self.answers_nothing, 4), (self.stop, 4), (self.escape, 3), (self.voices, 4), (self.crowd, 1.5), (self.room, 3), (self.held, 3), (self.cards, 4),
                  (self.close, 1.2), (self.naps, 1), (self.locks, 2), (self.sleeps, 2), (self.trouble, 12), (self.thinking, 5), (self.disk, 1), (self.slow_open, 1), (self.desk, 5)]
        while w.now < end and len(w.faults) < self.enough:
            f = r.choices([s for s, _ in scenes], [n for _, n in scenes])[0]; self.scene = f.__name__; w.count['scenes'] += 1; w.note('SCENE', f.__name__); f()
            if r.random() < .45: self.probe('after ' + f.__name__)
            if r.random() < .12: self.hello('after ' + f.__name__)
            w.sleep(r.choices((0, r.uniform(.2, 3), r.uniform(3, 30), r.uniform(60, 600)), (3, 6, 4, 1))[0])
            if r.random() < .05: self.rests()
        # at the end nothing is broken any more, and everything has to be there again
        if len(w.faults) < self.enough:
            w.note('SCENE', 'the end'); w.full = w.lost = w.limit = w.stuck_open = 0; w.signed = True; w.mics = set() if w.mics is not None else None
            for a in w.apps.values(): a.never = 0
            w.sleep(130)
            if self.closed: self.opens()
            self.probe('at the end'); w.sleep(3); self.hello('at the end'); self.rests(130); self.probe('at the very end')
        w.end()
    hours, enough = 2, 1


def day(seed, hours=2, say=False, enough=1):
    """One day. Gives back what went wrong, and the numbers."""
    w = World(seed, say); home = tempfile.mkdtemp(prefix='soak.', dir=os.environ.get('TMPDIR') or None); os.environ['HOME'] = home; os.environ.pop('JARVIS_KEPT', None); os.environ.pop('JARVIS_DRY', None); began = real.time()
    folder = home + '/Library/Application Support/VoyageDive/'; os.makedirs(folder); open(folder + 'claude-allowed', 'w').close(); w.picture = home + '/shot.jpg'; Image.new('RGB', (140, 85), (90, 120, 150)).save(w.picture)
    fakes = w.modules(); keep = {k: sys.modules[k] for k in fakes if k in sys.modules}; sys.modules.update(fakes); out = sys.stdout
    for n in [n for n, m in sys.modules.items() if n != '__main__' and os.path.dirname(getattr(m, '__file__', None) or '') == ROOT]: del sys.modules[n]     # its own modules took the clock and the folder of the day before along
    try: spec = importlib.util.spec_from_file_location('jarvis', ROOT + '/jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j)
    finally: sys.modules.update(keep)
    j.APPS = {n.lower(): (n, f'/Applications/{n}.app', True) for n in NAMES + ['Finder', 'Mail', 'Messages', 'Music']} | {'googlechrome': ('Google Chrome', '/Applications/Google Chrome.app', True), 'whatsapp': ('WhatsApp', '/Applications/WhatsApp.app', True), 'davinciresolve': ('DaVinci Resolve', '/Applications/DaVinci Resolve/DaVinci Resolve.app', False)}
    w.j, w.mics, w.locked, w.full, w.limit, w.moody, w.claude, w.brain, w.mouse, w.touched, w.opened, w.started = j, set(), False, 0, 0, None, None, None, (300, 300), 0, collections.deque(maxlen=50), w.now; w.asked = collections.deque(maxlen=20)
    j.microphones = lambda: None if w.mics is None else set(w.mics); j.locked = lambda: w.locked; j.pointer = lambda: w.mouse; j.idle = lambda: w.now - w.touched
    class Os:     # the disk may be full
        def __getattr__(self, k): return getattr(os, k)
        def open(self, path, flags, *a):
            if w.full > w.now and flags & os.O_WRONLY: raise OSError(28, 'No space left on device')
            return os.open(path, flags, *a)
    def disk(path, mode='r', *a, **k):
        if w.full > w.now and 'w' in mode: raise OSError(28, 'No space left on device')
        return open(path, mode, *a, **k)
    for m in (j, j.d, sys.modules['mind']): m.os, m.open = Os(), disk
    class Tape(io.TextIOBase):     # what the program prints for itself
        def write(self, s):
            for l in s.split('\n'):
                if l.strip():
                    w.note('prints', l); m = re.search(r'trouble: (\w+): (.*)', l)
                    if m and w.now - w.garbled > .3 and m[1] not in ('Stop', 'OSError', 'BrokenPipeError', 'ConnectionRefusedError', 'ConnectionResetError', 'timeout'): w.fault(f'{m[1]}: {m[2]}', 'in the middle of a round')
            return len(s)
    w.ears, w.hands, w.stage = Ears(w), Hands(w), Stage(w); life = Life(w); life.hours, life.enough = hours, enough
    x = w.rng.random(); life.closed = x < .15
    if x < .1: open(folder + 'jarvis.closed', 'w').close()
    if x > .05: open(folder + 'jarvis.open', 'w').close(); os.utime(folder + 'jarvis.open', (w.start + w.wall - (7200 if x < .15 else 60),) * 2)     # its owner woke it a minute ago, or before the Mac was started: then it begins asleep
    if w.chance(.15): w.ears.up = False
    if w.chance(.15): w.stage.up = False
    def program():
        sys.stdout = Tape(); w.J = J = j.Jarvis(); give = J.hand.give
        def gives(job): w.note('job', f'{job["said"]!r} -> {job["p"].code}'); give(job)
        J.hand.give = gives; turn = J.turn
        def timed():
            t = real.thread_time(); turn(); t = real.thread_time() - t; w.count['turns'] += 1; w.slowest = max(w.slowest, (t, J.full[:80]))
            if t > .6: w.fault(f'one round took {t:.2f} s of computing', J.full[:200])
        J.turn = timed; J.live(); w.fault('the program ended by itself')
    w.slowest = (0, ''); w.main = w.spawn(program, 'main'); w.spawn(life.run, 'life'); w.cur = w.main; w.main.gate.release()
    while w.alive and not (w.over and real.time() > (stop := locals().get('stop') or real.time() + 5)): real.sleep(.002)
    sys.stdout = out; shutil.rmtree(home, ignore_errors=True); w.life = life; w.took = real.time() - began; return w


def side_by_side(n, args):
    """The same days in n parts at once, and one sum."""
    ps = [true_subprocess.Popen([sys.executable, os.path.abspath(__file__), f'{k}/{n}', '-s'] + args, stdout=true_subprocess.PIPE, text=True) for k in range(1, n + 1)]; good = bad = hours = words = done = 0; times = []
    for p in ps:
        for l in p.communicate()[0].split('\n'):
            if l.startswith('=='): x = json.loads(l[2:]); good += x['good']; bad += x['bad']; hours += x['hours']; words += x['words']; times += x['times']; done += 1
            elif l.strip() and not l.startswith('ok '): print(l)
    t = sorted(times); print(f'== {good} good, {bad} bad, {done} of {n} parts finished; {hours:.0f} hours, {words} times words, {len(t)} commands done ' + (f'after {t[len(t) // 2] * 1000:.0f} ms in the middle, {t[int(len(t) * .95)] * 1000:.0f} ms for 95 of 100, {t[-1] * 1000:.0f} ms at worst' if t else ''))


if __name__ == '__main__':
    args, say, hours, enough = sys.argv[1:], False, 2, 1
    if '-j' in args: k = args.index('-j'); n = int(args.pop(k + 1)); args.remove('-j'); side_by_side(n, args); sys.exit()
    if '-v' in args: k = args.index('-v'); say = float(args.pop(k + 1)) if len(args) > k + 1 and re.fullmatch(r'[\d.]+', args[k + 1]) and len(args) > 2 else 0; args.remove('-v')
    if '-h' in args: k = args.index('-h'); hours = float(args.pop(k + 1)); args.remove('-h')
    short = '-s' in args; everything = '-a' in args; args = [a for a in args if a not in ('-s', '-a')]; enough = 999 if everything else 1
    part = next((a for a in args if '/' in a), '1/1'); k, n = map(int, part.split('/')); seeds = [s for a in args if '/' not in a for s in (range(int(a.split('-')[0]), int(a.split('-')[-1]) + 1))] or list(range(1, 9)); bad = 0; times, total = [], collections.Counter()
    for seed in seeds[k - 1::n]:
        w = day(seed, hours, say, enough); total += w.count; total['hours'] += (w.now - w.start) / 3600; times += w.life.times; bad += bool(w.faults)
        print(('ok ' if not w.faults else 'BAD') + f' day {seed}: {(w.now - w.start) / 3600:.1f} h in {w.took:.1f} s, {w.count["scenes"]} scenes, {w.count["words"]} times words, {w.count["claude"]} times Claude, {w.life.good["probe"]} commands, {w.life.good["crowd"]} among talk, slowest round {w.slowest[0] * 1000:.0f} ms' + (f', not judged {dict(w.life.lost)}' if say is not False else ''), flush=True)
        for t, what, more in w.faults[:12 if not everything else 400]: print(f'    after {t:.1f} s: {what}' + (f'\n        {more}' if more else ''), flush=True)
        if w.faults and say is False and not everything and not short:
            for t, kind, text in list(w.notes)[-46:]: print(f'      {t:9.2f} {kind:8} {text[:210]}', flush=True)
    t = sorted(x[0] for x in times)
    if short: print('==' + json.dumps({'good': len(seeds[k - 1::n]) - bad, 'bad': bad, 'hours': total['hours'], 'words': total['words'], 'times': [round(x, 3) for x in t]}), flush=True); os._exit(0)
    print(f'== {len(seeds[k - 1::n]) - bad} good, {bad} bad; {total["hours"]:.0f} hours, {total["words"]} times words; done after ' + (f'{t[len(t) // 2] * 1000:.0f} ms in the middle, {t[int(len(t) * .95)] * 1000:.0f} ms for 95 of 100, {t[-1] * 1000:.0f} ms at worst' if t else '-'), flush=True); os._exit(0)
