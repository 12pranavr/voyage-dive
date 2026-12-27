#!/usr/bin/env python3
"""A call that Jarvis hears by itself, with made-up sentences only: what becomes advice and what a note, what counts without the name, and that the words of a client never count as a wish.
No window, no microphone, no sound, nothing goes to Claude. Takes a second: checks/far.py"""
import json, os, sys, tempfile, time
os.environ['JARVIS_DRY'] = '1'; os.environ['JARVIS_KEPT'] = tempfile.mkdtemp() + '/'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import call, jarvis
bad = 0
def check(what, got, want=True):
    global bad
    ok = got == want; bad += not ok; print(('ok   ' if ok else 'BAD  ') + what + ('' if ok else f'\n       got  {got!r}\n       want {want!r}'))

# ---- what the ears for a call write wrong
for said, right in (('our budget is one and a half lax, another agency', 'our budget is one and a half lakhs, another agency'), ('maybe we can start after the valley.', 'maybe we can start after Diwali.'), ('We need for reels every month', 'We need four reels every month'),
                    ('we want 4 deals per month', 'we want 4 reels per month'), ('He lacks time for this', 'He lacks time for this'), ('we have good deals and offers', 'we have good deals and offers'), ('the valley is green', 'the valley is green'), ('We need for the reels a plan', 'We need for the reels a plan')): check('right: ' + said, call.put_right(said), right)

# ---- advice from words that are not final yet, once, and without jumping
c = call.Call(folder=tempfile.mkdtemp() + '/'); c.begins('com.example.call 1'); c.began -= 600
advice = lambda: [k for w, k in c.news if w == 'advice']
for t in ('Your', 'Your price', 'Your price is', 'Your price is too', 'Your price is too much', 'Your price is too much for us', 'Your price is too much for us and'): c.catches(t)
check('the price brings advice while they still speak', advice(), ['price'])
c.adds('them', 'Your price is too much for us and we have a budget of 2 lakhs per month.', time.time() - 4, .95)
check('the final words bring it no second time', advice(), ['price']); check('their budget is a note', [n for n in c.notes if n[0] == 'Budget'], [('Budget', '2 lakhs per month')])
c.catches('I have to ask'); c.catches('I have to ask my partner first'); check('the next thing brings the next advice', advice(), ['price', 'decides'])
c.adds('them', 'I have to ask my partner first.', time.time() - 2, .9); check('who decides is a note', ('Decides', 'their partner') in c.notes)
c.adds('them', 'Namage tingaligge nalku reels beku bele tumba jasti', time.time() - 2, .52); check('a language it does not know makes no notes', [n for n in c.notes if n[0] in ('Wants', 'Needs')], [])
check('and still the price in Kannada brings advice', [k for k, (w, *_) in call.TACTICS.items() if w.search('Naal Koreels Beku Bele Tumba Jasti Ai')], ['price'])
for said, want in (('nanu yochane madthini', 'think'), ('soch ke batata hoon', 'think'), ('nanna partner na kelabeku', 'decides'), ('papa se puchna padega', 'decides'), ('price zyada hai', 'price')): check('Kannada or Hindi: ' + said, [k for k, (w, *_) in call.TACTICS.items() if w.search(said)], [want])
check('but it is kept for Claude', 'nalku reels' in c.text())
c.adds('them', 'We need for reels every month before the valley.', time.time() - 2, .9); check('what they want, put right', [n for n in c.notes if n[0] in ('Wants', 'When')], [('Wants', 'four reels every month'), ('When', 'before Diwali')])
one = call.Call(folder=tempfile.mkdtemp() + '/'); one.begins('x 1')
for t in ('Can you give us a discount', 'Can you give us a discount because the price', 'Can you give us a discount because the price is too much'): one.catches(t)
check('two things in one sentence: the last one stands', [k for w, k in one.news if w == 'advice'], ['discount', 'price'])
check('a note without words is what they said last', (c.mark(''), c.notes[-1][0]), ('We need four reels every month before Diwali', 'Note'))
check('a note in the words of its owner', (c.mark('they want it by Friday'), c.notes[-1]), ('they want it by Friday', ('Note', 'they want it by Friday')))

