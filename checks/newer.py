# A newer Jarvis: what they say for it, a made-up GitHub with every state that a folder can be in, taking the newer one and going back, and the card on the screen. It asks no real GitHub, and no microphone, no screen, no sound and no Claude.
import os, sys, time, json, shutil, tempfile, importlib.util, subprocess, threading
T = os.path.realpath(tempfile.mkdtemp()) + '/'; os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=T + 'Jarvis/'); sys.dont_write_bytecode = True; sys.argv = ['x']; os.chdir(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))); sys.path.insert(0, os.getcwd())
import update as u
bad = good = 0
def check(name, ok, got=''):
    global bad, good
    bad += not ok; good += bool(ok); ok or print('BAD', name, '| got', got, flush=True)

# ---- what they say
for w in 'check for updates|Jarvis, check for updates|update yourself|update jarvis|Hey Jarvis, can you update yourself?|is there a new version|is there an update for you|are there any updates|are you up to date|check for a new version of jarvis|check github for updates|check on github for updates|do you have an update|is there a newer version of jarvis on github|get the latest version|install the new update|check if there is a new version|jarvis update please|are you the latest version'.split('|'): check('for an update: ' + w, u.WISH.fullmatch(w))
for w in 'update the invoice|update my calendar|check for updates in the app store|is there a new version of chrome|update chrome|what is the latest version of blender|check the version history|update me on the match|is there an update from Rohan|open software update|update|version|update this page|check for mails|update yourself about the match|get the latest news|install the new version of blender|are you there|you|jarvis'.split('|'): check('something else: ' + w, not u.WISH.fullmatch(w))

# ---- a made-up GitHub
def git(at, *a): return subprocess.run(['git', '-C', at, '-c', 'user.name=x', '-c', 'user.email=x@example.invalid', '-c', 'init.defaultBranch=main', *a], check=True, capture_output=True, text=True).stdout.strip()
def write(at, name, text): os.makedirs(os.path.dirname(f'{at}/{name}') or at, exist_ok=True); open(f'{at}/{name}', 'w').write(text)
def sends(subject, **files):     # its maker puts something new there
    for n, text in files.items(): write(maker, n.replace('__', '/').replace('_dot_', '.'), text)
    git(maker, 'add', '-A'); git(maker, 'commit', '-qm', subject); git(maker, 'push', '-q', 'origin', 'HEAD:main'); return git(maker, 'rev-parse', 'HEAD')
RUNS, BREAKS = "import sys; print(f'{sys.argv[2]!r}: closed=True')\n", 'import nothing_like_that\n'
hub, maker, n = T + 'hub.git', T + 'maker', [0]; git(T, 'init', '-q', '--bare', hub); git(T, 'clone', '-q', hub, maker); git(maker, 'checkout', '-q', '-B', 'main'); write(maker, '.gitignore', '*.app/\n'); sends('Jarvis: the first one', jarvis_dot_py=RUNS, notes_dot_txt='one\n')
def friend(*how):     # somebody who has installed what is there now
    n[0] += 1; at = f'{T}friend{n[0]}'; git(T, 'clone', '-q', *how, ('file://' if how else '') + hub, at); return u.Newer(at, f'{T}update{n[0]}.json')
