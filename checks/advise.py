#!/usr/bin/python3 -B
"""The sales adviser: the right chapters for a question, what Claude gets to see, the card, and the message that belongs to it. Silent: made-up clients in a folder of their own, a pretended Claude, nothing on the screen, nothing is sent. checks/advise.py"""
import datetime, os, re, sys, tempfile, time, types
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); T = tempfile.mkdtemp(prefix='advise-') + '/'
os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=T + 'Jarvis/'); sys.path.insert(0, W); sys.dont_write_bytecode = True
import jarvis as j, advise as a, clients as c, follow as f, mind
assert c.ROOT.startswith(T), 'these would be the real folders'
D, good, bad = datetime.datetime, 0, []; NOW = D(2026, 12, 28, 11, 20)     # a Monday
def ok(what, is_, want=True):
    global good
    if is_ == want: good += 1
    else: bad.append(what); print(f'WRONG  {what}: {is_!r}, not {want!r}')
def wait(what, most=12):
    end = time.time() + most
    while time.time() < end and not what(): time.sleep(.02)
    return bool(what())
A, B = 'Blue Lotus Skin', 'Tattva Gym'; c.begin(); os.makedirs(c.STUDIO, exist_ok=True)
for n in (A, B): c.make(n)
c.add(A, 'Meera Shah is the founder. Her partner decides about money.'); c.add(B, 'Rohan asked for the deck')
c.write(c.folder(A) + c.AFTER, 'My own note\n\n## 23 Dec 2026, 11:00 | WhatsApp | sent 23 Dec 2026, 11:02\nHi Meera, is the label final?\n\n## 30 Dec 2026, 10:00 | WhatsApp | open\nHi Meera, one more idea.\n\n## 5 Jan 2027, 10:00 | WhatsApp | open\nHi Meera, shall I close this?\n')
c.write(c.STUDIO + 'Packages.txt', 'One film: 1,80,000 plus GST\n'); c.write(c.STUDIO + c.SHELF, 'Studio deck, 38 MB: no price in it. Never to Nalanda Motors\n')
ANSWER = """# No. First the price she asked for.
Why | She asked twice, and **nobody** told her.
Nonsense | this has no place here

Leave out: 1
## 28 Dec 2026, 11:30 | WhatsApp | open
Hi Meera, you asked what it costs.
One film is 1,80,000 plus GST.
- ready on 8 February
Is that inside what you planned?
---
Do | Send the sum today | not the deck.
Careful | %s
If | Silent until Wednesday 30 December: ring her at eleven.""" % ('word ' * 60)
got = []
def claude(text): return lambda orders, words: got.append((orders, words)) or text
def ask(name, q, text=ANSWER, **more): got.clear(); return a.advise(claude(text), name, q, now=NOW, **more)

# the answer, taken apart
head, top, block, below = a.read(ANSWER); ok('the parts', (head, len(top), block.split('\n')[0], block.split('\n')[-1], [r[0] for r in below]), ('No. First the price she asked for.', 1, '## 28 Dec 2026, 11:30 | WhatsApp | open', 'Is that inside what you planned?', ['Do', 'Careful', 'If']))
for what, end in {'no dashes': '\nCareful | nothing for free', 'stars': '\n***\nCareful | nothing for free', 'an empty line': '\n\nCareful | nothing for free', 'bold': '\n**Careful** | nothing for free', 'a colon': '\nCareful: nothing for free', 'bold with a colon': '\n**Careful:** nothing for free'}.items():
    h, u, b, w = a.read('# Yes\nWhy | good\n## 28 Dec 2026, 11:30 | WhatsApp | open\nHi Meera, here it is.' + end); ok(f'no row gets into the message: {what}', (b.split('\n')[1:], w), (['Hi Meera, here it is.'], [('Careful', 'nothing for free')]) if what != 'an empty line' else (['Hi Meera, here it is.'], [('Careful', 'nothing for free')]))