# ---- what is an objection, and what only sounds like one, whole and while it still grows
def brings(said):
    whole, grows = [call.Call(folder=tempfile.mkdtemp() + '/') for _ in 'ab']
    for x in (whole, grows): x.begins('x 1'); x.began -= 600
    whole.adds('them', said, 0, .9); w = said.split()
    for i in range(len(w)): grows.catches(' '.join(w[:i + 1]))
    grows.adds('them', said, 0, .9); return [[k for w, k in x.news if w == 'advice'] for x in (whole, grows)]
for said, want in (('Your rates are on the higher side.', 'price'), ('Fifty thousand is too much.', 'price'), ('Itna budget nahi hai.', 'price'), ('Can you do it for thirty thousand?', 'discount'), ('Can you make it a little cheaper?', 'discount'), ('What does one reel cost?', 'charge'), ('Rate eshtu?', 'charge'), ('My father decides these things.', 'decides'), ('Partner se baat karni padegi.', 'decides'), ('I will revert to you by Monday.', 'think'), ('Thoda time chahiye.', 'think'),
                   ('Call me after Diwali.', 'later'), ("Let's do it next month.", 'later'), ('Baad mein dekhte hain.', 'later'), ('Have you worked with restaurants before?', 'trust'), ('What if nobody watches it?', 'trust'), ('Quotation bhej dijiye.', 'send'), ('We do it ourselves.', 'no need'), ('Namge beda.', 'no need'), ('How soon can you start?', 'ready'), ('My nephew can edit videos for free.', 'others'),
                   ('Too much.', 'price'), ('Two lakhs is a lot of money for us.', 'price'), ('I cannot decide this alone.', 'decides'), ('Let us talk again after Diwali.', 'later'), ('Can you come down to 80,000 rupees?', 'discount'), ('How much do you you charge for one film?', 'charge')): check('brings advice: ' + said, brings(said), [[want]] * 2)
for said in ('You have an expensive camera.', 'Our products are expensive, so the film must look premium.', "It's not expensive at all.", 'We give our customers a twenty percent discount.', 'Can you come down to our office in Jayanagar?', 'What do you think about this?', 'I am not sure if you can hear me.', 'We will launch the new menu next month.', 'We guarantee our customers fresh food.', 'We will send the details tomorrow.', 'No need to hurry.', 'We are happy with the script.', 'We already have a script.', 'I want to start a podcast.', 'How much do you know about our brand?', 'It is too much work for my team.'): check('brings nothing: ' + said, brings(said), [[], []])
# ---- the notes: amounts and days in every form, nothing twice, and the last word counts
def noted(*said):
    x = call.Call(folder=tempfile.mkdtemp() + '/'); x.begins('x 1')
    for t in said: x.adds('them', t, 0, .9)
    real = time.time; time.time = lambda: real() + 4     # and nothing more comes
    try: x.lives()
    finally: time.time = real
    return x.notes
