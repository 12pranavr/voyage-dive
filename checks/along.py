#!/usr/bin/python3 -B
"""Do long tasks go on by themselves? A game move by move, a way through a program, a render that has to be waited for, and a list with forty rows. The voice, the windows, the hands and Claude are made up. No microphone, no sound, no picture of the real screen. checks/along.py"""
import collections, json, os, re, sys, tempfile, threading, time, types
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True
where = tempfile.mkdtemp(prefix='al'); os.makedirs(where + '/kept'); os.environ.update(JARVIS_DRY='', JARVIS_KEPT=where + '/kept/', JARVIS_CLIENTS=where + '/clients/')
sys.path.insert(0, W); import jarvis as j, vigil
from PIL import Image, ImageDraw
d = j.d; d.HOME = where + '/'; bad = right = 0; only = sys.argv[1:]
def forbidden(*a, **k): raise d.Stop('THE TEST TOUCHED THE REAL MAC')
d.subprocess = j.subprocess = types.SimpleNamespace(Popen=forbidden, run=forbidden, DEVNULL=-3, PIPE=-1); d.hands.connect = forbidden
def check(what, ok, more=''):
    global bad, right
    right += bool(ok); bad += not ok
    if not ok: print(f'BAD  {what}\n       {str(more)[:900]}', flush=True)

# ---- the lines of Claude and the few dots, alone
for s, w in (('200,160 820,780 the chess game', ([200, 160, 820, 780], 'the chess game', '')), ('820,780 to 200,160 the game', ([200, 160, 820, 780], 'the game', '')), ('screen how to make a title', (None, 'how to make a title', '')), ('10,20 300,90 the export | open its folder and tell them', ([10, 20, 300, 90], 'the export', 'open its folder and tell them')), ('end the chess game', ('end', 'the chess game')), ('the arrow', None)): check(f'follow {s}', vigil.read(s) == w, vigil.read(s))
for s, w in (('5 min', 300), ('for 40 s', 40), ('20 minutes', 1200), ('2 hours', 7200), ('', None), ('they still think', None)): check(f'skip {s}', vigil.pause(s) == w, vigil.pause(s))
for s in ('follow 200,160 820,780 the chess game', 'follow screen the export | tell them', 'follow end'): check(f'a line: {s}', bool(j.MOVES.match(s)))
for s in ('Follow the arrow to the right.', 'follow the blue line'): check(f'no line: {s}', not j.MOVES.match(s))
for s in ('Just say “next” after each move.', 'Say next when you are ready.', 'Tell me when you are done.', 'Shall I go on with the others?', 'Do you want me to do the rest?'): check(f'hands it back: {s}', bool(j.HANDS_BACK.search(s)))
for s in ('Say: “Next, we make the first look.”', '- Say: “Next week works for me.”', 'Knight to f3.', 'The next move is yours.'): check(f'does not: {s}', not j.HANDS_BACK.search(s))

# ---- a made-up Mac. Its clock runs six times as fast.
SW, SH = 1512, 982; FAST = 6; base, real = 5000., time.monotonic(); j.clock = d.clock = lambda: base + (time.monotonic() - real) * FAST
class Watch:
    def __getattr__(self, n): return getattr(time, n)
    def sleep(self, s): time.sleep(s / FAST)
j.time = Watch()
page, logs, prompts, asked, pressed, talks, sizes, events, wrong = [], [], [], [], [], [], [], collections.deque(), []
j.SIGNS.draw = lambda *c, **k: page.extend((j.clock(), x) for x in c); d.page = lambda *c, **k: page.extend((j.clock(), x) for x in c); j.log = lambda *a: logs.append(' | '.join(str(x) for x in a[:2])); j.locked = lambda: False; j.speak = lambda w: None; j.bring = lambda s: None; j.files = lambda words, most=12: []; j.pointer = lambda: (5, 5); j.settle = lambda *a, **k: None; j.docked = lambda *a: []
world = {'app': 'Google Chrome', 'title': 'Play Chess Online', 'url': 'https://www.chess.example/play', 'moves': [], 'clock': 0, 'bar': None, 'text': '', 'rows': 0, 'behind': [], 'mouse': 0, 'pen': threading.Lock()}
RECT = [40, 60, 1400, 840]; BOARD = [300, 100, 560, 560]     # the window on the screen, and the board inside the window
def picture():
    """The whole screen, drawn from the state of the world."""
    i = Image.new('RGB', (SW, SH), (70, 90, 130)); p = ImageDraw.Draw(i); x, y, w, h = RECT; p.rectangle((0, 0, SW, 32), fill=(230, 230, 235)); p.text((1400, 8), time.strftime('%H:%M:%S'), fill=0); p.rectangle((x, y, x + w, y + h), fill=(250, 250, 250)); p.text((x + 20, y + 10), world['title'], fill=0)
    if world['moves'] is not None and world['app'] == 'Google Chrome':
        a, b, s = x + BOARD[0], y + BOARD[1], BOARD[2] / 8
        for r in range(8):
            for c in range(8): p.rectangle((a + c * s, b + r * s, a + c * s + s, b + r * s + s), fill=(235, 236, 208) if (r + c) % 2 == 0 else (119, 149, 86))
        men = {(7, 1): 0, (7, 2): 0, (6, 4): 0, (0, 1): 1, (0, 2): 1, (1, 4): 1}
        for f, t in world['moves']: men[t] = men.pop(f)
        for (r, c), black in men.items(): p.ellipse((a + c * s + 17, b + r * s + 12, a + c * s + 53, b + r * s + 62), fill=(40, 40, 40) if black else (250, 250, 250), outline=0, width=2)
        p.text((a + BOARD[2] - 60, b + 8), f'0:{int(j.clock()) % 60:02d}', fill=(200, 30, 30))     # a clock in a corner of the board, which never stands still
    if world['bar'] is not None: p.rectangle((x + 200, y + 300, x + 200 + 8 * world['bar'], y + 330), fill=(60, 130, 250)); p.text((x + 200, y + 350), world['text'], fill=0)
    if world['rows']:
        for n in range(world['rows']): p.rectangle((x + 100, y + 60 + 18 * n, x + 700, y + 72 + 18 * n), fill=(90, 160, 90))
    if world['app'] == 'DaVinci Resolve': p.rectangle((x + 60, y + 60, x + 1300, y + 200), fill=(30, 30, 34)); p.text((x + 90, y + 90), world['text'], fill=(255, 255, 255)); p.rectangle((x + 80, y + 240, x + 80 + 9 * len(world['text']), y + 420), fill=(200, 90, 40))
    return i
