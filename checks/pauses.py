# Sentences with a breath in the middle, words while a question is open, Claude that is not there, a fan and typing. On the stand-ins of ask.py: no microphone, no screen, no Claude. pauses.py runs all at the same time, pauses.py close fan only these.
import sys, time, os, re, io, contextlib, random, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE); cases = sys.argv[1:]; sys.dont_write_bytecode = True
GROUPS = 'call', 'chrome fails', 'close close2 bigger', 'close3 other man', 'able rohan meera long', 'fast', 'question', 'gone gone2', 'fan typing stuck', 'answer', 'pieces aside', 'early back', 'nothing named ears', 'late guest', 'stopped woken'
if not cases:
    all = [subprocess.Popen([sys.executable, '-u', __file__] + x.split(), stdout=subprocess.PIPE, text=True) for x in GROUPS]; text = ''.join(p.communicate()[0] for p in all); print('\n'.join(l[:300] for l in text.split('\n') if l.startswith(('ok', 'BAD', 'BROKEN'))))
    n = sum(l.startswith(('BAD', 'BROKEN')) for l in text.split('\n')); print('ALL GOOD' if not n else f'{n} BAD'); sys.exit(bool(n))
path = HERE + '/ask.py'; src = open(path).read().split("\nif '/' in group[0]")[0]
sys.argv = ['x', 'none']; g = {'__file__': path, '__name__': 'talks'}
exec(compile(src, path, 'exec'), g)
j, J, M, d, now, spin, did, logs, shows, prompts, events = (g[k] for k in ('j', 'J', 'M', 'd', 'now', 'spin', 'did', 'logs', 'shows', 'prompts', 'events'))
j.people = lambda: {'Default': 'Harbour', 'Profile 1': 'Rohan', 'Profile 2': 'Meera'}
def talk(*parts, after=2.6, gap=.17, by=lambda: False):
    """("close", 1.0), ("all the tabs", 0): the words, and how long it is quiet after them. Gives when the last word of every part was heard."""
    a, done, ends = now[0], [], []
    for text, quiet in parts:
        J.event({'ev': 'voice', 'on': True, 't': j.clock()})
        for w in text.split():
            done.append(w); now[0] += gap; J.event({'ev': 'words', 'text': ' '.join(done), 'final': False, 'from': a, 'to': now[0], 't': j.clock()}); spin(gap)
        ends.append(j.clock()); J.event({'ev': 'voice', 'on': False, 't': j.clock()}); now[0] += quiet; spin(quiet)
    J.event({'ev': 'words', 'text': ' '.join(done), 'final': True, 'from': a, 'to': now[0], 't': j.clock()}); now[0] += 1; t = ends[-1]; spin(after, by); return t
real_act = J.hand.act; when = []
def act(p): when.append(j.clock()); return real_act(p)
J.hand.act = act
real_ask = M.ask
def ask(words, *a, **k): when.append(j.clock()); return real_ask(words, *a, **k)
M.ask = ask
def heard_by_claude(): return [re.findall(r'"([^"]+)"', p)[:1] for p in prompts]
def show(name, t0, ok):
    first = when[0] - t0 if when else 0
    print('ok ' if ok else 'BAD', name, '| did', did, '| Claude got', [' '.join(x)[:90] for x in heard_by_claude()], '| log', logs[-3:], f'| {first * 1000:.0f} ms after the last word', '| sign', (g['signs']() or [''])[-1][:80], flush=True)
def fresh(): g['rest'](); when.clear(); prompts.clear(); J.did = (-99, '', '') if hasattr(J, 'did') else None
def rows(*r): M.script.clear(); M.script.append(list(r) or ['skip'])
has = lambda *w: any(all(x in p for x in w) for p in prompts)
def c_close():
    rows('click A'); t = talk(('Jarvis close', .9), ('all the tabs except the video', 0)); show('close … all the tabs except the video', t, has('close all the tabs except the video') and not any('close' in x or 'cmd' in x for x in did))
def c_close2():
    rows('click A'); t = talk(('Jarvis close this', .6), ('chrome tab', 0)); show('close this … chrome tab', t, not any('window' in x or 'cmd w' in x for x in did[:1]) or 'tab' in str(did))
