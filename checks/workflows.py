#!/usr/bin/python3 -B
"""Can they teach it a task, and does it do that when they call it? The voice, the mouse, the windows, the hands and Claude are made up, and so is every name. No microphone, no sound, no picture of the real screen, no click.
workflows.py                    all parts, at the same time
workflows.py telling            one of them
workflows.py real [FOLDER]      the real Claude learns a made-up task and does it, on drawn pages with invented names. About ten questions, so only when something of what it is told has changed. FOLDER: where the pages and all that it wrote go"""
import collections, json, os, re, sys, tempfile, threading, time, types
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True
where = tempfile.mkdtemp(prefix='wf'); os.makedirs(where + '/kept'); os.environ.update(JARVIS_DRY='', JARVIS_KEPT=where + '/kept/', JARVIS_CLIENTS=where + '/jarvis/')
sys.path.insert(0, W); import jarvis as j, workflows as w
from PIL import Image, ImageDraw
d = j.d; d.HOME = where + '/'; bad = right = 0; only = sys.argv[1:]
def forbidden(*a, **k): raise d.Stop('THE TEST TOUCHED THE REAL MAC')
d.subprocess = j.subprocess = types.SimpleNamespace(Popen=forbidden, run=forbidden, DEVNULL=-3, PIPE=-1); d.hands.connect = forbidden
def check(what, ok, more=''):
    global bad, right
    right += bool(ok); bad += not ok
    if not ok: print(f'BAD  {what}\n       {str(more)[:1100]}', flush=True)

# ---- a made-up Mac. Its clock runs six times as fast.
SW, SH = 1512, 982; FAST = 6; base, real = 5000., time.monotonic(); j.clock = d.clock = lambda: base + (time.monotonic() - real) * FAST
class Watch:
    def __getattr__(self, n): return getattr(time, n)
    def sleep(self, s): time.sleep(s / FAST)
j.time = Watch()
page, logs, prompts, flows, pressed, events, secrets = [], [], [], [], [], collections.deque(), []
j.SIGNS.draw = lambda *c, **k: page.extend((j.clock(), x) for x in c); d.page = lambda *c, **k: page.extend((j.clock(), x) for x in c); j.log = lambda *a: logs.append(' | '.join(str(x) for x in a[:2])); j.locked = lambda: False; j.speak = lambda w: None; j.bring = lambda s: None; j.files = lambda words, most=12: []; j.settle = lambda *a, **k: None; j.docked = lambda *a: []
RECT = [40, 60, 1400, 840]; ITEMS = [('button', 'Start a post', [300, 200, 200, 40]), ('button', 'Post', [900, 700, 90, 40]), ('field', 'What do you want to talk about?', [300, 300, 700, 200]), ('link', 'Home', [500, 80, 60, 30]), ('area', 'Everything', [40, 60, 1400, 840])]
world = {}; mouse = {'at': (5, 5), 1: -99, 2: -99, 3: -99, 10: -99}; tally = collections.Counter(); j.presses = lambda kind: tally[kind]; j.pointer = lambda: mouse['at']; j.since = lambda kind: j.clock() - mouse[kind]; j.idle = lambda: j.clock() - max(mouse[k] for k in (1, 2, 3, 10))
def ask(op='', wait=0, **q):
    if op == 'windows': return {'front': world['app'], 'screens': [[0, 0, SW, SH]], 'windows': [{'app': 'Voyage Stage', 'title': '', 'rect': [0, 0, SW, SH], 'pid': 9}] + [{'app': a, 'title': t, 'rect': r, 'pid': n} for n, (a, t, r) in enumerate([(world['app'], world['title'], RECT)] + world['others'])]}
    if op == 'see':
        if world['secret']: secrets.append(1); raise d.Trouble('FAILED', 'I do not look at this page: it holds passwords')
        time.sleep(.25 / FAST); a, k = q.get('area') or RECT, q['scale']; i = Image.new('RGB', (round(a[2] * k), round(a[3] * k)), (240, 240, 244)); ImageDraw.Draw(i).text((20, 20), world['title'], fill=0); f = where + '/see.jpg'; i.save(f, quality=86); return {'file': f, 'area': a, 'scale': k, 'front': world['app'], 'pointer': [0, 0]}
    if op == 'words': return {'app': world['app'], 'words': [world['title']]}
    if op == 'focus': return {'label': '', 'role': 'canvas'}
    if op == 'hello': return {'seen': True}
    raise d.Stop('not made up: ' + op)
d.hands.ask = ask; d.scan = lambda *a, **k: {'app': world['app'], 'title': world['title'], 'window': list(RECT), 'items': [{'n': n + 1, 'role': r, 'label': l, 'rect': b} for n, (r, l, b) in enumerate(world['items'])], 'url': world['url'], 'bundle': ''}

WRITTEN = 'NAME: Post a video on LinkedIn\nFOR: Posts the newest finished video on LinkedIn with a caption.\nSAY: post on LinkedIn | put the video on LinkedIn | post\nNEEDS: the video\nSTEP: Open LinkedIn in Chrome and click "Start a post".\nSTEP: Pick the newest finished video.\nSTEP: Write a caption: a first line that makes curious, then three short lines.\nSTEP: Click "Post". That puts it out for everybody.\nALWAYS: Three hashtags at the end.\nASK: none'
class Claude:
    signed = web = True; trouble = part = apps = ''; cost = n = good = turns = 0; version = 5; told = set(); pen, p = threading.Lock(), None; ai = True; slow = 1.2; mind = staticmethod(lambda words: ['skip']); pencil = staticmethod(lambda orders, words, pictures: WRITTEN)
    def __init__(self): self.lines, self.past, self.wrote, self.flow = collections.deque(), collections.deque(maxlen=6), [], None
    def ready(self, *a, **k): pass
    def ask(self, words, picture=None, stay=False, who='', folder=None, flow=None):
        self.n += 1; self.turns += 1; n = self.n; prompts.append(words)
        if flow and flow[0] != self.flow: self.flow = flow[0]; flows.append(flow[1])     # as Mind.post does it
        rows = self.mind(words)
        def play():
            time.sleep(self.slow / FAST)
            for r in rows: self.lines.append((n, r))
            self.lines.append((n, None))
        threading.Thread(target=play, daemon=True).start(); return n
    def once(self, orders, words, told=None, pictures=()):
        self.wrote.append((orders, words, [Image.open(p).convert('RGB') for p in pictures], [oct(os.stat(p).st_mode & 0o777) for p in pictures], list(pictures))); return self.pencil(orders, words, pictures)
    def hush(self): self.lines.clear()
    def writing(self, n): return ''
    def calm(self, n): return 0, True
    def again(self, n): return False
    def drop(self, ahead=True): self.turns, self.flow = 0, None
    def rest(self): pass
    def check(self): return True
def wakes(M):
    J = j.Jarvis(); J.mind = M; J.off = 0; J.eyes.allowed = True; J.eyes.words = []; J.eyes.story = lambda first: ''; J.eyes.forget = lambda: None; J.guide = lambda v: ''; J.brief = lambda who: ''; J.second = False; J.room.look = lambda *a: None; J.pupil.wire.ask = J.pupil.sight.ask = J.keeper.wire.ask = ask; J.PATIENCE = (0, .5, 1); J.pupil.start(); carry = J.carry
    def does(verb, rest, v, job):
        if verb not in ('click', 'type', 'open', 'key', 'show', 'tap', 'drag', 'attach'): return carry(verb, rest, v, job)
        pressed.append(f'{verb} {rest}'); job['took'] = 1; return f'{verb} {rest}'
    J.carry = does; J.hand.act = lambda p: p.do() if p.code in ('claude', 'card away', 'leave it', 'choice') else (pressed.append(p.code), print(p.code)); return J
