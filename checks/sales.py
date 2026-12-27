#!/usr/bin/python3 -B
"""Proposals, messages after a call and facts about the studio, the way Jarvis handles them. Silent: made-up clients in a folder of their own, a pretended Claude, nothing on the screen, nothing is sent. checks/sales.py"""
import os, sys, tempfile, threading, time, types
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); T = tempfile.mkdtemp(prefix='sales-') + '/'
os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=T + 'Jarvis/'); sys.path.insert(0, W); sys.dont_write_bytecode = True
import jarvis as j, clients as c, follow, papers, prices
assert c.ROOT.startswith(T), 'these would be the real folders'
good, bad = 0, []
def ok(what, is_, want=True):
    global good
    if is_ == want: good += 1
    else: bad.append(what); print(f'WRONG  {what}: {is_!r}, not {want!r}')
def wait(what, most=12):
    end = time.time() + most
    while time.time() < end and not what(): time.sleep(.02)
    return bool(what())

shown, signs, asked = [], [], []
j.draw = lambda m: shown.append(m); j.pill = lambda *a: signs.append(a); papers.pdf = lambda n: (open(c.folder(n) + 'Proposal, The serum film.pdf', 'w').write('x'), c.folder(n) + 'Proposal, The serum film.pdf')[1]
PROPOSAL = """# The serum film: ready before 10 March
For Meera Shah, Blue Lotus Skin | 27 December 2026
Three ads by 5 March for [price].
## What you told us
- An order costs 610 rupees now
## What you get
| | *Ad set | First look |
|---|---|---|
| Ads | 3 | no |
| Price | [price] | 75 thousand |
## The way there
Text.
## Next step
Say yes by Friday the 8th of January."""
PRICE = '''title: the serum film
currency: rupees
their money: unknown
size: The film
in it: one film of 45 seconds
seconds: 45
days: 9
people: 2
buy: music 6000
papers: no
price: 382000
why: it is a real film
size: First look
in it: 3 pictures
seconds: 5
days: 3
people: 2
buy: nothing
papers: no
price: 75000
why: they see their bottle first
recommend: The film
because: it is one strong film
others: nothing
worth: nothing
ask: What does one more order bring you?
say: You get the serum film. That is {The film} plus GST.
less: Then we begin with your bottle. That is {First look} plus GST.'''
WHY = '''mostly ours
ours | No day for the next step | nothing was fixed at the end
unsaid | They have not seen their own bottle move
## 29 Dec 2026, 10:00 | WhatsApp | open
Hi Meera, your bottle, ten seconds. Is the label right?'''
def claude(orders, words):
    asked.append((orders, words)); time.sleep(.05); o = orders[:260].lower()
    if 'find the price' in o: return PRICE
    if orders.startswith(prices.CHANGE[:60]): return 'The film | 400000'
    if orders[:200] == follow.orders(follow.WHY, '', 'silence', 'doubts')[:200] and follow.WHY[:80] != follow.FOLLOW[:80]: return WHY
    return PROPOSAL if 'proposal' in orders[:200].lower() else '## 28 Dec 2026, 10:00 | WhatsApp | open\nHi Meera, good talk. The bottle comes first.\n\n## 30 Dec 2026, 10:00 | E-mail | open\nSubject: Your bottle, from six sides\nHi Meera, one idea for your best ad.'
def fresh():
    call = types.SimpleNamespace(on=False, file='a', recent=lambda: True, text=lambda n: 'them: it is quite expensive'); front = types.SimpleNamespace(what=None); j.front = front
    me = types.SimpleNamespace(call=call, desk=types.SimpleNamespace(by=lambda f: 'Blue Lotus Skin'), pens={}, lies=None, files={}, mind=types.SimpleNamespace(once=claude), eyes=types.SimpleNamespace(now={}), hold=0, reminded=-999, told_due=set(), offer=[], asking=None, off=False, away=False,
        hand=types.SimpleNamespace(busy=lambda: False), others_hear=lambda: False, talking=lambda now: False, ways=lambda s: s, offered=0, with_claude=lambda *a: asked.append(a))
    for n in ('writes', 'lay', 'lays', 'lying', 'message', 'reminds'): setattr(me, n, types.MethodType(getattr(j.Jarvis, n), me))
    shown.clear(); signs.clear(); asked.clear(); return me