def c_close3():
    rows('click A'); t = talk(('Jarvis close', 1.9), ('all the tabs except the video', 0)); show('close (long breath) all the tabs except the video', t, has('all the tabs except the video', 'done without you') and bool(did))
def c_other():
    rows('skip'); t = talk(('Jarvis scroll down', .55), ('today we are going to look at how this company raised so much money in twelve days', 0)); show('a command, and then a video talks on', t, 'scroll' in str(did) or has('scroll down'))
def c_bigger():
    rows('click A'); t = talk(('make the screen', .6), ('bigger', 0)); show('make the screen … bigger', t, 'screenshot' not in str(did))
def c_man():
    rows('click A'); t = talk(('hey Jarvis one thing man close all the tabs except the video', 0),); show('hey Jarvis one thing man close …', t, has('close all the tabs except'))
def c_able():
    rows('skip'); t = talk(('are you able to listen to me', 0),); show('are you able to listen to me', t, not did and any('hear' in s.lower() or '👂' in s for s in g['signs']()))
def c_rohan():
    rows('skip'); t = talk(('Jarvis open Rohan', 0),); show('open Rohan', t, any('open the profile Rohan' in x for x in did))
def c_meera():
    rows('skip'); t = talk(('open Meera chrome account', 0),); show('open Meera chrome account', t, any('open the profile Meera' in x for x in did))
def c_fast():
    for said, want in (('Jarvis close it', 'c'), ('Jarvis scroll down', 'scroll'), ('Jarvis open Notes', 'open'), ('Jarvis close this window', 'c'), ('Jarvis close', 'c')): rows('skip'); t = talk((said, 0),); show(said, t, bool(did) and want in did[0]); fresh()
def c_long():
    rows('click A'); t = talk(('Jarvis play the video with the red car in the rain', 0),); show('play the video with the red car in the rain', t, has('play the video with the red car in the rain'))
def c_question():
    rows('click Send', 'click Next'); M.script.append(['skip']); g['questions']['Send'] = {'voice': True, 'say': ''}; g['say']('Jarvis send it to Rohan'); spin(4, lambda: J.asking); was = bool(J.asking); when.clear(); prompts.clear()
    t = talk(('and also put the date at the end of it', 0), after=1.6); kept = list(logs); g['answer'](True); spin(2.5); show(f'said while a question was open ({was})', t, was and has('put the date at the end') or any('kept' in x for x in kept)); print('     what became of it:', kept[-3:], 'prompts', [p[:60] for p in prompts][:3])
def c_gone():
    M.trouble = 'the line to Claude broke off'; rows(); M.script.clear(); M.script.append([]); t = talk(('Jarvis make the second video in the list play from the middle', 0), after=3); ok = not did and any('cannot reach Claude' in s for s in g['signs']()); show('Claude is not there, a long wish', t, ok); print('     kept for later:', getattr(J, 'kept', None) and J.kept[2]); M.trouble = ''
    if getattr(J, 'kept', None): M.good = time.time() + 1; rows('click A'); spin(1.5); print('     and when it is back:', did, [p[:80] for p in prompts][-1:])
def c_gone2():
    M.trouble = 'the line to Claude broke off'; M.script.clear(); M.script.append([]); t = talk(('Jarvis can you make a doodle on this', 0), after=3); show('Claude is not there, a doodle', t, not did and not any(c['a'] == 'card' for _, c in shows)); M.trouble = ''
def window(*items):
    real = J.eyes.now; J.eyes.now = {**real, 'app': 'Google Chrome', 'name': 'Google Chrome', 'items': [{'n': n, 'role': r, 'label': l, 'rect': [10, 30 * n, 80, 20]} for n, (r, l) in enumerate(items, 1)]}; return real