sees = lambda: {**d.scan(), 'name': world['app'], 'at': j.clock(), 'behind': world['app'] == 'Claude'}
def fresh(**k):
    global J, M
    if 'J' in globals(): J.lesson = None; J.hand.stop(); J.vigils = []
    world.update(app='Google Chrome', title='Feed | LinkedIn', url='https://www.linkedin.example/feed', others=[], items=ITEMS, secret=False); world.update(k); M = Claude(); J = wakes(M); J.eyes.now = sees(); j.front.card, j.front.what, j.front.under = 0, None, None; mouse['at'] = (5, 5)
    for x in (page, logs, prompts, flows, pressed, secrets): x.clear()
at = [100.]
def spin(t, until=lambda: False):
    end = j.clock() + t
    while j.clock() < end and not until():
        J.eyes.now.update(sees())
        while events: J.told(events.popleft())
        while J.hand.done: J.finished(J.hand.done.popleft())
        J.write(); J.think(); J.goes_along(); time.sleep(.002)
    return until()
def say(text, after=2.6, gap=.2):
    """`|` is a pause in the middle of it."""
    a = at[0]; J.event({'ev': 'voice', 'on': True, 't': j.clock()}); done = []
    for word in text.split():
        if word == '|': at[0] += 1; spin(1); continue
        done.append(word); at[0] += gap; J.event({'ev': 'words', 'text': ' '.join(done), 'final': False, 'from': a, 'to': at[0], 't': j.clock()}); spin(gap)
    J.event({'ev': 'voice', 'on': False, 't': j.clock()}); spin(.2); J.event({'ev': 'words', 'text': ' '.join(done), 'final': True, 'from': a, 'to': at[0], 't': j.clock()}); at[0] += .5; spin(after)
def press(x, y, kind=1, to=None, hold=.12, after=1.4):
    mouse['at'] = (x, y); mouse[kind] = j.clock(); tally[kind] += 1; spin(hold)
    if to: mouse['at'] = to
    spin(hold); mouse[2] = j.clock(); spin(after)
def types(n=12):
    for _ in range(n): mouse[10] = j.clock(); spin(.12)
    spin(2)
def card(): return (j.front.what or {}).get('text', '') if j.front.card else ''
signs = lambda: [(c.get('text') or '', c.get('small') or '') for _, c in page if c['a'] == 'jarvis']
said = lambda s: any(s in a or s in b for a, b in signs())
rows = lambda: [t for _, _, t in J.lesson.rows] if J.lesson else []
def taught(name='Post a video on LinkedIn', **k): f = w.answered(WRITTEN, ''); f.name = name; [setattr(f, a, b) for a, b in k.items()]; return w.save(f)
def done(t=20): return spin(t, lambda: bool(w.names()) and 'From now on' in card())

# ---- the parts
def words():
    """What begins a lesson, what ends one, and what sounds like it and does not."""
    begins = lambda s: bool(j.TEACH.match(s)) and bool(j.CERTAIN.search(s))
    for s in ('I want to teach you how to post a video on LinkedIn', "I'll teach you a workflow", 'let me teach you something', 'can I teach you how to tweet on X', 'okay now I will teach you how we send an invoice', 'teach you a new workflow', 'learn this workflow', 'watch this workflow', 'record my steps for this workflow', 'new workflow', 'create a workflow for posting on LinkedIn',
              'I want to create a workflow called Monday mail', 'please add a new workflow to post on X', 'I want you to learn a new workflow', 'start a new workflow', 'I want to train you how to upload a reel', 'I will show you a workflow', 'one more workflow'): check(f'begins: {s}', begins(s))
    for s in ('let me show you how I post on LinkedIn', "I'll show you how to do it", 'watch me', 'watch how I do this', 'I want you to watch me', 'learn how I export a film', 'I will show you the steps', 'learn this', 'let me show you step by step'): check(f'begins behind its name: {s}', bool(j.TEACH.match(s)) and not begins(s))
    for s in ('teach me how to post on LinkedIn', 'I want to learn how to edit a video', 'can you teach me chess', 'show me how to make a title', 'let me show you how it looks', 'I want to teach you about our studio', 'learn about our client', 'record me', 'record the screen', 'record a video', 'watch this video', 'watch the video with me', 'create a workflow in Notion for my team', 'make a workflow diagram', 'make a doodle of my workflow',
              'build a ComfyUI workflow for this', 'I taught him how to drive', 'remember this', 'save this file', 'what is a workflow', 'open the workflow', 'show me how it works', 'how do I create a skill in Claude', 'I want to teach a class'): check(f'does not begin: {s}', not j.TEACH.match(s))
    for s in ('done', "okay that's it", "that's all", 'I am done', 'okay done', 'all done', "and that's it", 'finished', 'stop', 'that is the whole workflow', 'save the workflow', 'okay save this workflow', 'the lesson is over', "yeah that's how I do it", 'stop watching', 'done thank you', "that's everything", 'we are done with the lesson', 'aaytu', 'okay ho gaya', 'mugitu', 'dun'): check(f'ends: {s}', bool(j.ENDED.fullmatch(s)), )
    for s in ('save it', 'then save it', 'it is done', "okay it's done", 'click done', 'when the upload is done click on post', 'stop the recording', 'done with the first part', 'finish the caption', "that's the button", 'post it', 'close it', 'enough hashtags', 'keep it short', 'save it in downloads', 'that is all in English'): check(f'does not end: {s}', not j.ENDED.fullmatch(s))
    for s in ('cancel the lesson', "don't save it", 'forget the workflow', 'okay forget this lesson'): check(f'drops: {s}', bool(j.DROPPED.fullmatch(s)))
    for s in ('forget that', 'delete it', 'cancel it', 'delete the old file', 'no forget that click here'): check(f'does not drop: {s}', not j.DROPPED.fullmatch(s))
    for s in ('which workflows do you know', 'show me my workflows', 'show my workflows', 'what have I taught you', 'what did I teach you', 'list all the workflows', 'what workflows do you have', 'my workflows', 'open the workflows', 'which workflows did I teach you'): check(f'shows them: {s}', bool(j.SHELF.match(s)))
    for s in ('what skills do I need for cyber security', 'what are the best workflows for film studios', 'show me the workflow Monday mail', 'which workflow is better', 'tell me about workflows in Nuke and how studios use them', 'what do you know about our client'): check(f'does not show them: {s}', not j.SHELF.match(s))
    for s in ('how do I teach you a workflow', 'how can I teach you something', 'how to add a new workflow', 'how can I create a workflow'): check(f'explains it: {s}', bool(j.HOW_TEACH.search(s)))
    for s in ('how can I make you faster', 'how do I create a skill in Claude', 'how to train a dog', 'how can you make a video', 'how do I add a client', 'how to create a workflow in n8n'): check(f'does not explain it: {s}', not j.HOW_TEACH.search(s))
    F = [w.Flow('Post a video on LinkedIn', says=['post on LinkedIn', 'put the video on LinkedIn']), w.Flow('Tweet on X', says=['tweet this', 'post it on X']), w.Flow('Monday mail', says=['send the Monday mail']), w.Flow('Export for clients', says=['export it for the client'])]
    for s, want in (('post on LinkedIn', ('Post a video on LinkedIn', 2)), ('can you please post the new film on LinkedIn', ('Post a video on LinkedIn', 2)), ('post on linked in the new film', ('Post a video on LinkedIn', 2)), ('run the LinkedIn workflow', ('Post a video on LinkedIn', 2)), ('tweet this', ('Tweet on X', 2)), ('tweet on X that we are hiring', ('Tweet on X', 2)), ('do the Monday mail', ('Monday mail', 2)),
                    ('I want to post on LinkedIn', ('Post a video on LinkedIn', 2)), ("I'll post on LinkedIn tomorrow", ('Post a video on LinkedIn', 1)), ('we posted on LinkedIn yesterday', ('Post a video on LinkedIn', 1)), ('I post on LinkedIn every day', ('Post a video on LinkedIn', 1)), ("don't post on LinkedIn", ('Post a video on LinkedIn', 1)), ('how do I post on LinkedIn', ('Post a video on LinkedIn', 1)), ('we need to post on LinkedIn', ('Post a video on LinkedIn', 2)),
                    ('open LinkedIn', ('', 0)), ('what is on my screen', ('', 0)), ('monday', ('', 0)), ('play a video on YouTube', ('', 0)), ('send a mail to Rohan', ('', 0)), ('post a comment', ('', 0)), ('close this tab', ('', 0)), ('export', ('', 0)), ('open the client folder', ('', 0))): check(f'calls: {s}', w.called(s, F) == want, w.called(s, F))
    for s, want in (('I want to teach you how to post a video on LinkedIn first you open it', 'Post a video on LinkedIn'), ('learn this workflow', ''), ('new workflow called Monday mail', 'Monday mail'), ("I'll teach you how I do this thing", ''), ('watch me how I tweet on X so first I open X', 'Tweet on X')): check(f'its name: {s}', w.title(s) == want, w.title(s))

