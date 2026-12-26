# The line to Claude: does every answer reach its own question, and what happens when it hangs, dies, or the limit is reached? line.py plays Claude's program itself, line.py real asks the real one, with made-up words only.
import sys, os, time, json, tempfile, subprocess, types, threading, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE); sys.dont_write_bytecode = True
if sys.argv[1:2] == ['--program']:     # plays Claude's program. "old" does not name the questions, as another version of it may do
    import queue
    how, count = sys.argv[2], sys.argv[3]
    try: n = int(open(count).read())
    except OSError: n = 0
    open(count, 'w').write(str(n + 1)); first = n == 0; q = queue.Queue(); gone, stop, now = set(), threading.Event(), [None]
    out = threading.Lock()
    def say(**m):
        with out: sys.stdout.write(json.dumps(m) + '\n'); sys.stdout.flush()
    def life(u, s): how == 'old' or say(type='command_lifecycle', command_uuid=u, state=s)
    def words(c): t = c[-1]['text']; return t.rsplit('word ', 1)[-1].strip(' ."') if 'word ' in t else 'skip'
    def work():
        while True:
            m = q.get(); u = m.get('uuid')
            if u in gone: continue
            now[0] = u; stop.clear(); life(u, 'started')
            if how == 'mute' and first: continue
            for _ in range(60):
                if stop.is_set(): break
                time.sleep(.01)
            if how == 'dies' and first: import os; os._exit(3)
            if how == 'limit': say(type='result', subtype='success', is_error=True, result="You've hit your limit · resets 3pm"); life(u, 'completed'); continue
            if stop.is_set(): say(type='result', subtype='error_during_execution', is_error=True); life(u, 'cancelled'); now[0] = None; continue
            say(type='stream_event', event={'type': 'message_start'})
            if how == 'stalls' and first: continue
            for t in ('say ' + words(m['message']['content'])[:3], words(m['message']['content'])[3:]): say(type='stream_event', event={'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': t}}); time.sleep(.02)
            say(type='stream_event', event={'type': 'content_block_stop'}); say(type='result', subtype='success', is_error=False, result='x', total_cost_usd=0); life(u, 'completed'); now[0] = None
    threading.Thread(target=work, daemon=True).start()
    for l in sys.stdin:
        m = json.loads(l)
        if m['type'] == 'user': life(m.get('uuid'), 'queued'); q.put(m)
        elif m['request']['subtype'] == 'interrupt': stop.set()
        elif m['request']['subtype'] == 'cancel_async_message' and how != 'old':
            u = m['request']['message_uuid']
            if u != now[0]: gone.add(u); life(u, 'cancelled')
    sys.exit()
if not sys.argv[1:]:     # every kind at the same time
    kinds = 'mute', 'dies', 'old', 'limit', 'stalls'; all = [subprocess.Popen([sys.executable, __file__, k], stdout=subprocess.PIPE, text=True) for k in kinds]; bad = 0
    for k, p in zip(kinds, all): text = p.communicate()[0]; bad += p.returncode != 0; print(''.join(l + '\n' for l in text.split('\n') if l.startswith(('ok', 'BAD'))), end='')
    print('ALL GOOD' if not bad else f'{bad} BAD'); sys.exit(bool(bad))
os.environ['JARVIS_DRY'] = '1'; os.environ['JARVIS_KEPT'] = tempfile.mkdtemp() + '/'; how = sys.argv[1]; sys.path.insert(0, W); os.chdir(W); import mind
mind.about = lambda: ''     # nothing about its owner leaves this Mac for a check
if how == 'real':
    t0, bad = time.time(), 0
    def answer(m, n, most=26):
        got, end = [], time.time() + most
        while time.time() < end:
            if not m.lines: time.sleep(.004); continue
            k, l = m.lines.popleft()
            if k == n and l is None: return got
            if k == n: got.append(l.strip())
        return got + ['NOTHING MORE CAME']
    q = lambda w: f'They said: "say only the word {w}"'
    def check(what, m, n, w):
        global bad
        got = answer(m, n); ok = len(got) == 1 and w in got[0].lower(); bad += not ok; print(f'{time.time() - t0:6.2f}', 'ok ' if ok else 'BAD', what, got, 'open:', list(m.open), flush=True)
    def moment(gap, on):     # 26 December, 15:56: the talk had its 24 wishes, so a new line was opened for the next one, and they went on speaking while it was opened. From then on every answer went to the question before
        m = mind.Mind(); m.web = m.signed = True; m.start(); time.sleep(3.5); m.lines.clear(); m.turns = 24; m.ask(q('apple')); time.sleep(on); m.hush(); time.sleep(gap)
        for w in ('banana', 'cherry'): check(f'broken off after {on} s, asked again after {gap} s', m, m.ask(q(w)), w)
        m.p.kill()
    def quick(*gaps):
        m = mind.Mind(); m.web = m.signed = True; m.start()
        for w, g in zip(('apple', 'banana', 'dates'), gaps): m.ask(q(w)); time.sleep(g)
        check(f'several questions at once {gaps}', m, m.ask(q('cherry')), 'cherry'); check('and the one after it', m, m.ask(q('mango')), 'mango'); m.p.kill()
    all = [threading.Thread(target=f, args=a) for f, a in ((moment, (0, .5)), (moment, (.003, .9)), (moment, (.015, .5)), (quick, (0, 0)), (quick, (.05, .3)), (quick, (.5, .06, 0)))]
    for t in all: t.start()
    for t in all: t.join()
    print('ALL GOOD' if not bad else f'{bad} BAD'); os._exit(bool(bad))
spec = importlib.util.spec_from_file_location('jarvis', 'jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j); d = j.d
def forbidden(*a, **k): raise RuntimeError('THE TEST TOUCHED THE REAL SCREEN')
d.stage.ask = d.hands.connect = d.hands.ask = forbidden; d.page = lambda *c: None; shows = []; j.draw = lambda c: shows.append(c); j.pill = lambda *a, **k: shows.append(a)
m = mind.Mind([sys.executable, __file__, '--program', how, tempfile.mktemp()]); m.web = m.signed = True
me = types.SimpleNamespace(mind=m, aside=lambda job: None, card=lambda *a: None); me.renew = lambda n, job: j.Jarvis.renew(me, n, job)
t0 = time.time(); bad = 0
def ask(word):
    job = {'said': f'say the word {word}', 'began': j.clock()}; n = m.ask(f'They said: "say only the word {word}"'); a = time.time()
    try: got = list(j.Jarvis.written(me, n, job, [], None)); why = ''
    except j.Gone as e: got, why = [], str(e)
    return got, why, round(time.time() - a, 1), bool(job.get('renewed'))
want = {'mute': [('say mango', True), ('say lemon', False)], 'dies': [('say mango', True), ('say lemon', False)], 'old': [('say mango', False), ('say lemon', False)], 'limit': [("You've hit your limit", False)], 'stalls': [('it took too long', False), ('say lemon', False)]}[how]
for w, (text, again) in zip(('mango', 'lemon'), want): r = ask(w); ok = text in (r[0] or [r[1]])[0] and r[3] == again; bad += not ok; print('ok ' if ok else 'BAD', how, r, [s[1:] for s in shows if isinstance(s, tuple)][-1:], flush=True)
print('ALL GOOD' if not bad else f'{bad} BAD'); m.p and m.p.kill(); os._exit(bool(bad))