c.begin(); c.make('Blue Lotus Skin'); c.add('Blue Lotus Skin', 'Meera Shah is the founder')
me = fresh(); me.writes('offer', 'Blue Lotus Skin', 'the first look is 75 thousand'); ok('a second one waits', me.pens, {'Blue Lotus Skin': 'proposal'})
try: me.writes('offer', 'Blue Lotus Skin'); ok('two at once', False)
except j.d.Trouble: ok('two at once', True)
ok('it comes', wait(lambda: shown)); ok('the call goes along', 'quite expensive' in asked[0][1]); ok('and the wish', '75 thousand' in asked[0][1]); ok('the file has a number', [f['name'] for f in me.files.values()], ['Proposal, The serum film.pdf'])
ok('the card', shown[-1]['title'], 'Blue Lotus Skin'); ok('what is missing goes to Claude', 'price' in me.lying('send it') and 'F1' in me.lying('send it')); ok('nobody is asked any more', me.pens, {})
ok('the text is kept', c.lines(c.folder('Blue Lotus Skin') + c.OFFER)[0], '# The serum film: ready before 10 March'); ok('Claude knows it in the next call', 'serum film' in c.text('Blue Lotus Skin'))
me = fresh(); me.writes('after', 'Blue Lotus Skin'); ok('messages come', wait(lambda: shown)); ok('the next one lies there', me.lies['kind'], 'after'); t = me.lying('send it'); ok('with its words', 'The bottle comes first.' in t and 'message sent' in t)
me.message('Blue Lotus Skin', 'sent'); ok('it is noted', [s.state for s in follow.steps('Blue Lotus Skin')], ['sent', 'open']); me.lays('Blue Lotus Skin'); ok('then the next', me.lies['step'].way, 'E-mail')
try: me.writes('after', 'Nobody Known'); ok('a client nobody knows', False)
except j.d.Trouble: ok('a client nobody knows', True)
me.message('Blue Lotus Skin', 'stop'); ok('they answered', [s.state for s in follow.steps('Blue Lotus Skin') if s.state == 'open'], [])
# they wrote back, or they do not write any more
me = fresh(); me.writes('reply', 'Blue Lotus Skin', 'it is too expensive for us'); ok('the answer', me.pens, {'Blue Lotus Skin': 'answer'}); ok('comes', wait(lambda: shown)); ok('to their words', 'too expensive for us' in asked[0][1]); ok('and lies ready', (me.lies['kind'], 'The bottle comes first.' in me.lying('send it')), ('after', True))
try: fresh().writes('reply', 'Blue Lotus Skin'); ok('an answer to nothing', False)
except j.d.Trouble as e: ok('an answer to nothing', 'THEIR WORDS' in str(e))
me = fresh(); me.call.file = ''; me.writes('why', 'Blue Lotus Skin'); ok('why they are silent', wait(lambda: shown)); ok('on the card', shown[-1]['text'].split('\n')[0], '# Mostly ours'); ok('and the message to it lies ready', me.lies['kind'], 'after')
# a price that nobody has fixed
me = fresh(); me.writes('price', 'Blue Lotus Skin', 'only one film'); ok('a price', me.pens, {'Blue Lotus Skin': 'price'}); ok('it comes too', wait(lambda: shown)); ok('with the wish', 'only one film' in asked[0][1]); ok('only a suggestion', (prices.state('Blue Lotus Skin'), 'only a suggestion so far' in me.lying('yes')), ('suggested', True)); ok('Claude knows how to take it', 'client Blue Lotus Skin | price ok' in me.lying('yes'))
ok('a call must not name it', 'ONLY A SUGGESTION' in c.text('Blue Lotus Skin')); me = fresh(); me.writes('yes', 'Blue Lotus Skin', 'the film 4 lakh'); ok('the yes with a change', wait(lambda: shown)); ok('now it counts', (prices.state('Blue Lotus Skin'), [p[:8] for _, p, best in prices.sizes(prices.saved('Blue Lotus Skin')) if best]), ('confirmed', ['4,00,000'])); ok('and a call may name it', 'confirmed by the owner' in c.text('Blue Lotus Skin'))
c.write(c.folder('Blue Lotus Skin') + c.OFFER, '# The serum film: ready\nFor Meera Shah, Blue Lotus Skin | 27 December 2026\nOne film for [₹3.8 lakh, not confirmed yet].\n## Next step\nSay yes by Friday.\n'); me = fresh(); me.writes('yes', 'Blue Lotus Skin'); wait(lambda: shown); ok('the proposal takes the price that counts', [w for o, w in asked if 'take the confirmed prices' in w] != [])
me = fresh(); me.mind.once = lambda o, w: 'unclear'; me.writes('yes', 'Blue Lotus Skin', 'a bit less perhaps'); wait(lambda: not me.pens); ok('nobody is sure: nothing changes', (shown, [p[:8] for _, p, best in prices.sizes(prices.saved('Blue Lotus Skin')) if best], signs[-1][1]), ([], ['4,00,000'], 'Which size, and how much?'))
ok('costs, by voice', (prices.tell('a day is 12 thousand, tools 15000 a minute'), prices.costs()[0]['day'], '12000' in c.studio()), ({'day': 12000, 'tools': 15000}, 12000, False))
# the lines that Claude writes for all of this
def line(rest, said='write to the client'):
    me = fresh(); got = []; me.writes = lambda kind, name, wish='': got.append((kind, name, wish)) or 'began'; me.message = lambda who, what: got.append((what, who)) or 'noted'; me.advises = lambda name, q: got.append(('advise', name, q)) or 'began'; me.desk.name = ''; me.telling = -999; me.owner = [said]; me.told_of = ''; j.Jarvis.folder_line(me, rest, said, {}); return got