def c_chrome():
    real = window(('menu', 'Chrome'), ('button', 'Chrome'), ('button', 'Settings'))
    for said, want in (('can you open chrome', 'open Google Chrome'), ('open Google Chrome', 'open Google Chrome'), ('Jarvis open the settings', 'open “Settings”')):
        J.eyes.now = {**J.eyes.now}; rows('skip'); t = talk((said, 0),); show(said + ', and things in the window are called the same', t, did == [want]); g['rest'](); when.clear(); prompts.clear()
    row = [{'n': 1, 'role': 'row', 'label': 'Numbers', 'rect': [0, 0, 9, 9]}, {'n': 2, 'role': 'button', 'label': 'YouTube', 'rect': [0, 0, 9, 9]}]; near = lambda code, said: j.nearer(j.Plan(None, code=code), {'items': row}, said)
    ok = near('open Numbers Creator Studio', 'open numbers') is None and near('open www.youtube.com', 'open youtube') == row[1]; print('ok ' if ok else 'BAD', 'the short name of an app is the app, the name of a site can be the button that is there')
    form = [{'n': 1, 'role': 'button', 'label': 'Continue to next step', 'rect': [0, 0, 9, 9]}, {'n': 2, 'role': 'link', 'label': 'Next', 'rect': [0, 0, 9, 9]}]; two = form + [{'n': 3, 'role': 'button', 'label': 'Next', 'rect': [0, 0, 9, 9]}]; plan = j.Plan(None, code='media next')
    ok = j.nearer(plan, {'items': form}, 'okay next') == form[0] and not j.nearer(plan, {'items': form}, 'next song') and not j.nearer(plan, {'items': form[1:]}, 'next') and j.suits(plan, 'next', {'items': form}) is plan and j.suits(plan, 'next', {'items': two}) is None and j.suits(plan, 'next song', {'items': two}) is plan
    print('ok ' if ok else 'BAD', 'next is the button in a form, and the next song when there is none')
    J.eyes.now = real
def c_fails():
    def act(p):
        when.append(j.clock())
        if p.code == 'open Notes': raise d.Trouble('FAILED', 'nothing has that name')
        return real_act(p)
    J.hand.act = act; rows('click A'); t = talk(('Jarvis open Notes', 0), after=3); show('a small command that fails goes to Claude', t, has('open Notes', 'that failed: nothing has that name') and 'A' in did)
LONG = ('see the thing is I want to make a cake for my sister', 1), ('and she does not like chocolate at all', .9), ('so maybe something with mango in it', 1.1), ('and it should be ready in one hour', .9), ('can you find me a recipe for that', 1), ('with a picture of how it looks', 0)
def last(): return (re.findall(r'They said[^"]*: "([^"]+)"', prompts[-1]) or [''])[0] if prompts else ''
def c_pieces():
    """Claude is never quick enough to answer before the next piece, and the last pieces alone are nothing that it could do."""
    keep = M.ask; M.ask = lambda words, *a, **k: (M.script.clear(), M.script.append(['click A'] if 'make a cake' in words.split('\n')[0] else ['skip']), keep(words, *a, **k))[2]
    M.wait = 3; J.awake = j.clock() + 30; t = talk(*LONG, after=6); M.ask = keep; whole = ' '.join(x for x, _ in LONG); show('a long wish in six pieces is one wish', t, last() == whole and did == ['A'])
def c_aside():
    """The same, and then somebody talks on for so long that it can no longer be one wish. Claude says of that talk that it was not for it."""
    M.wait = 3.5; J.grows = lambda j_: False; M.script.clear(); M.script.extend([['click A'], ['skip'], ['click B']]); J.awake = j.clock() + 30; t = talk(('can you find me a recipe for a mango cake', 1), ('and then the bicycle was standing in the rain all night', 0), after=12)
    show('what was cut off goes along with the next words', t, len(prompts) > 1 and 'find me a recipe for a mango cake" was not finished' in prompts[1]); show('and after a skip it is asked once more, alone', t, len(prompts) == 3 and last() == 'can you find me a recipe for a mango cake' and did == ['B']); del J.grows
def c_back():
    """It comes back once, and not at all when they took it back."""
    M.wait = 3.5; J.grows = lambda j_: False; M.script.clear(); J.awake = j.clock() + 30; t = talk(('can you find me a recipe for a mango cake', 1), ('and then the bicycle was standing in the rain all night', 0), after=14); show('three times skip: then it is quiet', t, len(prompts) == 3 and not did)
    fresh(); M.wait = 3.5; J.awake = j.clock() + 30; t = talk(('can you find me a recipe for a mango cake', 1), ('no leave that I do it on my phone', 0), after=5); show('they took it back: it does not come again', t, len(prompts) < 3 and not did); del J.grows