def head(f): return git(f.folder, 'rev-parse', 'HEAD')
a, shallow, zipped, offline, other, edited, ahead, late, clash, pulled = friend(), friend('--depth', '1'), friend(), friend(), friend(), friend(), friend(), friend(), friend(), friend()
q = a.look(1000); check('nothing new', q == {'is': 'newest'} and not a.asks(1000) and a.notes() == {'looked': 1000}, (q, a.notes()))
write(ahead.folder, 'notes.txt', 'mine\n'); q = ahead.look(1000); check('changed here, and nothing new there: that is the newest too', q['is'] == 'newest', q); git(ahead.folder, 'commit', '-qam', 'mine'); q = ahead.look(1000); check('its maker is ahead of GitHub: nothing to take', q['is'] == 'newest', q)
first = head(a); sends('A number in a check', notes_dot_txt='two\n'); two = sends('Jarvis: reminders, for a time or a day', jarvis_dot_py=RUNS + '# 2\n', stage__pen_dot_js='2\n')
check('looks once a day', not a.due(1000 + 3600) and a.due(1000 + u.DAY + 1)); q = a.look(90000); check('a newer one, with its news and nothing of the small things', q['is'] == 'new' and q['news'] == ['reminders, for a time or a day'] and (q['old'], q['new']) == (first, two), q)
check('only looked: nothing in the folder is another one', head(a) == first and open(a.folder + '/notes.txt').read() == 'one\n'); check('the card', a.card().startswith('- Reminders, for a time or a day\n\nIt takes'), a.card())
check('asks', a.asks(90000)); a.note(later=90000 + 3 * u.DAY); check('not now: three days of rest', not a.asks(90000 + 2 * u.DAY) and a.asks(90000 + 3 * u.DAY))
b = u.Newer(a.folder, a.file); check('after a restart it looks again, because there was one', b.due(90100) and not b.asks(90100)); b.look(90100); check('and "not now" still counts', not b.asks(90100) and b.asks(90000 + 3 * u.DAY))
open(a.folder + '/own.txt', 'w').write('mine'); os.mkdir(a.folder + '/Jarvis.app'); why = a.take(); check('taken: the newer one is here, and what was theirs is too', why == '' and head(a) == two and open(a.folder + '/notes.txt').read() == 'two\n' and open(a.folder + '/own.txt').read() == 'mine' and os.path.isdir(a.folder + '/Jarvis.app'), why)
c = u.Newer(a.folder, a.file); check('after the restart it says so once', c.came() and not c.came()); q = c.look(90200); check('and then it is the newest', q['is'] == 'newest' and not c.due(90300), q)
check('a second yes takes nothing', a.take() == 'There is nothing new.')
q = shallow.look(1); check('a clone with only the last commit', q['is'] == 'new' and not shallow.take() and head(shallow) == two, q)
shutil.rmtree(zipped.folder + '/.git'); q = zipped.look(1); check('it came as a ZIP', q['is'] == 'alone', q); git(offline.folder, 'remote', 'set-url', 'origin', T + 'gone.git'); q = offline.look(9e5); check('no line to GitHub: said, and tried again after an hour', q['is'] == 'line' and not offline.due(9e5 + 1800) and offline.due(9e5 + 3601) and not offline.asks(9e9), q)
git(other.folder, 'checkout', '-qb', 'mine'); q = other.look(1); check('another branch is left alone', q['is'] == 'apart', q); write(edited.folder, 'notes.txt', 'mine\n'); q = edited.look(1); check('a changed file: left alone', q['is'] == 'changed' and not edited.asks(9e9) and open(edited.folder + '/notes.txt').read() == 'mine\n', q); q = ahead.look(1); check('both went on: left alone', q['is'] == 'apart', q)
late.look(1); write(late.folder, 'notes.txt', 'mine\n'); old = head(late); why = late.take(); check('changed after it looked: not taken, and the change is still there', why and head(late) == old and open(late.folder + '/notes.txt').read() == 'mine\n', why)
write(clash.folder, 'stage/pen.js', 'mine'); clash.look(1); old = head(clash); why = clash.take(); check('a file of theirs lies where a new one comes: nothing is overwritten', why and head(clash) == old and open(clash.folder + '/stage/pen.js').read() == 'mine', why)
pulled.look(1); git(pulled.folder, 'pull', '-q'); why = pulled.take(); check('somebody was faster', 'once more' in why and head(pulled) == two, why)
e, yes = friend(), friend(); yes.look(1); sends('Jarvis: breaks', jarvis_dot_py=BREAKS); q = e.look(1); why = e.take(); check('the new one does not run: the old one is back', 'went back' in why and head(e) == two and open(e.folder + '/jarvis.py').read().endswith('# 2\n') and not git(e.folder, 'status', '--porcelain') and not e.came(), why)
f = friend(); sends('Jarvis: repaired', jarvis_dot_py=RUNS); check('a broken one is repaired by the next', f.look(1)['is'] == 'new' and not f.take()); g = friend(); g.look(1)
three = sends('Jarvis: a new pen', stage__pen_dot_js='3\n'); g.look(1); sends('Jarvis: and one more', stage__pen_dot_js='4\n'); check('exactly what the card said comes, and not what was sent since', not g.take() and head(g) == three, head(g)); q = g.look(1); check('and that is the next one', q['news'] == ['and one more'], q)
for path, built, switches in (('Sources/Jarvis/main.swift', 1, 1), ('Sources/VoyageHands/a.swift', 1, 1), ('Sources/HandsCore/a.swift', 1, 1), ('Support/Jarvis.plist', 1, 1), ('Sources/VoyageStage/main.swift', 1, 0), ('Sources/Brain/main.swift', 1, 0), ('requirements.txt', 1, 0), ('Sources/SecondEars/main.swift', 0, 0), ('install', 0, 0), ('checks/Sources/x.py', 0, 0)):
    f = friend(); old = head(f); write(maker, path, str(time.time())); sends('Jarvis: new ears'); q = f.look(1); ok = q['is'] == ('built' if built else 'new') and q['switches'] == bool(switches); check('what has to be built: ' + path, ok and ('switches' in f.card()) == bool(switches) and ('Claude Code' in f.card()) == bool(built), (q, f.card())); built and check('and that one is never taken by itself: ' + path, f.take() and head(f) == old)
