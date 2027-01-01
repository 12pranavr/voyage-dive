# Only words in, answers out: no screen, no hands, no window, no Claude.
import os, sys, tempfile, importlib.util
os.environ['JARVIS_DRY'] = '1'; os.environ['JARVIS_KEPT'] = tempfile.mkdtemp() + '/'; sys.dont_write_bytecode = True; os.chdir(sys.argv[1]); sys.path.insert(0, '.')
spec = importlib.util.spec_from_file_location('jarvis', 'jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j)
def forbidden(*a, **k): raise RuntimeError('touched the real screen')
j.d.stage.ask = j.d.hands.connect = forbidden
bad = 0
def ok(name, yes, got=''):
    global bad; bad += not yes; print('ok ' if yes else 'BAD', name, '' if yes else got)
off = ['do not see my screen', "don't look at my screen", 'do not look at my screen', 'stop looking at my screen', 'stop watching my screen', 'stop seeing my screen now', 'close your eyes', 'please stop watching', 'okay now do not see my screen', 'hey jarvis do not watch my screen for a minute', 'can you stop looking at my screen', 'look away', "don't watch me", 'stop screen watching', 'do not see my screen anymore', 'turn off your eyes', 'stop watching the screen']
no = ['do not close my screen', "don't look at the third mail", 'stop the video', 'stop watching youtube and open mail', 'close the screen', 'close this window', 'do not see him tomorrow', 'close your ears', 'stop recording my screen', 'stop sharing my screen', 'i do not see the button', 'do you see my screen', 'stop reading', 'stop']
on = ['see my screen', 'look at my screen', 'watch my screen again', 'open your eyes', 'you should be able to see my screen', 'make sure you can see my screen all the time', 'keep watching my screen', 'start looking at my screen', 'see my screen every time', 'look again', 'please see my screen now']
noton = ['can you see my screen', 'do you see my screen', 'look at my mail', 'open my screen recording', 'see you later', 'watch this video', 'do not see my screen']
P = lambda s: j.POLITE.sub('', s.lower().strip(' .,!?'))
for s in off: ok(f'closes the eyes: {s}', bool(j.UNWATCH.fullmatch(P(s))))
for s in no: ok(f'does not: {s}', not j.UNWATCH.fullmatch(P(s)))
for s in on: ok(f'opens them: {s}', bool(j.REWATCH.fullmatch(P(s))) and not j.UNWATCH.fullmatch(P(s)))
for s in noton: ok(f'does not open them: {s}', not j.REWATCH.fullmatch(P(s)) or bool(j.CAN_IT.search(s)))     # a question whether it can is no order, see think_about
for s in ('close yourself', 'close jarvis', 'close your eyes and ears', 'close your ears'): ok(f'closes all of it: {s}', bool(j.SHUT.fullmatch(P(s))) and not j.UNWATCH.fullmatch(P(s)))
for s in ('good night close yourself', "that's all close yourself", 'okay now turn yourself off', 'thank you jarvis close yourself'): ok(f'closes all of it, with a goodbye: {s}', bool(j.SHUT.fullmatch(P(s))))
for s in ('go to sleep', 'sleep', 'okay close it and sleep', 'good night go to sleep now'): ok(f'asleep is the small J: {s}', bool(j.SLEEPS.fullmatch(P(s))))
for s in ('i will sleep now', 'he went to sleep', 'sleep mode', 'put the mac to sleep', 'wait for your name'): ok(f'nobody sleeps: {s}', not j.SLEEPS.fullmatch(P(s)))
for s in ('bye', 'okay bye', 'good bye', 'okay thank you bye', 'bye jarvis', 'bye see you tomorrow'): ok(f'said twice or with the name it sleeps: {s}', bool(j.BYE.fullmatch(s)))
for s in ('say bye to him', 'type bye', 'bye bye birdie', 'okay', 'thank you', 'good night'): ok(f'no goodbye: {s}', not j.BYE.fullmatch(s))
for s in ('do not close yourself', 'good night', 'how do i close jarvis', 'close yourself in the room', 'now close it'): ok(f'does not close it: {s}', not j.SHUT.fullmatch(P(s)))
# who sees the screen: the list of macOS, in both of its forms
o = j.Onlookers(); lines = lambda *l: [o.read(x) for x in l] and o.on
ok('nobody sees the screen', lines('Sorted active attributions from SystemStatus update: []') == '' and o.known)
ok('its own eyes do not count, nor does a microphone', lines('Active activity attributions changed to ["mic:us.zoom.xos", "scr:in.voyage.advance"]') == '', o.on)
for name, a, b in (('zoom', 'us.zoom.xos', 'zoom.us (us.zoom.xos)'), ('chrome', 'com.google.Chrome.helper', 'Google Chrome Helper (Renderer) (com.google.Chrome.helper)')): ok(f'{name} sees it, the same in both forms', lines(f'Active activity attributions changed to ["scr:{a}"]') == name == lines(f'Sorted active attributions from SystemStatus update: [[mic] {b}, [scr] {b}]'), o.on)
for a in ('com.obsproject.obs-studio', 'com.apple.screencaptureui', 'com.carriez.rustdesk'): ok(f'Jarvis may be in there: {a}', lines(f'Active activity attributions changed to ["scr:{a}"]') == '', o.on)
for s in ('stop looking', 'close your eyes', 'stop watching me'): ok(f'closes only the eyes: {s}', not j.SHUT.fullmatch(P(s)))
# talk that must not press anything
for s in ('exit full screen', 'the video went full screen', 'awkward pause', 'i did not say pause', 'pause it before the end', 'come down we are leaving', 'leave full screen mode', 'he goes up and down', 'do not mute it', 'i love that sound louder than before'): p = j.buried(s); ok(f'nothing small in: {s}', not p, p and p.code)
for s, c in (('my eyes are dying man dim the screen', 'media darker'), ('nah boring next one', 'media next'), ('take a screenshot before it goes', 'screenshot'), ('i can not hear anything make it louder', 'media louder')): p = j.buried(s); ok(f'still small: {s}', p and p.code == c, p and p.code)
for s, c in (('open email in chrome', 'open gmail'), ('open my mails in the browser', 'open gmail'), ('open mail', 'open Mail'), ('open the mail app', 'open Mail')): p = j.plan(s); ok(f'which mail: {s}', p and p.code == c, p and p.code)
for s in ('pasted it', 'taste it'): ok(f'no paste: {s}', j.mend(s) == s, j.mend(s))
S = {'name': 'Finder', 'url': '', 'items': []}
for s in ('open the kitchen shot', "papa's photo, make it bigger", 'give me two more minutes on the timer', 'call me when it is done'): ok(f'a wish: {s}', not j.chatter(s, S, False))
for s in ('open the kitchen door', 'papa come here', 'give me two minutes', 'call me when you reach'): ok(f'talk: {s}', j.chatter(s, S, False))
for s in ('no thanks', 'no thank you'): p = j.plan(s); ok(f'no stop: {s}', not p or p.code != 'stop', p and p.code)
# nobody but the program itself slides windows
j.DRY = False; os.environ.pop('JARVIS_KEPT')
try: j.slide(); ok('no check can slide the windows', False)
except j.d.Stop: ok('no check can slide the windows', True)
j.DRY = True
# the story of the screen
e = j.Eyes(); t = [1000.0]; j.clock = lambda: t[0]
def see(name, title, url='', secs=5, words=None):
    for _ in range(secs): e.note({'name': name, 'title': title, 'url': url}); t[0] += 1
    if words is not None and e.trail[-1]['words'] is None: e.trail[-1]['words'] = words
see('Google Chrome', 'Dune trailer - YouTube', 'https://www.youtube.com/watch?v=1', 130, 'Dune / 12M views'); see('Google Chrome', 'My bank statement', 'https://bank.example/x', 20, 'BALANCE 999'); see('Finder', 'Downloads', '', 1); see('Freeform', 'Untitled', '', 40, 'moon'); see('Notes', 'Shot list', '', 3)
x = e.story(); print(x); ok('the story has the stops, not the one in front', 'Dune trailer' in x and 'Freeform "Untitled"' in x and 'Shot list' not in x and 'Downloads' not in x); ok('and never a word from the bank', 'BALANCE' not in x)
ok('nothing twice', e.story() == ''); ok('a new talk hears the last quarter of an hour', 'Freeform' in e.story(True)); e.forget(); ok('closed eyes forget it', not e.trail and e.now is None and e.story(True) == '')
j.Sight.off = True
v = j.View(e); ok('with closed eyes Claude gets no picture and knows why', v.file is None and 'not to look' in v.text())
for op in ('see', 'scan', 'words', 'find'):
    try: j.d.hands.ask(op=op); ok('no look with closed eyes: ' + op, False)
    except j.d.Trouble as g: ok('no look with closed eyes: ' + op, 'closed' in str(g))
print('ALL GOOD' if not bad else f'{bad} BAD')
