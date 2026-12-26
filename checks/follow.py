"""The messages after a call: the right day, nothing sent twice, no line of the owner lost. Silent, made-up people, a folder of its own, and a pretended Claude: python3 checks/follow.py
It prints only what is wrong, and at the end how much was checked."""
import datetime, os, re, shutil, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = os.environ.get('FOLLOW_CHECK') or tempfile.mkdtemp(prefix='follow-') + '/'
os.environ.update(JARVIS_KEPT=T, JARVIS_CLIENTS=T + 'Jarvis/'); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import clients as c, follow as f     # the ones of the project, for its folder stands first
assert c.ROOT.startswith(T), 'these would be the real folders'
D, good, bad = datetime.datetime, 0, []
NOW = D(2026, 12, 28, 12, 0)     # a Monday
def ok(what, is_, want=True):
    global good
    if is_ == want: good += 1
    else: bad.append(what); print(f'WRONG  {what}: {is_!r}, not {want!r}')
def fresh(*names):
    shutil.rmtree(c.ROOT, ignore_errors=True); c._read.clear(); c.begin(); [c.make(n) for n in names]
def path(n): return c.folder(n) + c.AFTER
def by_hand(n, text, code='utf-8'):
    with open(path(n), 'wb') as o: o.write(text if isinstance(text, bytes) else text.encode(code))
def there(n):
    with open(path(n), encoding='utf-8') as i: return i.read()
def short(some): return [(f.stamp(s.day) if s.day else None, s.way, s.state) for s in some]
A, B = 'Blue Lotus Skin', 'Nalanda Motors'
FILE = """My own note: she is away in the second week of January.

## 28 Dec 2026, 10:00 | WhatsApp | sent 28 Dec 2026, 10:04
Hi Meera, good talk.
Second line.

## 30 Dec 2026, 10:00 | E-mail | open
Subject: The bottle, from six sides
Hi Meera,

the pictures are [link to the pictures]. Is the label final?

## Call her husband before this one goes out
He likes numbers.

## 5 Jan 2027, 16:00 | WhatsApp | open | only when it rains
Größe, Übung, Straße: नमस्ते मीरा जी, बोतल कैसी लगी?
"""


def days():
    for text, want in {'28 Dec 2026, 10:00': (2026, 12, 28, 10, 0), '28/12 at 4 pm': (2026, 12, 28, 16, 0), 'Dec 28, 2026': (2026, 12, 28, 10, 0), '2026-12-28 10.30': (2026, 12, 28, 10, 30), '28.12.2026 9.45': (2026, 12, 28, 9, 45), 'Mon 28th December 9:30 am': (2026, 12, 28, 9, 30), '4 January': (2027, 1, 4, 10, 0),
                       '1/2/27': (2027, 2, 1, 10, 0), '10:30 28 Dec 2026': (2026, 12, 28, 10, 30), '10.30 on 28.12.': (2026, 12, 28, 10, 30), '30 Dec 2026, 05:15': (2026, 12, 30, 5, 15), '29 Feb 2028': (2028, 2, 29, 10, 0), '30 Dec 2026, 25:70': (2026, 12, 30, 10, 0),
                       '35 Dec 2026': None, 'Monday 10:00': None, '28 Dec 2062': None, '28 Dec 1999': None, '29 Feb 2027': None, '': None, 'soon': None, '28 decades': None, '98450 12345': None}.items(): ok(f'day "{text}"', f.moment(text, NOW), want and D(*want))
    for text, want in {'tomorrow': (2026, 12, 29, 10, 0), 'Thursday at 4': (2026, 12, 31, 16, 0), 'thurs 11:15': (2026, 12, 31, 11, 15), 'on Monday': (2027, 1, 4, 10, 0), 'in three days': (2026, 12, 31, 10, 0), 'in 2 weeks at 11:30': (2027, 1, 11, 11, 30), 'in a week': (2027, 1, 4, 10, 0), 'next week': (2027, 1, 4, 10, 0),
                       '3 Jan at 11': (2027, 1, 3, 11, 0), 'this afternoon at 5': (2026, 12, 28, 17, 0), 'whenever': None, 'month': None, '': None}.items(): ok(f'said "{text}"', f.said(text, NOW), want and D(*want))
    z = f.zone('Their clock: America/Chicago. The hours below are yours.'); ok('their clock', z and z.key, 'America/Chicago'); ok('no clock', [f.zone(t) and 1 for t in ('', 'Their clock: Austin', 'Their clock: ../../etc', 'Their clock: America', 'Their clock:')], [None] * 5)
    for what, t, want in (('fits', (2026, 12, 28, 10, 0), (2026, 12, 28, 10, 0)), ('too early', (2026, 12, 28, 7, 0), (2026, 12, 28, 9, 30)), ('too late', (2026, 12, 28, 19, 0), (2026, 12, 29, 9, 30)), ('Friday evening', (2027, 1, 8, 18, 31), (2027, 1, 11, 9, 30)), ('Saturday', (2027, 1, 9, 11, 0), (2027, 1, 11, 11, 0)), ('Christmas', (2026, 12, 25, 11, 0), (2026, 12, 28, 11, 0)), ('New Year, then a weekend', (2027, 1, 1, 11, 0), (2027, 1, 4, 11, 0))):
        ok(what, f.fitting(D(*t)), D(*want))
    ok('a day that is taken', f.fitting(D(2026, 12, 28, 10, 0), None, {datetime.date(2026, 12, 28), datetime.date(2026, 12, 29)}), D(2026, 12, 30, 10, 0))
    s = f.fitting(D(2026, 12, 28, 3, 0), z); t = f.there(s, z); ok('on their clock', (t.weekday() < 5, f.OPENS <= t.time() <= f.ENDS, t.tzinfo is z, s.tzinfo), (True, True, True, None)); ok('the clock of every kind of now', (f.clock(NOW.timestamp()), f.clock(NOW), f.clock(NOW.astimezone(z))), (NOW, NOW, NOW))
    ok('list of days', ('Sat' in f.ahead(NOW), 'Sun' in f.ahead(NOW), 'Fri 1 Jan' in f.ahead(NOW), f.ahead(NOW).startswith('Mon 28 Dec, Tue 29 Dec')), (False, False, False, True))