for rest, want in {'write proposal: the film is 5 lakh': ('offer', 'the film is 5 lakh'), 'write messages': ('after', ''), 'write message: shorter': ('after', 'shorter'), 'write price': ('price', ''), 'write price: only two films': ('price', 'only two films'), 'write answer: it is too much': ('reply', 'it is too much'), 'write reply: send me the work': ('reply', 'send me the work'), 'write why': ('why', ''), 'price ok': ('yes', ''), 'price ok: the film 3 lakh': ('yes', 'the film 3 lakh'), 'Price okay, the film 3 lakh': ('yes', 'the film 3 lakh')}.items(): ok(rest, line(f'Blue Lotus Skin | {rest}'), [(want[0], 'Blue Lotus Skin', want[1])])
for rest, said, want in (('Blue Lotus Skin | advise: Can I send this deck?', 'can I send this', 'Can I send this deck?'), ('Blue Lotus Skin | advice: what now', 'what now', 'what now'), ('Blue Lotus Skin | advise', 'she ignored me, what should I send', 'she ignored me, what should I send'), ('Nila Resorts | advise: the first call', 'how do I begin', 'the first call')): ok(f'their adviser: {rest}', line(rest, said), [('advise', rest.split(' |')[0], want)])
ok('what was sent', line('Blue Lotus Skin | message sent'), [('sent', 'Blue Lotus Skin')])
ok('the whole sums lie ready for the call', 'with 18 percent GST: 4,72,000 for the film' in c.text('Blue Lotus Skin'))
# the card before a call begins with the price
c.make('MoonCar'); c.add('MoonCar', 'Vikram launches a car in May'); me = types.SimpleNamespace(mind=types.SimpleNamespace(once=claude)); first = types.MethodType(j.Jarvis.priced, me); desk = c.Desk(lambda o, w: 'know | He fears for the badge\nask | Ask: “What must be exact?”', {}, first=first)
ok('prepared', desk.prepare('MoonCar', c.state('MoonCar'))); desk.name = 'MoonCar'; desk.learn(); ok('with an idea for the price', desk.ready['know'], ['Your price | The film: 3,80,000 plus GST. Only my idea, say yes or change it before the call', 'He fears for the badge']); ok('for the folder as it is now', desk.made('MoonCar'), c.state('MoonCar'))
prices.confirm('MoonCar'); asked.clear(); ok('after the yes', (first('MoonCar'), asked), ('Your price | The film: 3,80,000 plus GST', [])); c.make('Tattva Gym'); ok('nothing is known yet: no price', (first('Tattva Gym'), asked), ('', []))
# a message is due
p = c.folder('Blue Lotus Skin') + c.AFTER; c.write(p, '## 1 Dec 2026, 10:00 | WhatsApp | open\nHi Meera, has something changed?\n'); follow.due, due = (lambda now=None: follow.steps('Blue Lotus Skin')), follow.due
me = fresh(); me.reminds(1000); ok('it reminds', len(shown), 1); ok('with three ways', [r[0] for r in me.offer], ['Send it', 'Tomorrow', 'Leave it out']); me.offer = []; me.reminds(2000); ok('only once', len(shown), 1)
for k, v in {'off': True, 'away': True, 'offer': [1]}.items(): me = fresh(); setattr(me, k, v); me.reminds(1000); ok(f'not when {k}', shown, [])
me = fresh(); me.call.on = True; me.reminds(1000); ok('not in a call', shown, []); me = fresh(); j.front.what = {'a': 'card'}; me.reminds(1000); ok('not over another card', shown, [])
follow.due = due
ok('a price for every call', c.ours('The film alone costs 5 lakh plus GST'), 'The film alone costs 5 lakh plus GST'); ok('it is in the papers', '5 lakh plus GST' in c.studio()); ok('no secrets', c.ours('the password is lotus'), '')
ok('the library is there', all(x in c.library() for x in ('# The call', '# Doubts', '# Offers', '# The proposal'))); ok('a chapter alone', c.library('call')[:10], '# The call')
print(f'{good} right, {len(bad)} wrong', flush=True); os._exit(bool(bad))