def ask(op='', wait=0, **q):
    if op == 'windows':
        return {'front': world['app'], 'screens': [[0, 0, SW, SH]], 'windows': [{'app': world['app'], 'title': world['title'], 'rect': RECT, 'pid': 1}] + [{'app': a, 'title': '', 'rect': RECT, 'pid': 2} for a in world['behind']]}
    if op == 'see':
        if not world['pen'].acquire(blocking=False): wrong.append('two pictures at once'); world['pen'].acquire()
        try:
            a, k = (RECT if q.get('window') else q.get('area') or RECT), q['scale']; i = picture().crop((a[0], a[1], a[0] + a[2], a[1] + a[3])); f = where + '/see.jpg'; i.resize((round(a[2] * k), round(a[3] * k)), Image.BILINEAR).save(f, quality=86); return {'file': f, 'area': list(a), 'scale': k, 'pointer': [700, 400], 'front': world['app']}
        finally: world['pen'].release()
    if op == 'words': return {'app': q.get('app') or world['app'], 'words': [world['title'], world['text'] or 'nothing', f'{int(j.clock())} s']}
    if op == 'focus': return {'label': '', 'role': 'canvas'}
    if op == 'hello': return {'seen': True}
    raise d.Stop('not made up: ' + op)
d.hands.ask = ask; d.scan = lambda *a, **k: {'app': world['app'], 'title': world['title'], 'window': list(RECT), 'items': [{'n': n + 1, 'role': 'button', 'label': f'Tool {n}', 'rect': [60 + 40 * n, 860, 20, 20]} for n in range(20)], 'url': world['url'], 'bundle': ''}

class Claude:
    """`mind` says what it answers: a function of the words it got. What it is asked again because something moved while it was thinking belongs to the look before."""
    signed = web = True; trouble = part = apps = ''; cost = n = good = turns = 0; version = 5; told = set(); pen, p = threading.Lock(), None; ai = True; slow = 1.6; whole, head = True, ''; mind = staticmethod(lambda words: ['skip'])
    def __init__(self): self.lines, self.past = collections.deque(), collections.deque(maxlen=6)
    def ready(self, *a, **k): pass
    def ask(self, words, picture=None, stay=False, *a):
        self.n += 1; self.turns += 1; n = self.n; prompts.append(words); asked.append(j.clock())
        if picture: sizes.append(Image.open(picture).size)
        self.head = words if not words.startswith(('While you', 'After your')) else self.head; rows = self.mind(self.head if self.whole else words)
        def play():
            time.sleep(self.slow / FAST)
            for r in rows: self.lines.append((n, r))
            self.lines.append((n, None))
        threading.Thread(target=play, daemon=True).start(); return n
    def hush(self): self.lines.clear()
    def writing(self, n): return ''
    def calm(self, n): return 0, True
    def again(self, n): return False
    def drop(self, ahead=True): self.turns = 0; talks.append(j.clock())
    def rest(self): pass
    def check(self): return True
J = j.Jarvis(); J.mind = M = Claude(); J.off = 0; J.eyes.now, J.eyes.words, J.eyes.allowed = {**d.scan(), 'name': world['app'], 'at': 0, 'behind': False}, [], True; J.eyes.story = lambda first: ''; J.eyes.forget = lambda: None; J.guide = lambda v: ''; J.brief = lambda who: ''; J.second = False
J.room.look = lambda *a: None; J.keeper.wire.ask = ask; J.keeper.start(); carry = J.carry
def does(verb, rest, v, job):
    if verb not in ('click', 'type', 'open', 'key', 'show', 'tap', 'drag'): return carry(verb, rest, v, job)
    pressed.append(f'{verb} {rest}'); hook = world.get('hook'); hook and hook(verb, rest); return f'{verb} {rest}'
J.carry = does; act = J.hand.act
J.hand.act = lambda p: p.do() if p.code in ('claude', 'card away', 'leave it', 'choice') else (pressed.append(p.code), print(p.code)); at = [100.]
def spin(t, until=lambda: False):
    end = j.clock() + t
    while j.clock() < end and not until():
        J.eyes.now.update({**d.scan(), 'name': world['app'], 'at': j.clock(), 'behind': world['app'] == 'Claude'})
        while events: J.told(events.popleft())
        while J.hand.done: J.finished(J.hand.done.popleft())
        J.write(); J.think(); J.goes_along(); time.sleep(.002)
    return until()
def say(text, after=2.6, gap=.2):
    a = at[0]; J.event({'ev': 'voice', 'on': True, 't': j.clock()}); w = text.split()
    for n in range(1, len(w) + 1): at[0] += gap; J.event({'ev': 'words', 'text': ' '.join(w[:n]), 'final': False, 'from': a, 'to': at[0], 't': j.clock()}); spin(gap)
    t = j.clock(); J.event({'ev': 'voice', 'on': False, 't': t}); spin(.2); J.event({'ev': 'words', 'text': text, 'final': True, 'from': a, 'to': at[0], 't': j.clock()}); at[0] += .5; spin(after); return t
def card(): return (j.front.what or {}).get('text', '') if j.front.card else ''
def idle(): return not J.hand.busy() and not J.hand.done
def fresh(**w):
    J.hand.stop(); spin(1); J.let_go(); J.done(); J.awake = J.near = J.hold = J.other = J.shy = J.crowd = J.asks = J.tidy = J.ink = 0; J.offer, J.asking, J.left, J.lies = [], None, None, None; J.skips.clear(); J.unanswered, J.missed = [0, 0], (-99, ''); J.offered_words = {}; j.front.card, j.front.what, j.front.under = 0, None, None; j.front.gone = j.front.put_away = -99; M.lines.clear(); M.turns = 0; M.past.clear(); M.slow = 1.6; J.pieces, J.grid = {}, None
    world.update(app='Google Chrome', title='Play Chess Online', url='https://www.chess.example/play', moves=[], bar=None, text='', rows=0, behind=[], hook=None); world.update(w)
    for x in (page, logs, prompts, asked, pressed, talks, sizes, wrong): x.clear()