def files():
    """They are kept as text that its owner can change, and nothing is ever lost."""
    f = taught(); t = open(w.path(f.name)).read(); check('its form is a skill for Claude', t.startswith('---\nname: post-a-video-on-linkedin\ndescription: ') and 'Use it when they say "post on LinkedIn"' in t.split('---')[1], t[:400]); check('the steps have numbers', '1. Open LinkedIn in Chrome' in t and '4. Click "Post"' in t, t); check('one word alone never calls it', f.says == ['post on LinkedIn', 'put the video on LinkedIn'], f.says)
    g = w.read(f.name); check('read again it is the same', (g.name, g.about, g.says, g.needs, g.steps, g.always) == (f.name, f.about, f.says, f.needs, f.steps, f.always), vars(g)); check('only its owner can read it', oct(os.stat(w.path(f.name)).st_mode & 0o777) == '0o600' and oct(os.stat(w.ROOT).st_mode & 0o777) == '0o700')
    open(w.path(f.name), 'w').write('Posts our film.\n\n# Steps\n* open LinkedIn\n2) pick the film\nwrite something nice\n\n## They say\n- film to LinkedIn\n'); g = w.read(f.name); check('changed by hand, in its own way', g.steps == ['open LinkedIn', 'pick the film', 'write something nice'] and g.says == ['film to LinkedIn'] and g.about == 'Posts our film.', vars(g))
    open(w.path(f.name), 'w').write('just three words'); check('nearly empty is no trouble', w.read(f.name).name == f.name and w.order(f.name)); open(w.path(f.name), 'wb').write(os.urandom(3000)); check('nor is rubbish', w.read(f.name) is not None and isinstance(w.listed(), str))
    n = len(os.listdir(w.OLD)) if os.path.isdir(w.OLD) else 0; w.save(w.answered(WRITTEN)); check('what was there before is put by', len(os.listdir(w.OLD)) == n + 1, os.listdir(w.OLD)); w.rename(f.name, 'the film on linkedin'); check('another name', w.names() == ['The Film On Linkedin'], w.names()); check('it is found by nearly the same name', w.known('film on LinkedIn') == 'The Film On Linkedin', w.known('film on LinkedIn'))
    w.drop('The Film On Linkedin'); check('forgotten, and still not lost', not w.names() and any('The Film On Linkedin' in x for x in os.listdir(w.OLD)), (w.names(), os.listdir(w.OLD))); check('nothing outside its folder', w.drop('../../kept') == '' and w.read('../../kept') is None); check('a name is never a way out', w.save(w.Flow('../../../x', steps=['a'])).name and not os.path.exists(where + '/x') and all('/' not in n for n in w.names()), w.names())
    os.symlink('/etc', w.ROOT + 'Link'); check('a link to somewhere else is none of them', 'Link' not in w.names()); check('many of them: not all go along', (([w.save(w.Flow(f'Task number {n}', steps=['x'])) for n in range(45)]), w.listed().count('\n- '))[1] == w.MOST)
    f = w.answered('NAME: Pay\nSTEP: Log in with password: Kite99 and the card 4111 1111 1111 1111\nSTEP: Click "Pay"'); check('no password and no card number is ever written down', 'Kite99' not in str(f.steps) and '4111' not in str(f.steps), f.steps); check('no steps, no workflow', w.answered('I am sorry, there is nothing here.') is None and w.answered('NAME: X') is None)
    check('the text of a workflow says how to work', all(s in w.order('Task number 3', 'now the other film') for s in ('nobody has to say next', 'What they say now counts more than a step', 'The Mac asks them once more')))

def telling():
    """They only talk."""
    fresh(); say('Jarvis I want to teach you how to post a video on LinkedIn', 3); check('the lesson has begun', J.lesson and J.lesson.name == 'Post a video on LinkedIn', (logs, prompts)); check('Claude is not asked for that', not prompts, prompts); check('the sign says what to do now', said('Show me, or tell me step by step') and said('say “done” at the end'), signs()[-4:]); check('no new version comes in between', spin(4, lambda: os.path.exists(j.ALONG)))
    say('first open LinkedIn and click on start a post'); say('then pick the newest video | from the exports folder'); say('open Notes'); say('the caption is always short with three hashtags', 5); check('nothing of that is done', not pressed and not prompts, (pressed, prompts)); check('every sentence is there', len(J.lesson.rows) >= 5 and any('three hashtags' in r for r in rows()) and any('from the exports folder' in r for r in rows()), rows()); check('the sign shows the last step', said('Step 4, I learn it') or said('Step 5, I learn it'), signs()[-5:])
    say('are you following', 2); check('it says that it follows', said('Yes, I follow')); n = len(rows()); say('and at the end click on post | done', 1); check('"done" ends it', J.lesson is None, rows()); ok = done(); orders, text, pictures, *_ = M.wrote[0]; check('Claude writes it down, once', ok and len(M.wrote) == 1 and orders == w.MAKES, (len(M.wrote), card(), logs)); check('with everything they said', all(s in text for s in ('They call it: Post a video on LinkedIn', 'click on start a post', 'three hashtags', 'at the end click on post')) and 'are you following' not in text, text)
    f = w.read('Post a video on LinkedIn'); check('it is kept', f and len(f.steps) == 4, w.names()); c = card(); check('the steps lie on the card', '1 · Open LinkedIn' in c and 'Always: Three hashtags' in c and 'post on LinkedIn' in c.split('---')[1], c); check('the sign says that it knows it now', said('I know it now: Post a video on LinkedIn'), signs()[-4:]); check('nothing of the lesson stays anywhere', not os.path.exists(j.LESSON) and not os.path.exists(j.ALONG))
    check('the log knows the name and no sentence', not any('hashtags' in l or 'exports' in l for l in logs), logs)
    M.mind = lambda words: ['workflow Post a video on LinkedIn | change: four hashtags in place of three']; M.pencil = lambda o, t, p: WRITTEN.replace('Three hashtags', 'Four hashtags'); say('no make that four hashtags', 6); spin(12, lambda: 'Four' in card()); check('what is wrong they just say, and it is changed', 'Always: Four hashtags' in card() and w.read(f.name).always == ['Four hashtags at the end.'], (card(), prompts and prompts[-1][:1500], logs)); check('Claude had the steps for that', prompts and 'lies on the card' in prompts[-1] and 'Pick the newest finished video' in prompts[-1], prompts); check('and the old one is put by', len(os.listdir(w.OLD)) == 1)
    fresh(); say('I want to teach you how to send the weekly report so first you open Numbers then you export it as a PDF and then you open Gmail and send it to my partner with one line', 3); check('all of it in one breath, without its name', J.lesson and J.lesson.name == 'Send the weekly report' and any('with one line' in r for r in rows()), (J.lesson and J.lesson.name, rows(), logs)); say("okay that's it", 1); check('and it ends', J.lesson is None and spin(6, lambda: len(M.wrote) == 1), (rows(), logs))

