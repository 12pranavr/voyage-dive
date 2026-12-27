#!/usr/bin/python3 -B
"""Plays whole made-up calls through the help in a call: the real Jarvis.coach, call.py and live.py, and a small program in place of Claude's.
No window, no microphone, no sound, nothing goes to Claude or onto the net. All scenes run at the same time, under a minute: checks/live.py, or only some: checks/live.py owner dies. With -v also what is right."""
import collections, json, os, random, re, shutil, subprocess, sys, tempfile, threading, time, types
ME, W = os.path.realpath(__file__), os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True

# What the played Claude answers: the words that it looks for in what the client said last, and its lines
ANSWERS = [(r'what else', ['answer She asks what else you can do', 'say We can add poster frames, a Kannada version and four reels every month.', 'ask Which of these would bring you more guests?', 'how Offer one extra thing, never all of them', 'point Extras | asks for more than the one film, reels are possible']),
    (r'what will you deliver', ['answer She asks what she gets for 50k', 'say For 50k you get one thirty second film, script and voice included, plus three short cuts.', 'ask Where will you show it first, on Instagram or on the wall?', 'how Suggestion, adjust: thirty seconds, three cuts, ten days', 'point Price | 50k told, she asks what is in it']),
    (r'15 ?k', ['answer Her budget is 15k', 'say With 15k we can start with one short film of fifteen seconds, with music.', 'ask Is that for one film or for the whole month?', 'how Never drop the price, make the offer smaller', 'point Budget | 15k, said it is all that she can spend now']),
    (r'\bai video', ['answer She wants an AI video for the cafe', 'say Lovely, a short film that makes people taste your filter coffee.', 'ask What should people do after they have seen it?', 'how Let her tell about the place first', 'point Video | AI video for her cafe, shows the food and the garden']),
    (r'yoga studio', ['more', 'answer They tell about their yoga studio', 'say That sounds like a calm place, tell me more about it.', 'ask Who comes to your classes?', 'point In video | yoga studio, small and quiet']),
    (r'by friday', ['point Deadline | by Friday, it has to be ready then'])]
NOUNS = 'terrace breakfast chef parking garden dessert waiters lanterns kitchen brunch balcony piano'.split()     # for all other sentences: one of these is in each of them
def answers(text):
    """The lines for the last thing that the client said in this turn."""
    if 'the owner asks you' in text.lower(): return ASKED
    last = ' '.join(l.strip()[5:] for l in text.split('\n') if l.strip().lower().startswith('them:')).lower()     # all that they said in this piece. What came last counts
    found = max(((m.end(), lines) for what, lines in ANSWERS for m in re.finditer(what, last)), default=(0, None), key=lambda x: x[0]); nouns = [m for m in re.finditer(r'[a-z]+', last) if m[0] in NOUNS]; n = [m[0] for m in nouns]
    if found[1] and not (nouns and nouns[-1].end() > found[0]): return found[1]
    return [f'answer They speak about the {n[-1]}', f'say We would open the film with your {n[-1]} in the morning light.', f'ask Who comes for the {n[-1]} mostly?', f'how Stay with the {n[-1]} for a moment', f'point {n[-1].title()} | the {n[-1]} is what makes the place special'] if n else ['ok']
ASKED = ['answer The next good sentence for you', 'say Let me show you step by step how such a film comes together.', 'ask Shall we look at one example together?', 'how Slow down and smile']     # when its owner asks
ODD = ['Sure! Here is something you could tell them:', '', '**Answer:** something', 'say', 'answer', 'point Nothing', 'point | no label', 'gone', '{"say": "curly zebra"}', '- zebra in a list', 'click 12', 'client Zebra | next', 'x' * 3000, 'öäü \u2028 zebra', '# zebra heading', '---']

def program(where):
    """Plays Claude's program: the same lines in and out as mind.py knows them. how.json in its folder says how it behaves, and wire.ndjson gets everything that arrives and leaves."""
    if 'auth' in sys.argv: return print(json.dumps({'loggedIn': True}))
    sys.path.insert(0, W); from call import pause
    def half(text): last = [l.strip()[5:] for l in text.split('\n') if l.strip().lower().startswith('them:')]; return ['more'] * bool(last and pause(last[-1]) > 3)     # as the real one it sees when a sentence is not over
    def recalls(text):     # and it remembers what it was asked before it was cut off
        its = answers(text); had = cut[0] if 'broke off and nobody saw it' in text else ''; before = answers(had) if had and not [l for l in its if l[:4] == 'say '] else []; return before + its if [l for l in before if l[:4] == 'say '] else its
    cut = ['']
    pid, out, pen, q, gone, stop, now, bell = os.getpid(), threading.Lock(), threading.Lock(), collections.deque(), set(), threading.Event(), [], threading.Event()
    def note(what, **m):
        with pen, open(where + '/wire.ndjson', 'a') as o: o.write(json.dumps({'t': time.time(), 'pid': pid, 'what': what, **m}) + '\n')
    def say(**m):
        with out: sys.stdout.write(json.dumps(m) + '\n'); sys.stdout.flush()
    def life(u, s): u and say(type='command_lifecycle', command_uuid=u, state=s)
    def how():
        try: return json.load(open(where + '/how.json'))
        except (OSError, ValueError): return {}
    def words(m): c = m['message']['content']; return c if isinstance(c, str) else '\n'.join(x.get('text', '') for x in c)
    def wait(s): end = time.time() + s; [time.sleep(.005) for _ in iter(lambda: time.time() < end and not stop.is_set(), False)]
    def work():
        n = 0
        while True:
            bell.wait(); bell.clear()
            while q:
                some = [q.popleft()]     # whatever waits by now gets one answer together, as with the real one
                while q: some.append(q.popleft())
                some = [m for m in some if m.get('uuid') not in gone]
                if not some: continue
                h, n, text = how(), n + 1, '\n'.join(map(words, some)); mode = h.get('mode', '') if open(where + '/wire.ndjson').read().count('"key": %r' % h.get('key', 0)) < h.get('times', 99) else ''; stop.clear(); now[:] = [m.get('uuid') for m in some]; [life(u, 'started') for u in now]; note('begins', n=n, many=len(some), text=text, mode=mode, key=h.get('key', 0))
                say(type='system', subtype='init', session_id='x'); wait(h.get('first', .4))
                if mode == 'dies': note('dies', n=n); os._exit(3)
                if mode == 'mute': wait(999)
                if mode == 'limit': say(type='result', subtype='success', is_error=True, result="You've hit your limit \u00b7 resets 3pm"); [life(u, 'completed') for u in now]; note('ends', n=n); now.clear(); continue
                lines = ODD + answers(text) if mode == 'odd' else ['skip'] if 'test of the line' in text.lower() else half(text) + [l for l in recalls(text) if mode != 'bare' or l[:5] != 'point']; sent, done, whole = '', 0, '\n'.join(lines) + ('\n' if mode == 'ends' else '')
                if mode == 'half': whole = whole[:whole.index('\nsay ') + 24]
                if not stop.is_set(): say(type='stream_event', event={'type': 'message_start'}); say(type='stream_event', event={'type': 'content_block_start', 'index': 0, 'content_block': {'type': 'text', 'text': ''}})
                while len(sent) < len(whole) and not stop.is_set():
                    t = whole[len(sent):len(sent) + random.choice((3, 5, 7, 9) if len(whole) < 3000 else (200, 300))]; sent += t; say(type='stream_event', event={'type': 'content_block_delta', 'index': 0, 'delta': {'type': 'text_delta', 'text': t}})
                    while sent.count('\n') > done: note('line', n=n, text=lines[done]); done += 1     # a line is there with its end, which comes together with the next one
                    time.sleep(h.get('pace', .006))
                if mode == 'half': note('dies', n=n); os._exit(3)
                cut[0] = cut[0] + '\n' + text if stop.is_set() else ''
                if stop.is_set(): say(type='result', subtype='error_during_execution', is_error=True); [life(u, 'cancelled') for u in now]; note('stopped', n=n); now.clear(); continue
                say(type='stream_event', event={'type': 'content_block_stop', 'index': 0}); done < len(lines) and note('line', n=n, text=lines[done])
                say(type='stream_event', event={'type': 'message_stop'}); say(type='assistant', message={'role': 'assistant', 'content': [{'type': 'text', 'text': whole}]}); say(type='result', subtype='success', is_error=False, result=whole, total_cost_usd=0.01 * n); [life(u, 'completed') for u in now]; note('ends', n=n); now.clear()
    note('start', args=sys.argv[4:] if sys.argv[3:4] == ['--'] else sys.argv[3:])
    if how().get('mode') == 'never': os._exit(1)
    threading.Thread(target=work, daemon=True).start()
    for l in sys.stdin:
        try: m = json.loads(l)
        except ValueError: note('broken', text=l[:200]); continue
        if m.get('type') == 'user': note('asked', text=words(m), id=m.get('uuid')); life(m.get('uuid'), 'queued'); q.append(m); bell.set()
        elif m.get('type') == 'control_request':
            r = m['request']; note('control', kind=r['subtype'])
            if r['subtype'] == 'interrupt' and now: stop.set()
            elif r['subtype'] == 'cancel_async_message' and r['message_uuid'] not in now: gone.add(r['message_uuid']); life(r['message_uuid'], 'cancelled')
            say(type='control_response', response={'subtype': 'success', 'request_id': m.get('request_id')})
    note('closed')