for said, want in ((('Our budget is two and a half lakhs.',), [('Budget', 'two and a half lakhs')]), (('One point five lakhs is our limit.',), [('Budget', 'One point five lakhs')]), (('Around 1.5L we can do.',), [('Budget', '1.5L')]), (('Fifty to sixty thousand per month.',), [('Budget', 'Fifty to sixty thousand per month')]), (('Twenty-five thousand is what we have.',), [('Budget', 'Twenty-five thousand')]),
                   (('We can spend 50k.', 'Okay, we can go up to 70k.'), [('Budget', '70k')]), (('Two lakhs per month is fine.', 'Yes, two lakhs.'), [('Budget', 'Two lakhs per month')]), (('Our turnover is two crores.', 'My number is 98450 12345.', 'Another agency is asking for one lakh.'), []), (('I saw three videos of yours.',), []), (('We need four reels per month.', 'No, make it six reels per month.'), [('Wants', 'six reels per month')]), (('We need four reels per month.', 'And two videos per month.'), [('Wants', 'four reels per month'), ('Wants', 'two videos per month')]),
                   (('We need it by the 15th of January.',), [('When', 'by the 15th of January')]), (('We want it day after tomorrow.',), [('When', 'day after tomorrow')]), (('We need it in two weeks.',), [('When', 'in two weeks')]), (('Before Ugadi.', 'We need it after Ugadi.'), [('When', 'after Ugadi')]), (('We are not getting enough leads.',), [('Problem', 'not getting enough leads')]), (('Do we need to pay in advance?', 'I want to ask you something.'), []),
                   # the ears set a full stop at every breath, and write sums in their own way
                   (('Our budget is one.', '5 lakhs.'), [('Budget', '1.5 lakhs')]), (('Our budget is around.', 'One lack.', '50,000 rupees.'), [('Budget', 'one lakh 50,000 rupees')]), (('Our budget is 2 lakhs.', '3 reels per month.'), [('Budget', '2 lakhs'), ('Wants', '3 reels per month')]), (('One.5 lax is our limit.',), [('Budget', '1.5 lakhs')]), (('It is 12 blacks, not 2 lax.',), [('Budget', '12 lakhs')]),
                   (('We can spend 60 to 70,000 per month.',), [('Budget', '60 to 70,000 per month')]), (('3 lakh 50,000 rupees for everything.',), [('Budget', '3 lakh 50,000 rupees')]), (('Two lakhs for four reels is too expensive.',), [('Wants', 'four reels')]), (('I have to ask.', 'My partner first.'), [('Decides', 'their partner')]), (('One brand film and three reels per month.',), [('Wants', 'One brand film and three reels per month')])): check('notes: ' + ' '.join(said), noted(*said), want)
for said in ('Your audio lags, can you repeat?', 'The old video lacks a good story.', 'What do you need for videos?', 'We closed two deals for this month.'): check('stays: ' + said, call.put_right(said), said)

two = call.Call(folder=tempfile.mkdtemp() + '/'); two.begins('x 1'); two.adds('them', "We don't have.", 0, .9); two.adds('them', 'That kind of budget right now.', 0, .9); check('a breath in the middle of an objection', [k for w, k in two.news if w == 'advice'], ['price'])
check('the card has room for six, and an older day goes first', call.six([('Decides', 'a'), ('When', 'b'), ('Budget', 'c'), ('Wants', 'd'), ('Note', 'e'), ('When', 'f'), ('Needs', 'g')]), [('Decides', 'a'), ('Budget', 'c'), ('Wants', 'd'), ('Note', 'e'), ('When', 'f'), ('Needs', 'g')])
check('what came last never goes at once', call.six([('Note', str(i)) for i in range(6)] + [('Budget', 'x')])[-1], ('Budget', 'x'))

# ---- never both ears for one call
d = tempfile.mkdtemp() + '/'; os.makedirs(d + 'one'); f = d + 'one/live.ndjson'; row = lambda who, text: json.dumps({'speaker': {'source': who}, 'text': text, 'endEpochMs': (time.time() + 5) * 1000, 'startEpochMs': (time.time() + 4) * 1000}) + '\n'
k = call.Call(folder=d); k.begins('com.example.call 2'); open(f, 'w').write(row('mic', 'hello can you hear me')); k.look(); check('Flow with only its owner in it does not take over', k.own)
open(f, 'a').write(row('system', 'yes I can hear you')); k.look(); check('Flow hears them and it does not: Flow counts', (k.own, k.file == f), (False, True))
k = call.Call(folder=d); k.begins('com.example.call 3'); k.adds('them', 'Hello there.', 0, .9); k.look(); check('it hears them itself: Flow is left alone', k.own)
check('the names of the helpers', (call.begin('com.google.Chrome.helper', ['com.google.Chrome', 'com.google.Chrome.helper', 'com.apple.Music']), call.begin('com.apple.Safari', []), call.begin('com.apple.avconferenced', []), call.begin('us.zoom.xos', ['us.zoom.xos', 'us.zoom.caphost'])),
      (['com.google.Chrome'], ['com.apple.WebKit'], ['com.apple.avconferenced'], ['us.zoom.xos']))

