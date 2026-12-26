"""The proposal: what Claude gets, what is kept, how it is read and how the PDF looks. Silent, made-up people, a folder of its own, a pretended Claude: python3 checks/papers.py
It prints only what is wrong, and at the end how much was checked. The one test with a real browser is left out where there is none."""
import datetime, glob, html, os, re, shutil, stat, sys, tempfile, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(prefix='papers-') + '/'
os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=T + 'Jarvis/', TMPDIR=T); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; tempfile.tempdir = T
import clients as c, papers as p     # the ones of the project, for its folder stands first
assert c.ROOT.startswith(T), 'these would be the real folders'
good, bad = 0, []
def ok(what, is_, want=True):
    global good
    if is_ == want: good += 1
    else: bad.append(what); print(f'WRONG  {what}: {is_!r}, not {want!r}')
p.today = lambda: datetime.date(2026, 12, 27)     # a Sunday
D, A, B = datetime.date, 'Blue Lotus Skin', 'Tattva Gym'
TEXT = """# The vitamin C serum: three fresh ads before 10 March
For Meera Shah, Blue Lotus Skin | 1 January 2020

Three ads by Fri 5 March for ₹2.4 lakh plus GST. It starts with a first look for ₹75,000 plus GST.

## What you told us
- One order costs ₹610 in ads now, in October it was ₹380
- "Every letter on the label has to be right"

## If the label is still wrong
You stop. You have paid ₹37,500 plus GST by then, and nothing more is due.

## What you get
| | Ad set | *First look |
|---|---|---|
| Vertical ads | 3, up to 20 s | no |
| Ready | Fri 5 March | Mon 18 January |
| Price | ₹2.4 lakh plus GST | [price], counts towards the ads |

- In both: music with licence, two rounds of changes

## The way there
| When | What happens | What we need from you |
|---|---|---|
| Mon 11 January | You see the bottle | Your answer by Wed 13 January |
| Mon 18 January | The first look is ready | [name of the person who pays] |

## Already made
A film for a car, at www.example.com/film.

## Next step
We go through it with Mr. Rao on Tuesday 29 December. With your yes by Wed 30 December we start on Mon 4 January. The price of the first look: [price]."""
asked, answers = [], []
def think(orders, words): asked.append((orders, words)); a = answers.pop(0) if answers else TEXT; return a(words) if callable(a) else a
def fresh(*texts):
    shutil.rmtree(c.ROOT, ignore_errors=True); c._read.clear(); c.begin(); c.make(A); c.make(B); asked.clear(); answers[:] = texts
    c.add(A, 'Meera Shah is the founder'); c.add(B, 'Suresh owns the gym'); c.write(c.STUDIO + 'Studio.txt', 'Name: Banyan "Street" Films\nContact: Arjun Das, +91 98450 00000\nWeb: banyan.example\n'); c.write(c.STUDIO + 'Packages and prices.txt', 'Ad set 2.4 lakh, the film 5.5 lakh, the launch 12 lakh, all prices plus GST')
def there(name=A): return open(c.folder(name) + p.FILE, encoding='utf-8').read()
def old(name=A): return sorted(os.listdir(c.folder(name) + 'Old')) if os.path.isdir(c.folder(name) + 'Old') else []


def days():
    rows = p.ahead().split('\n'); ok('the first working day', rows[0].startswith('2026: Mon 28 Dec, Tue 29 Dec, Wed 30 Dec, Thu 31 Dec')); ok('New Year is free', 'Fri 1 Jan' in p.ahead(), False); ok('and Republic Day', 'Tue 26 Jan' in p.ahead(), False); ok('no weekend', re.findall('Sat|Sun', p.ahead()), []); ok('22 weeks', (len(rows), rows[-1][:4]), (21, '2027'))     # of this week only the Sunday is left
    for said, want in {'by Fri 12 March': [('Fri', D(2027, 3, 12))], 'on Friday, the 12th of March 2027': [('Fri', D(2027, 3, 12))], 'March 12': [('', D(2027, 3, 12))], 'Mon Jan 4, 2027': [('Mon', D(2027, 1, 4))], '30 December': [('', D(2026, 12, 30))], '26 December': [('', D(2026, 12, 26))], '31 February': [], 'in March 2027': [], 'May 45 seconds': [], '3 ads': [], '1 Sept': [('', D(2027, 9, 1))]}.items(): ok(f'day in "{said}"', [(w, d) for _, w, d in p.dates(said)], want)
    ok('written', p.written(D(2027, 1, 4)), '4 January 2027')


