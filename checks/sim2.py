# The way speech arrives, played into Jarvis without a microphone and without touching the screen. sim2.py 2/6 runs the second of six parts.
import os, sys, time, contextlib, io, importlib.util
os.environ['JARVIS_DRY'] = '1'; os.environ['JARVIS_KEPT'] = __import__('tempfile').mkdtemp() + '/'; sys.dont_write_bytecode = True; group = sys.argv[1:] or ['1', '2', '3', '4', '5']; sys.argv = ['x']; B = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    spec = importlib.util.spec_from_file_location('exam2', B + '/exam2.py'); x = importlib.util.module_from_spec(spec); spec.loader.exec_module(x)
j = x.j; shows, logs, bad = [], [], 0
def draw(c): j.front.card = j.clock() if c['a'] == 'card' else 0 if c['a'] == 'clear' and c.get('what', 'all') in ('all', 'card') else j.front.card; shows.append((j.clock(), c))
j.draw = draw; j.d.page = lambda *c: None; j.log = lambda *a: logs.append((j.clock(), a)); cuts = []; j.d.hands.cut = lambda: (setattr(j.d.hands, 'shut', True), cuts.append(j.clock()))
J = j.Jarvis(); now = [100.0]; slow = {}
def act(p):
    end = time.time() + slow.get(p.code, 0)
    while time.time() < end:
        if j.d.hands.shut: raise j.d.Stop('stopped')
        time.sleep(.02)
    print(f'(not done, only a test: {p.code})')
J.hand.act = act
def screen(n, words=(), **k): J.eyes.now = x.scans[n] | {'name': x.scans[n]['app'], 'window': [200, 40, 1100, 900], 'at': 0} | k; J.eyes.words = list(words)
def spin(t, until=lambda: False):
    end = time.time() + t
    while time.time() < end and not until():
        while J.hand.done: J.finished(J.hand.done.popleft())
        J.write(); J.think(); time.sleep(.02)
def say(text, final=True, gap=.13, after=2.2, stop=True, more=None):
    """Speaks word by word, the way the ears report it: growing words, then a final one a little after the last sound. `more` is another voice that goes on at once."""
    w = text.split(); a = now[0]; J.event({'ev': 'voice', 'on': True, 't': j.clock()}); rest = (more or '').split(); last = None
    for n in range(1, len(w) + len(rest) + 1):
        g = gap if n <= len(w) else .24
        now[0] += g; J.event({'ev': 'words', 'text': ' '.join((w + rest)[:n]), 'final': False, 'from': a, 'to': now[0], 't': j.clock()}); spin(g)
        if n == len(w): last = j.clock()
    if stop: end = j.clock(); J.event({'ev': 'voice', 'on': False, 't': end}); spin(.15)
    if final: J.event({'ev': 'words', 'text': ' '.join(w + rest), 'final': True, 'from': a, 'to': now[0], 't': j.clock()})
    now[0] += 1; spin(after); return last
def check(name, last, *want):
    """What was done, in this order. Nothing wanted means nothing may happen."""
    global bad
    did = [str(l[1][1]) for l in logs]; ok = len(did) == len(want) and all(w.lower() in g.lower() for w, g in zip(want, did)); bad += not ok; first = next((t for t, c in shows if c.get('a') == 'card'), None)
    print('ok ' if ok else 'BAD', name, '->', [g[:90] for g in did] or 'nothing', '' if ok else f'WANTED {want}', f'| {(logs[0][0] - last) * 1000:.0f} ms after the last word' if did and last else '', f'| card after {(first - last) * 1000:.0f} ms' if first and last else '', flush=True); logs.clear(); shows.clear()
def rest(): j.front.card = 0; J.woke = J.awake = J.near = J.hold = J.other = J.shy = J.crowd = J.asks = 0; J.lately.clear(); J.last = J.hey = -999; J.always = True; J.skips.clear(); J.mind.signed = False; J.eyes.now['behind'] = False; J.offer = []; J.asking = None; J.done(); spin(.3); logs.clear(); shows.clear(); J.stay = False; slow.clear()
def signs(): return [(c['state'], c['text'], c.get('dot')) for _, c in shows if c['a'] == 'jarvis']
page = ['YouTube', 'V12 engine explained', '1.2M views', 'How to price a biscuit', 'A small bakery owner shows how to work out the cost of flour, butter and packing, and the profit on every packet', 'Relaxing rain sounds']
other = 'today we are going to look at how this company raised so much money in only twelve days because nobody believed in it at first'
screen('chrome', page); time.sleep(.5); door = os.environ.get('CHECKS_WAIT')
if door:     # many parts start at once: nobody speaks before all of them have loaded, because a busy Mac would spoil the timing
    folder, n = door.rsplit(':', 1); open(f'{folder}/ready.{os.getpid()}', 'w').close(); end = time.time() + 15
    while time.time() < end and sum(f.startswith('ready.') for f in os.listdir(folder)) < int(n): time.sleep(.1)
    time.sleep(1)