# ---- the loudspeaker is not its owner
far = call.Far(c, None, '/nowhere'); far.line = object(); far.spoke = time.time()
c.adds('them', 'Can you open the proposal and close it again?', 0, .9)
check('their words out of the loudspeaker', far.theirs('open the proposal and close it again')); check('a wish of its owner with the name', far.theirs('Jarvis close it'), False); check('something else', far.theirs('make a note that they want four reels'), False)
c.adds('them', 'Yes.', 0, .9); check('their yes is no yes', far.theirs('yes')); far.spoke -= 10; far.last = (None, False); check('its owner says yes much later', far.theirs('yes'), False)

# ---- what counts without the name, and what does not
for said, want in (('make a note on the left side', ('', 'left')), ('note down that they need it by Friday', ('they need it by Friday', '')), ('okay make a note of that', ('', '')), ('can you add a note budget is two lax', ('budget is two lakhs', '')), ('write it down', ('', '')), ('make those notes like I have said to you before', ('', '')),
                   ('take a note please', ('', '')), ('put it in the notes', ('', '')), ('note they need it by Friday', ('they need it by Friday', '')), ('note the budget is two lakhs', ('the budget is two lakhs', '')), ('write down my number', None), ('add more points to the proposal', None), ('I will make a note of that', None), ('we made notes in the last meeting', None), ('please note our new address', None), ('this is a good point', None)):
    m = jarvis.NOTED.fullmatch(said); check('note: ' + said, m and jarvis.worded(m['what']), want)
for said, want in (('what should I say', True), ('so what do I say to that', True), ('how should I counter this', True), ('give me a tip', True), ('help me here', True), ('any tips', True), ('what should I tell him now', True), ('what can I say, it is a great team', False), ('what should I say to your partner tomorrow', False), ('what do you say', False), ('help me understand your business', False), ('how do I pay', False)): check('say now: ' + said, bool(jarvis.SAY_NOW.fullmatch(said)), want)
for said, want in (('show me the points', True), ('show me their notes again', True), ('what do they want', True), ('what do they want from the agency', False), ('show me your notes', False), ('open notes', False), ('I will show you the points', False), ('give me the notes', True)): check('points: ' + said, bool(jarvis.THEIR_POINTS.fullmatch(said)), want)
# ---- one function at a time: what a sentence in a call turns into, and what macOS is asked
from types import SimpleNamespace as S
def told(said, on=True, tip=('', 0), sales=None, smart=True, there='call', called=False):
    me = S(call=S(on=on, own=True, recent=lambda: True), room=S(has=lambda *a, **k: there), guests=lambda: there, offer=[], asking=None, sales=sales, tip=tip, smart=lambda: smart, about_client=lambda low, talk: None, aide=S(open=False)); me.tip_for = lambda x: jarvis.Jarvis.tip_for(me, x)
    p = jarvis.Jarvis.in_call(me, said, jarvis.POLITE.sub('', said.lower().strip(' .,!?')), called); return p and (p.code, bool(getattr(p, 'only', False)), p.back)