mine = lambda n: ((6, 4), (4, 4)) if n == 0 else ((4, 4), (3, 4)) if n == 1 else ((7, 2), (4, 5))     # what the owner plays
theirs = lambda n: ((1, 4), (2, 4)) if n == 0 else ((0, 1), (2, 2)) if n == 1 else ((0, 2), (3, 5))
drawn = lambda since: [c for t, c in page if t >= since and c['a'] == 'line']
def corners_():
    """Where the board is in the picture that Claude got."""
    k = min(1, max(1400, .72 * SW) / SW); return round((RECT[0] + BOARD[0]) * k), round((RECT[1] + BOARD[1]) * k), round((RECT[0] + BOARD[0] + BOARD[2]) * k), round((RECT[1] + BOARD[1] + BOARD[3]) * k)
FOLLOW = 'follow {},{} {},{} the chess game'.format(*corners_())
def chess(words):
    """Knows whose turn it is, as Claude would see it on the board."""
    n = len(world['moves'])
    if words.startswith('Nobody') and n % 2: return ['skip']
    if 'why' in words.split('\n')[0]: return ['say Because it takes the middle.']
    if n >= 6: return ['say Checkmate. You won!', 'follow end']
    return ['sketch new', 'sketch green 500,500 500,420 500,340', f'say Move {n // 2 + 1}: your next one.\n'.strip()] + ([] if words.startswith('Nobody') else [FOLLOW])

def game():
    fresh(); M.mind = chess; say('Jarvis help me with this chess game', 6); a = J.vigils[0] if J.vigils else None
    check('the first help is there at once', card() == 'Move 1: your next one.' and drawn(0), (card(), logs, prompts)); check('and it stays with the game', a and a.what == 'the chess game' and a.host == 'chess.example' and a.app == 'Google Chrome', (J.vigils and vars(a), logs)); check('its place moves along with the window', a and max(abs(p - q) for p, q in zip(a.box, BOARD)) < 2, a and a.box)
    check('the sign says so', any('I stay with it' in c.get('text', '') for _, c in page if c['a'] == 'jarvis'), [c.get('text') for _, c in page if c['a'] == 'jarvis']); check('a new version waits for that', os.path.exists(j.ALONG)); check('Claude hears that nobody shall have to say next', 'goes on for longer' in prompts[0], prompts[0][:900])
    k = len(asked); spin(25); check('nothing moves but the clock: nobody is asked', len(asked) == k, prompts[k:])
    for n in range(3):
        world['moves'].append(mine(n)); spin(5); k = len(asked); check(f'move {n + 1}, the other side thinks: the old help stays', card() == f'Move {n + 1}: your next one.' and not J.hand.busy(), (card(), logs[-3:]))
        t = j.clock(); world['moves'].append(theirs(n)); want = f'Move {n + 2}: your next one.' if n < 2 else 'Checkmate. You won!'; ok = spin(12, lambda: card() == want); check(f'move {n + 1}, the other side has moved: the next help comes by itself', ok, (card(), logs[-4:], prompts[-1][:500])); took.append(j.clock() - t); spin(1.5)
        if n < 2: check('with a new arrow in place of the old one', len(drawn(t)) == 1 and any(c['a'] == 'clear' and c.get('what') == 'marks' for u, c in page if u >= t), [c for u, c in page if u >= t][:9])
    p = next(x for x in prompts if x.startswith('Nobody')); check('Claude knows why it looks', all(s in p for s in ('the chess game', 'help me with this chess game', 'has come to rest', 'Move 1: your next one.', 'It is at {},{} {},{}'.format(*corners_()))), p[:900])
    check('the game is over, and so is that', not J.vigils and not os.path.exists(j.ALONG), J.vigils); check('nobody had to say anything', sum(x.startswith('They said') for x in prompts) == 1, [x[:60] for x in prompts]); check('no look too many', len(asked) <= 8, len(asked))
    check('Claude always got the whole screen', set(sizes) == {(1400, round(SH * 1400 / SW))}, set(sizes)); check('never two pictures at once', not wrong, wrong); check('no question to its owner', not J.offer and not J.asking)
took = []

def talk():
    """What its owner says in the middle of the game."""
    fresh(); M.mind = chess; say('Jarvis guide me through this chess game', 6); k = len(asked)
    say('why this move', 4); check('a question in between is answered', card() == 'Because it takes the middle.' and len(asked) == k + 1, (card(), prompts[k:])); check('Claude knows then that it stays with it', 'You stay with this by yourself' in prompts[-1] and 'follow end' in prompts[-1], prompts[-1][:900]); check('and it goes on', len(J.vigils) == 1)
    k = len(asked); say('next', 4); check('"next" means the game, and no song', len(asked) == k + 1 and not pressed, (pressed, logs[-3:]))
    k = len(asked); M.slow = 5; world['moves'] += [mine(0), theirs(0)]; ok = spin(6, lambda: J.hand.busy()); check('it looks', ok); said = len([x for x in prompts if x.startswith('They said')]); M.slow = 1.6; M.mind = lambda words: ['say Paris.'] if 'capital' in words.split('\n')[0] else chess(words); say('Jarvis what is the capital of France', 3); check('and gets its answer', any(c.get('text') == 'Paris.' for _, c in page if c['a'] == 'card'), (card(), logs[-3:])); check('the words of its owner come first', len([x for x in prompts if x.startswith('They said')]) == said + 1, ([x[:80] for x in prompts[k:]], logs[-6:])); spin(9, lambda: 'Move 2' in card()); check('and then it looks again by itself', 'Move 2' in card(), (card(), [x[:80] for x in prompts[k:]], logs[-5:]))
    spin(2); k = len(asked); say('mummy I am coming in five minutes', 3); check('words for somebody in the room change nothing', len(J.vigils) == 1 and 'Move 2' in card(), (card(), logs[-3:]))
    say('wait', 2); check('"wait" is no "stop"', len(J.vigils) == 1, logs[-2:]); say('thank you', 2); check('nor is "thank you"', len(J.vigils) == 1, logs[-2:])
    say('stop', 1.5); check('"stop" ends it', not J.vigils and 'stay no longer' in str([c.get('small') for _, c in page if c['a'] == 'jarvis'][-6:]), ([c for _, c in page if c['a'] == 'jarvis'][-3:], logs[-2:])); k = len(asked); world['moves'].append(mine(1)); spin(8); check('and then nobody looks any more', len(asked) == k, prompts[k:])
    fresh(); M.mind = chess; say('Jarvis help me with this chess game', 6); J.watches(False); check('closed eyes end it', not J.vigils); J.watches(True); M.mind = chess; say('Jarvis help me with this chess game', 6); check('and it can begin again', len(J.vigils) == 1); J.sleep(); check('asleep it stays with nothing', not J.vigils); J.off = 0