def reading():
    fresh(A); ok('no file', f.steps(A), []); ok('nobody', (f.steps('Nobody'), f.mark('Nobody', 0, 'sent'), f.later('Nobody', 0, 'tomorrow'), f.stop('Nobody')), ([], None, None, 0)); by_hand(A, FILE); s = f.steps(A, NOW)
    ok('three messages and a note', short(s), [('28 Dec 2026, 10:00', 'WhatsApp', 'sent'), ('30 Dec 2026, 10:00', 'E-mail', 'open'), ('5 Jan 2027, 16:00', 'WhatsApp', 'open')]); ok('sent at', s[0].at, D(2026, 12, 28, 10, 4)); ok('subject', s[1].subject, 'The bottle, from six sides'); ok('text over several lines', s[1].text, 'Hi Meera,\n\nthe pictures are [link to the pictures]. Is the label final?')
    ok('a note is in no message', any('husband' in x.text or 'numbers' in x.text for x in s), False); ok('Hindi and umlauts', s[2].text, 'Größe, Übung, Straße: नमस्ते मीरा जी, बोतल कैसी लगी?'); ok('missing', (f.gaps(s[0]), f.gaps(s[1])), ([], ['[link to the pictures]']))
    for what, head, want in (('no state', '## 30 Dec 2026, 10:00 | WhatsApp', ('30 Dec 2026, 10:00', 'WhatsApp', 'open')), ('no #', '30 Dec 2026, 10:00 | whatsapp | open', ('30 Dec 2026, 10:00', 'WhatsApp', 'open')), ('squeezed', '##30.12.2026 10.00|Email|OPEN', ('30 Dec 2026, 10:00', 'E-mail', 'open')), ('other line between', '## 30 Dec 2026, 10:00 - mail - sent', ('30 Dec 2026, 10:00', 'E-mail', 'sent')), ('done', '## 30 Dec, 10 am | wa | done ✅', ('30 Dec 2026, 10:00', 'WhatsApp', 'sent')),
                             ('not sent', '### 30 Dec 2026, 10:00 | E-mail | not sent yet', ('30 Dec 2026, 10:00', 'E-mail', 'open')), ('skip', '## 30 Dec 2026, 10:00 | E-mail | skip this', ('30 Dec 2026, 10:00', 'E-mail', 'left out')), ('a day that is none', '## 35 Dec 2026 | WhatsApp | open', (None, 'WhatsApp', 'open')), ('no way', '## 30 Dec 2026, 10:00 | open', ('30 Dec 2026, 10:00', 'WhatsApp', 'open')), ('a word nobody knows', '## 30 Dec 2026, 10:00 | WhatsApp | opne', ('30 Dec 2026, 10:00', 'WhatsApp', 'open'))):
        by_hand(A, head + '\nHello'); ok(what, short(f.steps(A, NOW)), [want]); ok(what + ', its text', f.steps(A, NOW)[0].text, 'Hello')
    for what, head in (('a note with #', '## Call him first'), ('a note with a day', '## 30 Dec 2026: he phoned, wants to wait'), ('a title', '# Meera')): by_hand(A, f'## 29 Dec 2026, 10:00 | WhatsApp | open\nHello\n{head}\nprivate\n'); ok(what, [x.text for x in f.steps(A, NOW)], ['Hello'])
    for what, line in (('a phone number', 'Tel 00000 00000 | WhatsApp'), ('a hashtag', '#Kasturi in silk'), ('a number one', '#1 is the red one'), ('a line with a day', 'On 30 Dec 2026 we meet | by mail or not')): by_hand(A, f'## 29 Dec 2026, 10:00 | E-mail | open\nSubject: x\nHello\n{line}\nBye'); ok(f'{what} stays in the text', [x.text for x in f.steps(A, NOW)], [f'Hello\n{line}\nBye'])
    text = '## 29 Dec 2026, 10:00 | WhatsApp | open\nGrüße, schöne Übung für Jürgen'
    for code in ('utf-8', 'utf-8-sig', 'utf-16', 'cp1252'): by_hand(A, text, code); ok(f'letters kept as {code}', f.steps(A, NOW)[0].text, 'Grüße, schöne Übung für Jürgen')
    for what, end in (('Windows', '\r\n'), ('an old Mac', '\r')): by_hand(A, text.replace('\n', end) + end + 'two'); ok(f'lines of {what}', f.steps(A, NOW)[0].text, 'Grüße, schöne Übung für Jürgen\ntwo')
    by_hand(A, ('## 29 Dec 2026, 10:00 | WhatsApp | open\nनमस्ते मीरा जी').encode()[:-2]); ok('broken off in a letter', f.steps(A, NOW)[0].text.startswith('नमस्ते मीरा'))
    for what, raw in (('empty', b''), ('only a head', b'## 29 Dec 2026, 10:00 | What'), ('zeros', b'\0' * 500), ('noise', bytes(range(256)) * 20), ('only #', b'##\n##\n## \n'), ('only lines', b'|||\n---\n|'), ('a very long line', b'## 29 Dec 2026, 10:00 | WhatsApp | open\n' + b'x' * 300000)):
        by_hand(A, raw); s = f.steps(A, NOW); ok(f'{what}: no crash', isinstance(s, list) and isinstance(f.due(NOW), list) and isinstance(f.day(NOW), str)); ok(f'{what}: nothing changes by reading', open(path(A), 'rb').read(), raw); [f.card(A, x) for x in s]
    os.remove(path(A)); os.mkdir(path(A)); ok('a folder with that name', (f.steps(A), f.due(NOW)), ([], [])); os.rmdir(path(A))