fresh = ('price', jarvis.clock())
for said, how, want in (('what should I say now', {}, ('claude', True, False)), ('what should I say now', {'tip': fresh}, ('sales tip', False, False)), ('if he says it is too expensive what should I say', {}, ('sales tip', False, False)), ('make a note that they need four reels', {}, ('note it', False, False)),
                        ('show me the points', {}, ('their points', False, False)), ('open the proposal', {}, None), ('scroll down', {}, None), ('close it', {}, None), ('send it to them', {}, None), ('yes', {}, None), ('what should I say now what should I say', {}, None), ('it is too expensive for them I think', {}, None),
                        ('what should I say now', {'on': False}, None), ('what should I say now', {'sales': False}, None), ('what should I say now', {'smart': False}, None)): check(f'in a call: {said} {list(how)}', told(said, **how), want)
class Line:
    """Plays the small app: what macOS says about its permission, before and after it was asked."""
    def __init__(self, first, then='yes'): self.leave, self.then, self.ops = first, then, []
    def ask(self, wait=9, **q): self.ops.append(q['op']); self.leave = self.then if q['op'] == 'ask' else self.leave; return {'leave': self.leave}
    def drop(self): pass
for name, first, may, want in (('never asked, nobody looks', 'not asked', None, (True, 'yes', ['hello', 'ask', 'quit'])), ('never asked, they share the screen', 'not asked', False, (False, 'not asked', ['hello'])), ('allowed already', 'yes', None, (False, 'yes', ['hello'])), ('they said no before', 'no', None, (False, 'no', ['hello']))):
    w = Line(first); f = call.Far(c, lambda: w, d); f.there = lambda: True; f.tells = lambda what: None; new = f.asks(lambda: may); check('the question of macOS: ' + name, (new, f.leave, w.ops), want)
# ---- the line breaks in the middle of a sentence: once more at once, but not over and over
k = call.Call(folder=tempfile.mkdtemp() + '/'); f = call.Far(k, None, d); f.tells, f.there, begun = lambda what: None, lambda: True, []
class Breaks:
    def __init__(self): self.n = 0
    def ask(self, wait=9, op='', **q): op == 'listen' and begun.append(time.time()); return {'leave': 'yes', 'mine': True, 'programs': []}
    def line(self, wait):
        self.n += 1
        if len(begun) == 1 and self.n == 1: return {'ev': 'words', 'text': 'We have a budget of two', 'final': False}
        if len(begun) < 3: raise OSError('gone')
        time.sleep(wait)
    def drop(self): pass
    cut = drop
f.wire = Breaks; f.start(); f.wants('com.example.call', 'com.example.call 9'); end = time.time() + 5
while len(begun) < 3 and time.time() < end: time.sleep(.02)
f.wants(''); check('a line that breaks is there again at once, the next time a little later', len(begun) == 3 and begun[1] - begun[0] < .4 and begun[2] - begun[1] > 1.2); check('and half a sentence is not lost', [t for _, w, t in k.said if w == 'them'], ['We have a budget of two'])