def c_early():
    """Claude is slow to let go of the first piece, because the second ears still listen to it. What comes in that time must not get lost or go alone."""
    def ears(s, **k): time.sleep(2); return {'ok': True, 'texts': [], 'ms': 9}
    J.ears, J.second = type('E', (), {'ask': ears})(), True; M.wait = .6; M.script.clear(); M.script.extend([['click A']] * 5); J.awake = j.clock() + 30; t = talk(('find me a film about a train', .8), ('that is not too long', .8), ('and for children', 0), after=7); J.ears, J.second = None, False
    show('three pieces while the first one still comes to its end', t, last() == 'find me a film about a train that is not too long and for children' and did == ['A'])
def c_nothing():
    M.wait = 1.3; M.script.clear(); M.script.extend([['skip']] * 5); J.awake = 0; t = talk(('did you see the match yesterday', 1), ('he was running like a horse', 1), ('and she was laughing all the time', 0), after=4); show('people who talk in the room stay alone', t, not prompts and not did)
def c_named():
    M.wait = 1.3; M.script.clear(); M.script.extend([['skip']] * 5); t = talk(('Jarvis find the blue bicycle', 1), ('with the small basket', 0), after=4); show('called by its name in the first piece: never silence', t, last() == 'find the blue bicycle with the small basket' and any('I did not get that' in s for s in g['signs']()))
def c_ears():
    """The second ears remember 20 seconds. What they wrote about the first pieces stays."""
    spans = []
    def ears(s, **k): spans.append((k['from'], k['to'])); return {'ok': True, 'texts': [{'lang': 'hi', 'text': f'piece {len(spans)}', 'share': 1}], 'ms': 9}
    J.ears, J.second = type('E', (), {'ask': ears})(), True; M.wait = 1.3; M.script.clear(); M.script.extend([['click A']] * 5); J.awake = j.clock() + 30; t = talk(('find me a film about a train', 1), ('that is not too long', 1), ('and for children', 0), after=4); J.ears, J.second = None, False
    show('the second ears hear every piece once, and all of it goes to Claude', t, len(spans) == 3 and spans[1][0] > spans[0][1] - 1 and has('second ears: Hindi "piece 1".', 'after that: Hindi "piece 2".', 'after that: Hindi "piece 3".'))
def c_stopped():
    """What Claude left alone does not come back when they said stop after it, and then its name."""
    M.wait = .3; M.script.clear(); M.script.extend([['skip'], ['click A']]); J.awake = j.clock() + 9; t = talk(('make it full screen at the office now', 0), after=2); was = J.missed[1]; talk(('stop', 0), after=1); talk(('Jarvis', 0), after=4); show('stop, and then its name: what was left alone stays alone', t, bool(was) and len(prompts) == 1 and not did)
def c_woken():
    """Right after the click on the J. While Claude listens as well a question can still be for Claude, and only a greeting is a greeting."""
    g['hears_too']('claude'); J.eyes.now['behind'] = True; J.woke = j.clock() + 30; t = talk(('what is the update man', 0), after=1.5); show('woken by a click while Claude listens: a question is left alone', t, not prompts and not did); fresh()
    J.room.known = True; J.eyes.now['behind'] = True; J.woke = j.clock() + 30; t = talk(('what is new in the chat', 0), after=1.5); show('woken by a click, Claude in front: that is no greeting', t, has('the window of Claude is in front')); fresh()
    J.eyes.now['behind'] = True; J.woke = j.clock() + 30; t = talk(('what is new man', 0), after=1.5); show('and this is one', t, has('right after they woke you with a click')); J.woke = 0
def c_guest():
    """In a call a wish does not go on and on: after two more pieces the words are for the client again."""
    M.wait = 3; M.script.clear(); M.script.extend([['skip']] * 9); J.others_hear = lambda *a: True; t = talk(('Jarvis find me a film about a train', 1), ('that is not too long', 1), ('and for children', 1), ('we could send you the offer', 1), ('and the cake is for free', 0), after=8); del J.others_hear
    show('in a call a wish takes two more pieces at most', t, bool(prompts) and not any('about a train' in x and ('the offer' in x or 'the cake' in x) for p in prompts for x in re.findall(r'They said[^"]*: "([^"]+)"', p)))