if '/' in group[0]: import parts; exec(parts.part(open(B + '/sim2.py').read(), group[0])); group = []
if '1' in group:
    check('a plain command', say('Hey Jarvis open notes'), 'open Notes')
    check('a second one without the name', say('open chrome'), 'open Google Chrome')
    check('the one that failed, without the name', say('open another profile'), 'open the profile'); rest()
    say('open another profile', after=1.8); logs.clear(); shows.clear(); say('Hey Jarvis', after=.7); check('the one that failed, in two parts', say('open another profile'), 'open the profile'); rest()
    check('in other words', say('Jarvis uh I want to see the things I saved for later'), 'Watch later')
    check('talk to somebody else', say('yeah so I told him we will do it tomorrow')); rest()
    check('the voice of the call 1', say("If Jarvis isn't reacting check the small capsule at the bottom")); rest()
    check('the voice of the call 2', say('Simple commands like Jarvis open WhatsApp should still work')); rest()
    check('no name at all', say('open whatsapp and send it'), 'open WhatsApp'); rest()
    check('name at the end', say('open notes Jarvis'), 'open Notes'); rest()
    t = say('Jarvis what is this page about', after=.2); spin(12, lambda: logs); check('a question', t, 'answered'); print('    card says:', J.answer['text'].replace('\n', ' / ')[:300]); rest()
    last = say('Jarvis do that other thing with the board', after=2.6); print('    asks back:', [r[0] for r in J.offer])
    if J.offer: logs.clear(); shows.clear(); check('then a number', say('number one'), 'choice')
    rest(); check('two at once', say('Jarvis open notes and make it full screen'), 'open Notes + place full'); rest()
    say('Jarvis open notes', after=1.2); logs.clear(); shows.clear(); check('said to Claude while it is awake', say('Hey Claude open the settings file')); rest()
if '2' in group:     # it never gets quiet
    check('another voice goes on at once', say('Hey Jarvis open notes', more=other), 'open Notes'); rest()
    check('another voice, joined with and', say('Hey Jarvis open notes', more='and ' + other), 'open Notes'); rest()
    check('another voice after a free sentence', say('Jarvis I want to see the things I saved for later', more=other), 'Watch later'); rest()
    check('another voice before the call', say(other + ' and Jarvis open notes'), 'open Notes'); rest()
    check('a voice that begins with something like a command', say('Jarvis open notes', more='make it full screen ' + other), 'open Notes'); rest()
    check('the name after the word of', say('and this is the story of Jarvis open notes'), 'open Notes'); rest()
    check('someone explains it', say('then you can simply say Jarvis open WhatsApp')); rest()
    check('a ring around it', say('Jarvis make a marker on watch later'), 'show “Watch later”'); rest()
    check('hi to a person', say('Jarvis send her hi to Rohan'), 'message Rohan: hi'); rest()
    check('the end of a sentence is no second command', say('Jarvis scroll down so I can read the next part of the page', gap=.28), 'scroll down'); rest()
    check('a long sentence is not cut in the middle', say('Jarvis open the settings of the chrome browser', gap=.3), 'open'); rest()
    say('Jarvis open notes', after=1); logs.clear(); shows.clear(); check('awake, and a video talks for long', say(other)); rest()
    check('the desktop', say('Jarvis open desktop'), 'minimize all'); rest()
    check('a video that is on the screen', say('Jarvis play the relaxing rain sounds'), 'open “Relaxing rain sounds”'); rest()
    check('the one about something', say('Jarvis play the one about the engine'), 'open “V12 engine explained”'); rest()
    J.eyes.now['name'] = 'Photo Booth'; check('a question about a person', say('Jarvis how is the person in the photo booth'), 'needs eyes'); screen('chrome', page); rest()
if '3' in group:     # hands busy, stop, keys
    slow['open Notes'] = 2.5; t = say('Jarvis open notes', after=.2); check('it hears while it works', say('Jarvis scroll down', after=3.2), 'open Notes', 'scroll down'); rest()
    slow['open Notes'] = 9; say('Jarvis open notes', after=3.2); cuts.clear(); check('a new command replaces a stuck one', say('Jarvis scroll down'), 'stopped before', 'scroll down'); print('    called off:', len(cuts)); rest()
    slow['open Notes'] = 9; say('Jarvis open notes', after=.6); t = say('stop', after=1); check('stop by voice', t, 'stopped', 'stopped before'); rest()
    slow['open Notes'] = 9; say('Jarvis open notes', after=.6); J.hush({'ev': 'esc'}); spin(.5); check('Escape', None, 'stopped', 'stopped before'); rest()
    slow['open Notes'] = 9; say('Jarvis open notes', after=.5); J.hush({'ev': 'question', 'words': 'Send?'}); spin(.1); shows.clear(); say('yes', after=.4); print('    yes by voice:', signs()[:2]); say('did you have lunch today', after=1.4); check('yes by voice does nothing', None); check('no by voice', say('no', after=.6), 'stopped', 'stopped before'); rest()
    J.told({'ev': 'talk', 'on': True}); say('open notes', after=.5); a = list(logs); J.told({'ev': 'talk', 'on': False}); t = j.clock(); spin(1); print('    before letting go:', a or 'nothing'); check('two keys held, no name', t, 'open Notes'); rest()
    J.told({'ev': 'talk', 'on': True}); say('scroll down', after=.1, stop=False, final=False); J.told({'ev': 'talk', 'on': False}); t = j.clock(); spin(2); check('two keys held, never quiet', t, 'scroll down'); J.event({'ev': 'voice', 'on': False, 't': j.clock()}); rest()
    J.told({'ev': 'jarvis', 'what': 'open'}); spin(.3); check('a click on the sign, then a wish', say('open notes'), 'open Notes'); rest()
    say('Jarvis open notes', after=7); print('    signs after a command:', signs()); rest(); J.hint = 0; spin(1.2); print('    asleep to the name:', signs()[-1:])