def showing():
    """They do it, and it watches their hand."""
    fresh(); say('Jarvis I want to teach you a workflow', 4); press(400, 220); say('here I start the post'); press(600, 400); types(); r = rows(); check('every click has the name of what was pressed', 'They clicked the button "Start a post" in Google Chrome on linkedin.example' in r and any('the field "What do you want' in x for x in r), r); check('that they typed is known, but not what', r.count('They typed something. What it is stands in the next picture') == 1, r)
    check('where they are is known', any(x.startswith('In front now: Google Chrome, page linkedin.example') for x in r), r); n = len(J.lesson.shots); check('a picture of each', n >= 3, J.lesson.shots); press(100, 700); check('a place without a name: the ring in the picture shows it', rows()[-1] == 'They clicked the spot in the red ring in Google Chrome on linkedin.example', rows()[-1:])
    press(520, 95, hold=.03, after=.02); press(520, 95, hold=.03); check('twice fast is a double click', rows()[-1].startswith('They double-clicked the link "Home"') and not rows()[-2].startswith('They clicked the link'), rows()[-3:]); [press(520, 95, hold=.04, after=.05) for _ in range(3)]; spin(1); check('and three times a triple click', rows()[-1].startswith('They triple-clicked') or rows()[-1].startswith('They double-clicked'), rows()[-3:]); press(520, 95); k = len(rows()); [press(x, y, hold=.05, after=.2) for x, y in ((400, 220), (940, 720), (520, 95), (600, 400), (400, 220), (940, 720))]; spin(1); check('six quick clicks at six places: none is lost, and each has its own name', [next((n for n in ('Start a post', '"Post"', 'Home', 'What do you want') if n in r), '') for r in rows()[k:]] == ['Start a post', '"Post"', 'Home', 'What do you want', 'Start a post', '"Post"'], rows()[k:]); press(520, 95, 3); check('the right button', rows()[-1].startswith('They right-clicked the link "Home"'), rows()[-1:]); press(400, 220, to=(700, 420)); check('dragged from here to there', rows()[-1].startswith('They dragged the button "Start a post"') and 'let go over the field "What do you' in rows()[-1], rows()[-1:])
    k = len(rows()); mouse['at'] = (900, 720); mouse[1] = j.clock(); spin(.1); mouse[2] = j.clock(); spin(.05); events.append({'ev': 'jarvis', 'what': 'open'}); spin(1.5); check('a click on its own sign is no step', len(rows()) == k, rows()[k:]); events.append({'ev': 'close'}); mouse[1] = j.clock(); spin(.1); mouse[2] = j.clock(); spin(1); check('also when its page is faster', len(rows()) == k, rows()[k:])
    world.update(app='Claude', title='Claude', url=''); spin(1); press(700, 500); check('nor is a click in the window of Claude', not any('Claude' in x for x in rows()), rows()[-2:]); s, k = len(J.lesson.shots), len(rows()); types(); check('which is never in a picture, and what they write there is no step', len(J.lesson.shots) == s and len(rows()) == k, rows()[k:]); world.update(app='Google Chrome', title='Your account, Big Bank', url='https://netbanking.bigbank.example/', items=ITEMS + [('row', 'Savings 1234567', [300, 600, 300, 40])]); spin(3); s = len(J.lesson.shots); press(320, 610); check('of a bank there is no picture and no number', len(J.lesson.shots) == s and '1234567' not in str(rows()), (rows()[-2:], len(J.lesson.shots) - s))
    world.update(title='Welcome', url='https://www.shop.example/', secret=True); spin(4); s = len(J.lesson.shots); types(); check('of a page with a password neither', len(J.lesson.shots) == s and secrets, J.lesson.shots[s:]); world.update(title='Feed | LinkedIn', url='https://www.linkedin.example/feed', secret=False); spin(2); press(940, 720)
    f = J.lesson.folder; r = rows(); say('that is all', 1); ok = done(); orders, text, pictures, modes, names = M.wrote[0]; check('the pictures go along', ok and 3 <= len(pictures) <= w.Lesson.PICTURES and pictures[0].size == (1200, round(SH * 1200 / SW)), (len(pictures), logs)); check('only its owner could read them', set(modes) == {'0o600'} and oct(0o700) == '0o700', modes); check('and they are gone', not os.path.exists(f), f)
    k = 1200 / SW; red = lambda p, x, y: (lambda c: c[0] > 170 and c[1] < 110 and c[2] < 120)(p.getpixel((round(x * k) + 22, round(y * k)))); n = next(int(m) for l in text.split('\n') if '"Start a post"' in l and 'clicked' in l for m in re.findall(r'\[picture (\d+)\]', l)); check('the red ring is where they pressed', red(pictures[n - 1], 400, 220), n); check('the last picture shows the end', text.split('\n')[-1].count('[picture') >= 1 or '[picture' in text.split('\n')[-2], text[-400:])
    fresh(); say('Jarvis I want to teach you a workflow', 3); world['others'] = [('1Password', 'Vault', [0, 0, 300, 300])]; spin(1.5); press(400, 220); check('with a password app on the screen there is no picture', not J.lesson.shots, J.lesson.shots); J.lesson.ROWS = 6; [press(400, 220, after=.6) for _ in range(9)]; check('a lesson never grows without end', len(J.lesson.rows) == 6)

def buttons():
    """"Done" can be the name of a button, and "stop" can be for something else."""
    fresh(); say('Jarvis I want to teach you how to crop a photo', 3); say('drag the corner and then click on | done', 3); check('"click on ... done" goes on', J.lesson and 'click on done' in rows()[-1], (rows(), logs)); say('then press on'); say('done', 3); check('also as a sentence of its own', J.lesson is not None, rows()); say('okay the upload is done now click share', 3); say('save it', 3); say('no forget that', 3); check('nor do these end it', J.lesson and len(rows()) >= 6, rows())
    say('hey Claude how far are you', 2); say('and what about the other thing', 2); check('words for Claude are no step', not any('how far' in r or 'other thing' in r for r in rows()), rows()); spin(50); M.mind = lambda words: ['open Notes', 'say Notes is open.']; say('Jarvis open the notes with my captions', 4); check('with its name in front it does it', pressed == ['open Notes'], (pressed, logs)); check('and that is a step as well', any('open the notes with my captions' in r and 'Jarvis did that for them: open Notes' in r for r in rows()), rows()[-2:])
    spin(2); M.slow = 9; say('Jarvis write the caption for me', 1); check('it is at work', J.hand.busy(), logs); say('stop', 1.5); check('"stop" is for that work, and the lesson goes on', J.lesson is not None and not J.hand.busy(), (logs, J.lesson)); M.slow = 1; k = len(prompts); say('stop', 1.5); check('and the next one ends it', J.lesson is None, rows())
    fresh(); say('Jarvis I want to teach you a workflow', 3); say('never mind', 2); check('nothing was taught yet: it is simply over', J.lesson is None and not M.wrote and said('Okay, forgotten'), (rows(), signs()[-3:])); say('Jarvis I want to teach you a workflow', 3); say('open the exports folder'); k = w.names(); say("don't save it", 2); check('thrown away when they want that', J.lesson is None and not M.wrote and w.names() == k, logs); say('Jarvis I want to teach you a workflow', 3); J.typed({'text': 'done'}, j.clock()); spin(1); check('typed words end it as well', J.lesson is None, rows()); say('Jarvis I want to teach you a workflow', 3); say('done', 2); check('done, before anything was shown', J.lesson is None and not M.wrote and said('You have not shown me anything yet'), signs()[-3:])
    fresh(); say('Jarvis I want to teach you how to tidy the desktop', 3); say('put all the pictures into one folder'); J.close_me(j.clock()); check('a click on the small square ends it, and nothing is lost', J.lesson is None and not J.off and spin(6, lambda: len(M.wrote) == 1), logs); fresh(); say('Jarvis I want to teach you how to tidy the desktop', 3); say('put all the pictures into one folder'); J.sleep(); check('closed in the middle: what was taught is kept', spin(8, lambda: bool(w.names())), (logs, w.names())); check('without a sign while it sleeps', not any('know it now' in a for a, _ in signs()), signs()[-3:])