def c_late():
    """What it left alone and was for it after all goes to Claude with the words of the second ears too."""
    def ears(s, **k): return {'ok': True, 'texts': [{'lang': 'hi', 'text': 'this slide is very ugly', 'share': 1}], 'ms': 9}
    J.ears, J.second = type('E', (), {'ask': ears})(), True; M.script.clear(); M.script.extend([['click A']] * 5); J.awake = 0; t = talk(('this slide very early', 0), after=2); asks = any('Was that for me' in s for s in g['signs']()); talk(('yes', 0), after=2)
    show('the card asks, they say yes', t, asks and has('said yes', 'Hindi "this slide is very ugly"') and did == ['A']); fresh(); M.script.extend([['click A']] * 5); J.awake = 0; J.unanswered = [5, j.clock()]; t = talk(('this slide very early', 0), after=2); talk(('Jarvis', 0), after=4)
    show('they call it by its name', t, has('So do not answer with skip', 'Hindi "this slide is very ugly"') and did == ['A']); J.ears, J.second = None, False; J.unanswered = [0, 0]
def c_call():
    """A call that it hears by itself. No line and no sound: the words of the client are put in where the small app would give them."""
    who = 'com.google.Chrome.helper'; name = who + ' 1'; J.room.who['call'] = who; g['hears_too']('call'); J.phone = (who, j.clock(), name); J.meets = j.clock(); J.far.who, J.far.name, J.far.line = who, name, type('W', (), {'cut': lambda s: None, 'drop': lambda s: None})()
    C = J.call; C.begins(name); them = lambda t: (C.adds('them', t, 0, .95), setattr(J.far, 'spoke', time.time() - 3)); coach = lambda: (setattr(J, 'coached', 0), J.coach()); cards = lambda: [c for _, c in g['shows'] if c['a'] == 'card']
    def ok(what, yes, got=''): print('ok ' if yes else 'BAD', 'in a call:', what, '' if yes else got, flush=True)
    coach(); ok('it goes on hearing', J.far.line is not None and J.met == name, (J.far.line, J.met)); them('Your price is too much for us.')
    for _ in range(50): cards() or (coach(), spin(.1))     # the card waits until the client has finished
    top = cards()[-1:]
    ok('too expensive brings the card, on the left, by itself', bool(top) and 'too expensive' in top[0]['text'] and top[0].get('side') == 'left', top)
    talk(('we can do four reels every month for your brand', 0)); ok('talk with the client does nothing, and is kept as theirs', not did and not prompts and C.said[-1][1:] == ('me', 'we can do four reels every month for your brand'), (did, prompts, list(C.said)[-1:]))
    n = len(cards()); talk(('what should I say', 0)); ok('what should I say: the tip is there at once, without Claude', not prompts and did == ['sales tip'] or len(cards()) > n and not prompts, (did, prompts, cards()[-1:])); did.clear()
    talk(('make a note that they need it by Friday', 0)); coach(); ok('a note without the name', ('Note', 'they need it by Friday') in C.notes and not prompts and not any('Friday' in l for l in logs), (C.notes, logs[-2:]))
    J.tip = ('', 0); them('We also have another office in the north.'); rows('say Ask them who decides there', 'click Send'); talk(('what should I say now', 0), after=3)
    ok('a question for Claude gets the call, and may only draw', has('in the middle of a call', 'another office in the north') and not did, (did, prompts[-1:])); ok('its answer stands on the left', cards()[-1].get('side') == 'left' and 'who decides' in cards()[-1]['text'], cards()[-1:])
    prompts.clear(); talk(('scroll down', 0)); talk(('open the link please', 0)); ok('and after it nothing that is said to the client counts', not did and not prompts, (did, prompts))
    them('Can you open the proposal please'); J.far.spoke = time.time(); talk(('can you open the proposal please', 0)); ok('their words out of the loudspeaker are neither a wish nor its owner', not did and not prompts and C.said[-1][1] == 'them', (did, list(C.said)[-2:]))
    talk(('Jarvis scroll down', 0)); ok('its name still counts', any('scroll' in x for x in did), did); did.clear(); J.awake = 0
    asks = lambda: (setattr(J, 'offer', [(w, j.Plan(j.does(w, lambda: None))) for w in ('Yes, send it', 'No')]), setattr(J, 'awake', j.clock() + 40))
    asks(); talk(('yes', .8), ('Jarvis', 0)); ok('"yes" to the client, a breath, its name: that is no answer to its own question', 'choice' not in did, did); did.clear()
    asks(); talk(('yes Jarvis', 0)); ok('in one breath it is the answer', 'choice' in did, did); did.clear(); J.offer, J.awake = [], 0
    J.sells(False); talk(('make a note of that', 0)); ok('no sales help: then not a word of it', J.far.who == '' or J.coach() or J.far.who == '', J.far.who); coach(); ok('and the line is closed', J.far.line is None and J.far.who == '', (J.far.who, J.far.line)); J.sales = None
