"""The folders of the clients: right name, one client at a time, nothing lost, nothing doubled. Silent, made-up people, a folder of its own, and no Claude: python3 checks/clients.py
It prints only what is wrong, and at the end how much was checked."""
import os, shutil, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(prefix='clients-') + '/'
os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=T + 'Jarvis/'); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import clients as c     # the one of the project, for its folder stands first
assert c.ROOT.startswith(T), 'these would be the real folders'
good, bad = 0, []
def ok(what, is_, want=True):
    global good
    if is_ == want: good += 1
    else: bad.append(what); print(f'WRONG  {what}: {is_!r}, not {want!r}')
def fresh(*names):
    shutil.rmtree(c.ROOT, ignore_errors=True); c._read.clear(); c.begin(); [c.make(n) for n in names]
def by_hand(path, text, mode='w'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode) as f: f.write(text)
def wait(what, most=8):
    end = time.time() + most
    while time.time() < end and not what(): time.sleep(.02)
    return bool(what())
KINDS = {'price': 'It costs too much', 'charge': 'They ask the price', 'no need': 'They need nothing'}
A, B, C = '/notes/a.jsonl', '/notes/b.jsonl', '/notes/c.jsonl'     # three calls


def names():
    fresh('Tattva Gym', 'Rohan', 'Blue Lotus Cafe', 'Vikram Motors')
    for said, want in {'that wa gym': 'Tattva Gym', 'tattva': 'Tattva Gym', 'thatva jim': 'Tattva Gym', 'row hand': 'Rohan', 'the client rohan': 'Rohan', 'blue lotus': 'Blue Lotus Cafe', 'wikram motors': 'Vikram Motors',
                       'vikas motors': '', 'tattva gym 2': '', 'rohan mehta': '', 'rohini': '', 'blue lotus spa': '', 'priya': '', '': '', '...': ''}.items(): ok(f'find "{said}"', c.find(said), want)
    c.make('Tattva Foods')
    for said in ('tattva', 'that wa'): ok(f'two alike, "{said}"', c.find(said), '')
    ok('two alike, the whole name', c.find('tattva foods'), 'Tattva Foods'); ok('two alike: no third folder', c.make('Tattva'), ''); ok('and no fact for either', c.add('Tattva', 'wants a film'), '')
    d = c.Desk(); ok('two alike: none is opened', (d.take('Tattva'), d.name), ('', '')); ok('they said it is a new one', d.take('Tattva', new=True), 'Tattva')
    ok('title', c.within('Meet - Tattva Gym and Harbour'), 'Tattva Gym'); ok('title of nobody', c.within('Meet - abc-defg-hij'), ''); ok('two in the title', c.within('Rohan, Vikram Motors'), '')
    c.make('Meera (Lotus Spa)'); c.make('Anil (Kestrel)'); c.make('Kavya (Kestrel EV)')
    for said, want in {'Meera': 'Meera (Lotus Spa)', 'lotus spa': 'Meera (Lotus Spa)', 'Meera (Lotus Spa)': 'Meera (Lotus Spa)', 'Kavya': 'Kavya (Kestrel EV)', 'Kestrel': '', 'Lotus': ''}.items(): ok(f'the person or the company, "{said}"', c.known(said), want)
    for title, want in {'Meet - Meera and Harbour': 'Meera (Lotus Spa)', 'Meet - Lotus Spa x Harbour': 'Meera (Lotus Spa)', 'Meera, Lotus Spa': 'Meera (Lotus Spa)', 'Meet - Kestrel EV film': 'Kavya (Kestrel EV)', 'Meet - Kestrel, first talk': 'Anil (Kestrel)', 'Meera and Rohan': '', 'Meet - Meerabai': ''}.items(): ok(f'title "{title}"', c.within(title), want)
    ok('the ears know both names', [x in c.heard() for x in ('Meera', 'Lotus Spa', 'Rohan', 'Meera (Lotus Spa)')], [True, True, True, False]); ok('no name twice', len(c.heard()) == len(set(c.heard()))); ok('no brackets, no parts', c.parts('Tattva Gym'), ['Tattva Gym'])
    for raw, want in {'../../etc': 'Etc', '..': '', '/': '', '🎬': '', 'a/b\\c': 'A B C', '.hidden': 'Hidden', 'Priya 🎬': 'Priya 🎬', 'x' * 99: 'X' + 'x' * 59}.items(): ok(f'clean {raw[:12]!r}', c.clean(raw), want)
    for n in ('../../out', 'Priya 🎬', 'A.B. & Sons', 'Cafe\u0301 Meera'): m = c.make(n); ok(f'folder {n!r}', bool(m) and os.path.dirname(os.path.realpath(c.folder(m))) == os.path.realpath(c.CLIENTS) and m in c.names())
    ok('the same with another kind of é', c.known('Café Meera'), 'Café Meera'); by_hand(c.CLIENTS + 'a file.txt', 'x'); ok('a file is no client', 'a file.txt' in c.names(), False)