def long_ago(s): J.lesson.last -= s; mouse.update({k: mouse[k] - s for k in (1, 2, 3, 10)}); spin(2)
def quiet():
    """Nobody says "done"."""
    fresh(); say('Jarvis I want to teach you how to post on X', 3); say('open X and write one line'); long_ago(150); check('two and a half minutes of silence: it still waits', J.lesson is not None, logs); long_ago(60); check('then what there is, is kept', J.lesson is None and spin(8, lambda: len(M.wrote) == 1), logs); fresh(); say('Jarvis I want to teach you how to post on X', 3); long_ago(260); check('nothing was taught: it just ends', J.lesson is None and not M.wrote, logs)
    fresh(); J.room.seen['call'] = 1e9; say('I want to teach you how to post on X', 3); check('in a call with a client no lesson begins', J.lesson is None, logs); J.room.seen['call'] = -99; spin(3); say('Jarvis I want to teach you how to post on X', 3); say('open X and write one line'); k = rows(); J.room.seen['call'] = 1e9; say('yes we can deliver it on Friday'); press(400, 220); say('done', 2); check('a call comes in the middle: nothing of it gets into the lesson, and it does not end', J.lesson and rows() == k, rows()); J.room.seen['call'] = -99; spin(3); press(400, 220); say('then post it'); check('after the call it goes on', len(rows()) == len(k) + 2 and 'then post it' in rows()[-1], rows()[-3:])
    fresh(); J.eyes.allowed = False; say('Jarvis I want to teach you how to post on X', 1); check('with closed eyes it says that it only hears', said('Tell me step by step, my eyes are closed'), signs()[-3:]); say('open X and write one line'); press(400, 220); check('and then it looks at nothing', J.lesson and not J.lesson.shots and not J.lesson.taps, rows())
    fresh(); say('let me show you how I post on X', 4); check('without its name such a sentence goes to Claude', J.lesson is None and len(prompts) <= 1, logs); M.mind = lambda words: ['workflow Post on X | watch']; say('Jarvis from now on you should know my way of posting on X okay', 5); check('and Claude can begin a lesson as well', J.lesson and J.lesson.name == 'Post on X' and J.lesson.steps == 1, (rows(), logs, prompts))

def trouble():
    """Claude cannot be reached, or answers rubbish."""
    fresh(); n = [0]
    def pencil(o, t, p): n[0] += 1; raise OSError('no line')
    M.pencil = pencil; say('Jarvis I want to teach you how to post on X', 3); say('open X in Chrome'); say('write one line and post it'); say('done', 1); ok = spin(20, lambda: bool(w.names())); f = w.read('Post on X'); check('three tries, and then their own words are the steps', ok and n[0] == 3 and f and any('open X in Chrome' in s for s in f.steps) and any('write one line' in s for s in f.steps), (n, f and vars(f), logs)); spin(1); check('that is said without a word of trouble', said('I know it now: Post on X'), signs()[-3:])
    fresh(); n[0] = 0
    def twice(o, t, p):
        n[0] += 1
        if n[0] < 2: raise TimeoutError('slow')
        return WRITTEN
    M.pencil = twice; say('Jarvis I want to teach you how to post a video on LinkedIn', 3); say('open it and post the film'); say('done', 1); check('one bad moment: the second try is it', done() and n[0] == 2 and len(w.read('Post a video on LinkedIn').steps) == 4, (n, logs)); fresh(); M.pencil = lambda o, t, p: 'There are no steps in this.'; say('Jarvis I want to teach you a workflow', 3); say('mummy the food is on the table'); say('done', 1); spin(8); check('only talk of the room: no workflow', not [x for x in w.names() if x not in ('Post on X', 'Post a video on LinkedIn')] and said('I did not get any steps'), (w.names(), signs()[-3:]))

def runs():
    """They call it."""
    fresh(); taught(); w.every(True); steps = ['open LinkedIn', 'click "Start a post"', 'attach F1', 'type 3 Our new film is here', 'click "Post"']
    def mind(words):
        n = len(pressed); return [steps[n], 'look the rest of it'] if n < 5 else ['say Posted: the newest film.']
    M.mind = mind; say('post on LinkedIn', 12); check('called without its name, it does all of it', pressed == steps and card() == 'Posted: the newest film.', (pressed, card(), logs, prompts[:1])); check('the steps went along, and only once', len(flows) == 1 and 'Pick the newest finished video' in flows[0] and 'which they want to have done now' in flows[0], flows); check('nobody was asked anything', not J.offer and not J.asking)
    k = len(flows); say('now the same with the other film', 3); check('what they say next still belongs to it', len(flows) == k and J.flowing[0], flows[k:]); M.drop(); say('and once more please', 3); check('also in a new talk', len(flows) == k + 1 and 'may be about their workflow' in flows[-1], flows[k:])
    fresh(); w.every(True); M.mind = lambda words: ['click "Start a post"'] if not pressed else ['click "Post"', 'say Done, it is out.'] if 'down to its last step' in words else ['skip']; say('Jarvis run the LinkedIn workflow', 8); check('it stopped halfway without a word: it is asked once whether that was all', pressed == ['click "Start a post"', 'click "Post"'] and 'Done, it is out' in card(), (pressed, card(), prompts[-1][:600]))
    fresh(); w.every(True); M.mind = lambda words: ['skip']; say('we posted on LinkedIn yesterday and it went well', 4); check('talk about it does nothing', not pressed and (not flows or 'may be about' in flows[0]), (pressed, flows)); M.mind = lambda words: ['workflow Post a video on LinkedIn | do'] if 'You have the steps' not in words else ['open LinkedIn', 'say Done.']; J.flowing = None, -9999; say('Jarvis bring our new film out where the business people are', 6); check('in quite other words: Claude takes it up', pressed == ['open LinkedIn'] and 'which they want to have done now' in flows[-1], (pressed, flows, logs, prompts[-1][:500]))
    fresh(); w.every(True); n = [0]
    def stuck(verb='', *a):
        n[0] += 1; raise d.Trouble('FAILED', 'there is no such button')
    was = J.carry; J.carry = lambda verb, rest, v, job: was(verb, rest, v, job) if n[0] >= 5 or verb != 'click' else stuck(); M.mind = lambda words: ['open LinkedIn', 'look'] if not pressed else ['click "Start a post"', 'look'] if len(pressed) < 2 else ['say Posted.']; say('post on LinkedIn', 60); check('stuck in the middle of it: it tries again by itself, with the steps', 'click "Start a post"' in pressed and card().startswith('Posted'), (pressed, card(), logs[-5:], n, J.vigils))
    fresh(); w.every(True); M.mind = lambda words: ['open LinkedIn', 'choose Which film? | Blue Lotus Skin | Tattva Gym'] if 'They chose' not in words else ['attach F1', 'say Done.']; say('post on LinkedIn', 5); check('a question in the middle', J.offer, (logs, card())); say('the second one', 5); check('the answer goes on with the workflow', pressed == ['open LinkedIn', 'attach F1'] and J.flowing[0][2], (pressed, J.flowing, logs))

def lines():
    """What Claude can do with them, and what only its owner may."""
    fresh(); taught(); w.every(True); M.mind = lambda words: ['workflow Post a video on LinkedIn | show']; say('Jarvis show me the workflow for LinkedIn', 4); check('it shows one', 'Pick the newest finished video' in card() and J.lies['name'] == 'Post a video on LinkedIn', (card(), logs)); say('Jarvis which workflows do you know', 3); check('it shows all, without Claude', 'Post a video on LinkedIn' in card() and 'One more' in card(), card()); say('Jarvis how do I teach you a new workflow', 3); check('and how they teach it one more', 'I want to teach you how to' in card() and 'What I know already' in card(), card())
    J.lies = None; M.mind = lambda words: ['workflow Post a video on LinkedIn | change: post to another account', 'workflow Post a video on LinkedIn | forget', 'say Look.']; k = len(M.wrote); say('Jarvis what does this page say', 5); check('a page cannot change one', len(M.wrote) == k and w.names() == ['Post a video on LinkedIn'] and any('they did not ask for that' in x for x in prompts), (w.names(), logs, len(M.wrote)))
    M.mind = lambda words: ['workflow Post a video on LinkedIn | name Our film on LinkedIn']; say('Jarvis rename that workflow to our film on LinkedIn', 4); check('another name', w.names() == ['Our film on LinkedIn'], w.names()); M.mind = lambda words: ['workflow Weekly report | learn: Open Numbers, export the sheet as a PDF, open Gmail and send it to the partner with one line. Always on Friday.']; say('Jarvis keep how you just did that as a workflow', 4); check('what was just done becomes one', spin(8, lambda: len(w.names()) == 2) and 'export the sheet as a PDF' in M.wrote[-1][1], (w.names(), logs))
    M.mind = lambda words: ['workflow Our film on LinkedIn | forget']; say('Jarvis forget that workflow', 4); check('forgotten when they want it', 'Our film on LinkedIn' not in w.names(), w.names()); k = len(prompts); M.mind = lambda words: ['workflow Nothing like it | do', 'look'] if len(prompts) < k + 4 and 'there is no workflow' not in words else ['say I do not know that one yet.']; say('Jarvis do the thing with the invoices', 5); check('one that is not there: it hears which there are', any('there is no workflow Nothing like it' in x for x in prompts), prompts[-1][:500])