# ---- the words come later than the voice: then it waits that much longer before it takes something for a wish of its owner
k = call.Call(folder=tempfile.mkdtemp() + '/'); f = call.Far(k, None, d); f.tells, f.line, f.heard = lambda what: None, True, 'c 1'; at = [1000.0]
call.time = type('T', (), {**{n: getattr(time, n) for n in dir(time) if not n.startswith('_')}, 'time': staticmethod(lambda: at[0])})
def later(s, text): f.event({'ev': 'voice', 'on': True}, 'c 1'); at[0] += s; f.event({'ev': 'words', 'text': text, 'final': False}, 'c 1'); at[0] += 1; f.event({'ev': 'voice', 'on': False}, 'c 1')
later(.4, 'Hello there'); a = f.behind; at[0] += 1.5; b = f.close_by(); later(2, 'Can you open the proposal'); c = f.behind; at[0] += 1.5; e = f.close_by(); at[0] += 1.2; g = f.close_by(); later(9, 'Yes'); check('how late their words are is learned, and only so long does it wait', abs(a - .4) < .01 and not b and abs(c - 2) < .01 and e and not g and f.behind == 2.4); 
f.event({'ev': 'voice', 'on': True}, 'c 1'); at[0] += 60; a = f.here(); f.event({'ev': 'voice', 'on': False}, 'c 1'); at[0] += 5; b = f.here(); at[0] += 2; c = f.here(); f.line = None; check('while they are heard it is a call, and a few seconds after hanging up it is none any more', (a, b, c, f.here()), (True, True, False, False)); call.time = time
# ---- one name is one thing: a second rule or method of the same name silently replaces the first
import ast
def twice(tree):
    for body, what in [(tree.body, '')] + [(c.body, c.name + '.') for c in ast.walk(tree) if isinstance(c, ast.ClassDef)]:
        names = [n.name for n in body if isinstance(n, (ast.FunctionDef, ast.ClassDef))] + [t.id for n in body if isinstance(n, ast.Assign) for a in n.targets for t in ast.walk(a) if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store) and not t.id.startswith('_') and t.id not in {x.id for x in ast.walk(n.value) if isinstance(x, ast.Name)}]
        yield from (what + n for n in names if names.count(n) > 1)
        yield from (what + n for n in sorted({a.attr for f in body if what and isinstance(f, ast.FunctionDef) for a in ast.walk(f) if isinstance(a, ast.Attribute) and isinstance(a.ctx, ast.Store) and isinstance(a.value, ast.Name) and a.value.id == 'self'} & {f.name for f in body if isinstance(f, ast.FunctionDef)}))
check('no name is given twice', [n for file in ('jarvis.py', 'call.py', 'mind.py', 'live.py', 'clients.py') for n in twice(ast.parse(open(os.path.join(sys.path[0], file)).read()))], [])

# ---- the small app gets stuck, or belongs to another Jarvis
def follows(acts, mine=True, still=15):
    """One call with a played app. `acts` gets the listener and gives one thing after the other that the app says. None: it says nothing."""
    k = call.Call(folder=tempfile.mkdtemp() + '/'); f = call.Far(k, None, d); f.who, f.name, f.still, f.tells, ops = 'com.example.call', 'com.example.call 9', still, lambda what: None, []; says = acts(f)
    class App:
        def ask(self, wait=9, op='', **q): ops.append(op); return {'leave': 'yes', 'mine': mine, 'programs': []}
        def line(self, wait):
            try: return next(says)
            except StopIteration: f.who = ''
        def drop(self): pass
        cut = drop
    f.wire = App; f.follow(f.who, f.name); return ops[ops.index('listen') + 1:] if 'listen' in ops else ops, f.given == f.name, k.own
speak, words, wait = {'ev': 'voice', 'on': True}, {'ev': 'words', 'text': 'Hello there.', 'final': True, 'sure': .9}, lambda f, s: (setattr(f, 'spoke', f.spoke - s), setattr(f, 'mark', f.mark - s))
def calm(f): yield {'ev': 'state', 'on': True}; yield speak; yield words; wait(f, 30); yield words; yield {'ev': 'voice', 'on': False}; yield None
def deaf(f): yield speak; wait(f, 15); yield {'ev': 'voice', 'on': False}; yield speak; wait(f, 15); yield None; yield {'ev': 'voice', 'on': False}; yield speak; wait(f, 60); yield None
def mute(f): yield {'ev': 'state', 'on': True}; yield None; yield None
for what, acts, how, want in (('all is well', calm, {}, ([], False, True)), ('they speak and no words come: the engine starts again, once', deaf, {}, (['again'], False, True)), ('it says nothing any more: it is started again', mute, {'still': 0}, (['quit'], False, True)),
                              ('it knows only another Jarvis: Flow is read', calm, {'mine': False}, (['hello'] * 3, True, False))): check('the small app: ' + what, follows(acts, **how), want)

for said, want in (('scroll down and let me know which is the most viewed video', True), ('play the first song', True), ('tell me which one is the best', True), ('open the second one', True), ('scroll feature is nice', False), ('close button does not work', False), ('open source version', False), ('show and tell', False), ('is really good', False), ('works for me too', False)):
    check('behind "your Jarvis": ' + said, bool(jarvis.TASK.match(said) and jarvis.REQUEST.match(said)), want)