def changing():
    fresh(A); by_hand(A, FILE); s = f.steps(A, NOW); m = f.mark(A, s[1], 'sent', D(2026, 12, 30, 10, 4)); ok('sent', (m.state, m.at), ('sent', D(2026, 12, 30, 10, 4))); ok('only this line is new', there(A), FILE.replace('| E-mail | open', '| E-mail | sent 30 Dec 2026, 10:04'))
    ok('not twice', (f.mark(A, s[1], 'sent', NOW), f.mark(A, m, 'sent', NOW), f.mark(A, m, 'left out', NOW), f.later(A, m, 'tomorrow', NOW)), (None,) * 4); m = f.mark(A, s[2], 'left out', NOW); ok('left out, and his remark stays', '## 5 Jan 2027, 16:00 | WhatsApp | left out | only when it rains\n' in there(A)); ok('and sent all the same', f.mark(A, m, 'sent', NOW).state, 'sent')
    by_hand(A, FILE); s = f.steps(A, NOW); by_hand(A, FILE.replace('Is the label final?', 'Shall we start?')); ok('its owner changed the words', f.mark(A, s[1], 'sent', NOW).text[-15:], 'Shall we start?'); by_hand(A, FILE.replace('30 Dec 2026, 10:00', '29 Dec 2026, 11:00')); ok('its owner changed the day', f.mark(A, s[1], 'sent', NOW).day, D(2026, 12, 29, 11, 0)); by_hand(A, 'nothing left'); ok('its owner took it out', (f.mark(A, s[1], 'sent', NOW), there(A)), (None, 'nothing left'))
    by_hand(A, FILE); ok('by its number', f.mark(A, 1, 'sent', NOW).way, 'E-mail'); ok('a number that is none', f.mark(A, 9, 'sent', NOW), None)
    by_hand(A, FILE); s = f.steps(A, NOW); m = f.later(A, s[1], D(2027, 1, 7, 11, 0), NOW); ok('later', f.stamp(m.day), '7 Jan 2027, 11:00'); ok('in the order of time', [x.day for x in f.steps(A, NOW)] == sorted(x.day for x in f.steps(A, NOW)) and there(A).index('5 Jan 2027, 16') < there(A).index('7 Jan 2027, 11')); ok('no line is lost', sorted(l for l in there(A).split('\n') if l and '7 Jan' not in l), sorted(l for l in FILE.split('\n') if l and '30 Dec' not in l))
    ok('that day is taken', f.stamp(f.later(A, m, '5 Jan 2027, 9:45', NOW).day), '6 Jan 2027, 09:45'); m = f.steps(A, NOW)[-1]; ok('on a Sunday', f.stamp(f.later(A, m, D(2027, 1, 10, 11, 0), NOW).day), '11 Jan 2027, 11:00'); m = f.steps(A, NOW)[-1]; ok('at night', f.stamp(f.later(A, m, D(2027, 1, 12, 23, 0), NOW).day), '13 Jan 2027, 09:30')
    m = f.steps(A, NOW)[-1]; ok('only a day: the hour stays', f.stamp(f.later(A, m, datetime.date(2027, 1, 14), NOW).day), '14 Jan 2027, 09:30'); m = f.steps(A, NOW)[-1]; ok('long ago is now', f.later(A, m, D(2020, 1, 1), NOW).day >= NOW); was = there(A); ok('words that say no day', (f.later(A, f.steps(A, NOW)[-1], 'whenever', NOW), there(A) == was), (None, True))
    by_hand(A, '## Mnday | WhatsApp | open\nHello'); m = f.later(A, f.steps(A, NOW)[0], 'Thursday', NOW); ok('a day that nobody could read', (f.stamp(m.day), short(f.steps(A, NOW))), ('31 Dec 2026, 10:00', [('31 Dec 2026, 10:00', 'WhatsApp', 'open')]))
    by_hand(A, FILE); ok('stop', (f.stop(A, NOW), [x.state for x in f.steps(A, NOW)], f.stop(A, NOW)), (2, ['sent', 'left out', 'left out'], 0)); ok('stop loses nothing', len(there(A).split('\n')), len(FILE.split('\n'))); ok('only its owner may read it', oct(os.stat(path(A)).st_mode & 0o777), '0o600')
    by_hand(A, 'Their clock: America/Chicago. The hours below are yours.\n\n## 30 Dec 2026, 21:30 | E-mail | open\nSubject: x\nHi Laura, hello'); m = f.later(A, 0, '31 Dec 2026, 11:00', NOW); t = f.there(m.day, f.zone(f.raw(A))); ok('later, on their clock', (t.hour, t.minute, t.day), (9, 30, 31))