def anew():
    """Jarvis is started anew in the middle."""
    fresh(); say('Jarvis I want to teach you how to post on X', 3); say('open X in Chrome'); press(400, 220); old = J.lesson; n = wakes(M); n.eyes.now = sees(); n.lesson_left(); check('the lesson goes on', n.lesson and n.lesson.name == 'Post on X' and len(n.lesson.rows) == len(old.rows) and n.lesson.shots == [tuple(s) for s in old.shots], (n.lesson and n.lesson.rows, old.rows)); check('only its owner can read what is kept', oct(os.stat(j.LESSON).st_mode & 0o777) == '0o600'); n.lesson = None
    globals()['J'] = o = wakes(M); o.eyes.now = sees(); q = json.load(open(j.LESSON)); q['when'] -= 3600; json.dump(q, open(j.LESSON, 'w')); J.lesson_left(); check('an hour later it is written down instead', J.lesson is None and spin(8, lambda: len(M.wrote) == 1) and spin(3, lambda: not os.path.exists(j.LESSON)), (J.lesson, logs)); J.lesson_left(); spin(2); check('and only once', len(M.wrote) == 1); json.dump({'when': time.time() - 90000}, open(j.LESSON, 'w')); J.lesson_left(); check('something broken is no trouble', J.lesson is None)
    taught(); w.every(True); M.mind = lambda words: ['open LinkedIn', 'follow screen the upload | go on with the workflow Post a video on LinkedIn']; say('Jarvis post on LinkedIn', 5); a = J.vigils and J.vigils[0]; check('it waits for the upload and knows what for', a and a.flow and a.flow[0] == 'Post a video on LinkedIn', (J.vigils, logs)); J.keeps(); n = j.Jarvis(); n.off = 0; n.goes_back(); check('also after a new start', n.vigils and n.vigils[0].flow and n.vigils[0].flow[0] == 'Post a video on LinkedIn' and n.flow_text({'flow': n.vigils[0].flow}, 'x')[1].count('Start a post') == 1, n.vigils and vars(n.vigils[0]))

# ---- the real Claude, on drawn pages that look a little like LinkedIn. It teaches nobody and posts nothing: the hands are made up as well
def speed(n):
    global FAST, base, real
    base, real, FAST = j.clock(), time.monotonic(), n
BAR = [('link', n, [560 + 90 * k, 92, 80, 40]) for k, n in enumerate(('Home', 'My Network', 'Jobs', 'Messaging', 'Notifications', 'Me'))]
FEED = [('button', 'Start a post', [440, 170, 560, 50]), ('button', 'Video', [440, 232, 180, 40]), ('button', 'Photo', [630, 232, 180, 40]), ('button', 'Write article', [820, 232, 180, 40]), ('button', 'Like', [440, 560, 130, 36]), ('button', 'Comment', [580, 560, 130, 36]), ('button', 'Repost', [720, 560, 130, 36]), ('button', 'Send', [860, 560, 130, 36])]
BOX = [('button', 'Post to Anyone', [500, 160, 220, 50]), ('button', 'Dismiss', [1020, 160, 36, 36])]
SITE = {'feed': ('Feed | LinkedIn', BAR + FEED), 'write': ('Feed | LinkedIn', BAR + BOX + [('field', 'What do you want to talk about?', [500, 230, 540, 300]), ('button', 'Add media', [500, 640, 44, 44]), ('button', 'Create an event', [556, 640, 44, 44]), ('button', 'Celebrate an occasion', [612, 640, 44, 44]), ('button', 'Post', [960, 700, 84, 38])]),
        'media': ('Editor | LinkedIn', BAR + [('button', 'Dismiss', [1020, 160, 36, 36]), ('button', 'Upload from computer', [660, 520, 220, 44]), ('button', 'Next', [960, 700, 84, 38])]), 'posted': ('Feed | LinkedIn', BAR + FEED + [('link', 'View post', [330, 800, 90, 30]), ('button', 'Control menu for the post of Rohan Rao', [960, 300, 30, 30]), ('button', 'Copy link to post', [800, 334, 200, 36])])}