ok('rows above the message stay above it', a.card(*[a.read('# Yes\nWhy | good\nDo | this\n## 28 Dec 2026, 11:30 | WhatsApp | open\nHi.')[i] for i in (0, 1)], ['WhatsApp', 'Hi.']), '# Yes\n- Why | good\n- Do | this\n---\nWhatsApp\nHi.'); ok('a price table in a message is no row', a.read('# Yes\nWhy | good\n## 28 Dec 2026, 11:30 | E-mail | open\nSubject: Two prices\nOne film | 1,80,000\nFour | 1,80,000')[2].count('|'), 4)
# the card while it is written: it only ever grows, and its end is the same as the finished one without the hour
seen, last = [a.growing(ANSWER[:n]) for n in range(1, len(ANSWER) + 1)], ''
for s in seen:
    if s != last and last and not s.startswith(last.rstrip()) and len(s) < len(last): ok('it never gets shorter', s, last); break
    last = s
first = next(i for i, s in enumerate(seen) if s); ok('the decision comes as soon as it is written', seen[first], '# No. First the price she asked for.'); ok('nothing before that', any(seen[:first]), False); ok('no half row', any(s.split('\n')[-1] in ('- Why | She asked', '- Why | ') for s in seen), False); ok('the message grows word by word', any(s.endswith('Hi Meera, you asked') for s in seen)); ok('no sign of a machine in it', [s for s in seen if '##' in s or 'Leave out' in s or '| open' in s], [])
ok('and ends as the whole', seen[-1].split('\n')[:3] + seen[-1].split('\n')[4:9], ['# No. First the price she asked for.', '- Why | She asked twice, and nobody told her.', '---', 'Hi Meera, you asked what it costs.', 'One film is 1,80,000 plus GST.', '- ready on 8 February', 'Is that inside what you planned?', '---'])

# the chapters
for q, want in {'She ignored my last message, what should I send?': ('silence', 'follow-up'), 'He is not replying to me': ('silence', 'follow-up'), "she didn't answer": ('silence', 'follow-up'), 'he doesnt reply': ('silence', 'follow-up'), 'she has not seen it, no answer': ('silence', 'follow-up'), 'they are ghosting me': ('silence', 'follow-up'), 'How do I prepare for the call?': ('call', 'clients'), 'Which questions should we ask them?': ('call', 'clients'), 'how should I start': ('call', 'clients'),
                'Can I send this proposal?': ('proposal', 'offers'), 'How should it look so that it is professional': ('proposal', 'offers'), 'Can I send that pitch deck?': ('offers', 'proposal'), 'should I make a free moodboard': ('offers', 'proposal'), 'he says it is too expensive': ('pricing', 'doubts'), 'he wants a discount': ('pricing', 'doubts'), 'her boss says no': ('doubts', 'people'), 'what should I reply to him?': ('doubts', 'people'), 'What does she mean?': ('doubts', 'people'), 'Can I invoice him now?': ('proposal', 'pricing'), 'he has not paid': ('proposal', 'pricing'), 'is this lead real or not': ('clients', 'silence'), 'Should I send the document or the PDF version?': ('proposal', 'offers'), 'How do I build a sales system?': ('system', 'clients'), 'how do I get more clients': ('system', 'clients'), 'should I use a CRM': ('system', 'clients'), 'what now': a.USUAL}.items():
    got_ = a.topics(q); ok(f'chapters for "{q}"', (got_[:2], set(want) <= set(got_)), (a.ALWAYS, True)); ok(f'not too many for "{q}"', len(got_) <= 6 and len(set(got_)) == len(got_))
ok('every chapter exists', [x for x in {x for _, s in a.TOPICS for x in s} | set(a.USUAL + a.ALWAYS) if not os.path.exists(f'{W}/sales/{x}.md')], [])
for q, want in {'can I send this deck': True, 'is the proposal good': True, 'how do I look': True, 'whom do I call today': False, 'she ignored me': False}.items(): ok(f'about the screen: "{q}"', bool(a.SHOWN.search(q)), want)