# ---- the picture of the screen: the one that was just taken, and not the app with that name, no old film, and no new one
J, where = jarvis, tempfile.mkdtemp() + '/'; code = lambda said: (J.plan(said) or J.buried(said) or type('No', (), {'code': None})).code
for said in ('show my a screenshot', 'show me the screenshot', 'where a screenshot', 'where is the screenshot', 'can you show me the screenshot you took', 'open the screenshot'):
    J.taken[:] = [(J.clock(), where + 'x.png')]; check('just taken: ' + said, code(said), 'the screenshot'); J.taken.clear(); check('none was taken, so Claude looks: ' + said, code(said), None)
J.taken[:] = [(J.clock(), where + 'x.png')]
for said, want in (('there is no screenshot here', None), ('no screenshot here', None), ('take a screenshot', 'screenshot'), ('no take a screenshot', 'screenshot'), ('no screenshot this', 'screenshot'), ('take a screenshot before it goes', 'screenshot'), ('open the screenshot app', 'open Screenshot' if J.APPS.get('screenshot') else code('open the screenshot app'))): check('the screenshot: ' + said, code(said), want)
ran, keep = [], (J.subprocess, J.files, J.HOMELY, J.SKIP); J.HOMELY = where; J.SKIP = J.re.compile('never this'); spot = []
class Run:
    SubprocessError, DEVNULL = keep[0].SubprocessError, None
    run = staticmethod(lambda a, **k: (ran.append(a), type('R', (), {'stdout': '\n'.join(spot), 'returncode': 0}))[1])
J.subprocess = Run; made = lambda name, ago: (open(where + name, 'w').close(), os.utime(where + name, (time.time() - ago,) * 2), where + name)[2]
mine, macs = made('Screenshot 2026-12-27 at 13.52.48.png', 60), made('Screenshot 2026-12-27 at 11.00.00.png', 9000); J.taken[:] = [(J.clock(), mine)]; spot[:] = [macs]
for said, want in (('show me the screenshot', ['open', mine]), ('where is the screenshot', ['open', '-R', mine])): ran.clear(); J.plan(said).do(); check('it opens the picture or its folder: ' + said, ran, [want])
hand = type('H', (), {'filmed': -999, 'files': {}})(); film = lambda said, age, job={}: J.Jarvis.film(hand, dict(job), said)['name']; J.files = lambda words, most=12: [{'path': '/x/Screen Recording 1.mov', 'name': 'film', 'kind': 'video', 'size': 9, 'age': ages[0] / 86400}]
ages = [80000]; check('an old film of the screen is not the screenshot', (film('where a screenshot', 0), film('show it to me', 0), film('send him the screen recording', 0)), (os.path.basename(mine), os.path.basename(mine), 'film'))
ages = [5]; check('the film that is newer is meant, unless they say screenshot', (film('send it to him', 0), film('send him the screenshot', 0)), ('film', os.path.basename(mine)))
newer = made('Screenshot 2026-12-27 at 13.53.30.png', 3); spot.append(newer); check('one that the Mac has made later is the newest', film('send him the screenshot', 0), os.path.basename(newer)); hand.filmed = J.clock(); check('a film that was just ended is meant by it', film('send it to him', 0), 'film')
J.subprocess, J.files, J.HOMELY, J.SKIP = keep; J.taken.clear()

# ---- Blender draws itself: the mouse stays where it was put, words go in letter by letter or through the clipboard, and a script only builds
sent, was, lent = [], (J.d.hands, J.pasted), []; J.pasted = lambda text, *a: lent.append(text)
class Hands:
    extra = staticmethod(dict); version = 5
    def ask(self, **q):
        sent.append(q['step'])
        if q['step'] == 'type " "': raise J.d.Trouble('FAILED', 'no text field has the cursor')