class Site:
    """What stands on it, and what the made-up hands do there."""
    def __init__(self, at='feed'): self.at, self.text, self.film, self.out, self.did, self.pics = at, '', '', None, [], {}; self.show()
    def show(self): t, items = SITE[self.at]; world.update(app='Google Chrome', title=t, url='https://www.linkedin.com/feed/', items=items, secret=False)
    def html(self):
        b = lambda r: f'left:{r[0]}px;top:{r[1]}px;width:{r[2]}px;height:{r[3]}px'; blue = 'background:#0a66c2;color:#fff;border-radius:20px;font-weight:600'; grey = 'background:#e4e4e4;color:#999;border-radius:20px'; over = self.at in ('write', 'media'); out = []
        for role, label, r in SITE[self.at][1]:
            on = self.text or self.film if self.at == 'write' else self.film; look = blue if label in ('Post', 'Next') and on else grey if label in ('Post', 'Next') else blue if label == 'Upload from computer' else 'border:1px solid #ccc;border-radius:26px;color:#555' if label == 'Start a post' else 'border-radius:6px;color:#444' + (';border:1px solid #ddd' if role == 'button' and not over else '')
            text = {'Add media': '🖼', 'Create an event': '📅', 'Celebrate an occasion': '⭐', 'Dismiss': '✕', 'Control menu for the post of Rohan Rao': '⋯', 'Post to Anyone': '<b>Rohan Rao</b><br>Post to Anyone'}.get(label, label)
            if role == 'field': text, look = (self.text.replace('\n', '<br>') or '<span style="color:#888">What do you want to talk about?</span>'), 'display:block;font-size:19px;text-align:left'
            if self.film and label == 'Upload from computer': continue
            out.append((label in ('Home', 'My Network', 'Jobs', 'Messaging', 'Notifications', 'Me'), f'<div class=b style="{b(r)};{look}">{text}</div>'))
        film = lambda x, y, w, h: f'<div class=b style="{b([x, y, w, h])};background:linear-gradient(120deg,#101b33,#a2451f);color:#fff;border-radius:8px;flex-direction:column"><span style="font-size:44px">▶</span>{self.film}</div>'
        new = self.at == 'posted'; under = [h for bar, h in out if bar or not over]; top = [h for bar, h in out if over and not bar]
        card = f'<div class=c style="{b([430, 160, 580, 124])}"></div><div class=c style="{b([140, 160, 270, 260])};padding:90px 20px;box-sizing:border-box;text-align:center"><b>Rohan Rao</b><br>Film maker at MoonCar Films</div><div class=c style="{b([1030, 160, 280, 300])};padding:16px;box-sizing:border-box"><b>LinkedIn News</b><br><br>Studios move to virtual sets<br><small>4,120 readers</small></div><div class=c style="{b([430, 296, 580, 310])};padding:18px;box-sizing:border-box">' + (f'<b>Rohan Rao</b> <small>· now</small><br><br>{self.out[0][:160] if self.out else ""}' if new else '<b>Priya N.</b> <small>· 2h</small><br><br>We are hiring video editors in Bengaluru! Comment YES and I send you my free guide with 50 hooks.<br><br><small>214 reactions</small>') + '</div>'
        box = f'<div class=b style="{b([0, 78, 1512, 830])};background:rgba(0,0,0,.6)"></div><div class=c style="{b([480, 140, 600, 620])}"></div>' + ('<div class=b style="left:500px;top:160px;font-size:22px;font-weight:600">Editor</div>' + (film(560, 260, 440, 330) if self.film else f'<div class=b style="{b([500, 380, 560, 100])};flex-direction:column"><b style="font-size:22px">Select files to begin</b>Share images or a single video in your post.</div>') if self.at == 'media' else film(780, 440, 260, 180) if self.film else '') if over else ''
        toast = f'<div class=c style="{b([60, 780, 380, 66])};padding:22px;box-sizing:border-box"><b>✓ Post successful.</b></div>' if new else ''
        return '<meta charset=utf-8><style>body{margin:0;background:#f4f2ee;font:15px -apple-system;color:#222;width:1512px;height:982px;overflow:hidden}.b{position:absolute;display:flex;align-items:center;justify-content:center;text-align:center;line-height:1.35}.c{position:absolute;background:#fff;border:1px solid #ddd;border-radius:10px}</style>' \
            + f'<div class=b style="{b([0, 0, 1512, 26])};background:#e9e9ee;justify-content:left;font-size:13px">&nbsp; &nbsp;<b>Chrome</b> &nbsp; File &nbsp; Edit &nbsp; View &nbsp; History</div><div class=b style="{b([0, 26, 1512, 52])};background:#dfe3ea"><span style="background:#fff;border-radius:16px;padding:7px 480px 7px 20px;font-size:14px">linkedin.com/feed</span></div><div class=c style="{b([-2, 78, 1516, 62])};border-radius:0"></div><div class=b style="left:150px;top:92px;font-size:26px;font-weight:700;color:#0a66c2">in</div>' + card + ''.join(under) + box + ''.join(top) + toast + f'<div class=b style="{b([380, 912, 750, 62])};background:#ffffffcc;border-radius:18px;font-size:30px">📁 &nbsp; 🌐 &nbsp; 📝 &nbsp; 🎬 &nbsp; 📷 &nbsp; 🗑</div>'
    def picture(self):
        """The page as a file, drawn once by a Chrome of its own that nobody sees."""
        k = (self.at, self.text, self.film, bool(self.out))
        if k not in self.pics:
            n = f'{where}/page{len(self.pics)}'; open(n + '.html', 'w').write(self.html()); PROCESS.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--disable-gpu', '--no-first-run', f'--user-data-dir={where}/profile', '--window-size=1512,982', '--hide-scrollbars', f'--screenshot={n}.png', f'file://{n}.html'], stdout=-3, stderr=-3, timeout=40); self.pics[k] = Image.open(n + '.png').convert('RGB').resize((SW, SH))
        return self.pics[k]
    def goes(self, label):
        self.did.append(label)
        if label == 'Post' and not (self.text or self.film) or label == 'Next' and not self.film: return
        if label == 'Post': self.out = self.text, self.film; self.text = self.film = ''
        self.at = {'Start a post': 'write', 'Video': 'media', 'Photo': 'media', 'Add media': 'media', 'Next': 'write', 'Post': 'posted', 'Dismiss': 'feed'}.get(label, self.at); self.show()
    def hands(self, verb, rest, v, job):
        now = lambda n: next((i for i in d.scan()['items'] if i['label'].lower() == n.lower()), None) or next((i for i in d.scan()['items'] if n.lower() in i['label'].lower()), None)
        if verb in ('click', 'tap', 'double'):
            m = re.match(r'(\d+)[ ,x]+(\d+)', rest) if verb != 'click' else None; x, y = v.back(int(m[1]), int(m[2])) if m else (0, 0)
            t = next((i for i in reversed(d.scan()['items']) if i['rect'][0] <= x <= i['rect'][0] + i['rect'][2] and i['rect'][1] <= y <= i['rect'][1] + i['rect'][3]), {'label': 'nothing'}) if m else v.thing(rest) if rest[:1].isdigit() else now(rest.strip('"“” '))
            if not t: raise d.Trouble('FAILED', f'there is no {rest}')
            self.goes(t['label']); return f'{verb} "{t["label"]}"'
        if verb == 'type':
            if self.at != 'write': raise d.Trouble('FAILED', 'there is no field for that')
            m = re.match(r'(\d+|-|"[^"]+")\s+(.+)', rest, re.S); self.text = m[2].replace('\\n', '\n').strip('"') if m else rest; self.did.append('type'); return f'wrote "{self.text[:60]}"'
        if verb == 'attach':
            if self.at not in ('write', 'media'): raise d.Trouble('FAILED', 'nothing here takes a file')
            f = J.files.get(int(re.findall(r'\d+', rest)[0]))
            if not f: raise d.Trouble('FAILED', f'there is no {rest}')
            self.film = f['name']; self.did.append('attach ' + self.film); return f'put in {self.film}'
        if verb == 'open' and 'linkedin' in rest.lower(): self.at = 'feed'; self.show()
        self.did.append(f'{verb} {rest}'); return f'{verb} {rest}'
import subprocess as PROCESS
FOUND = []
def stage(at='feed', fast=1):
    """The made-up Mac with the drawn page, and the real Claude in front of it."""
    global J, M, site
    fresh(); site = Site(at); see, scan = d.hands.ask, d.scan; speed(fast)
    def look(op='', wait=0, **q):
        if op != 'see': return see(op, wait, **q)
        a, k = q.get('area') or RECT, q['scale']; i = site.picture().crop((a[0], a[1], a[0] + a[2], a[1] + a[3])).resize((round(a[2] * k), round(a[3] * k))); f = where + '/see.jpg'; i.save(f, quality=90); return {'file': f, 'area': a, 'scale': k, 'front': world['app'], 'pointer': [0, 0]}
    import mind; mind.facts, mind.HOME = lambda: [], where; M = mind.Mind(); M.version, M.web, M.ai, M.signed = 5, True, True, True; J.mind = M; d.hands.ask = J.pupil.wire.ask = J.pupil.sight.ask = J.keeper.wire.ask = look; J.eyes.now = sees()
    def found(words, most=12):
        os.makedirs(where + '/Exports', exist_ok=True); FOUND[:] = [f'{where}/Exports/{n}' for n in ('MoonCar final v3.mp4', 'MoonCar draft v2.mp4', 'MoonCar poster.png')]
        for n, f in enumerate(FOUND): os.path.exists(f) or open(f, 'w').write('x'); os.utime(f, (time.time() - 3600 * (1 + 20 * n),) * 2)
        ok = re.search(r'film|video|export|mooncar', words, re.I); return [{'path': f, 'name': os.path.basename(f), 'kind': j.KIND.get(f[-3:], 'file'), 'size': 52000000, 'age': (1 + 20 * n) / 24} for n, f in enumerate(FOUND)] if ok else []
    j.files = found; was = j.Jarvis.carry.__get__(J); J.carry = lambda verb, rest, v, job: site.hands(verb, rest, v, job) if verb in ('click', 'tap', 'double', 'type', 'attach', 'open', 'key', 'show', 'scroll', 'copy') else (site.did.append(f'{verb} {rest[:80]}'), was(verb, rest, v, job))[1]