# what Claude sees
text, step = ask(A, 'She ignored my last message. What should I send?'); orders, words = got[0]
ok('nothing is left open in the orders', re.findall(r'\{(?:rules|library)\}', orders), []); ok('the handbook goes along', all(x in orders for x in ('# The way', '# Silence', '# Before anything goes out') if x in c.library('path', 'sending', 'silence'))); ok('the chapters are there', len(c.library(*a.topics('she ignored me'))) > 8000)
ok('the facts', 'Her partner decides' in words); ok('the price of the studio', '1,80,000' in words); ok('what there is to send', 'Studio deck, 38 MB' in words); ok('the question stands last', words.rstrip().split('\n')[-1], 'THE QUESTION of the founder: She ignored my last message. What should I send?')
ok('who is silent, and for how long', re.search(r'The last message went out on Wednesday, 23 Dec 2026.*Since then (\d) working days', words)[1], '2'); ok('today', '28 Dec' in words)
ok('the list is for nobody else', (a.shelf() in c.studio(), 'Nalanda' in c.text(A), any(p.endswith(c.SHELF) for p in map(str, c.files(c.STUDIO)))), (False, False, False))

# the card
rows = text.split('\n'); ok('the decision stands first', rows[0], '# No. First the price she asked for.'); ok('then the reason', rows[1], '- Why | She asked twice, and nobody told her.'); ok('then the message', rows[2:4], ['---', 'WhatsApp, Mon 28 Dec, 11:30']); ok('word for word', rows[4:8], ['Hi Meera, you asked what it costs.', 'One film is 1,80,000 plus GST.', '- ready on 8 February', 'Is that inside what you planned?'])
ok('the other rows below it', [r.split(' | ')[0] for r in rows[9:]], ['- Do', '- Careful', '- If']); ok('no second line in a row', rows[9], '- Do | Send the sum today , not the deck.'); ok('no endless row', max(map(len, rows)) <= a.WORDS + 14); ok('nothing that has no place', 'Nonsense' in text, False)
# the message
some = f.steps(A, NOW); ok('it is the next one, the unfit one is gone', [(f.stamp(s.day), s.state) for s in some], [('23 Dec 2026, 11:00', 'sent'), ('28 Dec 2026, 11:30', 'open'), ('30 Dec 2026, 10:00', 'left out'), ('5 Jan 2027, 10:00', 'open')]); ok('the same as on the card', step.text.split('\n')[0], 'Hi Meera, you asked what it costs.'); ok('their note stays', 'My own note' in c.lines(c.folder(A) + c.AFTER)[0])
f.mark(A, some.index(step) if step in some else 1, 'sent', NOW); t2, s2 = ask(A, 'shall I write again today?', ANSWER.replace('Leave out: 1\n', '')); ok('never two on one day', s2.day.date() > NOW.date())
c.write(c.folder(A) + c.AFTER, '## 28 Dec 2026, 10:00 | WhatsApp | sent 28 Dec 2026, 10:01\nHi Meera, here it is.\n\n## 4 Jan 2027, 10:00 | WhatsApp | open\nHi Meera, one more idea.\n'); t3, s3 = ask(A, 'what do I send', '# Wait until Monday\nWhy | She has it since this morning.\nUse: 1'); ok('the planned one is right', (s3.text, len(f.steps(A, NOW)), 'one more idea' in t3), ('Hi Meera, one more idea.', 2, True))
t4, s4 = ask('Nila Resorts', 'can I send a proposal', ANSWER); ok('nobody known: only on the card', (bool(s4), c.known('Nila Resorts'), 'There is no folder of this name' in got[0][1]), (True, '', True)); ok('and the hour is a good one', s4.day, D(2026, 12, 28, 11, 30))
t5, s5 = ask('', 'whom should I write to today?', '# Tattva Gym first\nDo | Tattva Gym: the deck he asked for\nDo | Blue Lotus Skin: nothing before Monday'); ok('all of them', (all(n in got[0][1] for n in (A, B)), s5, t5.count('- Do | ')), (True, None, 2)); ok('how old each note is', bool(re.search(r'last notes: \d{1,2} \w{3} 20\d\d: ', got[0][1]))); ask('', 'how should a proposal look?'); ok('not for a general one', 'Rohan asked for the deck' in got[0][1], False)
t6, s6 = ask(B, 'which questions do I ask?', '# Seven questions\nWhy | He wants a price.\n' + '\n'.join(f'Ask | “Number {i}?”' for i in range(1, 8)) + '\n\n## 28 Dec 2026, 16:00 | WhatsApp | open\nHi Rohan, tomorrow at four?'); ok('all questions stand before the message', (t6.count('- Ask | '), t6.index('Number 7') < t6.index('Hi Rohan')), (7, True))
t7, s7 = ask(B, 'what do I send', '# Send this\nWhy | He waits.\n\n## 28 Dec 2026, 12:00 | E-mail | open\nSubject: Your [month] film\nHi Rohan, it is [price].'); ok('what is missing is said', t7.split('\n')[-1], '- Still missing | [month], [price]'); ok('the subject', 'Subject: Your [month] film' in t7)
ok('no answer', ask(B, 'what do I send', ''), ('', None)); ok('no question', ask(B, '  '), ('', None)); ok('only talk', ask(B, 'what', 'I think you should wait.')[1], None)
# papers and the screen
p = T + 'Deck.txt'; c.write(p, 'Prices from 90,000. Sixteen pieces for free, and nothing about the day on which it is finished.\n'); ask(B, 'can I send this', files=(p,), seen='Something else'); ok('the paper', ('"Deck.txt"' in got[0][1], 'Sixteen pieces' in got[0][1], 'Something else' in got[0][1]), (True, True, False)); ask(B, 'can I send this', seen='Quotation: 90,000'); ok('the screen', 'Quotation: 90,000' in got[0][1])
q = T + 'Deck.png'; open(q, 'wb').write(b'x' * 3000000); ok('only pictures', (a.paper(q).startswith('The file that the question is about: "Deck.png", 3.0 MB'), 'No words could be read' in a.paper(q)), (True, True)); ok('a file that is gone', a.paper(T + 'gone.pdf'), '')

