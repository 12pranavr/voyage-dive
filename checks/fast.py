# How soon Claude gets the question: plain English does not wait for the second ears, everything else does, and nothing is lost by that. No microphone, no screen and no Claude: its lines are played from here. Every sentence is made up.
# fast.py real N asks the real Claude N times on a made-up screen, with second ears that take as long as they do on a Mac (1.1 s), and a look that takes 0.4 s. FROM=folder measures another copy of Jarvis.
import os, sys, time, collections, contextlib, importlib.util, io, tempfile, threading
os.environ['JARVIS_DRY'] = '1'; os.environ['JARVIS_KEPT'] = tempfile.mkdtemp() + '/'; sys.dont_write_bytecode = True; args, sys.argv = sys.argv[1:], ['x']; B = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get('FROM') or os.path.dirname(B); sys.path.insert(0, W); os.chdir(W)
spec = importlib.util.spec_from_file_location('jarvis', 'jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j); d, mind = j.d, sys.modules['mind']; d.HOME, d.mem.d = os.environ['JARVIS_KEPT'], {}
mind.about = mind.lists = lambda: ''     # nothing about its owner leaves this Mac for a check
def forbidden(*a, **k): raise RuntimeError('THE TEST TOUCHED THE REAL SCREEN')
d.stage.ask = d.hands.connect = forbidden; d.hands.ask = lambda **q: {} if q.get('op') == 'words' else forbidden(); d.replace = lambda **k: None; j.settle = lambda *a, **k: time.sleep(.1); j.locked = lambda: False; j.files = lambda words, most=12: []; j.DRY = False
shows, did, prompts, bad = [], [], [], 0; clock = j.clock
def draw(c): c['a'] == 'card' and shows.append((clock(), c))
j.draw = draw; j.log = lambda *a: None
PIC = B + '/page.jpg'; LIST = 'App in front: Google Chrome | YouTube | page www.youtube.com | picture 1400 x 900\nThings in the window:\n' + '\n'.join(f'{n + 1} link "{t} number {n} with a longer name as on a real page" {200 + n % 5 * 200},{100 + n * 6}' for n, t in enumerate(['Relaxing rain', 'Biscuit prices', 'Camera moves', 'Goa in 4K', 'Interview light'] * 25))
class View:
    takes, file = .05, None; frame, behind, open = None, False, []
    def __init__(self, *a, **k): time.sleep(View.takes); self.s = {'name': 'Google Chrome', 'title': 'YouTube', 'items': [], 'window': [0, 0, 1400, 900]}; self.now = lambda: None
    def text(self, most=0): return LIST if View.file else 'IN FRONT: YouTube'
    def floor(self): return []
    def wall(self): return None
j.View = View
class Claude:
    """Plays the lines that are next in the script, `wait` seconds after it was asked."""
    signed = web = tells = True; trouble = part = apps = ''; cost = asked = n = good = turns = version = 0; told = set(); wait = .3; p = at = None
    def __init__(self): self.lines, self.past, self.script, self.off = collections.deque(), collections.deque(maxlen=6), collections.deque(), set()
    def ready(self, *a, **k): pass
    def ask(self, words, picture=None, *a):
        self.n += 1; prompts.append((clock(), words)); n, rows = self.n, self.script.popleft() if self.script else ['skip']
        def play():
            time.sleep(self.wait)
            for r in rows + [None]: n in self.off or self.lines.append((n, r))
        threading.Thread(target=play, daemon=True).start(); return n
    def adds(self, n, words): self.hush(); return self.ask(words)
    def hush(self): self.off.add(self.n); self.lines.clear()
    def writing(self, n): return ''
    def calm(self, n): return 0, True
    def again(self, n): return False
    def drop(self, ahead=True): pass
    def rest(self): pass
    def wakes(self): woke.append(self.n)
    def check(self): return True
J = j.Jarvis(); J.eyes.words, J.eyes.allowed = [], True; J.eyes.now = {'app': 'Google Chrome', 'name': 'Google Chrome', 'title': 'YouTube', 'url': '', 'bundle': '', 'items': [], 'window': [0, 0, 1400, 900], 'at': 0, 'behind': False}; J.eyes.story = lambda first: ''; J.guide = lambda v: ''; J.brief = lambda who: None
J.carry = lambda verb, rest, v, job: (time.sleep(J.works), did.append((clock(), f'{verb} {rest}')), f'{verb} {rest}')[2]; J.works = .02
class Ears:
    """Second ears that hear `text`, after so many seconds. They work on one thing at a time, and of several that wait only on the newest."""
    def __init__(self, text, takes): self.text, self.takes, self.asked, self.pen = text, takes, [], threading.Lock()
    def ask(self, wait=95, **q):
        self.asked.append((clock(), q)); k = len(self.asked)
        with self.pen:
            if k < len(self.asked) and k > 1: return {'ok': False, 'why': 'too late', 'texts': []}
            time.sleep(min(wait, self.takes))
        if self.takes > wait: raise d.Stop('Jarvis does not answer')
        return {'ok': True, 'ms': 9, 'texts': [{'lang': 'kn', 'text': self.text, 'share': 1}] if self.text else []}
def says(said, text, takes):
    """One wish, with what the second ears hear of it. How long until it was given to Claude, until something was done or shown, and how often Claude was asked."""
    del shows[:], did[:], prompts[:]; J.ears, J.second = Ears(text, takes), True; J.start, J.place = 1.0, 3.0; J.near, J.named, J.maybe = 0, True, False; J.hand.done.clear(); J.ended = J.spoken = t = clock()
    with contextlib.redirect_stdout(io.StringIO()): J.go(said, J.to_claude(said, True))
    return t
def ends(t, most=9):
    while J.hand.busy() and clock() - t < most: time.sleep(.005)
    return [x[1] for x in did]
if args[:1] == ['real']:
    import statistics
    View.takes, View.file = .4, PIC; m = J.mind; m.web, m.signed, m.version, m.ai, m.apps = True, True, 5, True, 'Notes, Google Chrome, Finder'; m.start(); time.sleep(3.5); first, shown = [], []; kind = args[2] if len(args) > 2 else 'same'
    said = ['how are you', 'what is this page about', 'open the third rain video for me', 'how was your day', 'what can you see on my screen', 'is there a video about light on this page']
    for k in range(int(args[1])):
        w = said[k % len(said)]; t = says(w, w if kind == 'same' else 'ಈ ಪೇಜ್ ಅಲ್ಲಿ ಏನಿದೆ ಹೇಳು', 1.1); ends(t, 30); job = J.hand.done[-1]; first.append(round(job.get('first', clock()) - job['began'], 2)); shown.append(round(min([x[0] for x in shows + did] or [clock()]) - t, 2)); print(w, '| first line', first[-1], '| seen', shown[-1], '| asked', m.serial, '|', job.get('did', '')[:90], flush=True); time.sleep(.4)
    print(kind, 'first line: middle', statistics.median(first), sorted(first), '| seen: middle', statistics.median(shown), sorted(shown)); m.p.kill(); sys.exit()
def check(what, ok, *got):
    global bad
    bad += not ok; print('ok ' if ok else 'BAD', what, *(got if not ok else ()), flush=True)
J.mind = M = Claude(); line = lambda t: f'\nThe same words from the second ears: Kannada "{t}".'
plain = ['how are you', 'how is the weather there', 'open the second video', 'what is this file here', 'play the new song of Suresh please', 'can you make the heading bigger on this page', 'pause it', 'is there any email about the website']
other = ['Nadu Kuda Close Maadu', 'Alla Guru Tala close', 'types Maadu', 'Ailsa close', 'ee file move Maadu', 'what is idu here', 'open the door maadu', 'wo camera wala video chala do', 'is video ko band karo', 'idhi close chey', 'guru tala close', 'Ailsa', '']
check('plain English, also with a name in it', all(map(j.english, plain)), [w for w in plain if not j.english(w)]); check('everything else is not', not any(map(j.english, other)), [w for w in other if j.english(w)])
same = [('open the second video', 'Open the second video.'), ('okay play the song', 'ಓಕೆ, play the song.'), ('play the song', 'Jarvis, play the song.'), ('peel the second onion', 'Peal the second onion.'), ('what is this', ''), ('open the file about the tire', 'Open the file about the tair.'), ('can you open the milan note board', 'Can you open the Milanote board?')]
new = [('open the second video', 'ಎರಡನೇ ವಿಡಿಯೋ ಓಪನ್ ಮಾಡು'), ('either new my do', 'ಇದನ್ನು ಮಾಡು'), ('open the file', 'idannu open maadu'), ('put the lamp there', 'Uninstall the old app for me'), ('show me the camera', 'mujhe camera dikhao'), ('open the file called red cliff on my desktop', 'Open the file called Ridge Cliff on my desktop.'), ('open the rabbit app for me please', 'Open the Revit app for me please.'), ('play the new cantata song on the page', 'Play the new Kantara song on the page.')]
check('the same English says nothing new', not any(j.news(a, line(b) if b else '') for a, b in same), [b for a, b in same if j.news(a, line(b) if b else '')]); check('another language does, another sentence, and a name that they heard better', all(j.news(a, line(b)) for a, b in new), [b for a, b in new if not j.news(a, line(b))])
M.script.append(['click Two']); t = says('open the second video', 'Open the second video.', .8); a = ends(t); check('plain English is asked at once', a == ['click Two'] and len(prompts) == 1 and prompts[0][0] - t < .4 and 'second ears' not in prompts[0][1], a, [round(p[0] - t, 2) for p in prompts]); check('and done as soon as both are ready, not one after the other', .75 < did[0][0] - t < 1.05, did and did[0][0] - t)
M.script.append(['click Two']); t = says('open the second video', 'Open the second video.', .01); a = ends(t); check('ears that are ready in time come along with it', a == ['click Two'] and len(prompts) == 1 and 'second ears: Kannada "Open the second video."' in prompts[0][1], a, prompts)
M.script.extend([['click Wrong'], ['click Right']]); t = says('either new my do', 'ಇದನ್ನು ಮಾಡು', .8); a = ends(t); check('Kannada that looked like English: Claude gets both lines before anything is done', a == ['click Right'] and len(prompts) == 2 and 'They said: "either new my do"\nThe same words from the second ears: Kannada "ಇದನ್ನು ಮಾಡು".' in prompts[1][1] and 'IN FRONT: YouTube' in prompts[1][1], a, prompts)
M.script.extend([['say Wrong'], ['say Right']]); t = says('either new my do', 'ಇದನ್ನು ಮಾಡು', .8); ends(t); check('nor is anything of it shown', [c['text'] for _, c in shows] and set(c['text'] for _, c in shows) == {'Right'}, shows)
M.wait = 1.2; M.script.extend([['click Wrong'], ['click Right']]); t = says('either new my do', 'ಇದನ್ನು ಮಾಡು', .4); a = ends(t); check('also while Claude still thinks', a == ['click Right'] and len(prompts) == 2 and prompts[1][0] - t < .6, a, [round(p[0] - t, 2) for p in prompts]); M.wait = .3
M.script.append(['click One']); t = says('Nadu Kuda Close Maadu', 'ಇದನ್ನು ಕೂಡ ಕ್ಲೋಸ್ ಮಾಡು', .6); a = ends(t); check('what is no plain English waits for them, and is asked once', a == ['click One'] and len(prompts) == 1 and .55 < prompts[0][0] - t < .9 and 'ಕ್ಲೋಸ್' in prompts[0][1], a, [round(p[0] - t, 2) for p in prompts])
M.script.append(['click One']); t = says('open the first video', 'x', 9); a = ends(t); check('ears that hang: three seconds at most', a == ['click One'] and len(prompts) == 1 and did[0][0] - t < 3.3, a, did and did[0][0] - t)
M.script.append(['click One']); t = says('open the first video', 'ಎರಡನೇ ವಿಡಿಯೋ', .8); time.sleep(.3); J.hand.stop(); a = ends(t); time.sleep(.8); check('stop ends it while they still listen', a == [] and len(prompts) == 1, a, prompts); M.script.clear(); d.hands.shut = False
J.works = .9; M.script.extend([['click One', 'look'], ['click Two']]); t = says('open the first video', '', .01); time.sleep(.7); e = J.ears = Ears('ಎರಡನೇದು ಕೂಡ', .5); J.start, J.place, J.named = 4.0, 6.0, False; J.go('and the other one', J.to_claude('and the other one', True)); u = clock(); time.sleep(.1); k = len(e.asked); a = ends(t); J.works = .02
check('words while it works: the second ears hear them at once, not only with the next look', k == 1 and len(prompts) == 2 and 'and the other one' in prompts[1][1] and 'ಎರಡನೇದು ಕೂಡ' in prompts[1][1], k, prompts)
J.works = 1.6; M.script.extend([['click One', 'look'], ['click Two']]); t = says('open the first video', '', .01); time.sleep(.5); J.ears = Ears('ಎರಡನೇದು', .4)
for k, w in enumerate(('and the other one', 'and the last one', 'and the red one')): J.start, J.place, J.named = 4.0 + 3 * k, 6.0 + 3 * k, False; J.go(w, J.to_claude(w, True)); time.sleep(.05)
ends(t); J.works = .02; check('three things said one after the other: each is heard by them', len(prompts) == 2 and prompts[1][1].count('ಎರಡನೇದು') == 3, prompts[1:])
class Enough(BaseException): pass     # nothing smaller ends the loop that keeps the line
def looks():
    times.append(clock())
    if len(times) > 2: raise Enough
def keeps():
    try: J.warm()
    except Enough: pass
times, woke, M.rest = [], [], looks; J.off = 0; threading.Thread(target=keeps, daemon=True).start(); time.sleep(.2); a = len(times); J.open_ears = J.done = J.edge = J.cover = J.room.look = lambda *a: None; J.away = True; t = clock()
with contextlib.redirect_stdout(io.StringIO()): J.present(False); time.sleep(.2); b = len(times); J.off = clock(); J.rise(); time.sleep(.2)
check('unlocked or woken: the line to Claude is looked after at once, not up to 15 seconds later', (a, b, len(times)) == (1, 2, 3) and times[-1] - t < .5 and len(woke) == 1, a, b, times, woke); del M.rest
class Sent(mind.Mind):
    """The line itself, and what goes down it."""
    def __init__(self): super().__init__(); self.out = []; self.signed = True
    def start(self, ahead=True): self.p = type('P', (), {'poll': lambda s: None, 'kill': lambda s: None})(); self.ids, self.off, self.at, self.tells, self.made = {}, {}, None, True, (self.web, self.version, self.ai); self.open.clear(); self.turns = 0; self.gave = self.flow = None
    def write(self, m): self.out.append(m)
texts = lambda m: [x['message']['content'][-1]['text'] for x in m.out if x['type'] == 'user']
m = Sent(); m.start(); n = m.ask('first words', PIC, folder=('a', 'FOLDER')); m.at = n; k = m.adds(n, 'better words'); u = [x for x in m.out if x['type'] == 'user']; check('the question anew: a new number, the same picture, and the folder is known already', k == n + 1 and texts(m) == ['FOLDER\n\nfirst words', 'better words'] and u[0]['message']['content'][0] == u[1]['message']['content'][0] and u[1]['message']['content'][0]['type'] == 'image' and any(x.get('request', {}).get('subtype') == 'interrupt' for x in m.out) and m.last[0] == k, texts(m), n, k)
m = Sent(); m.start(); m.past.append('before'); n = m.ask('first words', folder=('a', 'FOLDER')); k = m.adds(n, 'better words'); check('a question that still waited for its turn is taken back whole, with its folder and what was before', texts(m)[1] == 'Before this: before\n\nFOLDER\n\nbetter words' and any(x.get('request', {}).get('subtype') == 'cancel_async_message' for x in m.out), texts(m))
m = Sent(); m.start(); m.heard = time.time(); m.wakes(); a = len(texts(m)); m.used = m.heard = time.time() - 400; m.open.append(7); m.wakes(); b = len(texts(m)); m.open.clear(); m.wakes(); c = texts(m); m.wakes(); check('a line that lay still for minutes gets one word ahead when they wake it, and only then', (a, b) == (0, 0) and c == texts(m) == ['This is only a test of the line. Write skip.'], a, b, c, texts(m))
print('ALL GOOD' if not bad else f'{bad} BAD'); sys.exit(bool(bad))