def hidden():
    """Another window lies over it."""
    fresh(); M.mind = chess; say('Jarvis help me with this chess game', 6); k = len(asked); world.update(app='WhatsApp', title='Chats', url='', behind=['Google Chrome']); spin(8); check('another window is no news of the game', len(asked) == k, prompts[k:]); world['moves'] += [mine(0), theirs(0)]; spin(6); check('and nobody looks under it', len(asked) == k)
    world.update(app='Google Chrome', title='Play Chess Online', url='https://www.chess.example/play', behind=[]); ok = spin(9, lambda: 'Move 2' in card()); check('back at the game: the next help', ok, (card(), logs[-3:]))
    spin(2); k = len(asked); world.update(url='https://mail.example/inbox', title='Inbox', moves=None); spin(6); check('another website in the same window is no news either', len(asked) == k, prompts[k:]); world.update(app='Claude', title='Claude', url=''); spin(4); check('the window of Claude is never looked at', len(asked) == k)

def private():
    """Chats, mails and money pages: into these it does not look by itself, unless what it stays with is there."""
    CHROME = dict(app='Google Chrome', moves=None, bar=None); WA = dict(app='WhatsApp', title='Rohan', url='', moves=None)
    def mind(words): return ['say Time to charge it.', 'follow end'] if words.startswith('Nobody') and 'has come.' in words.split('They wished')[1][:300] else ['say Next step.'] if words.startswith('Nobody') else ['follow screen the way to a title'] if 'step' in words.split('\n')[0] else ['follow screen the clock | tell them to charge the iPad', 'skip 40 s'] if 'iPad' in words.split('\n')[0] else ['follow screen what Rohan answers in WhatsApp | tell them']
    fresh(app='DaVinci Resolve', title='Project', url='', moves=None, text='Media page'); M.mind = mind; say('Jarvis show me step by step how to make a title', 5); k, s = len(asked), len(sizes)
    world.update(WA); spin(6); check('a chat in front: no look, although the whole screen counts', len(asked) == k, prompts[k:]); world.update(CHROME, url='https://netbanking.bigbank.example/', title='Accounts'); spin(6); check('a bank as well', len(asked) == k, prompts[k:]); world.update(app='DaVinci Resolve', title='Project', url='', text='Effects open'); ok = spin(9, lambda: len(asked) > k); spin(1); check('back at it, it goes on', ok and len(sizes) == s + 1, (len(asked), logs[-3:]))
    fresh(**WA); M.mind = mind; say('Jarvis remind me in forty seconds to charge my iPad', 4); s = len(sizes); ok = spin(60, lambda: 'charge' in card()); check('a reminder comes in front of a chat too', ok, (card(), logs[-3:], prompts[-1][:400])); check('but without a picture of the chat, and Claude knows why', len(sizes) == s and 'never look by yourself' in prompts[-1], (len(sizes), s, prompts[-1][-500:]))
    fresh(**WA); M.mind = mind; say('Jarvis tell me when Rohan answers', 5); k = len(asked); s = len(sizes); world.update(title='Rohan (1)', bar=30, text='Yes, Friday is fine'); ok = spin(12, lambda: len(asked) > k); spin(1); check('asked to watch that chat, it does', ok and len(sizes) == s + 1, (logs[-3:],))

def steps():
    """A way through a program, step by step, that its owner walks."""
    fresh(app='DaVinci Resolve', title='Project', url='', moves=None, text='Media page'); way = ['Edit page', 'Effects open', 'Title on the timeline', 'Title written']
    def mind(words):
        t = world['text']; n = (['Media page'] + way).index(t); return ['ring 100,900 Here', f'say Step {n + 1}: go on here.'] + ([] if words.startswith('Nobody') else ['follow screen how to make a title']) if n < 4 else ['say Done, your title is there.', 'follow end']
    M.mind = mind; say('Jarvis show me step by step how to make a title here', 6); check('the first step', card() == 'Step 1: go on here.' and len(J.vigils) == 1, (card(), logs)); check('its ring stays until that is done', J.tidy > j.clock() + 300, J.tidy - j.clock())
    for n, t in enumerate(way): world['text'] = t; want = f'Step {n + 2}: go on here.' if n < 3 else 'Done, your title is there.'; ok = spin(12, lambda: card() == want); check(f'step {n + 1} is done: the next one comes by itself', ok, (card(), logs[-3:])); spin(1)
    check('and then it is over', not J.vigils); check('nobody had to say anything', sum(x.startswith('They said') for x in prompts) == 1)