def facts():
    fresh('Tattva Gym'); n = 'Tattva Gym'
    for t in ('the password is lotus', 'passwords: x', 'her card number is 12', 'card 4111 1111 1111 1111', '4111-1111-1111-1111', '4111.1111.1111.1111', 'aadhar 1234', 'the otp was 9', 'atm pin 1234'): ok(f'secret "{t}"', c.add(n, t), '')
    keep = ['Budget 15k for the first video', 'Budget is 15,00,000 for the year', 'Phone +91 00000 00000', 'Wants a PAN India campaign', 'Pin code 570001', 'Opens on 2027-01-15']
    for t in keep: ok(f'kept "{t}"', c.add(n, t), t)
    c.add(n, 'budget 15K for the first video'); ok('each fact once', c.facts(n), keep); ok('a long one ends with a word', c.add(n, 'reel ' * 200).endswith('reel …'))
    ok('forgets nothing else', c.drop(n, 'they like the blue wall'), ''); ok('forgets the right one', c.drop(n, 'forget the pan india campaign'), 'Wants a PAN India campaign'); ok('and only that', c.facts(n)[:5], [k for k in keep if 'PAN' not in k])
    by_hand(c.folder(n) + c.ABOUT, 'no newline at the end'); c.add(n, 'one more'); ok('its owner wrote in it', c.facts(n), ['no newline at the end', 'one more']); c.add(n, 'half \ud83d sign'); ok('half a sign', len(c.facts(n)), 3)
    ts = [threading.Thread(target=lambda i=i: [c.add(n, f'fact {i} {k}') for k in range(25)]) for i in range(4)]; [t.start() for t in ts]; [t.join() for t in ts]; ok('four write at once', len(c.facts(n)), 103)
    err = []
    def over(i):
        for _ in range(40):
            try: c.write(c.ROOT + 'x.txt', str(i) * 9000)
            except Exception as e: err.append(e)
    ts = [threading.Thread(target=over, args=(i,)) for i in range(4)]; [t.start() for t in ts]; [t.join() for t in ts]; ok('a whole file each time', (len(err), len(set(open(c.ROOT + 'x.txt').read())), [x for x in os.listdir(c.ROOT) if x.endswith('.new')]), (0, 1, []))
    c.make('Rohan')
    for i in range(300): c.append(c.folder('Rohan') + c.ABOUT, f'26 Dec 2026: fact {i}, the budget is 2,50,{i:03d} rupees\n')
    t = c.text('Rohan', 3000); rows = [l for l in t.split('\n') if 'fact' in l]; ok('only whole lines', all(l.startswith('26 Dec 2026: fact ') and l.endswith(' rupees') for l in rows)); ok('the first and the newest', ('fact 0,' in t, 'fact 299,' in t, len(t) < 3300), (True, True, True))