plain = lambda t: ' '.join(re.sub(r'[^\w ]+', ' ', t.lower()).split())
top = lambda t: re.split(r'(?m)^#+ *Their points', t or '')[0].strip().strip('-').strip()
def part(line): return line.split(' ', 1)[1] if ' ' in line else ''
def holds(card, words, most=6): return plain(' '.join(words.split()[:most])) in plain(card or '')     # the board may cut a line that is too long


class Rig:
    """A real Jarvis without eyes, ears, hands and screen, in a made-up Google Meet. What it draws is kept in `cards`."""
    MEET = 'https://meet.google.com/abc-defg-hij'
    def __init__(self, where, **how):
        self.where, self.cards, self.pills, self.bad, self.good, self.instant, self.first, self.broke, self.touched, self.longest, self.facts, self.spoken = where, [], [], [], 0, [], [], [], [], 0, {}, []
        os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=where + '/kept/', JARVIS_CLIENTS=where + '/clients/'); os.makedirs(where + '/kept'); self.how(**how); sys.path.insert(0, W); os.chdir(where)
        import mind; mind.about, mind.HOME, mind.YES = (lambda: ''), where + '/kept/', where + '/kept/yes'; open(mind.YES, 'w').close()
        import live; self.live = live; begins = live.Live.__init__
        def init(me, call, brief, shows, cmd=None): begins(me, call, brief, shows, cmd=[sys.executable, '-B', ME, '--program', where])
        live.Live.__init__ = init; [setattr(live, k, getattr(mind, k)) for k in ('YES', 'HOME') if hasattr(live, k)]
        import call, clients, jarvis as j; self.j, self.call, self.clients = j, call, clients; d = j.d
        def forbidden(*a, **k): self.touched.append(repr((a, k))[:200]); raise d.Stop('THE TEST TOUCHED THE REAL MAC')
        for o in (d.stage, d.hands, j.front): o.ask = o.connect = forbidden
        d.page = lambda *c: None; j.subprocess = types.SimpleNamespace(run=forbidden, Popen=forbidden, PIPE=-1, DEVNULL=-3, SubprocessError=subprocess.SubprocessError, TimeoutExpired=subprocess.TimeoutExpired)
        j.Brain = lambda: types.SimpleNamespace(wait=.25, well=True, answers=collections.deque(), stop=lambda: None, meant=lambda *a: None); j.SIGNS.draw = self.draws; j.MARKS.draw = lambda *c, **k: None
        threading.excepthook = lambda a: self.broke.append(f'{a.exc_type.__name__}: {a.exc_value} in {self.at(a.exc_traceback)}')
        self.J = J = j.Jarvis(); self.line = J.aide; J.call.folder = where + '/flow/'; J.mind.signed = True; J.looks.known, J.far.leave = True, 'yes'; self.J.off = 0; self.on, self.url, self.given, self.since = False, self.MEET, '', 0
        for o in (J.eyes, J.room, J.call, J.desk): o.open = True
        self.line.start()     # in the program itself live() does that
        self.look()

    def at(self, tb):
        out = []
        while tb: out.append(f'{os.path.basename(tb.tb_frame.f_code.co_filename)}:{tb.tb_lineno} {tb.tb_frame.f_code.co_name}'); tb = tb.tb_next
        return ' > '.join(out[-3:])

    def how(self, **how):
        self.key = getattr(self, 'key', 0) + 1
        with open(self.where + '/how.new', 'w') as o: json.dump({**how, 'key': self.key}, o)
        os.replace(self.where + '/how.new', self.where + '/how.json')

    def draws(self, *cmds, wait=0):
        for c in cmds:
            if c['a'] == 'card': self.cards.append((time.time(), c.get('text') or '', c.get('title') or ''))
            elif c['a'] == 'clear' and c.get('what', 'all') in ('all', 'card'): self.cards.append((time.time(), '', ''))
            elif c['a'] == 'jarvis': self.pills.append(' '.join((c.get('text') or '', c.get('small') or '')))

    def look(self): self.J.eyes.now = {'app': 'Google Chrome', 'name': 'Google Chrome', 'title': 'Meet - abc-defg-hij' if 'meet.' in self.url else 'Start', 'url': self.url, 'bundle': '', 'items': [], 'window': [0, 0, 1400, 900], 'at': 0, 'behind': False}

    def tick(self):
        """What the loop of Jarvis and the ears for a call do, one time around."""
        J, j = self.J, self.j
        if self.on: J.room.seen['call'], J.room.who['call'] = j.clock(), 'com.google.Chrome'
        if J.far.who and self.given != J.far.name: self.given = J.far.name; J.call.begins(J.far.name)     # Far.follow does that
        if J.far.who: J.call.lives()
        j.front.guests = J.others_hear(); t = time.time()
        try: J.coach()
        except Exception as e: self.broke.append(f'coach: {type(e).__name__}: {e} in {self.at(e.__traceback__)}')
        self.longest = max(self.longest, time.time() - t); time.sleep(.02)

    def spin(self, most, until=None):
        end = time.time() + most
        while time.time() < end:
            self.tick()
            if until and until(): return True
        return bool(until and until())

    def begin(self, url=''):
        self.url = url or self.url; self.on = True; self.look(); ok = self.spin(3, lambda: self.J.call.on and self.given == self.J.phone[2]); self.check('the call is followed', ok, 'coach() does not take it for a call'); return self
    def hangs_up(self): self.on = False; self.J.room.seen['call'] = -99; self.url = 'https://example.com/'; self.look()

    def wire(self, *what):
        try: rows = [json.loads(l) for l in open(self.where + '/wire.ndjson') if l.endswith('\n')]
        except OSError: rows = []
        return [r for r in rows if not what or r['what'] in what]
    def asked(self): return [r for r in self.wire('asked') if 'test of the line' not in r['text'].lower()]     # a word ahead of the first question is no question

    @property
    def card(self): return self.cards[-1][1] if self.cards else ''
    def me(self, text): self.spoken.append(text); self.J.call.adds('me', text)
    def them(self, text, sure=.95): self.spoken.append(text); self.said = time.time(); self.J.call.adds('them', text, 0, sure); return self.said

    def ofclaude(self, card, lines=None):
        """Which lines of an answer of Claude stand on it."""
        return [l for l in (lines if lines is not None else [x['text'] for x in self.wire('line')]) if l.split(' ')[0] in ('answer', 'say', 'ask', 'how') and part(l) and holds(top(card), part(l))]

    def versions(self, since=0):
        """Each time other words to say came onto the card: when, and which."""
        out, was = [], ''
        for at, c, _ in self.cards:
            say = ' '.join(re.findall(r'(?mi)^\W*say\b.*', c))
            if say and say != was: was = say; at >= since and out.append((round(at - since, 2), say[:90]))
        return out

    def need(self, text): p = self.call.pause(text); return min(p, self.call.THROUGH if p < 3 else 2.6)     # so long it has to be quiet after this when Claude takes it for the end

    def quick(self, text):
        """The client says this and stops. As long as nobody can know whether more is coming, nothing changes on the card."""
        was, n = self.card, len(self.cards); self.them(text); self.spin(self.need(text) - .15); new = [c for _, c, _ in self.cards[n:] if c != was]; self.check(f'nothing changes before they have finished: "{text}"', not new, new[:1])

    def slow(self, text, most=10):
        """Then the lines of Claude come, once, in this order: title, Say, Ask, How, and below them the points."""
        own = answers('them: ' + text); before = [at for at, _ in self.versions()]
        ok = self.spin(most, lambda: len(self.ofclaude(self.card, own)) == 4); c = self.card
        self.check(f'the lines of Claude are on the card: "{text}"', ok, f'missing {[l for l in own[:4] if l not in self.ofclaude(c, own)]} on {c!r}, Claude was asked {len(self.asked())} times')
        rows = [x for x in self.wire('line') if x['text'] in own and x['t'] > self.said]; first = next((at for at, x, _ in self.cards if rows and at >= rows[0]['t'] - .02 and self.ofclaude(x, own)), None)
        if rows and first:
            late = first - max(rows[0]['t'], self.said + self.need(text), max([at for at in before if at < first - .1], default=0) + (5 if text[-1] == '?' else 8)); self.first.append(max(0, late))     # what stood there before stays long enough to be read
            self.check(f'it is there soon after that: "{text}"', late < 1.4, f'{late:.2f} s after they had finished and Claude had begun'); self.instant.append(first - self.said)
        if ok:
            t = plain(c); places = [t.find(plain(' '.join(part(l).split()[:6]))) for l in own[:4]] + [t.find('their points') if 'their points' in t else len(t)]
            self.check(f'title, Say, Ask, How, Their points: "{text}"', places == sorted(places) and min(places) >= 0 and all(re.search(rf'\b{w}\b', c, re.I) for w in ('say', 'ask', 'how')), f'{places} in {c!r}')
        return c

    def check(self, what, ok, more=''):
        if ok: self.good += 1
        else: self.bad.append([what, str(more)])
        return ok

    def ends(self):
        """What counts in every scene: nothing broke, nothing real was touched, nobody waited, and no word of the talk was written down."""
        time.sleep(.1); sys.stdout.flush(); sys.stderr.flush(); texts = {f: open(f, errors='replace').read() for d, _, fs in os.walk(self.where) for f in (os.path.join(d, x) for x in fs) if os.path.basename(f) not in ('wire.ndjson', 'live.ndjson', 'how.json', 'how.new')}
        titles = [t[1] for t in self.call.TACTICS.values()]; lines = {part(x['text']).replace('|', ' ') for x in self.wire('line')}
        for f, t in texts.items():
            for x in titles: t = t.replace(x, '')     # those are always the same words, whatever somebody said
            t = plain(t); words = {' '.join(w[i:i + 3]) for s in self.spoken + sorted(lines) for w in [plain(s).split()] for i in range(max(1, len(w) - 2)) if len(w) > 2}
            self.check(f'no word of the call in {os.path.basename(f)}', not [w for w in words if f' {w} ' in f' {t} '], [w for w in words if f' {w} ' in f' {t} '][:4])
        printed = texts.get(self.where + '/printed.txt', ''); self.check('nothing breaks', not self.broke and 'trouble:' not in printed and 'Traceback' not in printed, self.broke[:3] or [l for l in printed.split('\n') if 'rouble' in l or 'Error' in l][:4])
        self.check('nothing real is touched', not self.touched, self.touched[:3]); self.check('coach() never waits', self.longest < .25, f'{self.longest:.2f} s'); self.check('Claude\'s program keeps nothing of a call', all('--no-session-persistence' in x['args'] for x in self.wire('start')), [x['args'][:30] for x in self.wire('start')][:1])
        self.check('every line to Claude is good JSON', not self.wire('broken'), self.wire('broken')[:2])