BAR = [round(n * min(1, 1400 / SW)) for n in (RECT[0] + 150, RECT[1] + 280, RECT[0] + 1100, RECT[1] + 380)]
def render():
    """It waits for something and then does what they wished."""
    fresh(app='Media Encoder', title='Queue', url='', moves=None, bar=0, text='Rendering 0 %'); M.mind = WAITS
    say('Jarvis tell me when the render is done and open the folder', 5); check('it waits for the render', len(J.vigils) == 1 and J.vigils[0].then == 'open its folder and tell them', logs); k = len(asked)
    for n in range(1, 61): world.update(bar=n * 100 / 60, text=f'Rendering {n * 100 // 60} %'); spin(3)
    looks = len(asked) - k; check('three minutes of a bar that grows cost only a few looks', looks <= 4, looks); check('and nothing was opened before the time', not pressed, pressed)
    world.update(text='Export finished'); ok = spin(17, lambda: bool(pressed)); check('it is done: the folder opens by itself', ok and pressed == ['open F0'], (pressed, logs[-3:])); spin(3); check('and it tells them', card().startswith('Your film is ready') and not J.vigils, (card(), J.vigils))

WAITS = lambda words: (['open F0', 'say Your film is ready, and its folder is open.', 'follow end'] if 'finished' in world['text'] else ['skip']) if words.startswith('Nobody') else ['follow {},{} {},{} the render | open its folder and tell them'.format(*BAR)]
def behind():
    """The same behind another window: only its words can be read there."""
    M.mind = WAITS; fresh(app='Media Encoder', title='Queue', url='', moves=None, bar=0, text='Rendering 0 %'); say('Jarvis tell me when the render is done and open the folder', 5); world.update(app='Google Chrome', title='Mail', moves=None, behind=['Media Encoder'], bar=None); k = len(asked)
    for n in range(1, 21): world['text'] = f'Rendering {n * 5} %'; spin(2)
    check('numbers that count behind another window are no news', len(asked) == k, prompts[k:]); world['text'] = 'Export finished'; ok = spin(16, lambda: bool(pressed)); check('done, although its window lies behind another one', ok and 'Export finished' in prompts[-1], (pressed, logs[-3:], prompts[-1][:600]))

def shows():
    """Without a wish for it nothing is pressed."""
    fresh(); M.mind = lambda words: ['tap 500,500 the pawn', 'say Pawn to e5.'] if words.startswith('Nobody') else ['say Pawn to e4.', FOLLOW]; say('Jarvis help me with this chess game', 6); world['moves'] += [mine(0), theirs(0)]; ok = spin(10, lambda: card() == 'Pawn to e5.'); check('by itself it shows and tells, and presses nothing', ok and not pressed, (card(), pressed))

def clock():
    """Only the time counts."""
    fresh(); M.mind = lambda words: ['say Twenty minutes are over.', 'follow end'] if words.startswith('Nobody') else ['follow screen the tea | tell them', 'skip 60 s']; say('Jarvis remind me in one minute about the tea', 4); k = len(asked); t = j.clock(); world['title'] = 'Something else'; spin(40); check('nothing before the time', len(asked) == k, prompts[k:]); ok = spin(40, lambda: 'over' in card()); check('and then it says so', ok and 50 < j.clock() - t < 75, (card(), j.clock() - t))

def work():
    """Forty rows, one after the other."""
    fresh(app='Numbers', title='Leads', url='', moves=None); M.slow = .5
    world['hook'] = row
    def mind(words):
        n = world['rows']
        if n >= 40: return ['say All 40 rows are done.']
        return [f'type {n + 1} Row {n + 1}', f'doing Row {n + 1} of 40', f'look rows {n + 2} to 40 are left' if n < 39 else 'look']
    M.mind = mind; say('Jarvis write the city into all 40 rows', 1); ok = spin(260, lambda: card() == 'All 40 rows are done.'); check('forty rows without a word in between', ok and world['rows'] == 40, (world['rows'], card(), logs[-2:])); check('it says how far it is', any(c['a'] == 'task' and c['text'] == 'Row 23 of 40' for _, c in page), [c for _, c in page if c['a'] == 'task'][-2:])
    check('a long talk is followed by a fresh one, which knows the task', len(talks) >= 1 and any(x.startswith('You are in the middle of a long task') and 'write the city into all 40 rows' in x and 'are left' in x for x in prompts), (len(talks), [x[:200] for x in prompts if x.startswith('You are')])); check('nobody was asked to say go on', sum(x.startswith('They said') for x in prompts) == 1)

def row(verb, rest):
    if verb == 'type': world['rows'] += 1
def back():
    """Claude wants to hand it back."""
    fresh(app='Numbers', title='Leads', url='', moves=None); M.slow = .5; world['hook'] = row; seen = []
    def lazy(words):
        n = world['rows']; seen.append(words)
        if n < 5: return [f'type {n + 1} Row {n + 1}', 'look']
        if n == 5 and not any('never want to say next' in x for x in seen): return ['say Five are done. Shall I go on with the others?']
        return [f'type {n + 1} Row {n + 1}', 'look'] if n < 9 else ['say All nine are done.']
    M.mind = lazy; say('Jarvis write the city into the nine rows', 1); ok = spin(90, lambda: card() == 'All nine are done.'); check('"shall I go on" is no question for its owner', ok and world['rows'] == 9 and not J.offer, (world['rows'], card(), logs[-2:])); check('and it was taken off the card', not any('Shall I go on' in (c.get('text') or '') and not c.get('more') for _, c in page if c['a'] == 'card'), [c for _, c in page if c['a'] == 'card'])

def stuck():
    """It does not get on."""
    fresh(app='Numbers', title='Leads', url='', moves=None); M.slow = .3; M.mind = lambda words: ['key tab', 'look']; say('Jarvis fill in the rest of the list', 1); spin(120, idle); check('nothing changes any more: it stops by itself and says why', idle() and any('nothing changes' in l for l in logs) and len(pressed) < 14, (len(pressed), logs[-2:])); check('Claude was told before', any('exactly the same for five looks' in x for x in prompts))