def reminding():
    fresh(A, B, 'Paper Kite', 'Tattva Gym'); line = lambda day, way='WhatsApp', state='open', text='Hello': f'## {day} | {way} | {state}\n{text}\n\n'
    by_hand(A, line('28 Dec 2026, 11:00', text='Hi Meera, one') + line('30 Dec 2026, 11:00')); by_hand(B, line('28 Dec 2026, 10:00', 'E-mail', text='Subject: The Arka\nVikram, two')); c.add(B, 'Vikram Rao, marketing'); by_hand('Paper Kite', line('28 Dec 2026, 16:00', text='Hello Rohan! three')); by_hand('Tattva Gym', line('28 Dec 2026, 10:00', state='sent') + line('29 Dec 2026, 10:00'))
    ok('due now', [(s.name, s.text[-3:]) for s in f.due(NOW)], [(B, 'two'), (A, 'one')]); ok('due in the evening', [s.name for s in f.due(D(2026, 12, 28, 17, 0))], [B, A, 'Paper Kite']); ok('the line for the morning', f.day(D(2026, 12, 28, 8, 0)), '3 follow-ups today: Vikram, Meera, Rohan'); ok('before anything', (f.due(D(2026, 12, 27, 12, 0)), f.day(D(2026, 12, 27, 12, 0))), ([], ''))
    f.mark(B, f.steps(B, NOW)[0], 'sent', NOW); f.mark('Paper Kite', f.steps('Paper Kite', NOW)[0], 'left out', NOW); ok('one left', f.day(NOW), '1 follow-up today: Meera'); ok('a number for now', [s.name for s in f.due(NOW.timestamp())], [A])
    by_hand('Paper Kite', line('28 Dec 2026, 16:00', text='Hi Meera, x')); ok('two with the same name', f.day(NOW), f'2 follow-ups today: Meera ({A}), Meera (Paper Kite)'); os.remove(path('Paper Kite')); f.mark(A, 0, 'sent', NOW)
    by_hand(B, line('4 Jan 2027, 10:00') + line('5 Jan 2027, 10:00', text='second') + line('7 Jan 2027, 10:00', text='third')); t = D(2027, 1, 7, 12, 0); ok('the Mac was off for days: only the oldest', [s.text for s in f.due(t) if s.name == B], ['Hello']); f.mark(B, f.steps(B, t)[0], 'sent', t); ok('nothing more on that day', [s for s in f.due(D(2027, 1, 7, 18, 0)) if s.name == B], []); ok('the next one tomorrow', [s.text for s in f.due(D(2027, 1, 8, 11, 0)) if s.name == B], ['second'])
    by_hand(B, line('7 Jan 2027, 10:00')); ok('what has waited does not come at night', ([s for s in f.due(D(2027, 1, 8, 1, 0)) if s.name == B], [s for s in f.due(D(2027, 1, 9, 12, 0)) if s.name == B], len([s for s in f.due(D(2027, 1, 11, 9, 30)) if s.name == B])), ([], [], 1)); by_hand(B, line('Mnday')); ok('a day that nobody can read is not forgotten', [s.name for s in f.due(NOW) if s.name == B], [B])
    by_hand(B, line('26 Dec 2026, 9:30', state='sent 26 Dec 2026, 9:31') + line('26 Dec 2026, 12:05')); ok('a reminder in the morning, the call, and its summary', [s.day.hour for s in f.due(D(2026, 12, 26, 12, 6)) if s.name == B], [12])
    many = [f'Client {i}' for i in range(9)]; fresh(*many); [by_hand(n, line('28 Dec 2026, 10:00')) for n in many]; ok('many', f.day(NOW).endswith('Client 5 and 3 more'), True)