# ---- the calls
SCENES = {}
def scene(most):
    def takes(f): SCENES[f.__name__] = most, f; return f     # most: about how many seconds it takes. The long ones begin first
    return takes
DELIVER, ELSE = 'What will you deliver?', 'What else can you deliver?'

@scene(14)
def owner(r):
    """The call of 26 December: she names her budget, he says the price, she asks what she gets, and nothing came."""
    r.begin().spin(1.2); r.me('Hi Meera, thanks for taking the time. What do you need?'); r.spin(.5)
    for text in ('We want an AI video for our cafe.', 'My budget is 15k.', None, DELIVER, ELSE):
        if not text: r.me('The price will be 50k.'); r.spin(1); continue
        r.quick(text); c = r.slow(text); r.spin(.8); v = r.versions(r.said); r.check(f'one answer, not several versions: "{text}"', len(v) == 1, v); r.check(f'the answer of Claude stays: "{text}"', len(r.ofclaude(r.card, answers('them: ' + text))) == 4, repr(r.card))
    below = plain(re.split('Their points', r.card)[-1])
    for l in [ls[-1] for _, ls in ANSWERS[:4]]: a, b = part(l).split(' | '); r.check(f'the point {a} is there with its detail', plain(a) in below and plain(b) in below, repr(r.card))
    r.check('the words of the owner went along', any('50k' in x['text'] for x in r.asked()), [x['text'] for x in r.asked()])
    n = len(r.asked()); r.check('a sentence is one question', n <= 6, f'{n} questions for 6 sentences')