f = friend(); [sends(f'Jarvis: thing {k}', notes_dot_txt=str(k)) for k in range(6)]; f.look(1); check('many news: the last four and how many more', f.card().startswith('- Thing 5\n- Thing 4\n- Thing 3\n- Thing 2\n- and 2 more\n'), f.card()); f = friend(); sends('Jarvis: ' + 'a long story ' * 20, notes_dot_txt='x'); f.look(1); check('a long one is cut', len(f.card().split('\n')[0]) < 115 and ' …' in f.card(), f.card())
f = friend(); sends('only a small thing', notes_dot_txt='y'); f.look(1); check('no news to tell', f.card().startswith('Repairs and small things.'), f.card())
open(f.file, 'w').write('{broken'); check('broken notes do no harm', f.notes() == {} and f.due(9e9)); f.file = '/nowhere/at/all.json'; f.look(1); check('nor none at all', f.found['is'] == 'new')
seen = []; real = subprocess.run; u.subprocess = type(sys)('s'); u.subprocess.__dict__.update(subprocess.__dict__); u.subprocess.run = lambda a, **k: (seen.append((a, k.get('env') or {})), real(a, **k))[1]; friend().look(1); u.subprocess = subprocess
check('never a password, and never a login of theirs', len(seen) > 3 and all('credential.helper=' in a and e['GIT_TERMINAL_PROMPT'] == '0' for a, e in seen), seen[:1]); check('only git is asked, and only to fetch: nothing is sent', {a[a.index('maintenance.auto=false') + 1] for a, _ in seen} <= {'remote', 'symbolic-ref', 'fetch', 'rev-parse', 'merge-base', 'status', 'diff', 'log'})