def reading():
    ok('the pieces', [x[0] for x in p.parts(TEXT)], ['title', 'for', 'text', 'head', 'list', 'head', 'text', 'head', 'table', 'list', 'head', 'table', 'head', 'text', 'head', 'text']); ok('for whom', p.parts(TEXT)[1], ('for', 'For Meera Shah, Blue Lotus Skin', '1 January 2020'))
    ok('sizes', p.sizes(TEXT), [('Ad set', '₹2.4 lakh plus GST', False), ('First look', '[price], counts towards the ads', True)]); ok('gaps, each once', p.gaps(TEXT), ['price', 'name of the person who pays']); ok('a link is no gap', p.gaps('[here](http://x.y) and [a  b]'), ['a b'])
    k = p.card(TEXT).split('\n'); ok('card', k, ['# The vitamin C serum: three fresh ads before 10 March', '- Ad set | ₹2.4 lakh plus GST', '- First look, recommended | [price], counts towards the ads', '- Next step | We go through it with Mr. Rao on Tuesday 29 December.', '- Still missing: 2 | price, name of the person who pays'])
    many = '# T\nFor X | Y\n| | A | B | C | D | E | F |\n|---|---|---|---|---|---|---|\n| Price | 1 | 2 | 3 | 4 | 5 | 6 |\n## Next step\n' + 'word ' * 90 + ''.join(f'[gap {i}]' for i in range(40)); k = p.card(many).split('\n'); ok('never more than 8 lines, and short ones', (len(k) <= 8, max(map(len, k)) < 140), (True, True))
    ok('nothing', (p.parts(''), p.sizes(''), p.gaps(''), p.card(''), p.card('\n\n')), ([], [], [], '', ''))
    hand = '\ufeffThe serum film\r\nfor Meera | today\r\n\r\nHello\r\nthere\r\n* one\r\n• two\r\n   goes on\r\n1. three\r\n##   Money\r\n|  | *Small | Big |\r\n|:--|--:|---|\r\n| Price | 5\r\n\r\n| More | a \\| b | c | d |\r\nafter it\r\n---\r\nend'     # as somebody types who never heard of Markdown
    ok('written by hand', p.parts(hand), [('title', 'The serum film'), ('for', 'for Meera', 'today'), ('text', ['Hello', 'there']), ('list', [('', 'one'), ('', 'two goes on'), ('1.', 'three')]), ('head', 'Money'), ('table', [['', 'Small', 'Big', ''], ['Price', '5', '', ''], ['More', 'a | b', 'c', 'd']], 1), ('text', ['after it']), ('text', ['end'])])
    for t in ('# only a title', 'x', '|', '| a', '#', '##', '- ', '[', '[]', '**', '|---|', '| |\n|--|', '# a\nb | c\n\n|||\n|||', '\x00\x01'): ok(f'nothing breaks at {t!r}', isinstance(p.page(t) + p.card(t) + str(p.sizes(t)), str))