@scene(14)
def grows(r):
    """The ears give the words while they are being said, and set a full stop at every breath."""
    r.begin().spin(1.2); w = 'What will you deliver for that price'.split(); n = len(r.asked())
    for i in range(len(w)): r.J.call.catches(' '.join(w[:i + 1])); r.spin(.16)
    r.spin(.3); r.check('nothing changes while they still speak', not r.card, r.card); r.them(' '.join(w) + '?'); r.slow(' '.join(w) + '?'); r.spin(1)
    asked = r.asked()[n:]; r.check('one sentence that grows is not many questions', len(asked) <= 2, [x['text'] for x in asked])
    k = len(r.cards); r.J.call.adds('them', 'What else can.', 0, .95); r.spoken.append('What else can.'); r.spin(2.4); r.check('a breath in the middle of a question: it waits', len(r.cards) == k, r.card); r.them('you deliver?'); ok = r.spin(9, lambda: len(r.versions(r.said)) > 0); r.check('and then the answer comes', ok, repr(r.card))
    r.spin(1); r.check('and Claude got both halves', 'what else can' in plain(' '.join(x['text'] for x in r.asked()[-2:])) and 'you deliver' in plain(r.asked()[-1]['text']), [x['text'] for x in r.asked()[-2:]]); r.check('as one answer', len(r.versions(r.said)) == 1, r.versions(r.said))

@scene(24)
def halves(r):
    """As people talk: half a sentence, a pause to think, and on. The owner of this Mac on 26 December: until my friend has finished it gave me three versions."""
    r.begin().spin(1.2); r.me('Hi Meera, what do you need from us?'); r.spin(.4); start = time.time()
    for text, rest in (('So we have a small cafe and', 2.6), ('we want an AI video for the opening, because', 2.8), ('the terrace is new.', 1), ('People should come for the breakfast.', 1.5), ('My budget is', 2.8), ('15k for everything.', 1.2), ('And one more thing, um', 2.7)): r.them(text); r.spin(rest)
    r.check('17 seconds of half sentences and pauses: nothing on the card changes', not r.cards, r.cards[:1]); r.them(DELIVER); r.slow(DELIVER); r.spin(2.5); v = r.versions(start)
    r.check('then there is one answer', len(v) == 1, v); all_ = plain(' '.join(x['text'] for x in r.asked())); r.check('and Claude knows every piece', all(plain(s) in all_ for s in r.spoken), [s for s in r.spoken if plain(s) not in all_]); r.facts['half sentences for 17 seconds'] = f'{len(r.asked())} questions to Claude, one answer {v[0][0] + start - r.said if v else 0:.1f} s after the end'

@scene(26)
def voice(r):
    """What the sound itself says: a voice, a cough, and a fan that sounds like a voice."""
    r.begin().spin(1.2); c = r.J.call; c.sounds(True); c.catches('What will you'); r.spin(1); c.catches('What will you deliver'); r.spin(.4); r.them(DELIVER); r.spin(2.2); r.check('they still make a sound: it waits', not r.cards, r.cards[:1]); c.sounds(False, .35); r.spin(1); c.sounds(True); r.spin(.2); c.sounds(False, .1); at = time.time()
    r.check('a cough does not hold it up', r.spin(2, lambda: bool(r.versions())), repr(r.card)); r.spin(5.2); c.sounds(True); r.spin(.3); r.them(ELSE); k = r.said; ok = r.spin(9, lambda: len(r.ofclaude(r.card, answers('them: ' + ELSE))) == 4); r.check('a fan that never ends does not hold it up for ever', ok, repr(r.card)); r.facts['a sound that never ends'] = f'the answer came {time.time() - k:.1f} s after the question'
    c.sounds(False); r.spin(1); n = len(r.versions()); c.sounds(True); r.spin(.8); c.sounds(False, .35); r.spin(1); r.check('a voice without words yet: the card waits for them', len(r.versions()) == n)

@scene(20)
def floor(r):
    """The owner begins to speak: then the other side has finished for certain. What stands there stays long enough to be read out."""
    r.begin().spin(1.2); r.them('My budget is'); r.spin(1); r.them('15k and'); r.spin(.4); r.me('Yes, that is a good start for us.'); r.check('the owner has the word, so the answer comes without a longer wait', r.spin(2.6, lambda: bool(r.versions())), repr(r.card)); shown = time.time()
    r.spin(.6); r.them('Can you show the terrace?'); r.spin(9, lambda: len(r.versions()) > 1); r.check('it stays for five seconds, whatever comes', time.time() - shown > 4.6, f'{time.time() - shown:.1f} s'); r.spin(1); was = r.card; r.me('Yes, we would open with the terrace in the morning light.'); r.spin(1.5); r.them('Hmm, okay.'); r.spin(1); r.me('And then we go into the kitchen and meet your chef.'); r.spin(2.5); r.check('while its owner reads it out nothing changes', r.card == was, r.card)

@scene(22)
def story(r):
    """They tell about themselves, sentence by sentence. Claude sees that more is coming, so there is more time, and no answer to every sentence."""
    r.begin().spin(1.2); r.me('Hi Meera, what do you need from us?'); r.spin(.4); r.them('We run a small yoga studio.'); start = r.said; r.spin(3.4); r.check('Claude has seen that they go on', r.line.going); r.check('more than three seconds after a whole sentence: it still waits', not r.cards, r.cards[:1])
    r.them('And we want an AI video for it.'); own = answers('them: AI video'); ok = r.spin(9, lambda: len(r.ofclaude(r.card, own)) == 4); r.check('then the answer to all of it', ok, repr(r.card)); r.check('and only that one', len(r.versions(start)) == 1, r.versions(start)); r.spin(8.1 - (time.time() - r.said))
    r.them('Our yoga studio is in Indiranagar.'); r.spin(9, lambda: 'yoga studio' in top(r.card)); late = time.time() - r.said; r.check('when nothing more comes the answer is there all the same', 3.6 < late < 5.6, f'{late:.1f} s'); r.facts['a story that does not go on'] = f'the answer came {late:.1f} s after the last word'

@scene(18)
def fits(r):
    """An answer stands there, and they add a detail. The words stay as they are, and only the point comes."""
    r.begin().spin(1.2); r.them(DELIVER); r.slow(DELIVER); r.spin(1); was = top(r.card); r.them('We need it by Friday.'); r.spin(7); r.check('the words to say stay', len(r.versions()) == 1 and top(r.card) == was, r.versions()); r.check('the point is there', 'by friday' in plain(r.card), repr(r.card))
    r.how(first=.1, pace=.05); r.them('Can you show the terrace?'); r.spin(1.3); r.them('And it must be ready by Friday.'); ok = r.spin(9, lambda: len(r.ofclaude(r.card, answers('them: terrace'))) >= 2 or len(r.versions()) > 1); r.check('an answer that nobody has seen yet still comes, although only a detail followed', ok, repr(r.card)); r.spin(1); r.check('once', len(r.versions()) == 2, r.versions())

