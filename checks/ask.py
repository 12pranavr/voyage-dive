# A question under the notch that is answered by voice, and new words while something is being done. No microphone, no screen and no Claude: its lines are played from here.
# ask.py 2/6 runs the second of six parts.
import os, sys, time, contextlib, io, importlib.util, threading, collections, re
os.environ['JARVIS_DRY'] = '1'; os.environ['JARVIS_KEPT'] = __import__('tempfile').mkdtemp() + '/'; sys.dont_write_bytecode = True; group = sys.argv[1:] or ['1', '2', '3', '4', '5', '6', '9']; sys.argv = ['x']; B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, B); os.chdir(os.path.dirname(B))
spec = importlib.util.spec_from_file_location('jarvis', 'jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j); d = j.d; bad = 0
def forbidden(*a, **k): raise RuntimeError('THE TEST TOUCHED THE REAL SCREEN')
d.hands.ask = d.stage.ask = d.hands.connect = forbidden; d.page = lambda *c: None; j.settle = lambda *a: time.sleep(.1); lines = j.lines
shows, logs, spoken, did, broken, prompts, cuts, events = [], [], [], [], [], [], [], collections.deque()
def draw(c): j.front.card = j.clock() if c['a'] == 'card' else 0 if c['a'] == 'clear' and c.get('what', 'all') in ('all', 'card') else j.front.card; shows.append((j.clock(), c))
j.draw = draw; j.log = lambda *a: logs.append(str(a[1])); j.files = lambda words, most=12: []; j.locked = lambda: False; j.speak = lambda w: spoken.append(w); d.hands.cut = lambda: (setattr(d.hands, 'shut', True), cuts.append(j.clock()))
class View:
    def __init__(self, eyes, forward=False): self.s, self.file, self.open, self.behind = {'name': 'Milanote', 'items': []}, None, [], False
    def text(self, most=0): return 'IN FRONT: Milanote'
j.View = View
class Claude:
    """Plays the lines that are next in the script, 0.3 s after it was asked."""
    signed = web = True; trouble = part = apps = ''; cost = asked = n = 0; told = set()
    def __init__(self): self.lines, self.past, self.script = collections.deque(), collections.deque(maxlen=6), collections.deque()
    def ask(self, words, picture=None, stay=False):
        self.n += 1; prompts.append(words); n, rows = self.n, self.script.popleft() if self.script else ['skip']
        def play():
            time.sleep(self.wait)
            for r in rows: self.lines.append((n, r))
            self.lines.append((n, None))
        threading.Thread(target=play, daemon=True).start(); return n
    def hush(self): self.lines.clear()
    def rest(self): pass
    def check(self): return True
    wait = .3
J = j.Jarvis(); J.mind = M = Claude(); J.eyes.words = []; J.eyes.now = {'app': 'Milanote', 'name': 'Milanote', 'title': 'Board', 'url': '', 'bundle': '', 'items': [], 'window': [0, 0, 1400, 900], 'at': 0, 'behind': False}
questions, reply, slow = {}, [None], [.3]
def busy(t):
    end = time.time() + t
    while time.time() < end:
        if d.hands.shut: raise d.Stop('stopped')
        time.sleep(.01)
def goes(said, behind=False, awake=0):
    J.awake = j.clock() + awake; J.eyes.now['behind'] = behind; J.thought = (None, None); p = J.think_about(said, False); J.eyes.now['behind'] = False; return p.code if p else None
moved, still = [False], [0]; j.pointer = lambda: (int(min(time.time(), still[0]) * 20), 5)
def carry(verb, rest, v, job):
    """One step of Claude. It takes a moment, and it may have to ask."""
    if rest == 'Mouse' and moved[0]: moved[0] = False; raise d.Trouble('STOPPED', 'the owner moved the mouse')
    if rest in questions:
        reply[0] = None; events.append({'ev': 'question', 'words': questions[rest].get('words', 'Send it to Rohan 101?'), **{k: x for k, x in questions[rest].items() if k != 'words'}})
        while reply[0] is None: busy(.02)
        if not reply[0]: raise d.Trouble('STOPPED', 'the owner said no to: Send it to Rohan 101?')
    try: busy(slow[0])
    except d.Stop: broken.append(rest); raise
    did.append(rest); return f'{verb} {rest}'
def act(p):
    if p.code in ('claude', 'close Jarvis?', 'close Jarvis', 'stay'): return p.do()
    busy(.1); did.append(p.code); print(p.code)
J.carry, J.hand.act = carry, act; now = [100.0]
def spin(t, until=lambda: False):
    end = time.time() + t
    while time.time() < end and not until():
        while events: J.hush(events.popleft())
        while J.hand.done: J.finished(J.hand.done.popleft())
        J.write(); J.think(); time.sleep(.015)
def say(text, after=0, gap=.13):
    """Word by word, the way the ears report it, with a final one a little after the voice has ended."""
    a = now[0]; J.event({'ev': 'voice', 'on': True, 't': j.clock()}); w = text.split()
    for n in range(1, len(w) + 1): now[0] += gap; J.event({'ev': 'words', 'text': ' '.join(w[:n]), 'final': False, 'from': a, 'to': now[0], 't': j.clock()}); spin(gap)
    J.event({'ev': 'voice', 'on': False, 't': j.clock()}); spin(.15); J.event({'ev': 'words', 'text': text, 'final': True, 'from': a, 'to': now[0], 't': j.clock()}); now[0] += 1; spin(after)
def answer(yes, by='voice'): spin(.35); reply[0] = yes; J.hush({'ev': 'answered', 'yes': yes, 'by': by})     # Voyage Advance has decided
def signs(): return [c['text'] + (' | ' + c['more'] if c.get('more') else '') for _, c in shows if c['a'] == 'jarvis']
def check(name, **want):
    """`did`: these steps, in this order. `says`: spoken. `sign`: one of the signs. `last`: the newest sign. `log`, `prompt`: in the newest one. `never`: not in the newest prompt. `true`: anything else."""
    global bad
    got = {'did': did == want.get('did', did), 'says': spoken == want.get('says', spoken), 'sign': all(any(x.lower() in g.lower() for g in signs()) for x in want.get('sign', [])), 'last': want.get('last', '').lower() in (signs() or [''])[-1].lower(),
           'log': want.get('log', '') in (logs or [''])[-1], 'prompt': all(x in (prompts or [''])[-1] for x in want.get('prompt', [])), 'never': not any(x in (prompts or [''])[-1] for x in want.get('never', [])), 'true': want.get('true', True)}
    ok = all(got.values()); bad += not ok; print('ok ' if ok else 'BAD', name, '' if ok else f'WRONG: {[k for k, x in got.items() if not x]} did {did} said {spoken} signs {signs()[-6:]} logs {logs[-3:]} prompt {(prompts or [""])[-1][:400]!r}', flush=True)
def rest():
    J.room.seen.clear(); J.room.known = False; J.missed, J.guest, J.hellos, J.unanswered, J.eyes.now['behind'] = (-99, ''), '', 0, [0, 0], False; J.hand.stop(); reply[0] = False; spin(.4); J.awake = J.near = J.hold = J.other = J.shy = J.echo = J.crowd = J.asks = J.tidy = 0; J.worked = -9; J.lately.clear(); J.last = J.hey = -999; J.always = True; J.skips.clear(); J.offer = []; J.asking = J.left = None; J.done(); questions.clear(); slow[0] = .3; M.wait = .3; M.script.clear(); M.lines.clear(); spin(.1); j.front.card = 0
    for x in (shows, logs, spoken, did, broken, prompts, cuts): x.clear()
    J.typing = J.wants = J.esc = J.stepped = J.held = J.let = J.off = 0; J.taste = {}
def ask(*rows, **q): questions['Send'] = {'voice': True, 'say': '', **q}; M.script.append(list(rows) or ['click Send', 'click Next']); say('Jarvis send it to Rohan'); spin(4, lambda: J.asking)     # a wish that leads to a question
door = os.environ.get('CHECKS_WAIT')
if door:     # many parts start at once: nobody speaks before all of them have loaded
    folder, n = door.rsplit(':', 1); open(f'{folder}/ready.{os.getpid()}', 'w').close(); end = time.time() + 15
    while time.time() < end and sum(f.startswith('ready.') for f in os.listdir(folder)) < int(n): time.sleep(.1)
    time.sleep(1)
acts, ran, clips, asked, real = [], [], [], [], (d.act, d.use, d.scan, d.find, j.subprocess, j.clipboard, j.files, d.hands.ask, j.glance, j.DRY, j.PICTURES)
MINE = [('MoonCar_full_v4_FINAL.mp4', 'video', 195e6, .1), ('Moonsday_Porsche_footage', 'folder', 0, 1), ('salary_list.xlsx', 'document', 2e5, 3), ('Setup.command', 'other', 200, 3), ('teaser.mov', 'video', 2e6, 9)]
class V:     # a window with a picture of 1400 x 900 dots, half as large as the screen's points say
    file, open, behind, cursor, k, area = 'x.jpg', [], False, '', .5, (100, 50, 2800, 1800); s = {'name': 'Google Chrome', 'title': 'Watch', 'url': '', 'items': [{'n': 1, 'role': 'button', 'label': 'Play', 'rect': [10, 10, 80, 30]}]}
    def thing(self, n): return self.s['items'][0]
    def back(self, x, y): return self.area[0] + x / self.k, self.area[1] + y / self.k
    def around(self, r): return []
def files_ready(items=()):
    """The real steps, with a made-up Mac below them."""
    for x in (acts, ran, clips, asked): x.clear()
    j.DRY = False; J.files = {}; J.hunts.clear(); J.owner.clear(); d.act = lambda line, *a: acts.append(line); d.use = lambda v, i, *a: acts.append(f'{v} {i["label"]}'); d.find = lambda name, **k: {'label': name}
    d.scan = lambda *a, **k: {'app': 'x', 'title': 'x', 'items': [{'label': x, 'rect': [0, 0, 9, 9]} for x in items]}; j.clipboard = lambda kind, *p: clips.append((kind, *[os.path.basename(x) for x in p])); j.app = lambda n: (('Photoshop', '/Applications/Photoshop.app'), 1) if 'hotoshop' in n else (None, 0)
    j.subprocess = type('No', (), {'run': staticmethod(lambda a, **k: ran.append(a) or type('R', (), {'stdout': b'', 'returncode': 0})())}); j.files = lambda words, most=12: [{'path': '/Users/me/Downloads/' + n, 'name': n, 'kind': k, 'size': z, 'age': a} for n, k, z, a in MINE]
def files_over(): d.act, d.use, d.scan, d.find, j.subprocess, j.clipboard, j.files, d.hands.ask, j.glance, j.DRY, j.PICTURES = real; j.app = the_app; J.files = {}; J.owner.clear()
the_app = j.app
def does(verb, rest, said=''):
    """One step of Claude, done by the real function. What went wrong, or what it asked, comes back as text."""
    J.owner.clear(); J.owner.append(said); job = {}
    try: return j.Jarvis.carry(J, verb, rest, V(), job), job
    except j.Ask as a: asked.append(a); return 'ASKS ' + str(a), job
    except d.Stop as t: return 'NO ' + str(t), job
def hears_too(*kinds):     # these programs have the microphone open as well, until the next rest()
    J.room.known = True
    for k in kinds: J.room.seen[k] = j.clock() + 60
def tap(t=.12): J.told({'ev': 'talk', 'on': True}); spin(t); J.told({'ev': 'talk', 'on': False, 'held': t}); spin(.1)     # Control and Space, for t seconds
def typed(text, after=1): J.told({'ev': 'jarvis', 'what': 'typed', 'text': text}); spin(after)     # what the page tells after Return in the field
def really(*verbs):
    """These verbs are done and not only noted, until J.carry = carry."""
    def does(verb, rest_, v, job):
        if verb not in verbs: return carry(verb, rest_, v, job)
        j.DRY = False
        try: return j.Jarvis.carry(J, verb, rest_, v, job)
        finally: j.DRY = True
    J.carry = does
def drawn(a='style'): return ([c for _, c in shows if c['a'] == a] or [{}])[-1]     # the last command of this kind to the page
def field(): return [c['on'] for _, c in shows if c['a'] == 'type']     # opened, closed
def steps(run, typing=lambda: False):
    """The real way of a step from here to the hands, with a made-up screen and made-up hands: what went out, in this order. typing: whether somebody still writes in the field."""
    out, keep = [], (d.page, d.hands.ask, j.draw); d.page = lambda *c: out.extend(x['a'] for x in c)
    j.draw = lambda c: (draw(c), out.append(c['a']) if c['a'] == 'type' else None, typing() if c['a'] == 'type' and not c['on'] else None)[2]; d.hands.ask = lambda **q: (out.append(q.get('step', q['op'])), {'did': 'x'})[1]
    try: run()
    except d.Stop as t: out.append(str(t))
    finally: d.page, d.hands.ask, j.draw = keep
    return out
if '/' in group[0]: import parts; exec(parts.part(open(B + '/ask.py').read(), group[0])); group = []
if '1' in group:     # yes and no
    ask(); check('it says how to answer', last='Say yes or no', did=[]); say('yes'); check('the yes is shown', last='yes', says=[]); answer(True); check('understood', says=['understood'], sign=['Understood']); spin(1.5); check('and it goes on', did=['Send', 'Next'], says=['understood']); rest()
    ask(); say('yes'); answer(True); say('Understood.', after=1.5); check('its own voice is no wish', did=['Send', 'Next'], true=len(prompts) == 1); rest()
    ask(say='yes, send it'); check('beside another talk it says what to say', last='Say “yes, send it”'); say('yes send it'); answer(True); spin(1); check('yes, send it', did=['Send', 'Next'], says=['understood']); rest()
    ask(); say('no'); answer(False); spin(1); check('no', did=[], says=['okay'], log='they said no', sign=['Okay, I leave it'], true=not J.hand.busy()); rest()
    ask(); M.script.append(['type - hello']); say('no change the last word to hello'); answer(False); spin(2.5); check('no, and what to do instead', did=['- hello'], says=['okay'], prompt=['change the last word to hello', 'they said no to the last step'], never=['in the middle']); rest()
    ask(); say('so I told him we will do it tomorrow', after=1.6); check('other talk is no answer', did=[], says=[], last='Say yes or no', true=J.hand.busy() and bool(J.asking)); say('yes'); answer(True); spin(1.2); check('and the yes still counts after it', did=['Send', 'Next']); rest()
    ask(); M.script.append(['say Vikram then']); say('send it to Vikram', after=1.6); check('somebody else is no yes, it changes the wish', did=[], says=[], prompt=['send it to Vikram', 'in place of an answer to "Send it to Rohan 101?"', 'change it and offer it again']); rest()
if '2' in group:     # what takes the place of a question, and what needs a click
    ask(); say('open notes', after=1.5); check('a clear command replaces the question', did=['open Notes'], true=not J.asking or not J.hand.busy()); rest()
    ask(); M.script.append(['drag picture']); say('Jarvis move the picture to the left', after=2.5); check('a named wish replaces it', did=['picture'], prompt=['move the picture to the left', 'in place of an answer'], never=['in the middle']); rest()
    ask(voice=False, words='Pay now?'); check('money needs a click', last='Click Yes or No'); say('yes', after=.4); check('a spoken yes is not enough there', did=[], says=[], sign=['needs your click'], true=J.hand.busy()); reply[0] = True; J.hush({'ev': 'answered', 'yes': True, 'by': 'click'}); spin(1.2); check('the click is', did=['Send', 'Next'], says=[]); rest()
    questions['Send'] = {}; M.script.append(['click Send', 'click Next']); say('Jarvis send it to Rohan'); spin(4, lambda: J.asking); check('the Voyage Advance of before', last='Click Yes or No'); say('no', after=.8); check('no by voice there', did=[], true=not J.hand.busy()); rest()
    ask(); say('stop', after=1); check('stop', did=[], true=not J.hand.busy() and not J.asking); rest()
    J.event({'ev': 'words', 'text': 'x', 'final': True, 'from': 41, 'to': 42.5, 't': 0}); b = J.beside(); J.other = j.clock() + 9; c = J.beside(); J.event({'ev': 'ears', 'on': True, 'rate': 48000}); check('what goes along with a step', true=b == {'heard': 42.5, 'strict': False} and c['strict'] and J.beside()['heard'] == -1); rest()
if '3' in group:     # new words while something is being done
    slow[0] = .5; M.script.append([f'drag {n}' for n in range(6)]); say('Jarvis arrange all the images'); spin(.9); M.script.append(['drag rest']); say('the others too', after=3.6)
    check('added words go along with the work', did=['0', '1', '2', '3', '4', '5', 'rest'], prompt=['Meanwhile they said, without your name: "the others too"', '"arrange all the images" is done'], never=['Just before'], true=any('👂 the others too' in c.get('small', '') for _, c in shows)); check('and no step is broken off', true=not broken and not cuts); rest()
    slow[0] = .5; M.script.append([f'drag {n}' for n in range(6)]); say('Jarvis arrange all the images'); spin(.6); say('scroll down', after=3.2); check('a small command in between', true='scroll down 12' in did[1:5] and did[-1:] == ['5'] and len(prompts) == 1); rest()
    slow[0] = .8; M.script.append([f'drag {n}' for n in range(9)]); say('Jarvis arrange all the images'); spin(1.6); M.script.append(['drag left']); say('no not there on the left side', after=2.6); check('words that turn it round end it at once', prompt=['no not there on the left side', 'arrange all the images', 'in the middle of it', 'drag 0'], true=did[-1:] == ['left'] and len(did) < 7); rest()
    slow[0] = .8; M.script.append([f'drag {n}' for n in range(9)]); say('Jarvis arrange all the images'); spin(1); say('wait wait', after=1); n = len(did); spin(1); check('wait means stop while it works', true=not J.hand.busy() and len(did) == n < 5); rest()
    j.STUCK = 1.2; slow[0] = 9; M.script.append(['drag big']); say('Jarvis arrange all the images'); spin(.8); slow[0] = .3; M.script.append(['drag rest']); say('also arrange the remaining ones', after=3); j.STUCK = 5; check('a step that hangs is ended', did=['rest'], prompt=['also arrange the remaining ones', 'in the middle of it'], true=broken == ['big'] and len(cuts) == 1); rest()
    moved[0] = True; still[0] = time.time() + 99; M.script.extend([['drag Mouse', 'drag never'], ['drag done']]); say('Jarvis arrange all the images'); still[0] = time.time() + 1; spin(4); check('the owner moves the mouse, it waits and goes on', did=['done'], sign=['You have the mouse'], prompt=['they moved the mouse themselves', 'Go on with "arrange all the images"']); rest()
    M.wait = 1.6; M.script.extend([['drag early'], ['drag all']]); say('Jarvis arrange the images'); spin(.6); say('and the notes on the board', after=4); check('the sentence went on', did=['all'], prompt=['arrange the images and the notes'], never=['Just before']); rest()
    M.wait = 1.6; M.script.extend([['drag early'], ['drag both']]); say('Jarvis arrange the images'); spin(.6); say('Jarvis arrange the notes', after=4); check('called again before it began', did=['both'], prompt=['arrange the notes', '"arrange the images" was not finished', 'in the middle of it', 'Done: nothing yet']); rest()
    slow[0] = .8; M.script.append([f'drag {n}' for n in range(9)]); say('Jarvis arrange all the images'); spin(2); say('stop', after=.8); n = len(did); M.script.append(['drag other']); say('Jarvis arrange the notes', after=2.2); check('stop stays stop', did=did[:n] + ['other'], prompt=['they stopped you'], never=['in the middle']); rest()
    clip, sent = [], []; keep = (j.subprocess, d.act, d.hands.version); j.subprocess = type('No', (), {'run': staticmethod(lambda a, **k: (clip.append(a[0]), type('R', (), {'stdout': '«class PNGf», 5' if a[0] == 'osascript' else b''}))[1])}); d.act = lambda line, *a: sent.append(line)
    d.hands.version = 5; lines('one\n\ntwo "2"'); new = list(sent); sent.clear(); d.hands.version = 4; lines('one\n\ntwo'); j.subprocess, d.act, d.hands.version = keep; check('several lines while a picture is on the clipboard', true=new == ['type "one"', 'key shift return', 'key shift return', 'type "two \\"2\\""'] and sent == ['type "one two"'] and 'pbcopy' not in clip); rest()
if '4' in group:     # who a sentence is for, when nobody says the name
    for said in ('can you screenshot only the video', 'I need to mail that to Rohan', "what's going on during that creative review", 'definitely need more time for that can you move the crit to tomorrow', 'what should I prioritise right now', 'overlay this on top of the elevation map', 'go crazy rotate across different axes', 'order them all online and start my morning playlist', 'take a screenshot of this chart and attach it in an email to Leah let her know I am super down', 'yo man this headline is too small for me can you fix that', 'now I need to bring the moonsday folder footage which I made for Porsche here', 'so see the thing is I have this page here and it should have the pictures on the left side and the text on the right side can you arrange it like that', 'why is this not playing', 'could you open up her email', 'fix this chrome profile', 'arrange this neatly', 'from now on call Rohan 101 just Rohan', 'text Rohan that I come later', 'write to Rohan that I come later'): g = goes(said); check('for it: ' + said[:60], true=g == 'claude' or print('   got', g, J.why))
    rest()
    for said in ('yaar wo camera wala video chala do', 'gaana chala do', 'isko band karo', 'thoda bada karo ye', 'bhai Rohan ko message bhejo ki main nikal raha hoon', 'wo wala kholo', 'awaaz kam karo', 'mera wala board dikhao'): g = goes(said); check('half Hindi: ' + said, true=g == 'claude' or print('   got', g, J.why))
    rest()
    for said in ('kal shoot hai yaar', 'khana khaya kya', 'chai pi li maine', 'yeah so I told him we will do it tomorrow', 'did you have lunch today', 'how are you man', 'he said he will come at five', 'okay okay nice', 'hello Priya how are you', 'we are at the office now'): g = goes(said); check('not for it: ' + said, true=g is None or print('   got', g))
    for said in ('the others too', 'bigger', 'no the blue one', 'and the same for the second', 'why did you do that', 'no', 'not like that man'): g = goes(said, awake=30); check('right after it did something: ' + said, true=g == 'claude' or print('   got', g, J.why))
    for said in ('okay', 'nice man', 'wow that is really good', 'yeah'): g = goes(said, awake=30); check('only a remark: ' + said, true=g is None or print('   got', g))
    J.awake = 0; J.last = -999; was = J.eyes.now; J.eyes.now = {**was, 'name': 'Finder', 'title': 'Downloads', 'url': '', 'items': []}; J.unanswered = [0, 0]; say('tell Rahul we shoot on Monday', after=2.2); check('tell somebody: a small question', true=[r[0] for r in J.offer] == ['Yes, tell Rahul', 'No'] and not did, sign=['Shall I tell Rahul?'])
    M.script.append(['drag told']); say('yes', after=2); check('and a yes does it', did=['told'], prompt=['tell Rahul we shoot on Monday']); J.eyes.now = was; rest()
    J.awake = 0; J.last = -999; J.unanswered = [0, 0]; was = J.eyes.now; J.eyes.now = {**was, 'name': 'Finder', 'title': 'Downloads', 'url': '', 'items': []}; say('ask my brother if he is coming', after=2.2); shown_ = bool(J.offer); say('no', after=1); check('and a no leaves it', true=shown_ and not J.offer and did in ([], ['choice']) and not prompts); J.awake = 0; J.unanswered = [2, j.clock()]; check('nobody answered twice: it stops asking', true=J.think_about('tell Rahul we shoot on Monday', False) is None); J.unanswered = [0, 0]
    J.eyes.now = {**was, 'name': 'WhatsApp', 'title': 'WhatsApp', 'items': []}; check('tell him, with a chat in front', true=all(goes(x) == 'claude' for x in ('tell him I am leaving now ten minutes', 'ask her if she wants to come', 'let them know that I am late')))
    J.eyes.now = {**was, 'name': 'Finder', 'title': 'x', 'items': [{'n': 1, 'role': 'text', 'label': 'Rahul Menon, invoice', 'rect': [0, 0, 9, 9]}]}; check('tell a name that stands on the screen', true=goes('tell Rahul the invoice is fine') == 'claude'); J.eyes.now = was; rest()
    J.asks = j.clock() + 30; check('yes, after it asked something', true=goes('yes', awake=30) == 'claude' and goes('okay', awake=30) == 'claude'); J.asks = 0
    check('the window of Claude in front', true=goes('what is the update man', behind=True) is None and goes('make it like the video', behind=True) == 'claude' and goes('open notes', behind=True) == 'open Notes'); rest()
    J.offer = [('Open x.com', j.Plan(j.does('first', lambda: did.append('first')))), ('No', j.Plan(j.does('second', lambda: did.append('second'))))]; J.awake = j.clock() + 30; a, b = J.think_about('yes', False), J.think_about('no', False); a.do(); b.do(); check('yes and no answer a question on a card', did=['first', 'second']); rest()
    say('Jarvis can you shut down', after=1); check('shut down asks first', true=[r[0] for r in J.offer] == ['Close Jarvis', 'No, stay'] and not J.off, sign=['Your turn']); say('no', after=.8); check('and no means it stays', true=not J.off and not J.hand.busy()); rest()
    J.told({'ev': 'jarvis', 'what': 'sleep'}); check('a click on the square asks before it closes', true=[r[0] for r in J.offer] == ['Close Jarvis', 'No, stay'] and not J.off, sign=['Close me?']); rest()
    M.script.append(['drag 0']); say('Jarvis arrange all the images', after=.1); spin(3, lambda: did and not J.hand.busy()); J.told({'ev': 'jarvis', 'what': 'sleep'}); check('right after a job it only means stop', true=not J.offer and not J.off, sign=['Okay']); rest()
    J.at_end = False; check('close yourself needs no question', true=J.think_about('close yourself', True).code == 'close Jarvis' and J.think_about('turn yourself off', True).code == 'close Jarvis'); J.at_end = True; check('close Jarvis is not the window in front', true=J.think_about('close', True).code == 'close Jarvis?'); J.at_end = False; rest()
    say('Jarvis in this window make the text nicer', after=1); check('the name first, then in, on or for', true=len(prompts) == 1); rest()
    say('Jarvis is not working at all today', after=1.4); say('I talked to Jarvis in the morning', after=1.4); check('talk about it', true=not prompts and not did); rest()
    M.script.append(['say Here']); say('Jarvis what is new', after=1.2); now[0] = 1.0; J.event({'ev': 'ears', 'on': True, 'rate': 48000}); M.script.append(['say Here']); say('Jarvis what is new', after=1.2); check('the same words again after the ears have started over', true=len(prompts) == 2); now[0] = 5000.0; rest()
    tuned = []; J.ears = type('E', (), {'ask': lambda s, **k: tuned.append(k) or {'on': True}})(); J.keys = type('K', (), {'s': True})()
    J.mute = J.calls = 0; J.event({'ev': 'voice', 'on': True, 't': j.clock() - 9}); J.event({'ev': 'voice', 'on': False, 't': j.clock()}); J.check(); J.check(); a = [k['op'] for k in tuned]; J.event({'ev': 'voice', 'on': True, 't': j.clock() - 9}); J.event({'ev': 'voice', 'on': False, 't': j.clock()}); J.check(); b = [k['op'] for k in tuned]
    check('a voice and no word: the ears start over, and not again at once', true=a.count('tune') == 1 and b.count('tune') == 1); J.event({'ev': 'words', 'text': 'hello there', 'final': True, 'from': now[0], 'to': now[0] + 1, 't': j.clock()}); check('words arrive again', true=J.mute == J.calls == 0); J.ears = J.keys = None; rest()
    say('this page is about the new camera', after=1.4); check('heard words are to be seen, also when they are not for it', sign=['this page is about'], did=[], true=not prompts); M.script.append(['say Here']); say('can you tell me more', after=1.2); check('and help with the next wish', prompt=['A moment before they said, maybe not to you: "this page is about the new camera"']); rest()
if '5' in group:     # files, pictures and waiting, and what Claude is told about the app in front
    files_ready(); r, job = does('files', 'mooncar final'); check('looks for files', true='F1 MoonCar_full_v4_FINAL.mp4 | video 195 MB, today' in job['news'][0] and 'F2 Moonsday_Porsche_footage | folder' in job['news'][0]); a = [does('open', 'F1')[0], does('open', 'F1 in Photoshop')[0], does('show', 'F1')[0], does('show', 'F2')[0], does('copy', 'F1 F5')[0]]
    check('opens, shows and copies them', true=ran == [['open', '/Users/me/Downloads/MoonCar_full_v4_FINAL.mp4'], ['open', '-a', '/Applications/Photoshop.app', '/Users/me/Downloads/MoonCar_full_v4_FINAL.mp4'], ['open', '-R', '/Users/me/Downloads/MoonCar_full_v4_FINAL.mp4'], ['open', '/Users/me/Downloads/Moonsday_Porsche_footage']] and clips == [('files', 'MoonCar_full_v4_FINAL.mp4', 'teaser.mov')] or print('   got', ran, clips, a))
    ran.clear(); a = does('open', 'F4')[0]; check('a file that would start something is only shown', true=ran == [['open', '-R', '/Users/me/Downloads/Setup.command']] and 'because' in a or print('   got', ran, a)); check('a number that does not exist', true='no file has that number' in does('open', 'F9')[0]); files_over(); rest()
    files_ready(); does('files', 'mooncar final'); a = does('attach', 'F1', 'mail the final moon car video to Rahul')[0]; check('puts in the file they spoke of', true=clips == [('files', 'MoonCar_full_v4_FINAL.mp4')] and acts == ['menu "Edit" "Paste"'] and not asked or print('   got', a, clips, acts))
    clips.clear(); acts.clear(); a = does('attach', 'F3', 'mail it to Rahul')[0]; check('asks before it puts in one they never spoke of', true=a.startswith('ASKS') and 'salary_list' in a and not clips and not acts and [r[0] for r in asked[0].rows] == ['Yes, put it in', 'No'] or print('   got', a, clips, acts)); files_over(); rest()
    files_ready(('Recents', 'Downloads', 'Cancel', 'Open')); does('files', 'mooncar final'); a = does('attach', 'F1', 'import the moon car video')[0]; check('a dialog that asks for a file', true=acts == ['key cmd shift g', 'type "/Users/me/Downloads/MoonCar_full_v4_FINAL.mp4"', 'key return', 'click Open'] and not clips or print('   got', a, acts, clips)); files_over(); rest()
    import tempfile, numpy, cv2; files_ready(); j.PICTURES = tempfile.mkdtemp(); f = j.PICTURES + '/raw.jpg'; cv2.imwrite(f, numpy.zeros((40, 60, 3), 'u1')); q = []; d.hands.ask = lambda **k: q.append(k) or {'file': f}; a = does('shot', '30,40 480,293 the video')[0]; made = [x for x in os.listdir(j.PICTURES) if x.startswith('Screenshot')]
    check('a picture of only the video', true=q == [{'op': 'see', 'scale': 2, 'area': [160.0, 130.0, 900.0, 506.0]}] and len(made) == 1 and clips == [('picture', made[0])] and 'F1' in a or print('   got', a, q, made, clips)); clips.clear(); a = does('attach', 'F1', 'and send that to him')[0]; check('and it can be attached without a question', true=not asked and clips[0][1] == made[0] or print('   got', a, clips)); files_over(); rest()
    files_ready(); seen_ = [0]; numpy_ = __import__('numpy'); still_ = numpy_.zeros((60, 96), 'i2'); j.glance = lambda: (still_, 'x', 'x', 1); t = j.clock(); a, job = does('wait', '20'); early = j.clock() - t; check('waiting ends when nothing moves any more', true=4 < early < 8 and 'until nothing moved' in a or print('   got', a, early))
    def busy_(): seen_[0] += 40; m = still_.copy(); m[:4, :9] = seen_[0] % 200; return m, 'x', 'x', 1
    j.glance = busy_; t = j.clock(); a = does('wait', '6')[0]; check('and not while something moves', true=5.8 < j.clock() - t < 6.6 and a == 'waited 6 s' or print('   got', a, j.clock() - t)); one_ = still_.copy(); one_[3, 3] = 90; check('a cursor that blinks is no movement', true=not j.moved((still_, 'x', 'x', 1), (one_, 'x', 'x', 1)) and j.moved((still_, 'x', 'x', 1), (still_, 'x', 'x', 2)))
    job = {'off': 'stopped'}; J.owner.clear()
    try: j.Jarvis.carry(J, 'wait', '20', V(), job); a = 'waited'
    except d.Stop as t: a = str(t)
    check('stop ends the waiting', true=a == 'stopped'); files_over(); rest()
    files_ready(); J.carry = lambda verb, rest_, v, job: j.Jarvis.carry(J, verb, rest_, v, job) if verb in ('files', 'open') else carry(verb, rest_, v, job); M.script.extend([['files mooncar final', 'look'], ['open F1']]); say('Jarvis open the moon car thing', after=3); check('the answer about files comes without a new picture', true=len(prompts) == 2 and 'Files for "mooncar final"' in prompts[1] and 'IN FRONT' not in prompts[1] and ran and ran[-1][-1].endswith('FINAL.mp4') or print('   got', prompts, ran)); J.carry = carry; files_over(); rest()
    files_ready(); at = []; j.files = lambda words, most=12: at.append(j.clock()) or []; say('Jarvis open the final moon car video that I made', gap=.3); ended = j.clock(); spin(2); check('it looks for the file while they still speak', true=bool(at) and at[0] < ended - .3 or print('   got', [round(x - ended, 2) for x in at])); files_over(); rest()
    J.eyes.menus.all = {'Keynote': {'version': '', 'tree': {'Insert': [['Chart', []], ['Table', []]]}, 'grey': []}}; v = V(); v.s = {**V.s, 'name': 'Keynote'}; M.told = set(); a, b = j.Jarvis.guide(J, v), j.Jarvis.guide(J, v); M.told = set(); c = j.Jarvis.guide(J, v); check('the commands of an app are told once in every talk', true='Chart' in a and 'Table' in a and not b and c == a or print('   got', repr(a), repr(b))); J.eyes.menus.all = {}; rest()
    opened = []; keep = (J.open_ears, J.mine, J.eyes.open); J.open_ears = lambda: opened.append('ears'); J.mine = type('W', (), {'drop': lambda s: opened.append('closed'), 's': None, 'rest': b''})(); J.present(True); a = (list(opened), J.eyes.open); J.present(True); J.present(False); check('it rests while the Mac is locked, and is there again after that', true=a == (['closed'], False) and opened == ['closed', 'ears'] and J.eyes.open is True or print('   got', a, opened))
    J.off = j.clock(); opened.clear(); J.present(True); J.present(False); check('closed by its owner, it stays closed', true=opened == [] or print('   got', opened)); J.off = 0; J.open_ears, J.mine, J.eyes.open = keep; rest()
    check('names that nobody may see in a list', true=all(j.SECRET.search(x) for x in ('passwords.txt', 'login.keychain-db', '.env', 'id_rsa', 'server.pem', 'recovery key.pdf')) and not any(j.SECRET.search(x) for x in ('Keynote deck.key', 'MoonCar_full_v4_FINAL.mp4', 'environment.mov'))); check('what is a wish for a file', true=[bool(j.aims(x)) for x in ('open the final moon car video', 'my latest video', 'attach the invoice pdf')] == [True] * 3 and not j.FILEY.search('make it bigger') or print('   got', [j.aims(x) for x in ('open the final moon car video', 'my latest video', 'attach the invoice pdf', 'make it bigger')])); rest()
if '6' in group:     # hello, "are you listening", what it left alone although it was meant, and who else listens
    say('hello', after=1); check('a hello is answered at once, without the name', sign=['Hi! 👋'], did=[], says=[], true=not prompts and J.awake > j.clock() + 15); J.eyes.now['behind'] = False; M.script.append(['click Board']); say('the board with the car', after=1.5); check('and after it no name is needed', did=['Board'], prompt=['the board with the car']); rest()
    J.eyes.now['behind'] = True; J.room.known = True; say('hello', after=1); check('also with the window of Claude in front', sign=['Hi! 👋'], true=not prompts); rest()
    say('Jarvis are you there', after=1); check('called and asked whether it is there', sign=['Yes, I hear you'], says=['here'], true=not prompts); say('I am here', after=1.2); check('its own voice is no wish', true=not prompts and len(spoken) == 1); rest()
    say('Hello Jarvis', after=.6); check('hello with its name', sign=['Hi! 👋']); rest()
    say('can you hear me now', after=1); check('can you hear me', sign=['Yes, I hear you'], says=[], true=not prompts); rest()
    M.script.append(['tap Sound']); say('sound bar video', after=1.6); check('not sure: it asks', did=[], sign=['Was that for me?'], true=[r['rows'] for _, r in shows if r['a'] == 'card' and r.get('rows')] == [['Yes, that was for you', 'No']] or print('   got', shows[-3:])); say('yes', after=1.6); check('yes', did=['Sound'], prompt=['"sound bar video"', 'said yes when you asked']); rest()
    say('sound bar video', after=1.6); say('no', after=1); check('no', did=['choice'], true=not prompts and not J.offer); rest()
    M.script.append(['tap Sound']); say('sound bar video', after=1.6); say('Jarvis', after=3.2); check('called right after it: that was for it', did=['Sound'], prompt=['"sound bar video"']); rest()
    M.script.append(['tap Sound']); say('sound bar video', after=1.6); say('why are you not listening', after=2.2); check('a complaint: it does what it had left alone', did=['Sound'], prompt=['"sound bar video"']); rest()
    say('it is not listening to me', after=1); check('a complaint, and nothing was left alone', sign=['Sorry!'], true=not prompts and J.awake > j.clock() + 15); rest()
    for x in ('sound bar video', 'the green one there', 'panga panga song'): say(x, after=1.4); J.offer = []; j.front.card = 0
    check('nobody answers: after two times it is quiet', true=sum('Was that for me?' in l for l in logs) == 2 or print('   got', logs)); rest()
    say('yeah very nice man', after=1.4); say('he told me that yesterday', after=1.4); check('a remark and talk about others: no question', true=not any('asked' in l for l in logs) and not prompts); rest()
    say('whatsapp', after=1.4); check('only the name of an app', did=['open whatsapp']); rest()
    say('da vinci resolve', after=1.4); check('an app with two words', did=['open da vinci resolve']); say('notes', after=1); J.done(); rest()
    say('notes', after=1.4); check('an ordinary word alone is left alone', did=[], true=not prompts); rest()
    hears_too('dictation'); say('open notes', after=1.2); say('please send me the final video tomorrow', after=1.4); check('they dictate a text: nothing happens, and nothing is asked', did=[], true=not prompts and not logs); say('Jarvis open notes', after=1.2); check('its name still gets through', did=['open Notes']); rest()
    hears_too('call'); spin(.2); say('open notes', after=1.2); say('can you show me the board', after=1.4); check('on a call it waits for its name', did=[], sign=['You are on a call. Say “Jarvis” first'], true=not prompts); say('Jarvis open notes', after=1.2); check('called on a call', did=['open Notes']); say('scroll down', after=1.2); check('and right after that a clear command counts', did=['open Notes', 'scroll down 12']); rest()
    hears_too('claude'); J.eyes.now['behind'] = True; say('what is the update man', after=1.4); say('make a new video like that', after=0); check('a question while Claude listens', did=[], true=not any('update' in p for p in prompts)); spin(1); rest()
    J.room.known = True; J.eyes.now['behind'] = True; M.script.append(['say Two new messages']); say('what is new in the chat', after=1.6); check('the window of Claude is in front, but Claude cannot hear it', prompt=['"what is new in the chat"', 'the window of Claude is in front']); rest()
    b = J.beside()['strict']; hears_too('call'); c = J.beside()['strict']; check('beside a call a yes has to say what', true=not b and c); rest()
    keep = j.microphones; real_ = keep(); r = j.Room(); j.microphones = lambda: {'com.apple.CoreSpeech', 'com.electron.wispr-flow.helper', 'net.whatsapp.WhatsApp'}; r.start(); time.sleep(.3); check('which program is which', true=r.known and r.has('dictation') and r.has('call') and not r.has('claude') and not r.has('recording') and (real_ is None or isinstance(real_, set)) or print('   got', r.seen, real_)); j.microphones = lambda: None; time.sleep(2.6); check('and it notices when they are gone', true=not r.known and not r.has('dictation', 'call')); r.open = False; j.microphones = keep; rest()
if '9' in group:     # typing in place of speaking, how it looks, and how fast it goes
    tap(); check('a short tap opens the field', did=[], true=field() == [True] and bool(J.typing) and J.awake > j.clock() + 10); spin(.6); check('the sign over it stays big', true=shows[-1][1].get('a') == 'jarvis' and not shows[-1][1]['dot'] or shows[-1][1]); tap(); check('and the next one closes it', true=field() == [True, False] and not J.typing); rest()
    tap(.6); spin(1.2); check('held down it still means: speak', sign=['Speak. I listen while you hold the keys'], true=field() == []); rest()
    J.told({'ev': 'talk', 'on': True}); say('open notes', after=.2); J.told({'ev': 'talk', 'on': False, 'held': .9}); spin(1); check('held down and spoken', did=['open Notes'], true=field() == []); rest()
    J.told({'ev': 'talk', 'on': True}); J.event({'ev': 'words', 'text': 'open notes', 'final': False, 'from': now[0], 'to': now[0] + .3, 't': j.clock()}); J.told({'ev': 'talk', 'on': False, 'held': .3}); spin(1.5); now[0] += 2; check('short, but something was said', did=['open Notes'], true=field() == []); rest()
    keep = J.open_ears; J.open_ears = lambda: None; J.off = j.clock(); tap(); spin(.5); check('closed by its owner: a tap wakes it and does nothing else', true=not J.off and field() == [] and not J.typing); J.off = j.clock(); J.told({'ev': 'jarvis', 'what': 'typing', 'on': False}); check('the field that goes when it is closed does not wake it', true=bool(J.off)); J.open_ears = keep; rest()
    J.told({'ev': 'jarvis', 'what': 'type'}); check('the small keyboard in the sign opens it too', true=field() == [True]); rest()
    typed('open notes'); check('typed words are done at once, without the name', did=['open Notes'], says=[], true=not prompts); rest()
    M.script.append(['click Board']); typed('the one with the red car', after=1.6); check('and they go to Claude like words with its name', did=['Board'], prompt=['They said: "the one with the red car"']); rest()
    typed('hello', after=.3); check('a typed hello is answered, but not aloud', sign=['Hi! 👋'], says=[], did=[]); rest()
    slow[0] = .5; M.script.append([f'drag {n}' for n in range(6)]); say('Jarvis arrange all the images'); spin(.9); M.script.append(['drag rest']); typed('the others too', after=3.6); check('typed while it works, they go along with the work', did=['0', '1', '2', '3', '4', '5', 'rest'], prompt=['Meanwhile they said', '"the others too"'], true=not cuts); rest()
    J.offer = [(t, j.Plan(j.does('claude', lambda t=t: did.append(t)))) for t in ('Yes, put it in', 'No')]; J.awake = J.offered = j.clock() + 30; typed('yes'); a = list(did); did.clear(); J.offer = [(t, j.Plan(j.does('claude', lambda t=t: did.append(t)))) for t in ('Yes, put it in', 'No')]; typed('no'); check('yes and no answer its own questions', true=a == ['Yes, put it in'] and did == ['No'] or print('   got', a, did)); rest()
    ask(); typed('yes', .5); typed('ok send it', .5); check('a typed yes is no yes for sending', did=[], says=[], last='Say yes or no', true=J.hand.busy() and bool(J.asking) and reply[0] is None); say('yes'); answer(True); spin(1); check('the voice is', did=['Send', 'Next']); rest()
    ask(voice=False, words='Pay now?'); typed('yes please', .5); check('and not for paying', did=[], last='Click Yes or No', true=J.hand.busy() and reply[0] is None); typed('no', .5); check('a typed no leaves it', did=[], true=not J.hand.busy()); rest()
    ask(); M.script.append(['type - hello']); typed('no, change the last word to hello', 2.5); check('a typed change takes the place of the question', did=['- hello'], prompt=['change the last word to hello', 'in place of an answer']); rest()
    ask(); tap(); check('the field opens also while a question waits', true=field() == [True]); answer(True); check('and it goes before the hands do what was allowed', true=field() == [True, False]); rest()
    J.typing = j.clock(); end = time.time() + .5; out = steps(lambda: d.act('type "hello"'), lambda: time.time() < end); check('no step while somebody types: the keyboard is back first', true=out[-2:] == ['type', 'type "hello"'] and time.time() > end and out.count('type') > 3 and not J.typing or print('   got', out)); rest()
    J.typing = j.clock(); J.hand.job = {'off': 'stopped', 'p': j.Plan(None)}; out = steps(lambda: d.act('key return'), lambda: True); J.hand.job = None; check('stopped while it waited for the keyboard', true=out[-1] == 'stopped' and 'key return' not in out or print('   got', out)); rest()
    d.hands.pen.acquire(); t = threading.Thread(target=tap); t.start(); t.join(); a = field(); d.hands.pen.release(); spin(.1); check('the field waits until the step is over', true=a == [] and field() == [True] or print('   got', a, field())); rest()
    slow[0] = .5; M.script.append([f'drag {n}' for n in range(6)]); say('Jarvis arrange all the images'); spin(.8); tap(); J.hush({'ev': 'esc'}); spin(.3); check('Escape only closes the field', true=field() == [True, False] and J.hand.busy()); J.hush({'ev': 'esc'}); a = J.hand.job and J.hand.job.get('off'); spin(.5); J.hush({'ev': 'esc'}); check('the next one stops the work', true=not a and bool(cuts)); rest()
    told = J.style('background #0B1F3A, text #8EC5FF, size 20'); c = drawn(); check('colours and size, for the sign and the card', true=c['sign'] == c['card'] == ['#0B1F3A', '#8EC5FF'] and c['k'] == 1.25 and told.startswith('a new look') or print('   got', c, told)); J.style('size +4'); check('bigger by so much, and the colours stay', true=drawn()['k'] == 1.5 and drawn()['sign'] == ['#0B1F3A', '#8EC5FF']); J.style('normal'); c = drawn(); check('like before', true='sign' not in c and 'card' not in c and c['k'] == 1 and not J.taste or print('   got', c, J.taste)); rest()
    told = J.style('background #303030, text #444444'); c = drawn(); check('letters that cannot be read there become white, and Claude hears it', true=c['sign'] == c['card'] == ['#303030', '#FFFFFF'] and 'it is white' in told or print('   got', c, told)); J.style('normal'); J.style('background #ffe'); check('on a light background the letters turn black', true=drawn()['sign'] == ['#FFFFEE', '#000000'] or print('   got', drawn())); rest()
    J.style('text #1E3A8A'); c = drawn(); check('dark letters alone: the dark sign turns white, the card stays', true=c['sign'] == c['card'] == ['#FFFFFF', '#1E3A8A'] or print('   got', c)); J.style('text #8EC5FF'); c = drawn(); check('light letters alone: the white card turns dark', true=c['sign'] == c['card'] == [j.DARK, '#8EC5FF'] or print('   got', c)); rest()
    check('every colour can be read', true=all(j.contrast(*j.readable(t, back, text)) >= j.WEAK for back, text in ((j.DARK, j.WHITE), (j.WHITE, '#15110F')) for a in range(0, 256, 51) for b in range(0, 256, 51) for t in ({'text': f'#{a:02X}{b:02X}80'}, {'background': f'#{a:02X}80{b:02X}'}, {'background': f'#{a:02X}{a:02X}{a:02X}', 'text': f'#{b:02X}{b:02X}{b:02X}'})))
    J.style('text #8EC5FF, size 20'); check('kept for the next start', true=j.chosen() == {'text': '#8EC5FF', 'size': 20} and os.stat(j.LOOK).st_mode & 0o77 == 0 or print('   got', j.chosen())); shows.clear(); j.shown = 'x'; J.told({'ev': 'ready'}); check('a page that was loaded again gets the look back', true=drawn()['k'] == 1.25 and j.shown is None); open(j.LOOK, 'w').write('{broken'); check('a broken file is no harm', true=j.chosen() == {}); os.remove(j.LOOK); rest()
    try: J.style('purple please'); a = ''
    except d.Trouble as t: a = str(t)
    check('nothing to be found in it: Claude hears how it goes', true='style takes' in a and not J.taste); J.style('size 90'); check('not bigger than the screen can take', true=drawn()['k'] == 30 / 16); rest()
    really('style'); M.script.append(['style text #8EC5FF', 'say Like this']); say('Jarvis make your text light blue', after=1.8); check('Claude changes the look when asked', prompt=['make your text light blue'], sign=['Like this? 🎨'], true=any(c['a'] == 'style' for _, c in shows) and J.taste == {'text': '#8EC5FF'} or print('   got', J.taste)); J.carry = carry; rest()
    slow[0] = .5; M.script.append([f'drag {n}' for n in range(5)]); say('Jarvis arrange all the images'); spin(.8); say('slower, I cannot follow', after=2.6); check('slower, at once, and the work goes on', did=['0', '1', '2', '3', '4'], true=J.taste == {'pace': 'slow'} and drawn('pace')['v'] == 'slow' and len(prompts) == 1 and not cuts and any('🐢' in (c.get('small') or '') for _, c in shows) or print('   got', J.taste, len(prompts), cuts)); rest()
    typed('go faster', .2); a = dict(J.taste); typed('faster please', .2); b = dict(J.taste); typed('go faster', .2); c = dict(J.taste); typed('back to normal speed', .2); check('one step at a time, and back', did=[], sign=['Normal speed 🙂', 'Full speed 🚀'], true=(a, b, c, J.taste, j.chosen()) == ({'pace': 'fast'}, {'pace': 'fast'}, {'pace': 'fast'}, {}, {}) and not prompts or print('   got', a, b, c, J.taste)); rest()
    J.style('text #8EC5FF'); J.pace('slow'); a = J.pace(1); J.pace('slow'); check('the speed and the look do not touch each other', true=a == 'the speed is normal now' and j.chosen() == {'text': '#8EC5FF', 'pace': 'slow'}); J.style('normal'); check('also not on the way back', true=J.taste == {'pace': 'slow'}); shows.clear(); J.told({'ev': 'ready'}); check('a page that was loaded again knows the speed', true=drawn('pace').get('v') == 'slow'); rest()
    for t in ('make the video faster', 'do it quickly please'): M.script.append(['say Okay']); say('Jarvis ' + t, after=1.4); check(f'not its own speed: {t}', prompt=[f'"{t}"'], true=not J.taste); rest()
    say('go faster', after=1); check('said into the room, not to it', did=[], true=not J.taste); rest()
    really('pace'); M.script.append(['pace slow', 'say Slowly now']); say('Jarvis show me calmly how that works', after=1.8); check('Claude can choose it too', true=J.taste == {'pace': 'slow'} or print('   got', J.taste)); J.carry = carry; rest()
    J.taste = {'pace': 'slow'}; t = time.time(); out = steps(lambda: d.act('key return')); a = time.time() - t; J.taste = {}; t = time.time(); steps(lambda: d.act('key return')); check('slow: a moment to look before each step, else none', true=a > j.REST and time.time() - t < .1 and out[-1] == 'key return' or print('   got', a, time.time() - t, out)); rest()
    J.taste = {'pace': 'slow'}; J.hand.job = {'p': j.Plan(None)}; threading.Timer(.15, J.hand.job.update, [{'off': 'stopped'}]).start(); t = time.time(); out = steps(lambda: d.act('key return')); J.hand.job = None; check('stopped in that moment, the step is never sent', true=out[-1] == 'stopped' and 'key return' not in out and time.time() - t < .35 or print('   got', out)); rest()
    j.draw = lambda c: (draw(c), {'works': 1} if c['a'] == 'state' else None)[1]; J.last = j.clock(); say('clear that', after=.8); check('what was drawn goes, without Claude and without the name', did=[], true=drawn('clear') == {'a': 'clear', 'what': 'marks'} and not prompts); say('now remove the drawings please', after=.8); check('all the drawings', did=[], true=[c['what'] for _, c in shows if c['a'] == 'clear'] == ['marks'] * 2 and not prompts or print('   got', [c for _, c in shows if c['a'] == 'clear'])); j.draw = draw; rest()
    M.script.append(['say Which one?']); say('Jarvis clear that', after=1.4); check('nothing drawn there: then something else is meant', prompt=['"clear that"'], true=not drawn('clear').get('what') == 'marks' or print('   got', drawn('clear'))); rest()
print('ALL GOOD' if not bad else f'{bad} BAD', flush=True); os._exit(0)
