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
Do | Send the sum today | not the deck.
Nonsense | this has no place here
Careful | %s
If | Silent until Wednesday 30 December: ring her at eleven.

Leave out: 1
## 28 Dec 2026, 11:30 | WhatsApp | open
Hi Meera, you asked what it costs.
One film is 1,80,000 plus GST.
- ready on 8 February
Is that inside what you planned?""" % ('word ' * 60)
got = []
def claude(text): return lambda orders, words: got.append((orders, words)) or text
def ask(name, q, text=ANSWER, **more): got.clear(); return a.advise(claude(text), name, q, now=NOW, **more)

# the chapters
for q, want in {'She ignored my last message, what should I send?': ('silence', 'follow-up'), 'He is not replying to me': ('silence', 'follow-up'), "she didn't answer": ('silence', 'follow-up'), 'he doesnt reply': ('silence', 'follow-up'), 'she has not seen it, no answer': ('silence', 'follow-up'), 'they are ghosting me': ('silence', 'follow-up'), 'How do I prepare for the call?': ('call', 'clients'), 'Which questions should we ask them?': ('call', 'clients'), 'how should I start': ('call', 'clients'),
                'Can I send this proposal?': ('proposal', 'offers'), 'How should it look so that it is professional': ('proposal', 'offers'), 'Can I send that pitch deck?': ('offers', 'proposal'), 'should I make a free moodboard': ('offers', 'proposal'), 'he says it is too expensive': ('pricing', 'doubts'), 'he wants a discount': ('pricing', 'doubts'), 'her boss says no': ('doubts', 'people'), 'what now': a.USUAL}.items():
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
t5, s5 = ask('', 'whom should I write to today?', '# Tattva Gym first\nDo | Tattva Gym: the deck he asked for\nDo | Blue Lotus Skin: nothing before Monday'); ok('all of them', (all(n in got[0][1] for n in (A, B)), s5, t5.count('- Do | ')), (True, None, 2)); ask('', 'how should a proposal look?'); ok('not for a general one', 'Rohan asked for the deck' in got[0][1], False)
t6, s6 = ask(B, 'which questions do I ask?', '# Seven questions\nWhy | He wants a price.\n' + '\n'.join(f'Ask | “Number {i}?”' for i in range(1, 8)) + '\n\n## 28 Dec 2026, 16:00 | WhatsApp | open\nHi Rohan, tomorrow at four?'); ok('all questions stand before the message', (t6.count('- Ask | '), t6.index('Number 7') < t6.index('Hi Rohan')), (7, True))
t7, s7 = ask(B, 'what do I send', '# Send this\nWhy | He waits.\n\n## 28 Dec 2026, 12:00 | E-mail | open\nSubject: Your [month] film\nHi Rohan, it is [price].'); ok('what is missing is said', t7.split('\n')[-1], '- Still missing | [month], [price]'); ok('the subject', 'Subject: Your [month] film' in t7)
ok('no answer', ask(B, 'what do I send', ''), ('', None)); ok('no question', ask(B, '  '), ('', None)); ok('only talk', ask(B, 'what', 'I think you should wait.')[1], None)
# papers and the screen
p = T + 'Deck.txt'; c.write(p, 'Prices from 90,000. Sixteen pieces for free, and nothing about the day on which it is finished.\n'); ask(B, 'can I send this', files=(p,), seen='Something else'); ok('the paper', ('"Deck.txt"' in got[0][1], 'Sixteen pieces' in got[0][1], 'Something else' in got[0][1]), (True, True, False)); ask(B, 'can I send this', seen='Quotation: 90,000'); ok('the screen', 'Quotation: 90,000' in got[0][1])
q = T + 'Deck.png'; open(q, 'wb').write(b'x' * 3000000); ok('only pictures', (a.paper(q).startswith('The file that the question is about: "Deck.png", 3.0 MB'), 'No words could be read' in a.paper(q)), (True, True)); ok('a file that is gone', a.paper(T + 'gone.pdf'), '')

# in Jarvis
shown, signs, asked = [], [], []; j.draw = lambda m: shown.append(m); j.pill = lambda *x: signs.append(x)
def fresh(text=ANSWER, seen='', on=False, sees=True):
    me = types.SimpleNamespace(call=types.SimpleNamespace(on=on, file='', recent=lambda: False, text=lambda n: ''), desk=types.SimpleNamespace(by=lambda x: '', name=''), pens={}, lies=None, files={}, sales=None, hold=0, mind=types.SimpleNamespace(once=lambda o, w: asked.append((o, w)) or time.sleep(.05) or text), eyes=types.SimpleNamespace(now={}, allowed=sees, text=lambda: seen), others_hear=lambda: False, telling=-999, owner=['x'])
    for n in ('advises', 'lay', 'lying', 'folder_line'): setattr(me, n, types.MethodType(getattr(j.Jarvis, n), me))
    shown.clear(); signs.clear(); asked.clear(); return me
me = fresh(seen='App: Preview. Quotation'); job = {}; me.folder_line(f'{B} | advise: Can I send this deck? Is it really helpful?', 'can I send this deck to him, is it really helpful', job); ok('it thinks in the background', (list(me.pens), bool(shown), signs[0][:2]), ([B], False, ('think', f'Thinking about {B} 🤝')))
ok('and comes', wait(lambda: shown)); ok('on the card', (shown[-1]['title'], shown[-1]['text'].split('\n')[0]), (B, '# No. First the price she asked for.')); ok('the question goes along', 'Can I send this deck? Is it really helpful?' in asked[0][1]); ok('and what is on the screen', 'App: Preview. Quotation' in asked[0][1]); ok('nobody thinks any more', wait(lambda: not me.pens))
t = me.lying('send it'); ok('"send it" has something to be about', ('Hi Meera, you asked what it costs.' in t, f'client {B} | message sent' in t, f'client {B} | advise: ' in t, '- Why | She asked twice' in t), (True,) * 4)
me = fresh(seen='secret'); me.folder_line(f'{B} | advise: she ignored me, what now', 'she ignored me', {}); wait(lambda: shown); ok('the screen only when it can be about it', 'secret' in asked[0][1], False)
me = fresh(seen='secret', sees=False); me.folder_line(f'{B} | advise: is this deck good', 'is this good', {}); wait(lambda: shown); ok('closed eyes stay closed', 'secret' in asked[0][1], False)
me = fresh(on=True); me.folder_line(f'{B} | advise: what now', 'what now', {}); wait(lambda: not me.pens); ok('nothing over a call', shown, []); ok('nothing to talk about in it', me.lying('send it'), '')
me = fresh(''); me.folder_line(f'{B} | advise: what now', 'what now', {}); wait(lambda: not me.pens); ok('no answer is said', (shown, signs[-1][:2]), ([], ('no', 'I lost that thought'))); me.pens[B] = 'advice'
try: me.folder_line(f'{B} | advise: and now', 'and now', {}); ok('two at once', False)
except j.d.Trouble: ok('two at once', True)
me = fresh(); me.advises('', 'how should a deck look?'); wait(lambda: shown); ok('about nobody', (shown[-1]['title'], me.lies['known'], 'message sent' in me.lying('send it')), ('My advice', False, False))
for w in ('advise', 'advice', 'Advise'): me = fresh(); me.folder_line(f'Nila Resorts | {w}: can I send it', 'can I send it', {}); ok(f'"{w}" for somebody unknown', wait(lambda: shown) and shown[-1]['title'], 'Nila Resorts')
ok('Claude knows both lines', ('client NAME | advise: QUESTION' in mind.ORDERS, '\nadvise: QUESTION' in mind.ORDERS, 'advise' in j.VERBS), (True, True, True))
print(f'{good} right, {len(bad)} wrong', flush=True); os._exit(bool(bad))