def apart():
    """Nothing of one client is ever in the text for another."""
    fresh('Tattva Gym', 'Blue Lotus Cafe'); a, b = 'Tattva Gym', 'Blue Lotus Cafe'; c.add(a, 'AAA budget 15k'); c.add(b, 'BBB budget 90k'); by_hand(c.folder(a) + 'offer.txt', 'AAA offer'); by_hand(c.folder(b) + 'offer.txt', 'BBB offer'); sent = []
    def think(orders, words): sent.append((orders, words)); return 'know | ' + ('AAA' if 'AAA' in words else 'BBB') + ' line'
    d = c.Desk(think, KINDS); clear = lambda t, other: other not in t
    ok('text', (clear(c.text(a), 'BBB'), clear(c.text(b), 'AAA')), (True, True)); ok('nobody has no text', (c.text(''), c.state(''), c.files(c.folder('')), c.facts('')), ('', '', [], []))
    for n in (a, b): ok('prepared', d.prepare(n, c.state(n)))
    ok('to Claude goes one', [('AAA' in w, 'BBB' in w) for _, w in sent], [(True, False), (False, True)]); ok('and no client in the orders', any(x in o for o, _ in sent for x in ('AAA', 'BBB')), False)
    d.take(a, A); ok('open', (d.here(A), d.by(A), 'AAA' in d.card()), (a, a, True)); d.take(b, A); ok('switched in the call', (d.here(A), d.by(A), clear(d.card() + str(d.ready), 'AAA'), clear(d.during([('Budget', '15k')]), 'AAA')), (b, b, True, True))
    ok('the next call is not theirs', (d.joins(B), d.here(B), d.by(B), d.card()), ('', '', '', ''))
    d.take(a); ok('still to come', (d.waits(B), d.here(B)), (True, '')); d.skip(B); ok('with somebody else', (d.joins(B), d.waits(B), d.here(B), d.by(B), d.name), ('', False, '', '', a)); e = c.Desk(); ok('and after a new start', (e.name, e.joins(B), e.here(B)), (a, '', '')); ok('the one after it', e.joins(C), a)
    d = c.Desk(); d.take(a, A); e = c.Desk(); ok('a new start in the call', (e.joins(A), e.here(A), e.by(A)), (a, a, a)); e = c.Desk(); ok('a new start, then another call', (e.joins(C), e.name), ('', ''))
    d = c.Desk(); d.take(a, B); d.skip(B); d.take(b); e = c.Desk(); ok('the next client does not get the call that is on', (d.waits(B), e.joins(B), e.name), (False, '', b)); ok('until they say so', (e.take(b, B), e.joins(B), e.by(B)), (b, b, b))
    d = c.Desk(); d.take(a, 'by itself 1'); e = c.Desk(); ok('a call that Jarvis hears by itself has a new name after a new start', e.joins('by itself 2'), a); e = c.Desk(); e.seen = time.time() - 300; ok('but not five minutes later', e.joins('by itself 3'), '')
    d = c.Desk(); d.take(a, A); ok('they said it, whatever the title says', (d.joins(A, 'Meet - Blue Lotus Cafe'), d.here(A), d.by(A)), (a, a, a))
    d = c.Desk(); d.take(a); ok('the title is surer than the line', (d.joins(B, 'Meet - Blue Lotus Cafe'), d.by(B), d.then), (b, b, a))
    stop = []; d = c.Desk(None, KINDS); mixed = []     # one switches all the time, the other reads
    def switch():
        while not stop: d.take(a); d.take(b)
    t = threading.Thread(target=switch); t.start(); end = time.time() + 1.5
    while time.time() < end:
        d.learn()
        with d.pen: mixed += [1] if d.ready.get('know') and ('AAA' in d.ready['know'][0]) != (d.name == a) else []
    stop.append(1); t.join(); ok('never the lines of the other one', len(mixed), 0)