def early():
    """It said "in 30 min", and the render is done after one."""
    fresh(app='Media Encoder', title='Queue', url='', moves=None, bar=0, text='Rendering 0 %'); M.mind = lambda words: WAITS(words) if 'finished' in world['text'] or not words.startswith('Nobody') else ['skip 30 min']; say('Jarvis tell me when the render is done and open the folder', 5)
    for n in range(1, 25): world.update(bar=n * 4, text=f'Rendering {n * 4} %'); spin(2.5)
    a = J.vigils[0] if J.vigils else None; k = len(asked); check('it set itself a time', a and a.due - j.clock() > 1000, a and a.due - j.clock()); check('and asks no more until then, although the bar grows', k <= 3, k); world.update(bar=100, text='Export finished'); ok = spin(12, lambda: bool(pressed)); check('but when it is done before that, it sees it', ok and pressed == ['open F0'], (pressed, logs[-3:]))

def between():
    """Its owner says something in the middle of forty rows, and has the mouse for a moment."""
    fresh(app='Numbers', title='Leads', url='', moves=None); M.slow = .5; world['hook'] = row; at_, spot = [0], [5]
    def mind(words):
        n = world['rows']; asks = words.startswith('They said')
        if 'mummy' in words: return ['skip']     # it does not even go on by itself then
        if asks and 'how many' in words: return [f'say {n} rows so far.', f'type {n + 1} Row {n + 1}', f'look rows {n + 2} to 40 are left']
        return ['say All 40 rows are done.'] if n >= 40 else [f'type {n + 1} Row {n + 1}', f'look rows {n + 2} to 40 are left' if n < 39 else 'look']
    M.mind, M.whole = mind, False; say('Jarvis write the city into all 40 rows', 1); spin(60, lambda: world['rows'] >= 8); check('it is in the middle of it', 8 <= world['rows'] < 20 and J.hand.busy(), world['rows']); say('mummy I am coming in five minutes', 1); n = world['rows']; ok = spin(30, lambda: world['rows'] >= n + 4); check('words for somebody in the room do not end it', ok, (n, world['rows'], logs[-3:], [x[:160] for x in prompts[-2:]]))
    say('Jarvis how many rows are done', 1); n = world['rows']; ok = spin(30, lambda: world['rows'] >= n + 4); check('a question in between is answered', any('rows so far' in (c.get('text') or '') for _, c in page if c['a'] == 'card'), (card(), logs[-3:])); check('and the work goes on', ok, (n, world['rows'], logs[-3:])); check('Claude hears at every look what the long task was', 'write the city into all 40 rows' in prompts[-1], prompts[-1][:500])
    def hook(verb, rest):
        if verb == 'type' and world['rows'] >= 24 and not at_[0]: at_[0] = j.clock(); raise d.Stop('the owner moved the mouse')
        row(verb, rest)
    world['hook'] = hook; was, j.pointer = j.pointer, lambda: (5 + (int(j.clock() * 9) if at_[0] and j.clock() - at_[0] < 8 else 0), 5); ok = spin(200, lambda: world['rows'] >= 40); spin(6, idle); j.pointer = was; check('its owner takes the mouse for eight seconds: it waits, and then goes on to the end', ok and at_[0] and world['rows'] == 40, (world['rows'], at_, logs[-4:])); check('and it says so', card().endswith('All 40 rows are done.'), (card(), logs[-3:])); M.whole = True
    say('stop', 1); fresh(app='Numbers', title='Leads', url='', moves=None); M.slow = .5; world['hook'] = row; M.mind = mind; say('Jarvis write the city into all 40 rows', 1); spin(30, lambda: world['rows'] >= 5); say('stop', 2); n = world['rows']; spin(6); check('"stop" ends the work at once', world['rows'] <= n + 1 and not J.hand.busy(), (n, world['rows']))

def several():
    """A game and a render at the same time."""
    fresh(); M.mind = chess; say('Jarvis help me with this chess game', 6); M.mind = lambda words: (['say The export is ready.', 'follow end the export'] if 'finished' in world['text'] else ['skip']) if words.startswith('Nobody') and 'the export' in words.split('They wished')[0] else ['follow screen the export | tell them'] if 'export' in words.split('\n')[0] else chess(words); say('Jarvis tell me when the export is done', 5); check('two at once', [a.what for a in J.vigils] == ['the chess game', 'the export'], [a.what for a in J.vigils])
    world['moves'] += [mine(0), theirs(0)]; ok = spin(20, lambda: 'Move 2' in card()); check('the game goes on', ok, (card(), logs[-4:])); world['text'] = 'finished'; world['bar'] = 50; ok = spin(24, lambda: 'export' in card()); check('and the export is told', ok, (card(), logs[-4:])); check('only that one is over', [a.what for a in J.vigils] == ['the chess game'], [a.what for a in J.vigils])

def life():
    """It does not look for ever."""
    global base
    fresh(); M.mind = chess; say('Jarvis help me with this chess game', 6); a = J.vigils[0]; a.stirred = a.asked = j.clock() - 41 * 60; spin(1); check('after forty minutes without a move it ends', not J.vigils and any('stays no longer' in l for l in logs), logs[-2:])
    v = vigil.Vigil('x', 'x', 0, None); v.begins(0); n = [v.ends(0, 'skip') or v.wait for _ in range(8)]; check('looks that bring nothing become rarer, but who is helped does not wait long', n == [0, 0, 1, 2, 3, 5, 8, 8], n); w = vigil.Vigil('x', 'x', 0, None, 'tell them'); w.begins(0); n = [w.ends(0, 'skip') or w.wait for _ in range(8)]; check('waiting for a render, it looks less often', n == [0, 0, 2, 5, 10, 20, 30, 30], n);
    w = vigil.Vigil('tea', 'x', 0, None, 'tell them'); w.rests(0, 60); check('a time is a time', not w.ready(59) and w.ready(60) == 'time'); w.begins(60); w.ends(61, 'way'); check('its owner spoke just then: it comes right after that', w.ready(62) == 'time'); w.begins(62); w.ends(63, 'skip', 60); check('and once more in a minute', not w.ready(100) and w.ready(123) == 'time'); w.begins(123); w.ends(124, 'fail'); check('no Claude at that moment: it tries again', w.ready(140) == 'time'); v.ends(0, 'help', told='a'); check('and after a help it is quick again', v.wait == 0 and v.skips == 0)
    v.fails = 0; n = [v.ends(0, 'fail') or v.wait for _ in range(5)]; check('trouble: it tries again at once, and then it waits longer and longer', n == [.5, 2, 4, 8, 15], n)
    v = vigil.Vigil('the chess game', 'x', 0, [0, 0, 90, 90], 'play it', '', '', [0, 0, 90, 90]); import numpy as np; p = np.zeros((64, 64, 3), dtype=np.int16); one, two = p.copy(), p.copy(); one[5:15, 5:15] = 200; two[5:15, 5:15] = two[40:50, 40:50] = 200
    v.looked(p, .1); v.knows(); v.begins(1); v.steps(2, ['pawn'], p); n = []
    for t in range(1, 30): v.looked(one if t < 12 else two, 2 + t * .1 + (.2 if t > 11 else 0)); v.ready(v.now) and n.append((round(v.now, 1), v.ready(v.now)))
    check('its own move is no news, the answer to it is', n and n[0][1] == 'changed' and 3.9 < n[0][0] < 4.4, n[:3])