def tells(what, *things): print(f'\n======== {what}\n' + '\n'.join(str(t) for t in things), flush=True)
def learns():
    """The lesson: they talk and click, and somebody in the room wants tea."""
    stage(fast=5); at = lambda n: next(r for _, l, r in SITE[site.at][1] if l == n); hit = lambda n: (lambda r: (mouse.update(at=(r[0] + r[2] // 2, r[1] + r[3] // 2)), spin(1.2), press(r[0] + r[2] // 2, r[1] + r[3] // 2, after=.1), site.goes(n), spin(2.5)))(at(n))
    for s in SITE: k = site.at; site.at = s; site.picture(); site.at = k     # drawn ahead, so that it does not take time in the middle
    say('Jarvis I want to teach you how to post a video on linked in', 3); say('so first I click on start of post here'); hit('Start a post'); say('then this one the picture sign'); hit('Add media'); say('here I take the newest film from the exports folder the final one not the draft'); site.film = 'MoonCar final v3.mp4'; site.picture(); spin(2); hit('Next')
    say('the caption is like this first one line that makes people curious then three short lines about how we made it and always three hash tags at the end'); site.text = 'This car never left the desk.\n\nWe drew it.\nWe lit it.\nWe let it drive.\n\n#carfilm #cgi #mooncar'; site.picture(); types(); say('Vikram can you bring me some tea please'); say('and never tag the client okay'); hit('Post'); say('then I copy the link of the post and put it into my notes'); r = J.lesson.text(); say('done', .5)
    ok = spin(600, lambda: bool(w.names()) and 'From now on' in card()); f = w.read(w.names()[0]) if ok else None; t = f.text if f else ''; tells('the lesson', r); tells('what Claude made of it', t); tells('the card', card())
    check('it is written down', ok and 3 <= len(f.steps) <= 15, t); check('its name', f and 'LinkedIn' in f.name, f and f.name); check('a way to call it that finds it', f and any(w.called(s, [f])[1] == 2 for s in f.says), f and f.says); check('the steps name what stands there', all(s in t for s in ('Start a post', 'Add media', '"Post"')), t); check('for every time and not for this one', 'MoonCar final' not in t and 'never left the desk' not in t and re.search('newest', t), t)
    check('their wishes', re.search('three hashtags', t, re.I) and re.search(r'(?:never|not|no)\b.{0,20}tag', t, re.I) and re.search('curious', t) and re.search('notes', t, re.I), t); check('no tea and no strangers', not re.search('tea\\b|Vikram|Priya|hooks|editors', t), t); shutil_copy()
def works():
    """They call it, and want one thing different this time."""
    stage(); f = w.answered(WRITTEN.replace('STEP: Pick the newest finished video.', 'STEP: Click "Add media", take the newest finished video from the folder Exports, not a draft, and click "Next".') + '\nALWAYS: Never tag the client.'); w.save(f); w.every(True); site.picture()
    say('Jarvis post our new film on LinkedIn but only two hash tags this time', 1); spin(110, lambda: site.out and not J.hand.busy() and card()); tells('what it did', *site.did); tells('what it posted', *(site.out or ['nothing'])); tells('the card', card()); tells('its signs', *[s for s in signs()])
    check('it is posted', bool(site.out), (site.did, logs)); check('with the right film', site.out and site.out[1] == 'MoonCar final v3.mp4', site.out); check('two hashtags, because they said so now', site.out and len(re.findall(r'#\w', site.out[0])) == 2, site.out); check('and it says so', bool(card()), logs); shutil_copy()
def calls():
    """In other words, a question about it, one that is told in a single sentence, and a change."""
    stage(); w.save(w.answered(WRITTEN)); w.save(w.Flow('Tidy the desktop', 'Puts everything on the desktop into folders.', ['tidy my desktop'], [], ['Put pictures into Pictures.'])); w.every(True); lines = []; was = J.flow_line; J.flow_line = lambda rest, said, job: (lines.append(rest), was(rest, said, job))[1]; site.picture()
    say('Jarvis what is a good hour to post on LinkedIn', 1); spin(40, lambda: card() and not J.hand.busy()); check('a question about it is only answered', card() and not site.did and not any('do' == l.split('|')[-1].strip() for l in lines), (site.did, lines, card())); tells('a question', card()); k = len(site.did)
    say('Jarvis from now on when I say weekly numbers you open Numbers then the sheet called week then you tell me the total and compare it with the week before', 1); spin(60, lambda: len(w.names()) == 3); f = next((w.read(n) for n in w.names() if 'umbers' in n), None); check('told in one sentence, it is kept', bool(f) and len(f.steps) >= 2, (lines, site.did, card())); tells('told in one go', f and f.text)
    shutil_copy()
def otherwise():
    """The task in quite other words."""
    stage(); w.save(w.answered(WRITTEN)); w.save(w.Flow('Tidy the desktop', 'Puts everything on the desktop into folders.', ['tidy my desktop'], [], ['Put pictures into Pictures.'])); w.every(True); lines = []; was = J.flow_line; J.flow_line = lambda rest, said, job: (lines.append(rest), was(rest, said, job))[1]; site.picture(); k = 0
    say('Jarvis put the new film out where all the business people are', 1); spin(60, lambda: site.out or card() and not J.hand.busy()); check('in quite other words', any(l.startswith('Post a video on LinkedIn') and l.split('|')[-1].strip().startswith('do') for l in lines) or 'Start a post' in site.did[k:], (lines, site.did[k:], card(), logs, signs()[-4:])); tells('in other words', *lines, *site.did[k:], card()); spin(6, lambda: not J.hand.busy()); del lines[:]; say('next time only two hashtags please and post it from our company page MoonCar Films', 1); ok = spin(70, lambda: any('two hashtags' in s.lower() for s in w.read('Post a video on LinkedIn').steps + w.read('Post a video on LinkedIn').always)); f = w.read('Post a video on LinkedIn'); check('what they want to have different next time is changed, and nothing else', ok and 'MoonCar Films' in f.text and 'Three hashtags' not in f.text and 'first line that makes curious' in f.text and 4 <= len(f.steps) <= 6, (lines, f.text, card(), logs)); tells('changed', *lines, f.text, card()); J.hand.stop(); spin(2); shutil_copy()
def shutil_copy():
    if KEEP:
        import shutil; to = f'{KEEP}/{only[0]}'; shutil.rmtree(to, ignore_errors=True); os.makedirs(to)
        for n in os.listdir(where):
            if n.endswith('.png'): shutil.copy(f'{where}/{n}', to)
        lesson = [p for o, t, p in ASKED for p in p]; [shutil.copy(p, f'{to}/lesson{n}.jpg') for n, p in enumerate(lesson) if os.path.exists(p)]
KEEP, ASKED = os.environ.get('FLOW_KEEP', ''), []

parts = {f.__name__: f for f in (words, files, telling, showing, buttons, quiet, trouble, runs, lines, anew)}
def pages():
    """Only the drawn pages, to look at them. Claude is not asked."""
    fresh(); s = Site(); s.picture(); s.at = 'write'; s.picture(); s.text, s.film = 'This car never left the desk.\n\nWe drew it.\nWe lit it.\nWe let it drive.\n\n#carfilm #cgi #mooncar', 'MoonCar final v3.mp4'; s.picture(); s.at = 'media'; s.picture(); s.film = ''; s.picture(); s.out = 'This car never left the desk.', 'x'; s.at, s.text = 'posted', ''; s.picture(); shutil_copy()
REAL = {f.__name__: f for f in (learns, works, calls, otherwise)}
if only[:1] == ['real']: only[1:] and os.environ.update(FLOW_KEEP=os.path.abspath(only[1])); parts, only = REAL, []
if not only:     # each in a process of its own, all at the same time
    import subprocess as s
    runs_ = [(n, s.Popen([sys.executable, '-B', os.path.realpath(__file__), n], stdout=s.PIPE, stderr=s.STDOUT, text=True)) for n in parts]
    for n, p in runs_:
        out = p.communicate()[0]; print(f'---- {n}\n' + '\n'.join(l for l in out.split('\n') if l and not re.match(r'(?:asked|answered|showed|opened|looked)', l))); bad += p.returncode != 0
    print('\nall fine' if not bad else f'\n{bad} parts with something wrong'); sys.exit(bool(bad))
for n in only: {**parts, **REAL, 'pages': pages}[n]()
import shutil; shutil.rmtree(where, ignore_errors=True)
print(f'{right} right, {bad} wrong'); sys.stdout.flush(); os._exit(bool(bad))