def desk():
    fresh('Tattva Gym', 'Rohan', 'Blue Lotus Cafe'); told = []; d = c.Desk(None, KINDS, told.append); a, r = 'Tattva Gym', 'Rohan'
    d.since, gone = 0, []; d.away = lambda: gone.append(1); d.look(); del d.away; ok('nobody is open, so nothing is closed', gone, [])
    by_hand(c.NEXT, 'Tattva Gym\n'); d.look(); ok('written from outside', (d.name, d.call, told), (a, '', [a])); d.look(); ok('told once', len(told), 1)
    by_hand(c.NEXT, 'Tattva Gym\nThen: Rohan\n'); d.look(); ok('who comes after it', (d.name, d.then, told[-1]), (a, r, r))
    by_hand(c.NEXT, 'Meera\n'); d.look(); ok('no such folder', d.name, ''); c.make('Meera'); d.look(); ok('the folder came later', d.name, 'Meera')
    by_hand(c.NEXT, '\x00\xff🎬' * 50); d.look(); ok('nonsense in it', d.name, ''); by_hand(c.NEXT, 'Rohan'); d.look(); os.remove(c.NEXT); d.look(); ok('they removed it', d.name, '')
    d.take(a, A); d.take(r, later=True); ok('then', (d.name, d.then, c.lines(c.NEXT)[2]), (a, r, 'Then: Rohan')); ok('the one after it', (d.joins(B), d.then, d.by(A), d.by(B)), (r, '', a, r)); ok('and then nobody', (d.joins(C), d.name), ('', ''))
    d.take(a, A); d.take(r, later=True); d.take(r, B); ok('then is used up', (d.joins(C), d.name), ('', '')); d.take(r, later=True); ok('nobody is open: it is the next', (d.name, d.then), (r, ''))
    d.take(a, A); d.seen = time.time() - 2300; d.look(); ok('38 minutes after the call', d.name, a); d.seen = time.time() - 2500; d.look(); ok('42 minutes after it', (d.name, d.here(A), d.by(A)), ('', '', a))
    d.take(a, A); d.seen = time.time() - 2500; d.lives(); d.look(); ok('a long call stays', d.here(A), a); d.take(a); d.since = time.time() - d.WAITS * .9; d.look(); ok('waits for its call', d.name, a); d.since = time.time() - d.WAITS * 1.1; d.look(); ok('a call that never came', d.name, '')
    d.take(a); shutil.rmtree(c.folder(a)); d.look(); ok('they threw the folder away', (d.name, d.card(), d.count()), ('', '', 0)); c.make(a)
    d.take(a); os.chmod(c.ROOT, 0o500); d.take(r); os.chmod(c.ROOT, 0o700); d.look(); ok('a disk that is full: their word counts', d.name, r)
    rows = [('Budget', '15k'), ('Video', 'AI video'), ('Note', 'card 4111 1111 1111 1111')]; d.take(a, A); path = c.folder(a) + c.CALLS; ok('nothing is kept by itself', os.path.exists(path), False)
    ok('points', (d.points(A, rows), d.points(A, rows), [l for l in c.lines(path) if l[0] == '-']), (a, a, ['- Budget: 15k', '- Video: AI video'])); d.points(A, rows + [('When', 'Diwali')]); ok('only the new one', sum(l[0] == '-' for l in c.lines(path)), 3)
    d.whose[A] = r; d.points(A, rows); ok('kept for the right one after all', '- Budget: 15k' in c.lines(c.folder(r) + c.CALLS)); ok('nobody knows whose', d.points(C, rows), '')
    d = c.Desk(None, KINDS); d.take('Blue Lotus Cafe', new=True); ok('an empty folder says how', d.card().startswith('# New folder: Blue Lotus Cafe')); c.add('Blue Lotus Cafe', 'Priya owns it'); ok('card', (d.card(), d.count()), ('# Blue Lotus Cafe\n- Priya owns it', 1))
    ok('during', d.during([('Budget', '15k')]), '# Blue Lotus Cafe\n# Their points\n- Budget | 15k')


def ready():
    """What Claude prepares is written, read, and made anew only when something changed."""
    fresh('Tattva Gym'); n = 'Tattva Gym'; asked = []
    def think(orders, words): asked.append(words); return 'Here it is:\nknow | Meera decides with her brother\n**Ask** | Ask: “Which day do you open?”\nprice | Say: “Too much compared to what?”\nno need | Ask: “Who films for you today?”\nweather | sunny\ncharge |\n' + 'know | more\n' * 9
    d = c.Desk(think, KINDS); d.QUIET = 0; d.take(n); d.look(); ok('nothing about nothing', (len(asked), c.state(n)), (0, '')); c.add(n, 'Budget 15k'); by_hand(c.STUDIO + 'Prices.txt', 'One reel 25k'); one = c.state(n)
    d.look(); ok('asked', wait(lambda: d.made(n) == one)); ok('with facts and prices', ('Budget 15k' in asked[0], 'One reel 25k' in asked[0]), (True, True)); wait(lambda: not d.busy); d.look()
    ok('lines', ({k: len(v) for k, v in d.ready.items()}, d.lines('price'), d.lines('charge')), ({'know': 4, 'ask': 1, 'price': 1, 'no need': 1}, ['Say: “Too much compared to what?”'], ())); ok('card', '# Ask them\n- Ask: “Which day do you open?”' in d.card()); ok('during', d.during([('Budget', '15k')]).startswith('# Ask them'))
    d.tried = ('', 0); d.look(); ok('not twice for the same', len(asked), 1); ok('not made out of itself', c.state(n), one); c.add(n, 'Opens on 15 January'); ok('another sign', c.state(n) != one); two = c.state(n); by_hand(c.STUDIO + 'Prices.txt', 'One reel 30k'); ok('a new price as well', c.state(n) != two)
    d.tried = ('', 0); d.look(); ok('made anew', wait(lambda: len(asked) == 2 and not d.busy)); d.think = lambda o, w: 1 / 0; c.add(n, 'x y'); d.tried = ('', 0); sys.stdout, was = open(os.devnull, 'w'), sys.stdout
    d.look(); wait(lambda: not d.busy); sys.stdout = was; ok('Claude is not there: the old lines stay', len(d.ready), 4); d.think = lambda o, w: 'I am sorry'; ok('an answer without lines', d.prepare(n, 'x'), False)
    by_hand(c.STUDIO + 'About.txt', 'We are five people'); ok('the studio about itself', ('We are five' in c.studio(), 'One reel 30k' in c.studio()), (True, True)); ok('in time', len(c.studio(200)) < 420)