# ---- what it does itself, and what can go wrong with that
def plays(words):
    """Claude plays the white men itself, as it would see the board."""
    n, box = len(world['moves']), world['bar'] is not None
    if world['app'] != 'Google Chrome': return ['key cmd w', 'doing Back to the board']
    if box: return ['key escape', 'doing That box is in the way']
    if n >= 6: return ['say Checkmate. I won!', 'follow end']
    return ['skip'] if n % 2 else [f'drag 500,500 500,420 man number {n // 2 + 1}', f'doing Move {n // 2 + 1}, for the middle'] + ([] if words.startswith('Nobody') else [FOLLOW + ' | play every move yourself until the game is over'])
def board(lost=(), box=(), away=(), think=1.5):
    """The page of the game. In which drags the click is lost, after which own moves a box lies over it, and after which one something else comes to the front."""
    count = [0]
    def answers(n):
        if len(world['moves']) == 2 * n + 1: world['moves'].append(theirs(n))
    def hook(verb, rest):
        n = len(world['moves']) // 2
        if verb == 'drag':
            count[0] += 1
            if count[0] in lost or len(world['moves']) % 2 or world['bar'] is not None or n > 2: return
            world['moves'].append(mine(n))
            if n + 1 in box: world.update(bar=40, text='Are you still there?')
            elif n + 1 in away: world.update(app='WhatsApp', title='Chats', url='', behind=['Google Chrome'])
            else: threading.Timer(think / FAST, answers, [n]).start()
        elif rest.startswith('escape') and world['bar'] is not None: world.update(bar=None, text=''); threading.Timer(think / FAST, answers, [n]).start()
        elif rest.startswith('cmd w') and world['app'] == 'WhatsApp': world.update(app='Google Chrome', title='Play Chess Online', url='https://www.chess.example/play', behind=[]); threading.Timer(think / FAST, answers, [n]).start()
    world['hook'] = hook
nobody = lambda: sum(x.startswith('They said') for x in prompts) == 1
small = lambda: [c.get('small') or '' for _, c in page if c['a'] == 'jarvis']

def itself():
    """It plays the game itself, to the end."""
    fresh(); M.mind = plays; board(); say('Jarvis play against the bot and win', 3); a = J.vigils[0] if J.vigils else None; check('its first move, and it stays', a and a.then.startswith('play every move') and len(pressed) == 1, (pressed, logs)); ok = spin(60, lambda: 'Checkmate' in card()); check('it plays to the end by itself', ok and not J.vigils, (card(), logs[-4:])); check('nobody had to say anything', nobody()); check('no move twice', len(pressed) == 3, pressed); check('and it did not look for nothing', len(asked) <= 5, [x[:90] for x in prompts])
    check('the sign says its last move and what it waits for', any('the other side thinks' in s for s in small()) and any(c.get('text') == 'Move 2, for the middle' for _, c in page if c['a'] == 'jarvis'), [c for _, c in page if c['a'] == 'jarvis'][-9:]); check('Claude hears what it did', any('dragged' in x or 'man number 1' in x for x in prompts[1:]), prompts[-1][:900]); check('and that no second look is needed', 'When a step is due, do it now' in prompts[-1], prompts[-1][:1200])

def twice():
    """In every look it writes down the place once more, and forgets what it does there by itself."""
    fresh(); M.mind = lambda words: plays(words) + ([FOLLOW] if words.startswith('Nobody') and world['app'] == 'Google Chrome' and len(world['moves']) in (2, 4) else []); board(); say('Jarvis play against the bot and win', 3); ok = spin(60, lambda: 'Checkmate' in card()); check('it goes on playing all the same', ok and len(pressed) == 3, (card(), pressed, [(a.what, a.then) for a in J.vigils], logs[-4:]))
    fresh(); M.mind = plays; board(think=600); say('Jarvis play against the bot and win', 4); M.mind = lambda words: ['say Your move.', FOLLOW]; say('Jarvis from now on I play myself', 4); check('but when they want to play themselves, it only helps', len(J.vigils) == 1 and not J.vigils[0].then, [(a.what, a.then) for a in J.vigils])

def lost():
    """A click that went nowhere, a box over the board, and a window that came to the front."""
    fresh(); M.mind = plays; board(lost=(2, 3)); say('Jarvis play against the bot and win', 3); t = j.clock(); ok = spin(70, lambda: 'Checkmate' in card()); check('two clicks are lost: it notices that, and plays on to the end', ok, (card(), logs[-4:], len(asked))); check('Claude knows that it went nowhere', any('went nowhere' in x for x in prompts), [x[:300] for x in prompts]); check('nobody had to say anything', nobody()); check('within a few seconds', j.clock() - t < 40, j.clock() - t)
    fresh(); M.mind = plays; board(box=(1,)); say('Jarvis play against the bot and win', 3); ok = spin(90, lambda: 'Checkmate' in card()); check('a box over the board: it puts it away and plays on', ok and 'key escape' in pressed, (card(), pressed, logs[-4:]))
    fresh(); M.mind = plays; board(away=(2,)); say('Jarvis play against the bot and win', 3); ok = spin(90, lambda: 'Checkmate' in card()); check('something else comes to the front with its own click: it goes back and plays on', ok and 'key cmd w' in pressed, (card(), pressed, logs[-4:], len(J.vigils))); check('and Claude knows why it looks', any('something else is in front of it' in x for x in prompts), [x[:300] for x in prompts])
    fresh(); M.mind = plays; board(); say('Jarvis play against the bot and win', 3); was, j.pointer = j.pointer, lambda: (400, 300); world.update(app='WhatsApp', title='Chats', url='', behind=['Google Chrome']); k = len(asked); spin(20); j.pointer = was; check('when its owner goes somewhere else, it stays away from there', len(asked) == k and len(J.vigils) == 1, [x[:200] for x in prompts[k:]]); check('and the sign says what it waits for', any('in front again' in s for s in small()), small()[-5:])