def writing():
    fresh(f'Here it is:\n```markdown\n{TEXT}\n```\n'); c.write(c.folder(A) + 'chat.txt', 'She has 700 orders a month'); t = p.proposal(think, 'blue lotus skin', 'them: my label was wrong last time', 'the ad set is 3 lakh'); orders, words = asked[0]
    ok('only the document', (t.split('\n')[0], t.endswith('[price].'), '```' in t), ('# The vitamin C serum: three fresh ads before 10 March', True, False)); ok('with the day of today', t.split('\n')[1], 'For Meera Shah, Blue Lotus Skin | 27 December 2026'); ok('it is kept', there(), t + '\n'); ok('only for its owner', stat.S_IMODE(os.stat(c.folder(A) + p.FILE).st_mode), 0o600)
    for what in ('Sunday, 27 December 2026', 'Mon 28 Dec', 'Meera Shah is the founder', '700 orders', 'Ad set 2.4 lakh', 'my label was wrong', 'the ad set is 3 lakh'): ok(f'goes along: {what}', what in words)
    ok('nothing of somebody else', 'Suresh' in words + orders, False); ok('no client in the orders', 'Meera' in orders, False); ok('the chapters', all(p.chapter(n)[:200] in orders for n in ('offers', 'proposal'))); ok('nothing is there to change', ('already' in words, orders.endswith(p.CHANGE)), (False, False)); ok('asked once', len(asked), 1); ok('nothing old', old(), [])
    answers[:] = [lambda w: TEXT.replace('₹2.4 lakh', '₹3 lakh')]; t = p.proposal(think, A, '', 'the ads are 3 lakh'); orders, words = asked[-1]; ok('a wish for the one that is there', (orders.endswith(p.CHANGE), words.count('# The vitamin C serum'), 'No call was written down' in words, '₹3 lakh' in there()), (True, 1, True, True)); ok('the older one is kept', (len(old()), '₹2.4 lakh' in open(c.folder(A) + 'Old/' + old()[0], encoding='utf-8').read()), (1, True)); ok('with its time', bool(re.fullmatch(r'Proposal, \d{4}-\d\d-\d\d \d\d\.\d\d\.txt', old()[0])))
    for i in range(3): p.proposal(think, A, 'them: hello')
    ok('nothing is ever lost', len(old()), 4); ok('and Old is no paper for Claude', words.count('Old/'), 0)
    before = there()
    for what, a in {'no document': ['I am sorry, I cannot do that.'] * 2, 'no next step': [TEXT.split('## Next step')[0]] * 2, 'nothing': ['', ''], 'None': [None, None]}.items(): asked.clear(); answers[:] = a; ok(f'{what}: nothing is written', (p.proposal(think, A), there() == before, len(old()), len(asked)), ('', True, 4, 2))
    asked.clear(); answers[:] = ['## What you get\nno title', TEXT]; ok('asked again, then it is right', (p.proposal(think, A)[:9], len(asked), 'You wrote this:' in asked[1][1], 'begin with a line "# TITLE"' in asked[1][1]), ('# The vit', 2, True, True)); now = there()
    def away(orders, words): raise OSError('no net')
    try: p.proposal(away, A); ok('Claude is not there', False)
    except OSError: ok('Claude is not there: all as it was', there(), now)
    ok('a client nobody knows', (p.proposal(think, 'Nobody Known'), p.pdf('Nobody Known'), p.proposal(think, ''), sorted(os.listdir(c.CLIENTS))), ('', '', '', [A, B])); ok('no half file', [n for n in os.listdir(c.folder(A)) if n.endswith('.new')], [])