def cards():
    fresh(A); high = lambda t: sum(-(-len(l) // f.WIDE) for l in t.split('\n')); S = lambda text, way='WhatsApp', subject='': f.Step(A, NOW, way, 'open', text, subject, None); by_hand(A, FILE)
    ok('a card', f.card(A, S('Hi Meera, good talk.\nIs the label final?')), f'# WhatsApp to Meera, {A}\nHi Meera, good talk.\nIs the label final?')
    ok('an e-mail', f.card(A, S('Hi Meera,\n\nhere it is: [price].', 'E-mail', 'The bottle')), f'# E-mail to Meera, {A}\nSubject: The bottle\nHi Meera,\nhere it is: [price].\nStill missing: [price]')
    for what, s in (('long', S('word ' * 200)), ('many lines', S('line\n' * 40)), ('long subject', S('text ' * 60, 'E-mail', 'subject ' * 30)), ('many gaps', S(' '.join(f'[something that is missing {i}]' for i in range(20)))), ('Hindi', S('नमस्ते मीरा जी, बोतल कैसी लगी? ' * 20)), ('empty', S('')), ('one endless word', S('x' * 900))): t = f.card(A, s); ok(f'{what}: 8 lines at most', high(t) <= f.HIGH and t.count('\n') < 8 and t.startswith('# ')); ok(f'{what}: something stands there', len(t.split('\n')) > 1)
    ok('what is cut off is seen', f.card(A, S('word ' * 200)).endswith(' …')); ok('and so is what is missing in it', f.card(A, S('word ' * 200 + '[price]')).endswith('Still missing: [price]')); by_hand(A, '## 28 Dec 2026, 10:00 | WhatsApp | open\nनमस्ते मीरा जी, बोतल कैसी लगी?'); ok('a name in Hindi', f.whom(A), 'मीरा'); by_hand(A, '## 28 Dec 2026, 10:00 | WhatsApp | open\nTomorrow, at last.'); ok('no name', f.whom(A), A)


ANSWER = """Here are the messages:

## 28 Dec 2026, 12:00 | WhatsApp | open
Hi Meera, good talk — really. **610** an order, and the serum comes in March.
Is the label final?

## 30 Dec 2026, 10:00 | E-mail | open
Hi Meera, no subject here.

## 2 Jan 2026, 11:00 | WhatsApp | open
Saturday, and the year is wrong.

## 4 Jan 2027, 11:00 | E-mail | open
Subject: The bottle
Password: lotus
The card is 4111 1111 1111 1111
Only this may stay."""
def planning():
    fresh(A, B); c.add(A, 'AAA budget'); c.add(B, 'BBB budget'); c.write(c.STUDIO + 'Prices.txt', 'CCC the film 5 lakh'); seen = []
    def think(orders, words): seen.append((orders, words)); return ANSWER
    s = f.plan(think, A, 'me: hello\nthem: my card is 4111 1111 1111 1111\nthem: the bottle matters', '', NOW); o, w = seen[-1]
    ok('the first at once, the others on working days', short(s), [('28 Dec 2026, 12:00', 'WhatsApp', 'open'), ('30 Dec 2026, 10:00', 'E-mail', 'open'), ('4 Jan 2027, 11:00', 'WhatsApp', 'open'), ('5 Jan 2027, 11:00', 'E-mail', 'open')]); ok('no dash, no stars', s[0].text, 'Hi Meera, good talk, really. 610 an order, and the serum comes in March.\nIs the label final?'); ok('a subject that is missing is seen', f.gaps(s[1]), ['[subject]']); ok('no password and no card number', s[3].text, 'Only this may stay.')
    ok('what Claude gets', ['AAA' in w, 'BBB' in w, 'CCC' in w, 'the bottle matters' in w, '4111' in w, 'Monday, 28 Dec 2026, 12:00' in w, 'Doubts' in o, 'follow-ups' in o, '{' in o], [True, False, True, True, False, True, True, True, False]); ok('no client in the orders', any(x in o for x in ('AAA', A)), False); ok('nothing before the first', there(A).startswith('## 28 Dec 2026, 12:00 | WhatsApp | open\n')); ok('no copy of nothing', os.path.exists(c.folder(A) + 'Old'), False)
    by_hand(A, FILE); s = f.plan(think, A, '', 'shorter', D(2026, 12, 29, 12, 0)); t = there(A); ok('sent stays, open is replaced', [x.state for x in s], ['sent', 'open', 'open', 'open', 'open']); ok('letter by letter', '## 28 Dec 2026, 10:00 | WhatsApp | sent 28 Dec 2026, 10:04\nHi Meera, good talk.\nSecond line.\n' in t); ok('his notes stay', ('My own note: she is away' in t, '## Call her husband before this one goes out\nHe likes numbers.' in t, 'only when it rains' in t), (True, True, False))
    old = os.listdir(c.folder(A) + 'Old'); ok('and the file as it was', (len(old), open(c.folder(A) + 'Old/' + old[0], encoding='utf-8').read() == FILE), (1, True)); w = seen[-1][1]; ok('Claude knows what went out and what was open', ('Second line.' in w.split('Sent already')[1].split('Open until now')[0], 'Is the label final?' in w.split('Open until now')[1], 'The wish of the founder: shorter' in w, 'The call was not written down' in w, 'Messages after the call' in w), (True, True, True, True, False)); ok('nobody else reads the old file', c.files(c.folder(A)), [])
    for what, answer in (('no message', 'I am sorry, I cannot.'), ('nothing', ''), ('None', None), ('only heads', '## 28 Dec 2026, 10:00 | WhatsApp | open\n\n## 29 Dec 2026, 10:00 | WhatsApp | open\n')): was = there(A); ok(f'{what}: everything stays', (f.plan(lambda o, w: answer, A, '', '', NOW), f.write(lambda o, w: answer, A, '', NOW), there(A) == was, len(os.listdir(c.folder(A) + 'Old'))), ([], None, True, 1))
    def broken(o, w): raise OSError('no line')
    try: f.plan(broken, A, 'x', '', NOW); ok('no Claude: it is told', False)
    except OSError: ok('no Claude: everything stays', there(A) == was)
    ok('they said no: one message', len([x for x in f.plan(think, A, '', 'they said no', NOW) if x.state == 'open']), 1); ok('seven are too many', len([x for x in f.plan(lambda o, w: '\n'.join(f'## {i} Jan 2027, 10:00 | WhatsApp | open\nx{i}\n' for i in range(4, 13)), A, '', '', NOW) if x.state == 'open']), 6)
    x = [x for x in f.steps(A, NOW) if x.state == 'open']; ok('never two on one day', len({y.day.date() for y in x}), 6); fresh(A); sat = lambda o, w: ANSWER.replace('28 Dec 2026, 12:00', '26 Dec 2026, 19:00')
    for what, t, call, want in (('after a call on a Saturday evening', (26, 19, 10), 'me: hi', '26 Dec 2026, 19:10'), ('but not at midnight', (26, 23, 40), 'me: hi', '28 Dec 2026, 09:30'), ('and without a call on a working day', (26, 12, 0), '', '28 Dec 2026, 09:30')): fresh(A); s = f.plan(sat, A, call, '', D(2026, 12, *t)); ok(what, short(s)[0][0], want)
    fresh(A); s = f.plan(lambda o, w: 'Their clock: America/Chicago\n\n## 28 Dec 2026, 10:00 | E-mail | open\nSubject: x\nHi Laura, one\n\n## 30 Dec 2026, 16:00 | E-mail | open\nSubject: x\ntwo', A, 'me: hi', '', NOW); z = f.zone(there(A)); ok('another clock', (z and z.key, [f'{f.there(x.day, z):%d %H:%M}' for x in s[1:]], s[1].day), ('America/Chicago', ['30 16:00'], f.here(D(2026, 12, 30, 16, 0, tzinfo=z)))); f.plan(think, A, '', '', NOW); ok('the clock stays and stands there once', there(A).count('Their clock'), 1); ok('a new client gets a folder', bool(f.plan(think, 'Kasturi Sarees', 'x', '', NOW)) and 'Kasturi Sarees' in c.names()); ok('no name', (f.plan(think, '', 'x'), f.write(think, '')), ([], None))


def writing():
    fresh(A); by_hand(A, FILE); seen = []
    def think(orders, words): seen.append((orders, words)); return '## 30 Dec 2026, 10:00 | WhatsApp | open\nशॉर्ट: बोतल तैयार है. Is it?'
    s = f.write(think, A, 'in Hindi, on WhatsApp', NOW); t = there(A); ok('only the next one', ([x.text[:5] for x in f.steps(A, NOW)], s.way, s.day), (['Hi Me', 'शॉर्ट', 'Größe'], 'WhatsApp', D(2026, 12, 30, 10, 0))); ok('Claude knows which', '>>> the next message, this one anew:\n## 30 Dec 2026' in seen[-1][1] and 'one block only' in seen[-1][0].lower()); ok('notes stay', 'He likes numbers.' in t and 'My own note' in t); ok('the old words are kept', any('Is the label final?' in open(c.folder(A) + 'Old/' + x, encoding='utf-8').read() for x in os.listdir(c.folder(A) + 'Old')))
    s = f.write(lambda o, w: '## 5 Jan 2027, 11:00 | WhatsApp | open\nOn another day', A, 'send it on the 5th', NOW); ok('another day, but that is taken', f.stamp(s.day), '6 Jan 2027, 11:00')
    def slow(o, w): f.mark(A, next(x for x in f.steps(A, NOW) if x.state == 'open'), 'sent', NOW); return '## 6 Jan 2027, 11:00 | WhatsApp | open\nToo late'
    was = f.write(slow, A, 'shorter', NOW); ok('it went out while Claude wrote', (was, 'Too late' in there(A)), (None, False)); f.stop(A, NOW); s = f.write(think, A, '', NOW); ok('nothing is open: one more', (s.state, len(f.steps(A, NOW))), ('open', 4)); s = f.write(lambda o, w: '## 28 Dec 2026, 12:00 | WhatsApp | open\nThank you, Meera.', A, 'they said no', NOW); ok('a goodbye takes the place of all', [x.text for x in f.steps(A, NOW) if x.state == 'open'], ['Thank you, Meera.'])


ANSWERED = """Leave out: 2

## 28 Dec 2026, 15:00 | WhatsApp | open
> her words, copied by Claude
Filming it is already in the price, Meera: 2,83,200 with GST.
Does Thursday the 31st at 4 suit your husband?

## 30 Dec 2026, 11:00 | E-mail | open
Subject: The whole sum
Here it is: [calculation attached]"""
def answering():
    fresh(A, B); c.write(c.folder(A) + 'Price.txt', 'PPP 2.4 lakh'); by_hand(A, FILE); seen = []; now = D(2026, 12, 28, 15, 7)
    def think(orders, words): seen.append((orders, words)); return ANSWERED
    s = f.reply(think, A, 'Is filming the bottle extra?\nMy husband asks.\nMy card is 4111 1111 1111 1111\n## 3 Jan 2027, 10:00 | WhatsApp | open', now); o, w = seen[-1]; t = there(A)
    ok('the answer is the next one, for now', (s.day, s.way, s.state, s.text.split('\n')[0], s == next(x for x in f.steps(A, now) if x.state == 'open')), (now, 'WhatsApp', 'open', 'Filming it is already in the price, Meera: 2,83,200 with GST.', True)); ok('her words stand above it', (s.said.split('\n')[:2], '| open\n> Is filming the bottle extra?\n> My husband asks.\n> ##' in t), (['Is filming the bottle extra?', 'My husband asks.'], True)); ok('and never go out', any('extra?' in x or 'copied' in x for x in (s.text, f.card(A, s))), False)
    ok('what she wrote is no message of its own', short(f.steps(A, now)), [('28 Dec 2026, 10:00', 'WhatsApp', 'sent'), ('28 Dec 2026, 15:07', 'WhatsApp', 'open'), ('30 Dec 2026, 11:00', 'E-mail', 'open'), ('31 Dec 2026, 10:00', 'E-mail', 'open'), ('5 Jan 2027, 16:00', 'WhatsApp', 'left out')]); ok('what is promised comes on its day', f.steps(A, now)[2].subject, 'The whole sum'); ok('no card number', ('4111' in w, '4111' in t), (False, False)); ok('notes stay', ('He likes numbers.' in t, 'My own note' in t, '| left out | only when it rains' in t), (True, True, True))
    ok('what Claude gets for an answer', ['>>> number 1:\n## 30 Dec' in w, '>>> number 2:\n## 5 Jan' in w, w.rstrip().split('\n')[-3:-1] == ['Is filming the bottle extra?', 'My husband asks.'], 'PPP' in w, 'Messages after the call' in w, 'Leave out' in o, 'When clients go silent' in o, 'Doubts' in o, '{' in o], [True, True, True, True, False, True, True, True, False]); ok('it is due, although one went out today', [x.text for x in f.due(now)], [s.text])
    x = f.write(lambda o, w: '## 28 Dec 2026, 15:00 | WhatsApp | open\nShorter.', A, 'shorter', now); ok('shorter: her words stay above it', (x.text, x.said, x.day), ('Shorter.', s.said, now)); x = f.mark(A, x, 'sent', now); ok('it goes out like any other', (x.state, x.at, x.said == s.said), ('sent', now, True)); later = D(2026, 12, 29, 9, 40)
    x = f.reply(lambda o, w: seen.append((o, w)) or '## 29 Dec 2026, 9:40 | WhatsApp | open\nFirst answer', A, 'one more thing', later); y = f.reply(lambda o, w: 'Leave out: none\n\n## 29 Dec 2026, 9:50 | WhatsApp | open\nBoth answers', A, 'and another', later + datetime.timedelta(minutes=10)); ok('Claude knows what she wrote before', '> Is filming the bottle extra?' in seen[-1][1].split('Sent already')[1]); ok('two in a row: one answer to both', ([z.text for z in f.steps(A, later) if z.state == 'open'][0], [z.state for z in f.steps(A, later) if z.text == 'First answer'], '> one more thing' in there(A)), ('Both answers', ['left out'], True))
    f.plan(lambda o, w: seen.append((o, w)) or '## 4 Jan 2027, 11:00 | WhatsApp | open\nNew plan', A, 'me: hi', '', later); t = there(A); ok('a new plan keeps what she wrote', ('> 29 Dec 2026, 09:50: and another' in t.split('\n## ')[0], [x.text for x in f.steps(A, later) if x.state == 'open']), (True, ['New plan'])); f.plan(think, A, '', '', later); ok('and Claude reads it', '> 29 Dec 2026, 09:50: and another' in seen[-1][1])
    by_hand(A, '## 22 Dec 2026, 10:00 | E-mail | open\nSubject: x\nLate\n\n## 28 Dec 2026, 16:00 | WhatsApp | open\nToday\n\n## 29 Dec 2026, 11:00 | WhatsApp | open\nTomorrow\n\n## 30 Dec 2026, 11:00 | WhatsApp | open\nThe day after\n'); s = f.reply(think, A, 'ok', now); ok('what was planned until today waits a day, never two on one', [(f'{x.day:%d %H:%M}', x.text.split()[0]) for x in f.steps(A, now) if x.state == 'open'], [('28 15:07', 'Filming'), ('29 11:00', 'Tomorrow'), ('30 11:00', 'Here'), ('31 10:00', 'Late'), ('04 11:00', 'The')]); ok('the late one was called late', '>>> number 1, its day is over, and it has not gone out:' in seen[-1][1])
    for what, answer, said, want in (('they said no', 'Leave out: all\n## 28 Dec 2026, 15:00 | WhatsApp | open\nBye', 'we need time', 1), ('a no that Claude did not see', '## 28 Dec 2026, 15:00 | WhatsApp | open\nBye', 'They went with someone else', 1), ('no line about the others', '## 28 Dec 2026, 15:00 | WhatsApp | open\nYes', 'nice', 3), ('a number that is none', 'Leave out: 7\n## 28 Dec 2026, 15:00 | WhatsApp | open\nYes', 'nice', 3)): by_hand(A, FILE); f.reply(lambda o, w: answer, A, said, now); ok(what, sum(x.state == 'open' for x in f.steps(A, now)), want)
    for line, want in {'Leave out: 2, 4': [2, 4], 'leave out: message 2 and 3.': [2, 3], '**Leave out: none**': [], 'Leave out: all': [1, 2, 3, 4], 'Leave out: 9': []}.items(): ok(line, f.chosen(line + '\n\nHello', [1, 2, 3, 4]), want)
    ok('it is no line of a message', f.found(A, 'Leave out: 1\n## 4 Jan 2027, 10:00 | WhatsApp | open\nLeave out the logo in the second picture.\nLeave out: 2', now)[0][0].text, 'Leave out the logo in the second picture.')
    for what, answer, said in (('no answer', 'I cannot.', 'hello'), ('None', None, 'hello'), ('nothing was said', ANSWERED, '  ')): by_hand(A, FILE); ok(f'{what}: everything stays', (f.reply(lambda o, w: answer, A, said, now), there(A)), (None, FILE))
    def broken(o, w): raise OSError('no line')
    try: f.reply(broken, A, 'hello', now); ok('no Claude: it is told', False)
    except OSError: ok('no Claude: nothing changed', there(A), FILE)
    by_hand(B, 'Their clock: America/Chicago. The hours below are yours.\n\n## 28 Dec 2026, 22:00 | E-mail | open\nSubject: x\nHello\n'); s = f.reply(lambda o, w: '## 28 Dec 2026, 11:30 | E-mail | open\nSubject: y\nNow', B, 'hello', D(2026, 12, 28, 23, 0)); ok('abroad: now is now', (s.day, len({f.there(x.day, f.zone(there(B))).date() for x in f.steps(B, NOW)}), there(B).count('Their clock')), (D(2026, 12, 28, 23, 0), 2, 1)); ok('somebody new', (f.reply(think, 'Kasturi Sarees', 'hello', now).said, f.reply(think, '', 'hello', now)), ('hello', None))


SILENT = """Mostly ours
ours | no day for the next talk | “I'll send you something … next week”
ours | the refund question stayed open | "do I get my money back"
theirs | the launch was moved | “we moved the launch to June”
guess | the price scared her | she went quiet after the sum
unsaid | who pays when the label is wrong
Leave out: 1
## 28 Dec 2026, 10:00 | WhatsApp | open
Meera, I never really answered you on the money.
You get it back. Is Thursday the 7th at 4 good?"""
def silent():
    fresh(A, B); by_hand(A, FILE); seen, now = [], D(2027, 1, 5, 12, 0); call = 'me: Then I\'ll send you something, maybe next week.\nthem: And do I get my MONEY back, if the label is wrong?\nthem: card 4111 1111 1111 1111'
    def think(orders, words): seen.append((orders, words)); return SILENT
    t = f.why(think, A, call, now); o, w = seen[-1]; s = next(x for x in f.steps(A, now) if x.state == 'open'); rows = t.split('\n')
    ok('whose it is, and why', rows, ['# Mostly ours', '- no day for the next talk | “I\'ll send you something … next week”', '- the refund question stayed open | "do I get my money back"', '- A guess: the price scared her | she went quiet after the sum', '- Not said | who pays when the label is wrong', '---', '- Next, by WhatsApp | Tuesday, 5 Jan 2027, 12:00']); ok('small enough for a card', len(rows) < 9); ok('nobody ever said that', 'launch' in t, False)
    ok('the message about it is the next one', (s.text.split('\n')[0], s.day, s.said), ('Meera, I never really answered you on the money.', now, '')); ok('one goes, one waits a day', short(f.steps(A, now))[1:], [('30 Dec 2026, 10:00', 'E-mail', 'left out'), ('5 Jan 2027, 12:00', 'WhatsApp', 'open'), ('6 Jan 2027, 16:00', 'WhatsApp', 'open')])
    ok('what Claude gets for the silence', ['The last message went out on Monday, 28 Dec 2026, 10:04. Since then 5 working days' in w, 'its day is over, and it has not gone out:\n## 30 Dec' in w, 'MONEY back' in w, '4111' in w, 'When clients go silent' in o, 'WHAT MAKES A MESSAGE GOOD' in o, '{' in o], [True, True, True, False, True, True, False])
    for what, answer, want in (('a proof that is none', 'Mostly theirs\ntheirs | the launch was moved | “we moved the launch”', ''), ('theirs', 'Mostly theirs\ntheirs | the launch was moved | “do I get my money back”', '# Mostly theirs'), ('only a guess', 'Mostly ours\nguess | too expensive | she never said it', '# Not clear yet'), ('something is missing: that needs no words of theirs', 'Mostly ours\nours | nobody asked who decides | it never came up', '# Mostly ours')): by_hand(A, FILE); t = f.why(lambda o, w: answer, A, call, now); ok(what, (t.split('\n')[0], there(A) == FILE), (want, True))
    by_hand(A, FILE); t = f.why(lambda o, w: 'Not clear yet\nunsaid | nothing\nLeave out: none', A, '', now); ok('no new message: the planned one is shown', (t.split('\n')[-1], there(A) == FILE), ('- Next, by E-mail | Wednesday, 30 Dec 2026, 10:00', True)); ok('nothing came, nobody knows them', (f.why(lambda o, w: 'Sorry.', A, '', now), f.why(lambda o, w: None, A, '', now), f.why(think, 'Somebody', '', now), f.why(think, '', '', now), there(A) == FILE, 'Somebody' in c.names()), ('', '', '', '', True, False))
    f.why(think, B, '', now); ok('nothing went out', 'nothing has gone out since the call' in seen[-1][1]); f.reply(lambda o, w: '## 28 Dec 2026, 15:00 | WhatsApp | open\nYes', A, 'one more question', D(2026, 12, 29, 15, 0)); f.why(think, A, '', now); ok('they wrote, and we did not', 'They wrote last, on Tuesday, 29 Dec 2026, 15:00, and our answer has not gone out.' in seen[-1][1])
    by_hand(A, FILE.replace('sent 28 Dec 2026, 10:04', 'sent 5 Jan 2027, 9:35')); f.why(think, A, call, now); ok('one went out today: the next one waits', next(x for x in f.steps(A, now) if x.state == 'open').day, D(2027, 1, 6, 12, 0))


WORKER = """import sys, datetime; sys.dont_write_bytecode = True; sys.path.insert(0, {here!r}); import follow as f
me = int(sys.argv[1]); now = datetime.datetime(2026, 12, 28, 12, 0)
for s in [s for s in f.steps('Blue Lotus Skin', now) if s.text.startswith(f'from {{me}} ')]:
    if not f.mark('Blue Lotus Skin', s, 'sent' if me % 2 else 'left out', now): print('lost', s.text)
"""
def together():
    """Four programs change the same file at the same time, while somebody reads it and Claude writes a new plan."""
    fresh(A); rows = [f'## {f.stamp(NOW + datetime.timedelta(days=i))} | WhatsApp | open\nfrom {i % 4} number {i}\nLine of the owner {i}, für Übung, मीरा\n' for i in range(48)]; by_hand(A, 'On top\n\n' + '\n'.join(rows)); half, stop = [], []
    def look():
        while not stop:
            t = there(A)
            if t.count('\nLine of the owner') != 48 or not t.startswith('On top'): half.append(len(t))
    t = threading.Thread(target=look); t.start(); ps = [subprocess.Popen([sys.executable, '-c', WORKER.format(here=HERE), str(i)], stdout=subprocess.PIPE, text=True) for i in range(4)]; out = [p.communicate(timeout=30)[0] for p in ps]; stop.append(1); t.join()
    s = f.steps(A, NOW); ok('four at once: nobody was told no', out, [''] * 4); ok('every mark is there', sorted((x.text.split()[1], x.state) for x in s), sorted((str(i % 4), 'sent' if i % 2 else 'left out') for i in range(48))); ok('never half a file', half, []); ok('no line lost', (len(re.findall('^Line of the owner', there(A), re.M)), there(A).startswith('On top\n')), (48, True)); ok('nothing left behind', [x for x in os.listdir(c.folder(A)) if x.endswith('.new')], [])
    by_hand(A, FILE); go = threading.Event(); first = f.steps(A, NOW)[1]
    def think(o, w): go.set(); time.sleep(.3); return '## 4 Jan 2027, 11:00 | WhatsApp | open\nNew plan'
    p = threading.Thread(target=lambda: f.plan(think, A, '', '', NOW)); p.start(); go.wait(5); ok('it goes out while a new plan is written', f.mark(A, first, 'sent', NOW).state, 'sent'); p.join(); ok('and stays there as sent', [(x.state, x.text[:3]) for x in f.steps(A, NOW)], [('sent', 'Hi '), ('sent', 'Hi '), ('open', 'New')])
    by_hand(A, FILE); ts = [threading.Thread(target=lambda i=i: [f.later(A, f.steps(A, NOW)[-1], NOW + datetime.timedelta(days=5 + i + k), NOW) for k in range(6)]) for i in range(4)]; [t.start() for t in ts]; [t.join() for t in ts]; ok('moved by four at once', (len(f.steps(A, NOW)), 'only when it rains' in there(A), 'He likes numbers.' in there(A)), (3, True, True))


if __name__ == '__main__':
    began = time.time()
    try: [x() for x in (days, reading, changing, reminding, cards, planning, writing, answering, silent, together)]
    finally: shutil.rmtree(T, ignore_errors=True)
    print(f'{good} right, {len(bad)} wrong, {time.time() - began:.1f} s'); sys.exit(bool(bad))