# in Jarvis
shown, signs, asked = [], [], []
def draw(m): shown.append(m); j.front.what = m if m['a'] == 'card' else None
j.draw = draw; done = lambda: shown and not shown[-1].get('more'); j.pill = lambda *x: signs.append(x)
def writes(text):
    def once(orders, words, told=None):
        asked.append((orders, words))
        for n in range(20, len(text), 40) if told and text else (): told(text[:n]); time.sleep(.012)
        time.sleep(.05); return text
    return once
def fresh(text=ANSWER, seen='', on=False, sees=True):
    j.front.what, j.front.put_away = None, -99
    me = types.SimpleNamespace(call=types.SimpleNamespace(on=on, file='', recent=lambda: False, text=lambda n: ''), desk=types.SimpleNamespace(by=lambda x: '', name=''), pens={}, lies=None, files={}, sales=None, hold=0, mind=types.SimpleNamespace(once=writes(text)), eyes=types.SimpleNamespace(now={}, allowed=sees, text=lambda: seen), others_hear=lambda: False, telling=-999, owner=['x'])
    for n in ('advises', 'lay', 'lying', 'folder_line'): setattr(me, n, types.MethodType(getattr(j.Jarvis, n), me))
    shown.clear(); signs.clear(); asked.clear(); return me