def faults():
    ok('nothing to say', p.faults(TEXT), [])
    wrong = TEXT.replace('Mon 11 January', 'Tue 11 January').replace('Mon 18 January | The', 'Sun 17 January | The'); ok('days', p.faults(wrong), ['"Tue 11 January" is a Monday', 'nobody works on "Sun 17 January"']); ok('a Sunday that they named', p.faults(wrong, 'me: then we meet on Sunday'), ['"Tue 11 January" is a Monday'])
    ok('today is no mistake', p.faults(TEXT.replace('Mon 11 January | You', 'Sun 27 December | You')), []); ok('the wrong order, and long ago', p.faults(TEXT.replace('Mon 11 January | You', '30 June 2026 | You').replace('Mon 18 January | The', 'Thu 11 June 2026 | The')), ['"30 June 2026" is over already', '"Thu 11 June 2026" is over already', 'the days in the plan do not follow each other']); ok('words nobody uses', p.faults(TEXT + ' A seamless pipeline.'), ['"seamless" is a word that they do not use', '"pipeline" is a word that they do not use']); ok('it is their word', p.faults(TEXT + ' Your sales pipeline.', 'them: my pipeline is empty'), [])
    ok('too long', len(p.faults(TEXT + ' word' * 700)), 1); fresh(wrong, wrong); t = p.proposal(think, A); ok('asked once more, then the date counts', (len(asked), 'Mon 11 January' in t, 'Tue 11' in t, 'is a Monday' in asked[1][1]), (2, True, False, True)); ok('right', p.right('Tuesday, 11 January and Tue 12 January'), 'Monday, 11 January and Tue 12 January')
    fresh(TEXT.replace('You stop. You', '**You stop** — you').replace('up to 20 s', '16–20 s')); t = p.proposal(think, A); ok('no signs of a machine', ('You stop, you have paid' in t, '16–20 s' in t, '**' in t), (True, True, False))
    own = TEXT.replace('You stop. You', '**You stop** — you').replace('Mon 11 January', 'Tue 11 January'); fresh(lambda w: own.replace('₹2.4', '₹3')); c.write(c.folder(A) + p.FILE, own); t = p.proposal(think, A, '', 'three lakh'); ok('what its owner wrote like that stays', ('**You stop** — you' in t, 'Tue 11 January' in t, '₹3 lakh' in t, len(asked)), (True, True, True, 1))