def again():
    """A long task that gets stuck is not over."""
    fresh(app='Numbers', title='Leads', url='', moves=None); M.slow = .3; no = [6]
    def hook(verb, rest):
        if world['rows'] >= 5 and no[0]: no[0] -= 1; raise d.Trouble('FAILED', 'there is nothing that can be written into')
        row(verb, rest)
    world['hook'] = hook
    def mind(words): n = world['rows']; return ['say All 12 rows are done.'] + (['follow end'] if words.startswith('Nobody') else []) if n >= 12 else [f'type {n + 1} Row {n + 1}', 'look rows are left']
    M.mind = mind; say('Jarvis write the city into all 12 rows', 1); ok = spin(90, lambda: card() == 'All 12 rows are done.'); check('six times it does not work, and it still gets to the end', ok and world['rows'] == 12, (world['rows'], card(), logs[-4:])); check('it said that it tries another way', any('another way' in s for s in small()), small()[-9:]); check('Claude hears that it must be another way', any('Never try the same a third time' in x for x in prompts) and any('got stuck' in x for x in prompts if x.startswith('Nobody')), [x[:200] for x in prompts][-4:]); check('nobody had to say anything', nobody())
    fresh(app='Numbers', title='Leads', url='', moves=None); world['hook'] = lambda verb, rest: (_ for _ in ()).throw(d.Trouble('FAILED', 'there is no such button')); M.slow = .3; M.mind = lambda words: ['click "Go"', 'look']; say('Jarvis click the go button', 1); spin(30, idle); spin(12); check('a short wish that does not work ends there', not J.vigils and any('NOT DONE' in l for l in logs), (logs[-3:], J.vigils))
    fresh(); M.mind = plays; board(); say('Jarvis play against the bot and win', 3); world['hook'] = lambda verb, rest: (_ for _ in ()).throw(d.Trouble('FAILED', 'the board does not take it')); vigil.Vigil.AGAIN = (.5, 1, 2, 3, 3, 3, 3, 3, 3); ok = spin(220, lambda: not J.vigils); check('when nothing helps at all, it says at the end what is in the way', ok and 'What is in the way: the board does not take it' in card(), (card(), logs[-3:])); check('and before that it said that it is stuck and keeps trying', any('I am stuck here, and I keep trying' in (c.get('text') or '') for _, c in page if c['a'] == 'card'))

def kept():
    """Jarvis is started anew in the middle of it, or closed by its owner."""
    fresh(); M.mind = plays; board(think=600); say('Jarvis play against the bot and win', 4); J.keeps(); n = j.Jarvis(); n.off = 0; n.goes_back(); a = n.vigils[0] if n.vigils else None; check('started anew, it goes on', a and (a.what, a.then) == (J.vigils[0].what, J.vigils[0].then) and list(a.done) == list(J.vigils[0].done) and a.box, (n.vigils, logs[-2:])); check('only its owner can read what it keeps', oct(os.stat(j.TASKS).st_mode)[-3:] == '600')
    q = json.load(open(j.TASKS)); q['at'] -= 1200; json.dump(q, open(j.TASKS, 'w')); n = j.Jarvis(); n.off = 0; n.goes_back(); check('after twenty minutes it does not begin by itself', not n.vigils and n.parted[1], n.vigils); J.keeps(); n = j.Jarvis(); n.off = 1; n.goes_back(); check('and never when it is asleep', not n.vigils)
    J.sleep(); check('closed by its owner, it is over', not J.vigils); n = j.Jarvis(); n.off = 0; n.goes_back(); check('also after a new start', not n.vigils and n.parted[1]); J.off = 0; J.awake = 0; world['moves'] = []; board(); say('Jarvis continue the chess game', 4); check('but it knows what it was, when they come back to it', 'you stayed with this, and it was not over yet' in prompts[-1] or any('it was not over yet' in x for x in prompts[-2:]), prompts[-1][:900]); ok = spin(60, lambda: 'Checkmate' in card()); check('and goes on with it to the end', ok, (card(), logs[-3:]))

parts = {f.__name__: f for f in (game, talk, hidden, private, steps, render, early, behind, shows, clock, work, between, back, stuck, several, life, itself, twice, lost, again, kept)}
if not only:     # each in a process of its own, all at the same time
    import subprocess as s
    runs = [(n, s.Popen([sys.executable, '-B', os.path.realpath(__file__), n], stdout=s.PIPE, stderr=s.STDOUT, text=True)) for n in parts]
    for n, r in runs: out = r.communicate()[0].strip().split('\n'); a = re.fullmatch(r'(\d+) right, (\d+) wrong(.*)', out[-1]); right += int(a[1]) if a else 0; bad += int(a[2]) if a else 1; print(f'{n}: {out[-1]}' if a else f'{n}: broke off'); [print('  ' + x) for x in (out[:-1] if a else out)]
else:
    try: [parts[n]() for n in only]
    except Exception:
        import traceback; traceback.print_exc(); bad += 1
import shutil; shutil.rmtree(where, ignore_errors=True)
print(f'{right} right, {bad} wrong' + (f', the next help after {sum(took) / len(took):.1f} s' if took else ''), flush=True); os._exit(bool(bad))
