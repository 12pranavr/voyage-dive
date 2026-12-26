#!/usr/bin/python3 -B
"""Proposals, messages after a call and facts about the studio, the way Jarvis handles them. Silent: made-up clients in a folder of their own, a pretended Claude, nothing on the screen, nothing is sent. checks/sales.py"""
import os, sys, tempfile, threading, time, types
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); T = tempfile.mkdtemp(prefix='sales-') + '/'
os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=T + 'Jarvis/'); sys.path.insert(0, W); sys.dont_write_bytecode = True
import jarvis as j, clients as c, follow, papers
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
def claude(orders, words): asked.append((orders, words)); time.sleep(.05); return PROPOSAL if 'proposal' in orders[:200].lower() else '## 28 Dec 2026, 10:00 | WhatsApp | open\nHi Meera, good talk. The bottle comes first.\n\n## 30 Dec 2026, 10:00 | E-mail | open\nSubject: Your bottle, from six sides\nHi Meera, one idea for your best ad.'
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
# a message is due
p = c.folder('Blue Lotus Skin') + c.AFTER; c.write(p, '## 1 Dec 2026, 10:00 | WhatsApp | open\nHi Meera, has something changed?\n'); follow.due, due = (lambda now=None: follow.steps('Blue Lotus Skin')), follow.due
me = fresh(); me.reminds(1000); ok('it reminds', len(shown), 1); ok('with three ways', [r[0] for r in me.offer], ['Send it', 'Tomorrow', 'Leave it out']); me.offer = []; me.reminds(2000); ok('only once', len(shown), 1)
for k, v in {'off': True, 'away': True, 'offer': [1]}.items(): me = fresh(); setattr(me, k, v); me.reminds(1000); ok(f'not when {k}', shown, [])
me = fresh(); me.call.on = True; me.reminds(1000); ok('not in a call', shown, []); me = fresh(); j.front.what = {'a': 'card'}; me.reminds(1000); ok('not over another card', shown, [])
follow.due = due
ok('a price for every call', c.ours('The film alone costs 5 lakh plus GST'), 'The film alone costs 5 lakh plus GST'); ok('it is in the papers', '5 lakh plus GST' in c.studio()); ok('no secrets', c.ours('the password is lotus'), '')
ok('the library is there', all(x in c.library() for x in ('# The call', '# Doubts', '# Offers', '# The proposal'))); ok('a chapter alone', c.library('call')[:10], '# The call')
print(f'{good} right, {len(bad)} wrong', flush=True); os._exit(bool(bad))