def looks():
    fresh(); evil = TEXT.replace('One order costs', '<script>alert(1)</script> <img src=x onerror=y> & "quoted" it\'s').replace('# The vitamin', '# <b>The</b> vitamin'); h = p.page(evil)
    ok('all is escaped', ('<script' in h, '<img' in h, '&lt;script&gt;' in h, '&lt;b&gt;The' in h, '&amp;' in h), (False, False, True, True, True)); ok('nothing is loaded from anywhere', (re.findall(r'(?:src|url)\s*[=(]\s*["\']?http', h), "default-src 'none'" in h), ([], True)); ok('an address can be clicked', '<a href="https://www.example.com/film">www.example.com/film</a>.' in h)
    ok('an open price: the number big, the remark small', p.cost('[₹3,80,000, not confirmed yet] plus GST'), '<mark>[₹3,80,000]</mark><small><mark>[not confirmed yet]</mark> plus GST</small>'); ok('any other gap stays whole', p.cost('[price of a third round, in lakh]'), '<mark>[price of a third round, in lakh]</mark>'); ok('a day does not break', 'Mon\u00a011\u00a0January' in h); ok('a part may go on on the next page', ('class="flow"' in p.page(TEXT), 'class="flow"' in p.page(TEXT, 0, True, True)), (False, True))
    ok('what is missing is marked', (h.count('<mark>[price]</mark>'), h.count('<mark>')), (2, 3)); ok('one size is recommended', h.count('<small>Recommended</small>'), 1); ok('the number is big, what belongs to it small', '₹2.4\u00a0lakh<small>plus GST</small>' in h); ok('quotes of a printer', '“Every letter on the label has to be right”' in h); ok('the name, for there is no logo', '<b>Banyan &quot;Street&quot; Films</b>' in h); ok('at the bottom', 'Banyan\\20 \\22 Street\\22 \\20 Films' in h and 'Arjun' in h)
    plain = lambda s: re.sub(r'[\W_]+', ' ', re.sub(r'<.*?>', ' ', s)); body = plain(html.unescape(re.sub(r'<style>.*?</style>', '', p.page(TEXT), flags=re.S))).split(); ok('no word gets lost', [w for w in plain(TEXT).split() if w.lower() not in [b.lower() for b in body]], [])
    c.write(c.STUDIO + 'Logo.svg', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 3"><rect width="9" height="3"/></svg>'); ok('the logo', ('src="data:image/svg+xml;base64,' in p.page(TEXT), '<b>Banyan' in p.page(TEXT)), (True, False)); shutil.rmtree(c.STUDIO); ok('without any papers', 'vitamin C serum' in p.page(TEXT)); ok('odd letters', 'शिव' in p.page('# शिव की कथा 🎬: नौ दिन\nFor X | Y\nnice'))


def files():
    fresh(); some = p.BROWSERS; where = c.folder(A); ok('nothing to print', p.pdf(A), ''); c.write(where + p.FILE, TEXT)
    p.BROWSERS = []; h = p.pdf(A); ok('without a browser it is a page', (os.path.basename(h), '<footer>' in open(h, encoding='utf-8').read()), ('Proposal, The vitamin C serum, three fresh ads before 10 March.html', True)); t = os.path.getmtime(h); ok('not made twice', (p.pdf(A), os.path.getmtime(h)), (h, t)); ok('and not in Old', old(), [])
    slow, wild = T + 'slow', T + 'wild'
    for path, does in {slow: f'echo $$ > {T}pid; sleep 60 & echo $! >> {T}pid; wait', wild: 'for a in "$@"; do case "$a" in --print-to-pdf=*) echo "no pdf at all" > "${a#*=}";; esac; done'}.items():
        with open(path, 'w') as f: f.write(f'#!/bin/sh\n{does}\n')
        os.chmod(path, 0o700)
    p.BROWSERS = [slow]
    for most in (.6, 4):     # on a busy Mac a new program takes a while to start
        began = time.time(); r = p.printed('x', most)
        if os.path.exists(T + 'pid'): break
    ok('a browser that hangs', r, b''); ok('is ended in time', time.time() - began < most + 2); time.sleep(.1)
    def lives(n):
        try: os.kill(int(n), 0); return True
        except OSError: return False
    ok('with its helpers', [n for n in open(T + 'pid').read().split() if lives(n)], []); p.BROWSERS = [wild]; ok('one that writes nonsense', p.printed('x', 2), b''); ok('nothing is left behind', glob.glob(T + 'proposal-*'), []); p.BROWSERS = some
    c.write(where + p.FILE, TEXT.replace('three fresh ads', 'four: fresh/ads "now"')); p.BROWSERS = []; n = p.pdf(A); ok('changed by hand: a new one, the older in Old', (os.path.basename(n), len(glob.glob(where + 'Proposal, *')), [x[-5:] for x in old()]), ('Proposal, The vitamin C serum, four, fresh ads now before 10 March.html', 1, ['.html'])); p.BROWSERS = some
    if not p.browser(): return
    c.write(where + p.FILE, there() * 1); began = time.time(); f = p.pdf(A); took = time.time() - began; raw = open(f, 'rb').read(); ok('a real one', (f.endswith('.pdf'), raw[:5], raw.rstrip()[-5:], p.pages(raw)), (True, b'%PDF-', b'%%EOF', 2)); ok('fast enough', took < 10); ok('the page went into Old', len(old()), 2); ok('no profile is left', glob.glob(T + 'proposal-*'), []); began = time.time(); ok('and then it is there', (p.pdf(A), time.time() - began < .2), (f, True))


began = time.time()
def newyear():
    """In January a day of December without its year is the one that has just been."""
    was = p.today; p.today = lambda: datetime.date(2027, 1, 5)
    ok('last week', [d for _, _, d in p.dates('Mon 28 December, Fri 15 January, 29 February')], [datetime.date(2026, 12, 28), datetime.date(2027, 1, 15), datetime.date(2028, 2, 29)][:2]); ok('a right weekday stays', p.right('We spoke on Mon 28 December'), 'We spoke on Mon 28 December'); p.today = was


try:
    for test in (newyear, days, reading, writing, faults, looks, files): test()
finally: shutil.rmtree(T, ignore_errors=True)
print(f'{good} right, {len(bad)} wrong, {time.time() - began:.1f} s'); sys.exit(bool(bad))