@scene(20)
def aloud(r):
    """The owner reads the answer aloud. What is new waits until they pause, but not for ever."""
    r.begin().spin(1.2); r.them(DELIVER); r.slow(DELIVER); r.spin(3); r.them('My budget is 15k.'); own, n, i = answers('them: 15k'), len(r.versions()), 0
    while time.time() - r.said < 6.5: i += 1; r.J.full, r.J.changed = 'for 50k you get one thirty second film ' + 'and more ' * i, r.j.clock(); r.spin(.2)
    r.check('while they read nothing changes', len(r.versions()) == n, r.versions()); end = time.time(); r.check('then it comes', r.spin(4, lambda: len(r.ofclaude(r.card, own)) == 4), repr(r.card)); r.facts['read aloud'] = f'the new answer came {time.time() - end:.1f} s after the last word of the owner'

@scene(24)
def pace(r):
    """A client who thinks for a long time between two sentences. After the first time it knows."""
    r.begin().spin(1.2); c = r.J.call
    def says(text, rest): c.sounds(True); r.spin(.3); c.catches(text[:len(text) // 2]); r.spin(.5); c.sounds(False, .35); r.them(text); r.spin(rest)
    says('We have a new terrace.', 2.9); says('People love the breakfast there.', .5); r.check('it has learned how long they think', .5 < c.slack <= .8, c.slack); r.spin(9, lambda: 'breakfast' in top(r.card)); r.check('the answer comes', 'breakfast' in top(r.card), repr(r.card)); r.spin(8.2); n = len(r.versions())
    says('The garden is lovely too.', 1.9); r.check('the same pause changes nothing any more', len(r.versions()) == n, r.versions()); says('And the lanterns are new.', .1); r.spin(9, lambda: 'lanterns' in top(r.card)); r.check('and then one answer comes', len(r.versions()) == n + 1, r.versions()); was = c.slack; r.me('Lovely, we would begin with the lanterns.'); r.check('with every turn of the owner it forgets a little', 0 < c.slack < was, c.slack)

@scene(18)
def talks_on(r):
    """The client goes on while Claude answers. What was asked before never comes over what was asked last."""
    r.how(first=.9, pace=.012); r.begin().spin(1.2); b = 'Can you also show the terrace?'; own = answers('them: ' + b); first = ANSWERS[1][1]
    def after(what, gap, until):
        r.J.call.told.clear(); r.them(DELIVER); r.spin(gap, until); r.them(b); at = r.said; r.spin(9, lambda: len(r.ofclaude(r.card, own)) == 4); r.spin(1)
        new = next((t for t, c, _ in r.cards if t > at and (r.ofclaude(c, own) or top(c) and not r.ofclaude(c, first + own))), at + .35); old = [round(t - at, 2) for t, c, _ in r.cards if t > new and r.ofclaude(c, first)]
        r.check(f'{what}: the last question is answered', len(r.ofclaude(r.card, own)) == 4, repr(r.card)); r.check(f'{what}: nothing old comes over it', not old, f'the answer to the question before stood there again, {old[:4]} s after the new question, which had its answer after {new - at:.2f} s')
    after('before the first line', .35, None); r.spin(.5); after('in the middle of the lines', 4, lambda: r.ofclaude(r.card, first[1:2]))
    r.how(first=.9); r.J.call.told.clear(); r.them(ELSE); r.spin(.35); r.them('Hmm, okay.'); r.check('a "hmm, okay" does not cost the answer', r.spin(9, lambda: len(r.ofclaude(r.card, ANSWERS[0][1])) == 4), repr(r.card))
    r.them('Can you show the garden?'); r.spin(.35); r.me('Good question, one second please.'); r.check('nor does the owner who speaks', r.spin(9, lambda: len(r.ofclaude(r.card, answers('them: garden'))) == 4), repr(r.card))

@scene(17)
def ten(r):
    """Ten sentences in ten seconds."""
    r.how(first=1.1, pace=.012); r.begin().spin(1.2); start = time.time()
    said = ('Can you show the terrace?', 'We also love the breakfast.', 'What about our chef?', 'The parking is behind the house.', 'Could you film the garden in the evening?', 'People come for the dessert.', 'How long will the waiters be busy?', 'We have new lanterns.', 'Is the kitchen too dark?', 'Can the brunch be in it?')
    for i, s in enumerate(said): r.them(s); r.spin(start + i + 1 - time.time())
    r.check('the last one is answered', r.spin(6, lambda: len(r.ofclaude(r.card, answers('them: brunch'))) == 4), repr(r.card)); r.spin(.3)
    n = most = 0; ids = set()
    for x in r.wire():
        if x['what'] == 'asked' and 'test of the line' not in x['text'].lower(): n += 1; ids.add((x['pid'], x['id']))
        if x['what'] in ('ends', 'stopped', 'dies'): ids.clear()
        most = max(most, len(ids))
    r.facts['ten sentences in ten seconds'] = f'{n} questions, never more than {most} at the same time'; r.check('never many questions at once', most <= 2, f'{most} at the same time'); stopped = len(r.wire('stopped')); r.check('what nobody needs any more is not written to its end', stopped >= n - 3, f'{stopped} of {n} were stopped')
    seen = ' '.join(x['text'] for x in r.asked()); r.check('Claude got every sentence', all(plain(s) in plain(seen) for s in said), [s for s in said if plain(s) not in plain(seen)]); r.check('nothing changes before the end', not [1 for t, _, _ in r.cards if t < start + 10], r.cards[:1]); r.check('and then there is one answer', len(r.versions()) == 1, r.versions())
    twice = [s for s in said if plain(seen).count(plain(s)) > 1 and len({x['pid'] for x in r.asked()}) < 2]; r.check('no sentence went there twice', not twice, twice)

@scene(16)
def dies(r):
    """Claude's program ends before its answer, and then in the middle of a line."""
    r.begin().spin(1.2)
    for how, text, own in (('dies', DELIVER, ANSWERS[1][1]), ('half', ELSE, ANSWERS[0][1])):
        r.J.call.told.clear(); r.how(mode=how, first=.3, times=1); k, n = len(r.cards), len(r.wire('start')); r.quick(text); r.spin(4, lambda: [x for x in r.wire('dies') if x['t'] > r.said])
        ok = r.spin(9, lambda: len(r.ofclaude(r.card, own)) == 4); r.check(f'{how}: the answer still comes, by itself', ok, f'7 s later: {r.card!r}, {len(r.wire("start")) - n} new starts, asked {len(r.asked())} times'); late = [x for t, x, _ in r.cards[k:] if t > r.said + .4]
        r.check(f'{how}: the card is never empty in between', all(top(x) for x in late), 'the card was empty for a moment'); piece = plain(' '.join(part(own[1]).split()[:3])); r.check(f'{how}: half a line is never shown', not [x for x in late if piece in plain(x) and not r.ofclaude(x, own[1:2])], late[:1]); r.spin(.5)
    r.how(mode='dies', first=.05); r.J.call.told.clear(); n = len(r.wire('start')); r.quick(DELIVER); r.spin(5); m = len(r.wire('start')) - n; r.check('it dies again and again: no storm of new programs', m <= 5, f'{m} starts in 6 s'); r.check('then one of the general answers is there', bool(top(r.card)), 'nothing is on the card')

@scene(24)
def mute(r):
    """Claude says nothing at all."""
    r.how(mode='mute'); r.begin().spin(1.2); r.quick(DELIVER); r.spin(5.5); r.check('after five seconds a general answer is there', bool(r.versions()), 'nothing is on the card'); r.how()
    ok = r.spin(14, lambda: len(r.ofclaude(r.card, ANSWERS[1][1])) == 4); r.facts['Claude says nothing'] = f'the answer came {time.time() - r.said:.0f} s after the question, on a new line' if ok else 'no answer came any more'; r.check('the line comes back by itself', ok, f'nothing after {time.time() - r.said:.0f} s')
    r.quick(ELSE); r.slow(ELSE)

@scene(12)
def slow(r):
    """Claude takes six seconds."""
    r.how(first=6); r.begin().spin(1.2); r.quick(DELIVER); r.spin(4.7); r.check('after five seconds a general answer is there', len(r.versions()) == 1, repr(r.card)); r.check('and then that of Claude', r.spin(9, lambda: len(r.ofclaude(r.card, ANSWERS[1][1])) == 4), repr(r.card))

@scene(9)
def odd(r):
    """Claude writes what is no line of ours, and the last line has no end."""
    r.how(mode='odd'); r.begin().spin(1.2); r.quick(DELIVER); r.slow(DELIVER); r.spin(.6); r.check('nothing odd is on the card', not [c for _, c, _ in r.cards if 'zebra' in c or 'xxx' in c or 'no label' in c or 'Sure!' in c], [c for _, c, _ in r.cards if 'zebra' in c or 'xxx' in c][:1])
    r.check('the last line counts without its end', 'she asks what is in it' in plain(r.card), repr(r.card))

@scene(9)
def limit(r):
    """The owner's limit at Claude is reached."""
    r.how(mode='limit', first=.05); r.begin().spin(1.2); r.quick(DELIVER); r.spin(3); n = len(r.asked()); r.check('it does not ask again and again', n <= 3, f'{n} questions for one sentence'); r.check('a general answer is there', bool(r.versions()) and 'limit' not in r.card, repr(r.card)); r.quick('Your price is too much for us.'); r.check('and the next one too', r.spin(6, lambda: len(r.versions()) == 2), r.versions())

@scene(8)
def never(r):
    """Its program ends at once, each time."""
    r.how(mode='never'); r.begin(); r.quick(DELIVER); r.spin(5); n = len(r.wire('start')); r.facts['the program ends at once'] = f'{n} starts in 5 s'; r.check('no storm of new programs', n <= 5, f'{n} starts in 5 s'); r.check('a general answer is there', bool(r.versions()), 'nothing is on the card'); r.quick('Your price is too much for us.'); r.check('and the next one too', r.spin(6, lambda: len(r.versions()) == 2), r.versions())

@scene(9)
def held(r):
    """The loop of Jarvis is held up for more than half a second, right when they speak."""
    r.begin().spin(1.2)
    for text, s in (('Your price is too much for one piano.', .7), ('Can you give us a discount on the garden film?', .4), (DELIVER, .7), (ELSE, .5)): r.J.call.told.clear(); r.them(text); time.sleep(s); r.slow(text); r.spin(.5)

@scene(25)
def known(r, all=('Your price is too much for one piano.', 'Can you give us a discount on the garden film?', 'I have to ask my partner about the kitchen.')):
    """What this Mac has a general answer to: that one is not shown first, there is only the one of Claude."""
    r.begin().spin(1.2)
    for i, text in enumerate(all): r.quick(text); r.slow(text); r.spin(.41 + .07 * i); v = r.versions(r.said); r.check(f'one answer, not two: "{text}"', len(v) == 1, v)

@scene(18)
def known2(r): known(r, ('Let me think about it over brunch.', 'We already have an agency for the balcony.'))

@scene(8)
def keeps(r):
    """Claude answers and writes no point, or only ok. Then what this Mac has noted by itself stays on the card."""
    r.how(mode='bare'); r.begin().spin(1.2); r.quick('My budget is 15k.'); r.slow('My budget is 15k.'); r.check('the budget is noted', '15k' in r.card.split('Their points')[-1], repr(r.card)); r.spin(1); r.check('and it stays when Claude writes no point for it', 'Budget' in r.card.split('Their points')[-1] and 'Their points' in r.card, repr(r.card))

@scene(9)
def wants(r):
    """The owner asks by themself what to say."""
    r.begin().spin(1.2); r.quick(DELIVER); r.slow(DELIVER); r.spin(.5); said = 'what should I say now'
    def asks(): p = r.J.in_call(said, said, False); r.check('"what should I say now" is taken', bool(p)); r.said = time.time(); p and p.do(); return p
    n = len(r.asked()); p = asks(); r.check('the answer comes', r.spin(4, lambda: len(r.ofclaude(r.card, ASKED)) == 4), repr(r.card)); r.check('with one question', len(r.asked()) == n + 1, len(r.asked()) - n); r.spin(.5)
    r.J.unshow(); r.spin(.5); asks(); r.check('also when the card was closed before', r.spin(4, lambda: r.ofclaude(r.card, ASKED[1:2])), repr(r.card)); r.how(mode='limit', first=.05); r.spin(1.5); r.J.unshow(); asks(); r.spin(3); r.facts['asked while Claude is at its limit'] = 'something is on the card' if r.card else 'NOTHING comes, the sign only says ' + repr(r.pills[-1:])

@scene(13)
def closed(r):
    """The owner closes the card."""
    r.how(first=.6, pace=.02); r.begin().spin(1.2); r.quick(DELIVER); r.slow(DELIVER); r.spin(.3); r.J.unshow(); k = len(r.cards); r.spin(3.5); back = [c for _, c, _ in r.cards[k:] if c]; r.check('closed: it stays closed', not back, f'it came back {len(back)} times by itself, first with {back[0]!r}' if back else '')
    r.J.unshow(); r.spin(.4); r.them('Can you show the terrace?'); r.spin(9, lambda: r.ofclaude(r.card, answers('them: terrace')[1:2])); r.J.unshow(); k = len(r.cards); r.spin(3); back = [c for _, c, _ in r.cards[k:] if c]; r.check('closed in the middle of the lines: it stays closed', not back, f'it came back {len(back)} times by itself' if back else '')
    k = len(r.cards); r.them('Can you show the garden?'); r.spin(8, lambda: any(c for _, c, _ in r.cards[k:])); r.facts['closed'] = 'with the next thing that they say it ' + ('is back' if any(c for _, c, _ in r.cards[k:]) else 'stays closed')

@scene(11)
def nohelp(r):
    """The owner wants no help in this call. In the next one it is there again."""
    r.how(first=.5, pace=.02); r.begin().spin(1.2); r.them(DELIVER); r.spin(.2); r.J.sells(False); r.tick(); k, n = len(r.cards), len(r.asked()); r.spin(1)
    for s in ('Can you show the terrace?', 'My budget is 15k.'): r.them(s); r.spin(1)
    r.check('nothing more is drawn', not [c for _, c, _ in r.cards[k:] if c], [c for _, c, _ in r.cards[k:] if c][:1]); r.check('nothing more goes to Claude', len(r.asked()) == n, [x['text'] for x in r.asked()[n:]]); r.check('the line knows that it is not wanted', not r.line.open)
    r.hangs_up(); r.spin(1.5); r.J.call.changed -= 200; r.how(); r.begin('https://meet.google.com/xyz-uvwx-rst'); r.spin(.8); r.quick(ELSE); r.slow(ELSE)

@scene(9)
def nocall(r):
    """No call is on, or one that is nobody's business: nothing goes to Claude, ever."""
    r.spin(2); r.check('no call: its program does not even start', not r.wire('start'), f'{len(r.wire("start"))} starts'); os.makedirs(r.where + '/flow/one'); f = r.where + '/flow/one/live.ndjson'
    row = lambda who, text: r.spoken.append(text) or json.dumps({'speaker': {'source': who}, 'text': text, 'endEpochMs': time.time() * 1000, 'startEpochMs': time.time() * 1000 - 900}) + '\n'
    r.url = 'https://example.com/'; r.look(); r.J.room.who['call'] = 'net.whatsapp.WhatsApp'
    for who, text in (('mic', 'Hello Priya, how is the family doing?'), ('system', 'What will you deliver to grandmother?'), ('system', 'My budget is 15k for the sweets.'), ('mic', 'I bring them on Sunday.')):
        with open(f, 'a') as o: o.write(row(who, text))
        r.J.call.look(); r.J.room.seen['call'] = r.j.clock(); r.spin(.7)
    r.check('a call with the family is really there', r.J.call.on and len(r.J.call.said) == 4, len(r.J.call.said)); r.check('a call with the family: nothing goes to Claude', not r.asked() and not r.line.open, [x['text'] for x in r.asked()]); r.check('and no card', not [c for _, c, _ in r.cards if c], r.cards[:1])
    n = len(r.wire('asked')); r.J.room.seen.clear(); r.J.call.changed = -999; r.spin(1); r.check('after it: nothing', len(r.wire('asked')) == n == 0, n)

@scene(12)
def second(r):
    """One call after the other. Nothing of the first gets into the second, also when Claude was still writing."""
    r.how(first=1.2); r.begin().spin(1.2); r.me('Hello Rohan from Tattva Gym.'); r.them('We need a film with the lanterns for our gym.'); r.spin(4, lambda: r.ofclaude(r.card)); r.them('Can you show the piano?'); r.spin(1); r.hangs_up(); r.spin(.6); one = {x['pid'] for x in r.asked()}; mark = len(r.wire())
    r.begin('https://meet.google.com/xyz-uvwx-rst'); k = len(r.cards); r.spin(1.5); r.quick(DELIVER); r.slow(DELIVER); r.spin(1); two = [x for x in r.wire()[mark:] if x['what'] == 'asked' and 'test of the line' not in x['text'].lower()]
    old = 'lantern', 'piano', 'tattva', 'rohan', 'gym'; r.check('what goes to Claude has nothing of the first call', two and not [w for w in old for x in two if w in x['text'].lower()], [x['text'] for x in two]); r.check('and that talk with Claude never knew the first call', two and not {x['pid'] for x in two} & one, 'the same program got both calls')
    bad = [c for _, c, _ in r.cards[k:] if any(w in c.lower() for w in old)]; r.check('the card has nothing of the first call', not bad, bad[:1])
    r.hangs_up(); r.spin(.5); r.J.call.changed -= 100; n = len(r.asked()); r.spin(1.2); r.check('after hanging up nothing goes there any more', len(r.asked()) == n and not r.line.open)

@scene(17)
def folder(r):
    """The folder of the client lies open: it goes along once, and never the one of somebody else."""
    c = r.clients; c.make('Blue Lotus Cafe'); c.add('Blue Lotus Cafe', 'They love warm copper light'); c.make('Tattva Gym'); c.add('Tattva Gym', 'A boxing ring in the basement'); open(c.STUDIO + 'Prices.txt', 'w').write('One brand film costs forty thousand rupees.\n'); r.J.desk.take('Blue Lotus Cafe'); r.J.desk.learn(); c.studio(); c.text('Blue Lotus Cafe')
    r.begin().spin(1.2); r.check('the call is with this client', r.J.desk.here(r.J.call.file) == 'Blue Lotus Cafe')
    for s in (DELIVER, 'Can you show the terrace?', ELSE): r.them(s); r.slow(s)
    count = lambda w: collections.Counter(x['pid'] for x in r.asked() for _ in range(x['text'].lower().count(w)))
    r.check('its folder went along once', list(count('warm copper light').values()) == [1], dict(count('warm copper light'))); r.check('the prices of the studio went along once', list(count('forty thousand').values()) == [1], dict(count('forty thousand')))
    r.check('it is there with the first question', bool(r.asked()) and 'warm copper light' in r.asked()[0]['text'].lower(), r.asked()[:1]); r.how(mode='dies', first=.1, times=1); r.them('Can you show the garden?'); r.spin(3, lambda: r.wire('dies')); r.slow('Can you show the garden?', 11); r.check('a new line gets it once more, once', sorted(count('warm copper light').values()) == [1, 1], dict(count('warm copper light')))
    r.check('nothing of another client, also not the name', not [x for x in r.wire('asked') if re.search('tattva|boxing', x['text'], re.I)] and not [a for x in r.wire('start') for a in x['args'] if re.search('tattva|boxing', a, re.I)]); r.check('the card says whose call it is', 'Blue Lotus Cafe' in r.cards[-1][2], r.cards[-1][2])

@scene(8)
def nofolder(r):
    """There are folders, but none lies open."""
    c = r.clients; c.make('Tattva Gym'); c.add('Tattva Gym', 'A boxing ring in the basement'); r.begin().spin(1.2)
    for s in (DELIVER, 'Can you show the terrace?'): r.them(s); r.slow(s)
    r.check('no folder goes along', not [x for x in r.wire('asked') if re.search('tattva|boxing', x['text'], re.I)], [x['text'] for x in r.asked()][:1]); r.check('its name does not either', not [a for x in r.wire('start') for a in x['args'] if re.search('tattva|boxing', a, re.I)])

@scene(24)
def long(r):
    """An hour of talk: what is sent stays small."""
    r.begin(); c = r.J.call
    with c.pen: c.said.extend((time.time() - 3600 + i * 4, 'them' if i % 3 else 'me', f'And then number {i} is about the balcony, the season, the staff and all the small things that we do there every day.') for i in range(880))
    r.how(first=.02, pace=0); r.spin(1.2); r.quick(DELIVER); r.slow(DELIVER); one = max((len(x['text']) for x in r.asked()), default=0); r.check('it comes late into a long call: the first question is small', 0 < one < 8000, f'{one} letters')
    ahead = [0]; real = r.live.clock; keep, r.call.pause = r.call.pause, lambda t: .9     # or it would take a minute
    r.live.clock = lambda: real() + ahead[0]
    for i in range(54): n = len(r.wire('ends')); r.them(f'Can you show the {NOUNS[i % 12]} once more, number {i}?'); r.spin(1.5, lambda: len(r.wire('ends')) > n)
    r.call.pause = keep; r.spin(.3); ahead[0] += 30; r.spin(1.5); r.J.call.told.clear(); r.them(ELSE); r.slow(ELSE); size = collections.Counter(); [size.update({x['pid']: len(x['text'])}) for x in r.asked()]; big = max(len(x['text']) for x in r.asked())
    r.facts['a long call'] = f'{len(r.asked())} questions, the biggest has {big} letters, all of one talk with Claude {max(size.values())}'; r.check('no question gets big', big < 9000, f'{big} letters'); r.check('a long talk begins anew in a pause', len(size) > 1, f'{len(r.asked())} questions on one line, {max(size.values())} letters')
    r.check('after that it still knows the call', 'number 53' in r.asked()[-1]['text'], r.asked()[-1]['text'][-300:])

@scene(1)
def board(r):
    """The board alone, line by line, and whether main() can start at all."""
    b = r.live.Board(); t = lambda l, want, what='': r.check(f'takes: {l}{what}', b.takes(l) is want, f'gave {not want}, wanted {want}'); r.check('an empty card', b.card() == '', b.card()); t('ok', False); t('answer She asks for the price', False, ' (its words are still on the way)'); r.check('a title alone is no card', b.card() == '', b.card())
    for l, want in (('say It is forty thousand.', True), ('say It is forty thousand.', False), ('ask Is that fine?', True), ('how Stay calm', True), ('point Budget | 15k, all she has', True), ('point Budget | 15k, all she has', False), ('point budget | 20k by now', True), ('point Budget', False), ('point | nothing', False), ('hello there', False), ('', False), ('say', False), ('gone Worry', False)): t(l, want)
    c = b.card(); at = [c.find(x) for x in ('She asks for the price', 'Say', 'It is forty', 'Ask', 'Is that fine', 'How', 'Stay calm', 'Their points', 'Budget', '20k by now')]; r.check('title, Say, Ask, How, Their points', at == sorted(at) and at[0] >= 0, c); r.check('a label stands there once', c.lower().count('budget') == 1 and '15k' not in c, c)
    t('answer Something new', False); r.check('the old answer stays until the new words are there', 'forty thousand' in b.card(), b.card()); t('say New words.', True); r.check('then nothing of the old one is left', 'forty' not in b.card() and 'Stay calm' not in b.card() and 'Something new' in b.card() and '20k' in b.card(), b.card()); t('gone Budget', True); t('gone Budget', False); b.wipe(); r.check('wiped', (b.card(), b.title, b.say, b.ask, b.how, b.points) == ('', '', [], [], [], {}), b.card())
    for file in ('jarvis.py', 'mind.py', 'call.py', 'live.py', 'clients.py'):
        for what in clashes(file): r.check(f'{file}: a name is a method or a field, never both', False, what)
        r.good += 1
    J = r.J
    for o in (J, J.aide, J.aide.mind, J.mind, J.call, J.far, J.desk, J.hand, J.eyes, J.room, J.looks):     # and the same with the real objects
        gone = [n for k in type(o).__mro__ if k.__module__ in ('jarvis', 'mind', 'call', 'live', 'clients', 'threading') for n, f in vars(k).items() if isinstance(f, types.FunctionType) and not callable(getattr(o, n))]; r.check(f'every method of {type(o).__name__} can be called', not gone, gone)

def clashes(file):
    """A field hides the method of the same name. On 26 December main() called me.live(), and that was a field by then: Jarvis would not have started."""
    import ast
    tree = ast.parse(open(os.path.join(W, file)).read()); kinds = {c.name: c for c in ast.walk(tree) if isinstance(c, ast.ClassDef)}
    def own(c): return {n.name for n in c.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    def all(c, seen=()): return own(c) | {m for b in c.bases for n in [getattr(b, 'id', getattr(b, 'attr', ''))] if n not in seen for m in (all(kinds[n], (*seen, n)) if n in kinds else {'run', 'start', 'join', 'is_alive'} if n == 'Thread' else ())}
    for c in kinds.values():
        methods = all(c)
        for f in ast.walk(c):
            if isinstance(f, ast.Attribute) and isinstance(f.ctx, ast.Store) and isinstance(f.value, ast.Name) and f.value.id == 'self' and f.attr in methods: yield f'line {f.lineno}: self.{f.attr} hides the method {c.name}.{f.attr}()'


def main():
    a = sys.argv[1:]; loud = '-v' in a; a = [x for x in a if x != '-v']
    if a[:1] == ['--program']: return program(a[1])
    if a[:1] == ['--scene']:
        r = None
        try: r = Rig(a[2]); SCENES[a[1]][1](r)
        except Exception as e:
            import traceback; tb = traceback.extract_tb(e.__traceback__); r = r or types.SimpleNamespace(bad=[], good=0, instant=[], first=[], facts={}, line=None, ends=lambda: None); r.bad.append(['the scene broke off', f'{type(e).__name__}: {e} in ' + ' > '.join(f'{os.path.basename(f.filename)}:{f.lineno} {f.name}' for f in tb[-4:])])
        try: r.ends()
        except Exception as e: r.bad.append(['the end broke off', repr(e)])
        with open(a[2] + '/result.json', 'w') as o: json.dump({'bad': r.bad, 'good': r.good, 'instant': r.instant, 'first': r.first, 'facts': r.facts}, o)
        p = getattr(getattr(r.line, 'mind', None), 'p', None); p and p.kill(); sys.stdout.flush(); os._exit(0)
    names = [x for x in a if x in SCENES] or sorted(SCENES, key=lambda k: -SCENES[k][0]); base = tempfile.mkdtemp(prefix='live.'); began, todo, runs, out = time.time(), list(names), {}, {}
    while todo or runs:
        while todo and len(runs) < 11: k = todo.pop(0); w = f'{base}/{k}'; os.makedirs(w); runs[k] = subprocess.Popen([sys.executable, '-B', ME, '--scene', k, w], stdin=subprocess.DEVNULL, stdout=open(w + '/printed.txt', 'w'), stderr=subprocess.STDOUT), time.time()
        for k, (p, at) in list(runs.items()):
            if p.poll() is None and time.time() - at < 55: continue
            hung = p.poll() is None; p.kill(); del runs[k]
            try: out[k] = json.load(open(f'{base}/{k}/result.json'))
            except (OSError, ValueError): out[k] = {'bad': [['the scene has no end' if hung else 'the scene fell over', open(f'{base}/{k}/printed.txt', errors='replace').read()[-900:]]], 'good': 0, 'instant': [], 'first': [], 'facts': {}}
        time.sleep(.05)
    good, bad, instant, first = sum(o['good'] for o in out.values()), 0, sorted(x for o in out.values() for x in o['instant']), sorted(x for o in out.values() for x in o['first'])
    for k in names:
        for what, more in out[k]['bad']: bad += 1; print(f'BAD  {k}: {what}\n       {more[:700]}')
        if loud: print(f'     {k}: {out[k]["good"]} right')
    if loud: [print(f'     {a}: {b}') for o in out.values() for a, b in o['facts'].items()]
    of = lambda x: f'on average {sum(x) / len(x):.2f} s, worst {x[-1]:.2f} s ({len(x)} times)' if x else 'none came'; print('kept:', base) if os.environ.get('LIVE_KEEP') else shutil.rmtree(base, ignore_errors=True)
    print(f'{"all fine" if not bad else str(bad) + " BAD"}, {good} right, {len(names)} calls in {time.time() - began:.0f} s. From the last word of the client to the answer: {of(instant)}. Of that lost, although they had finished and Claude had begun: {of(first)}'); sys.exit(bool(bad))
if __name__ == '__main__': main()