if '4' in group:     # nobody says its name, and nothing was done for a long time
    check('open, cold', say('open notes'), 'open Notes'); rest()
    check('scroll, cold', say('can you scroll down a little bit'), 'scroll down'); rest()
    check('close an app, cold', say('close the whatsapp'), 'quit WhatsApp'); rest()
    check('close this window, cold', say('close this window please'), 'close'); rest()
    check('close it, cold', say('close it')); rest()
    say('open notes', after=1.6); logs.clear(); check('close it, right after something', say('close it'), 'close'); rest()
    check('one clear word, cold', say('minimise'), 'minimize'); rest()
    check('one ordinary word, cold', say('next')); rest()
    check('closing somewhere else', say('yeah I will close the shop tomorrow')); rest()
    check('type, cold', say('type hello to everybody')); rest()
    check('said to a person, or to it', say('tell Akash that we come tomorrow'), 'asked: Shall I tell Akash?'); rest()
    say('open notes', after=1.6); logs.clear(); check('said to a person, but it wrote for them before', say('send Rohan a message saying I come at nine'), 'message Rohan'); rest()
    check('Hey Claude', say('Hey Claude open the settings file', after=.9)); check('and what they say next', say('make sure that you fix all of the things')); check('a short command in between', say('open notes'), 'open Notes'); rest()
    say('Jarvis wait for your name', after=1.2); J.always = False; logs.clear(); J.awake = 0; check('asleep, no name', say('open notes')); check('asleep, with the name', say('Jarvis open notes'), 'open Notes'); rest()
    p = J.think_about('turn yourself off', True); print('ok ' if p and p.code == 'close Jarvis' else 'BAD', 'turn yourself off ->', p and p.code); bad += not (p and p.code == 'close Jarvis'); rest()
    check('bigger letters', say('make it bigger I cannot see'), 'cmd ='); rest()
    say('open notes', after=7); w = [x for x in signs() if x[0] == 'awake']; print('ok ' if w and w[-1][2] else 'BAD', 'the ear stays, small', w[-1:]); bad += not (w and w[-1][2]); rest()
if '5' in group:     # with Claude behind it: which sentences go there
    J.mind.signed = True; check('a wish without the name', say('find me something good about lighting for interviews'), 'claude'); rest()
    J.mind.signed = True; check('organise', say('organise this milanote completely'), 'claude'); rest()
    J.mind.signed = True; check('a question about the screen', say('what can you see in the screen'), 'claude'); rest()
    J.mind.signed = True; check('a text about something', say('type about something which is recent news about AI and post it'), 'claude'); rest()
    J.mind.signed = True; say('open notes', after=1.5); logs.clear(); check('and type what they say', say('type hello my friend'), 'type'); rest()
    J.mind.signed = True; check('talk', say('yeah so I told him we will do it tomorrow')); rest()
    J.mind.signed = True; check('people', say('did you have lunch today')); rest()
    J.mind.signed = True; J.eyes.now['behind'] = True; check('the talk with Claude is in front', say('what is the update man')); check('a command there', say('open whatsapp'), 'open WhatsApp'); check('and what follows it', say('show me what is new in there'), 'claude'); rest()
    J.mind.signed = True; J.skips.extend([j.clock() - 9] * 3); J.finished({'said': 'x', 'p': J.to_claude('x', True), 'ok': True, 'did': '', 'skip': True, 'behind': False}); logs.clear(); check('a talk goes on, four times not for it', say('this headline is too small for me')); check('then only clear wishes count', say('show me how you did that'), 'claude'); J.awake = J.near = 0; J.crowd = j.clock() + 60; logs.clear(); check('and after eight only its name', say('show me how you did that')); check('a command still works', say('scroll down'), 'scroll down'); rest()
    J.mind.signed = True; check('a video talks for long', say(other)); rest()
print('ALL GOOD' if not bad else f'{bad} BAD', flush=True); os._exit(0)