random.seed(4); asked, hand = [], [99]; real, skip = j.clock, [0]
def quiet():
    """From here on the clock jumps ahead with every sound, and the ears are played."""
    j.idle = lambda: hand[0]; J.ears = type('E', (), {'ask': lambda self, **q: asked.append(q['op']) or {'on': True, 'mic': True}})(); J.mine = None; asked.clear(); hand[0] = 99; J.levels.clear(); J.mute = J.calls = J.piece = 0; j.clock = lambda: real() + skip[0]
def loud(v, n=1):
    for _ in range(n): skip[0] += .045; J.event({'ev': 'loud', 'v': max(0, min(1, v() if callable(v) else v))})
fan = lambda: random.gauss(.36, .02)
def speech(t=[0]): t[0] += .045; return .36 + .8 * max(0, math.sin(t[0] * 2 * math.pi * 3)) * (math.sin(t[0] * .9) > -.6)
def watch(seconds, v):     # it looks every 2.5 seconds, as it does in life
    for _ in range(int(seconds / 2.5)): loud(v, 55); J.listens()
def c_fan():
    quiet(); loud(.02, 90); J.event({'ev': 'voice', 'on': True, 't': j.clock()}); watch(120, fan); print('ok ' if not asked else 'BAD', 'two minutes of a fan, as loud as a voice: ears started over', len(asked), 'times')
def c_typing():
    quiet()
    loud(.02, 90); hand[0] = .2; J.event({'ev': 'voice', 'on': True, 't': j.clock()}); watch(60, lambda: .5 if random.random() < .3 else .03); print('ok ' if not asked else 'BAD', 'a minute of typing:', len(asked), 'times'); hand[0] = 99
    for _ in range(40): J.event({'ev': 'voice', 'on': True, 't': j.clock()}); loud(.4, 7); J.event({'ev': 'voice', 'on': False, 't': j.clock()}); loud(.02, 130); J.listens()
    print('ok ' if not asked else 'BAD', 'forty small noises in four minutes:', len(asked), 'times')
def c_stuck():
    quiet(); loud(.02, 90); J.event({'ev': 'voice', 'on': True, 't': j.clock()}); watch(45, speech); print('ok ' if 1 <= len(asked) <= 2 else 'BAD', 'three quarters of a minute of a voice and no word: ears started over in a pause, or after forty seconds,', len(asked), 'time(s)'); watch(175, speech); print('ok ' if 2 <= len(asked) <= 4 else 'BAD', 'a talk of three minutes on the radio:', len(asked), 'times')
def c_answer():
    quiet()
    J.eyes.now['behind'] = False
    for name, noise in (('in a quiet room', False), ('with a fan as loud as a voice', True)):
        fresh(); rows('click A'); a = now[0]; done = []; J.levels.clear(); loud(fan if noise else .02, 90); J.event({'ev': 'voice', 'on': True, 't': j.clock()})
        for w in 'Jarvis play the second video in the list'.split():
            done.append(w); now[0] += .2; J.event({'ev': 'words', 'text': ' '.join(done), 'final': False, 'from': a, 'to': now[0], 't': j.clock()})
            for k in range(4): J.event({'ev': 'loud', 'v': .9 if k < 3 else .4}); spin(.045)
        t = j.clock(); end = t + 3
        if not noise: J.event({'ev': 'voice', 'on': False, 't': t})
        while j.clock() < end and not when: J.event({'ev': 'loud', 'v': fan() if noise else .02}); spin(.045)
        ms = (when[0] - t) * 1000 if when else 9999; print('ok ' if ms < 900 else 'BAD', f'{name}: Claude is asked {ms:.0f} ms after the last word', [x[0][:60] for x in heard_by_claude() if x])
for c in cases:
    fresh()
    try: globals()['c_' + c]()
    except Exception as e: print('BROKEN', c, type(e).__name__, e, flush=True)
sys.stdout.flush(); os._exit(0)