def papers():
    """Odd files, and one of each kind."""
    fresh('Tattva Gym'); n = 'Tattva Gym'; w = c.folder(n); offer = 'Offer for Tattva Gym\nOne video 50k\n'; by_hand(w + 'plain.txt', offer); by_hand(w + 'prices.csv', 'reel,25000\n')
    for kind in ('rtf', 'docx'): subprocess.run(['/usr/bin/textutil', '-convert', kind, w + 'plain.txt', '-output', f'{w}offer.{kind}'], capture_output=True); ok(kind, '50k' in (c.words(f'{w}offer.{kind}') or ''))
    t = 'BT /F1 24 Tf 60 700 Td (Offer for Tattva Gym) Tj 0 -40 Td (One video 50k) Tj ET'; out, at = '%PDF-1.4\n', []
    for i, x in enumerate(['<< /Type /Catalog /Pages 2 0 R >>', '<< /Type /Pages /Kids [3 0 R] /Count 1 >>', '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>', f'<< /Length {len(t)} >>\nstream\n{t}\nendstream', '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>'], 1): at.append(len(out)); out += f'{i} 0 obj\n{x}\nendobj\n'
    by_hand(w + 'offer.pdf', out + 'xref\n0 6\n0000000000 65535 f \n' + ''.join(f'{x:010d} 00000 n \n' for x in at) + f'trailer << /Size 6 /Root 1 0 R >>\nstartxref\n{len(out)}\n%%EOF\n'); subprocess.run(['/usr/bin/sips', '-s', 'format', 'jpeg', w + 'offer.pdf', '--out', w + 'chat.jpg'], capture_output=True)
    ok('late ones are named', 'Still being read' in c.text(n, wait=False)); ok('pdf', '50k' in c.words(w + 'offer.pdf')); ok('picture', '50k' in c.words(w + 'chat.jpg')); ok('now they are there', 'Still being read' in c.text(n, wait=False), False)
    by_hand(w + 'empty.txt', ''); by_hand(w + 'broken.pdf', 'x'); by_hand(w + 'noise.txt', os.urandom(5000), 'wb'); by_hand(w + 'film.mp4', 'x'); by_hand(w + 'huge.txt', 'START ' + 'word ' * 400000 + 'the last price is 77k'); by_hand(w + 'mine.txt', 'x'); os.chmod(w + 'mine.txt', 0); by_hand(w + '~$offer.docx', 'x'); os.symlink('/etc/hosts', w + 'link.txt'); os.mkfifo(w + 'pipe.txt'); by_hand(w + 'sub/deep/ok.txt', 'two deep'); by_hand(w + 'sub/deep/er/no.txt', 'three deep')
    t = c.text(n, 7000); ok('odd files', ('Also there, not shown' in t, 'film.mp4' in t, 'link.txt' in t, 'pipe.txt' in t, '~$offer' in t, 'two deep' in t, 'three deep' in t), (True, True, False, False, False, True, False)); ok('not too long', len(t) < 9000)
    os.chmod(w + 'mine.txt', 0o600); ok('rights came back', c.words(w + 'mine.txt'), 'x'); by_hand(w + 'chat export.txt', '\n'.join(f'{i}: hello' for i in range(3000)) + '\nMeera: fine, 42k then'); ok('the end of a long chat', ('0: hello' in c.text(n), '42k then' in c.text(n)), (True, True))
    by_hand(T + 'About.txt', 'of its owner'); c.add(n, 'one fact'); ok('put beside', (c.put(n, T + 'About.txt'), c.facts(n)), ('About 2.txt', ['one fact'])); ok('put again', c.put(n, T + 'About.txt'), 'About 3.txt')
    try: c.put('', T + 'About.txt'); ok('put for nobody', 'went through', 'refused')
    except OSError: ok('put for nobody', True)


began = time.time()
for part in (names, facts, apart, desk, ready, papers):
    try: part()
    except Exception as e: bad.append(part.__name__); at = e.__traceback__.tb_next; print(f'WRONG  {part.__name__} broke off in line {at.tb_lineno if at else "?"}: {type(e).__name__} {e}')
shutil.rmtree(T, ignore_errors=True)
print(f'{good} right, {len(bad)} wrong, {time.time() - began:.0f} s'); sys.exit(bool(bad))