J.d.hands = Hands(); J.spell('cube'); check('a word goes in letter by letter', sent, ['key c', 'key u', 'key b', 'key e']); sent.clear()
J.spell('-0.39'); check('a number too', sent, ['key -', 'key 0', 'key .', 'key 3', 'key 9']); sent.clear(); J.spell('F2 m'); check('a capital and a space', sent, ['key shift f', 'key 2', 'type " "', 'key space', 'key m']); sent.clear()
J.spell('import bpy, math\nfor x in range(3):\n    print(x)'); check('a script goes in whole, with its spaces', (sent, lent), ([], ['import bpy, math\nfor x in range(3):\n    print(x)'])); J.d.hands, J.pasted = was
def refused(text):
    try: J.only_builds(text)
    except J.d.Trouble: return True
    return False
for text in ('import bpy, math\nfrom mathutils import Vector, Matrix\nimport bmesh\nc = bpy.data.collections.new("Console")\nfor o in list(c.objects): c.objects.unlink(o)\nbpy.ops.mesh.primitive_cube_add(size=1)\nbpy.ops.object.shade_auto_smooth()', 'from math import pi, sin; import random as r', 'cube', 'bpy.ops.render.render()', 'bpy.context.window.workspace = bpy.data.workspaces["Layout"]\nif __name__ == "__main__": pass'): check('it may build: ' + text[:40], refused(text), False)
for text in ('import os', 'import bpy, os', 'import bpy; import subprocess', 'from pathlib import Path', 'import bpy\nopen("/tmp/x", "w")', 'import bpy\nexec("x = 1")', 'import bpy\nbpy.ops.wm.quit_blender()', 'bpy.ops.wm.read_homefile()', 'bpy.ops.wm.save_mainfile()', 'import bpy\n__import__("os").system("ls")', 'import bpy\nbpy.app.timers.register(f)', 'bpy.ops.preferences.addon_install()', 'import bpy\n().__class__.__base__.__subclasses__()', 'import bpy\nt = bpy.data.texts.new("a"); t.write(x); t.as_module()', 'bpy.ops.text.run_script()'): check('it may not: ' + text[:44], refused(text))
for name, want in (("Don't Save", True), ('Don’t Save', True), ('the button Discard Changes', True), ('Save', False), ('Cancel', False), ('Shade Auto Smooth', False)): check('nothing is thrown away: ' + name, bool(J.THROWS.search(name)), want)
class Me: led = J.Jarvis.led
for app, want in (('Blender', True), ('Google Chrome', False), (None, False)): me = Me(); me.eyes = type('E', (), {'now': {'name': app} if app else None})(); check(f'the mouse stays there: {app}', me.led(), want)

# ---- "play" in front of a game, and "open chess" in front of the browser
game, song, plain = {'name': 'Google Chrome', 'bundle': 'com.google.Chrome', 'title': 'Play Chess Online - Chess.com', 'url': 'https://www.chess.com/game/live/1'}, {'name': 'Google Chrome', 'bundle': 'com.google.Chrome', 'title': 'Snakes and ladders game song - YouTube', 'url': 'https://www.youtube.com/watch?v=1'}, {'name': 'Finder', 'bundle': 'com.apple.finder', 'title': 'Downloads'}
fits = lambda said, s: getattr(J.suits(J.plan(said), said, s) if J.plan(said) else None, 'code', None)
for said, s, want in (('play fast fast fast', game, None), ('play', game, None), ('play the music', game, 'media play'), ('play', song, 'media play'), ('play', plain, 'media play'), ('open chess', game, 'open chess in Chrome'), ('open chess', plain, 'open Chess'), ('open notes', game, 'open Notes')): check(f'{said}, in front of {s["title"][:22]}', fits(said, s), want)

print('all fine' if not bad else f'{bad} BAD'); sys.exit(bool(bad))