me = fresh(seen='App: Preview. Quotation'); job = {}; me.folder_line(f'{B} | advise: Can I send this deck? Is it really helpful?', 'can I send this deck to him, is it really helpful', job); ok('it thinks in the background', (list(me.pens), bool(shown), signs[0][:2]), ([B], False, ('think', f'Thinking about {B} 🤝')))
ok('and comes', wait(done)); ok('on the card', (shown[-1]['title'], shown[-1]['text'].split('\n')[0]), (B, '# No. First the price she asked for.')); ok('it grew before', len(shown) > 1 and all(m.get('more') for m in shown[:-1]) and shown[0]['title'] == B); ok('the question goes along', 'Can I send this deck? Is it really helpful?' in asked[0][1]); ok('and what is on the screen', 'App: Preview. Quotation' in asked[0][1]); ok('nobody thinks any more', wait(lambda: not me.pens))
t = me.lying('send it'); ok('"send it" has something to be about', ('Hi Meera, you asked what it costs.' in t, f'client {B} | message sent' in t, f'client {B} | advise: ' in t, '- Why | She asked twice' in t), (True,) * 4)
me = fresh(seen='secret'); me.folder_line(f'{B} | advise: she ignored me, what now', 'she ignored me', {}); wait(done); ok('the screen only when it can be about it', 'secret' in asked[0][1], False)
me = fresh(seen='secret', sees=False); me.folder_line(f'{B} | advise: is this deck good', 'is this good', {}); wait(done); ok('closed eyes stay closed', 'secret' in asked[0][1], False)
me = fresh(on=True); me.folder_line(f'{B} | advise: what now', 'what now', {}); wait(lambda: not me.pens); ok('nothing over a call', shown, []); ok('nothing to talk about in it', me.lying('send it'), '')
me = fresh(); me.folder_line(f'{B} | advise: what now', 'what now', {}); wait(lambda: shown); j.front.put_away = j.clock(); n = len(shown); wait(lambda: me.lies); time.sleep(.05); ok('closed while it was written: it stays closed, and can still be sent', (len(shown) <= n + 1, all(m.get('more') for m in shown), 'you asked what it costs' in me.lying('send it')), (True, True, True))
me = fresh(); other = {'a': 'card', 'title': 'Something else', 'text': 'x'}; j.front.what = None; me.folder_line(f'{B} | advise: what now', 'what now', {}); j.front.what = other; wait(done); ok('it does not grow over another card', len(shown), 1)
me = fresh(ANSWER[:200]); once = me.mind.once
def breaks(o, w, told=None): once(o, w, told); raise OSError('gone')
me.mind.once = breaks; me.folder_line(f'{B} | advise: what now', 'what now', {}); wait(lambda: not me.pens); ok('no half answer is left', (shown[-1], signs[-1][:2]), ({'a': 'clear', 'what': 'card'}, ('no', 'I lost that thought')))
me = fresh(''); me.folder_line(f'{B} | advise: what now', 'what now', {}); wait(lambda: not me.pens); ok('no answer is said', (shown, signs[-1][:2]), ([], ('no', 'I lost that thought'))); me.pens[B] = 'advice'
try: me.folder_line(f'{B} | advise: and now', 'and now', {}); ok('two at once', False)
except j.d.Trouble: ok('two at once', True)
me = fresh(); me.advises('', 'how should a deck look?'); wait(done); ok('about nobody', (shown[-1]['title'], me.lies['known'], 'message sent' in me.lying('send it')), ('My advice', False, False))
for w in ('advise', 'advice', 'Advise'): me = fresh(); me.folder_line(f'Nila Resorts | {w}: can I send it', 'can I send it', {}); ok(f'"{w}" for somebody unknown', wait(done) and shown[-1]['title'], 'Nila Resorts')
ok('Claude knows both lines', ('client NAME | advise: QUESTION' in mind.ORDERS, '\nadvise: QUESTION' in mind.ORDERS, 'advise' in j.VERBS), (True, True, True))
# Claude's own program, pretended: letter by letter, and as a whole
P = T + 'claude.py'; c.write(P, """import json, sys, time
if 'stream-json' not in sys.argv: print(json.dumps({'type': 'result', 'result': 'whole', 'total_cost_usd': 1})); sys.exit()
w = sys.stdin.read(); say = lambda m: print(json.dumps(m), flush=True)
if 'break' in w: say({'type': 'stream_event', 'event': {'delta': {'type': 'text_delta', 'text': 'Hal'}}}); sys.exit(1)
print('no json'); say({'type': 'system'}); say({'type': 'stream_event', 'event': {'type': 'content_block_delta', 'delta': {'type': 'thinking_delta', 'thinking': 'hm'}}})
for x in ('Hel', 'lo ', 'नमस्ते'): say({'type': 'stream_event', 'event': {'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': x}}})
say({'type': 'result', 'result': 'no' if 'bad' in w else 'Hello नमस्ते', 'is_error': 'bad' in w, 'total_cost_usd': 2}); time.sleep(9)
"""); m = mind.Mind([sys.executable, P]); m.signed = True; heard = []; t0 = time.time(); ok('letter by letter', (m.once('o', 'w', heard.append), heard), ('Hello नमस्ते', ['Hel', 'Hello ', 'Hello नमस्ते'])); ok('it does not wait for the program to end', time.time() - t0 < 5); ok('as a whole', (m.once('o', 'w'), m.cost), ('whole', 3))
for w in ('break', 'bad'):
    try: m.once('o', w, heard.append); ok(f'an answer that is none: {w}', False)
    except OSError: ok(f'an answer that is none: {w}', True)
print(f'{good} right, {len(bad)} wrong', flush=True); os._exit(bool(bad))