# ---- the whole way in Jarvis, with a page that only remembers
spec = importlib.util.spec_from_file_location('jarvis', 'jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j); d = j.d; d.HOME, d.mem.d = T, {}
def forbidden(*a, **k): raise RuntimeError('THE TEST TOUCHED THE REAL SCREEN')
d.stage.ask = d.hands.connect = d.hands.ask = forbidden; d.page = lambda *c: None; j.button = lambda awake: True; shows, logs, again = [], [], []; j.SIGNS.draw = lambda *c, wait=0: shows.extend(c); j.log = lambda *a: logs.append(a); u.again = lambda *a: again.append(a)
check('the name for it is not taken by something else', isinstance(j.UPDATES, u.Newer) and j.UPDATES.folder == os.getcwd(), j.UPDATES)     # it was once, and then every look ended in an error
J = j.Jarvis(); clock = [1e5]; j.clock = lambda: clock[0]; J.room.look = lambda: None; card = lambda: next((c for c in reversed(shows) if c['a'] == 'card'), {}); sign = lambda: next((c['text'] for c in reversed(shows) if c['a'] == 'jarvis'), '')
def until(ok):
    end = time.time() + 20
    while not ok() and time.time() < end: time.sleep(.02)
    return ok()
def fresh(new=True, look=True):
    f = friend(); new and sends('Jarvis: a better pen', stage__pen_dot_js=str(time.time())); j.UPDATES = f; look and f.look(time.time()); shows.clear(); logs.clear(); again.clear(); J.room.seen.clear(); J.offer, J.off, J.asking, J.typing, J.private, J.lesson, J.rung, J.held, J.looks.on, J.hold, J.renewing, J.awake = [], 0, None, 0, False, None, None, 0, '', 0, 0, 0; j.front.card, j.front.what, j.front.under = 0, None, None; j.shown = None; return f
def goes(s=31): clock[0] += s; J.renews(clock[0])
f = fresh(); goes(); check('the card asks', card().get('rows') == ['Update now', 'Not now'] and 'A better pen' in card()['text'], card()); J.told({'ev': 'choice', 'i': 1, 'text': 'Not now'}); check('not now: nothing comes, and it is away', until(lambda: not J.offer and not j.front.card and not f.asks(time.time() + 2 * u.DAY)) and not again and f.asks(time.time() + 3.1 * u.DAY), (J.offer, f.notes()))
shows.clear(); goes(4000); check('and it does not ask again', not card())
f = fresh(); goes(); J.offer = []; j.front.card, j.front.what = 0, None; shows.clear(); goes(4000); check('nobody answered: not again today', not card() and not f.asks(time.time()) and f.asks(time.time() + u.DAY + 1))
f = fresh(); goes(); new = f.found['new']; J.told({'ev': 'choice', 'i': 0, 'text': 'Update now'}); check('a click on it: it comes, and Jarvis starts again', until(lambda: again) and head(f) == new and again == [(j.HERE,)] and 'start again' in sign(), (again, sign())); shows.clear(); J.renewing = 0; J.renewed(); check('and says so afterwards, once', 'newest Jarvis now' in sign() and (shows.clear(), J.renewed(), not shows)[2], sign())
for what, name in ((lambda: setattr(J, 'off', 1), 'asleep'), (lambda: setattr(J, 'asking', 'Send it?'), 'a question stands there'), (lambda: setattr(J, 'typing', 1), 'they type'), (lambda: setattr(J.looks, 'on', 'zoom'), 'the screen is shared'), (lambda: setattr(J, 'private', True), 'somebody else sees the screen'), (lambda: setattr(J, 'lesson', object()), 'they teach it something'), (lambda: J.room.seen.update(call=clock[0] + 1e4), 'on a call'), (lambda: j.draw({'a': 'card', 'title': '', 'text': 'an answer'}), 'they read an answer')):
    fresh(); what(); shows.clear(); goes(); check('it does not ask: ' + name, not J.offer and not card(), shows)
fresh(); J.lesson = None; goes(); check('and then it does', bool(J.offer))
f = friend(); write(maker, 'Sources/Jarvis/main.swift', str(time.time())); sends('Jarvis: better ears'); fresh(False, False); j.UPDATES = f; f.look(time.time()); goes(); check('one that has to be built: it only says so', card().get('rows') == ['Okay'] and 'Claude Code' in card()['text'] and 'switches' in card()['text'], card()); J.told({'ev': 'choice', 'i': 0, 'text': 'Okay'}); check('and nothing is taken', until(lambda: not J.offer) and not again and head(f) != f.found['new'])
# when they ask for it
J.eyes.now = {'name': 'Finder', 'title': '', 'url': '', 'items': [], 'window': [0, 0, 900, 700], 'at': clock[0], 'behind': False}
fresh(False); J.awake = clock[0] + 60; p = J.think_about('check for updates', True); check('said: check for updates', p and p.code == 'update', p and p.code); p.do(); check('the newest: a sign says so', until(lambda: 'newest Jarvis ✅' in sign()) and not card(), (sign(), card()))
fresh(look=False); J.seeks_new(); check('a newer one: the card', until(lambda: J.offer) and card()['rows'][0] == 'Update now', card())
for w, n_ in (('yes', 0), ('update now', 0), ('yes please', 0), ('no', 1), ('not now', 1)): p = J.think_about(w, False); check('the answer to it: ' + w, p and p.code == 'update' and p.do is J.offer[n_][1].do, p and p.code)
f = j.UPDATES; J.go('not now', J.think_about('not now', False)); check('"not now" puts it off, at once', not J.offer and not j.front.card and not f.asks(time.time() + 2 * u.DAY) and 'Okay' in sign(), (J.offer, sign()))
f = fresh(); goes(); new = f.found['new']; J.go('yes', J.think_about('yes', False)); check('"yes" takes it, and the sign says so until it is there', until(lambda: again) and head(f) == new and [c['text'] for c in shows if c['a'] == 'jarvis'][-2:] == ['Getting the newer Jarvis', 'Here it is. I start again 🔄'], [c['text'] for c in shows if c['a'] == 'jarvis'])
fresh(False); git(j.UPDATES.folder, 'remote', 'set-url', 'origin', T + 'gone.git'); J.seeks_new(); check('no line: it says so', until(card) and card()['text'] == u.SAYS['line'], card())
f = fresh(); write(f.folder, 'stage/pen.js', 'mine\n'); J.takes_new(); check('it did not work: said, and no restart', until(card) and 'nothing was changed' in card()['text'] and not again, (card(), again))
fresh(); J.off = 1; J.seeks_new(); until(lambda: not J.renewing); check('put to sleep meanwhile: no card', not card())
check('in a check Jarvis never asks the real GitHub', (setattr(j, 'UPDATES', u.Newer(os.getcwd(), T + 'real.json')), fresh, J.__setattr__('off', 0), goes(), time.sleep(.3), j.UPDATES.found is None and not j.UPDATES.notes())[-1])
shutil.rmtree(T, ignore_errors=True); print(f'{good} right, {bad} wrong', flush=True); os._exit(bool(bad))
