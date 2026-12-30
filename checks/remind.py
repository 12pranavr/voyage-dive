# Reminders: the time in words, the list on the disk, and what happens on the screen when the time has come. No microphone, no screen, no sound and no Claude, and the clock is made up.
import os, sys, time, json, tempfile, datetime, importlib.util, threading, collections
T = tempfile.mkdtemp() + '/'; os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=T + 'Jarvis/'); sys.dont_write_bytecode = True; sys.argv = ['x']; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '.')
import reminders as r
bad = good = 0
def check(name, ok, got=''):
    global bad, good
    bad += not ok; good += bool(ok); ok or print('BAD', name, '| got', got, flush=True)
at = lambda *a: datetime.datetime(*a).timestamp(); now = at(2026, 12, 30, 14, 20)

# ---- the lines of Claude
q = r.read('2026-12-31 11:18 | The free videos expire at 12:18 PM', now); check('a day and a time', q == ('new', at(2026, 12, 31, 11, 18), 'The free videos expire at 12:18 PM', ''), q)
q = r.read('in 20 min | "drink water"', now); check('in 20 minutes', q == ('new', now + 1200, 'drink water', ''), q)
q = r.read('in half an hour | tea', now); check('in half an hour', q[1] == now + 1800, q)
q = r.read('in an hour | tea', now); check('in an hour', q[1] == now + 3600, q)
q = r.read('2026-12-30 5:30 pm | tea', now); check('with pm behind it', q[1] == at(2026, 12, 30, 17, 30), q)
q = r.read('2026-12-31 12:10 am | tea', now); check('ten past midnight', q[1] == at(2026, 12, 31, 0, 10), q)
q = r.read('2026-12-30 09:00 every day | stand up', now); check('every day, and today it is over: tomorrow', q[1] == at(2026, 12, 31, 9) and q[3] == 'day', q)
q = r.read('2027-01-02 09:00 weekdays | stand up', now); check('weekdays, and that is a Saturday: Monday', q[1] == at(2027, 1, 4, 9), q)
q = r.read('2027-01-04 09:00 every monday | list', now); check('every Monday is every week', q[3] == 'week', q)
for w in ('2026-12-30 09:00 | x', '2026-02-30 09:00 | x', '2036-01-01 09:00 | x', '2026-12-31 25:00 | x'):
    try: check('no such time: ' + w, False, r.read(w, now))
    except ValueError: check(w, True)
for w in ('tomorrow | x', '2026-12-31 11:00', 'in 20 min', 'off', 'her in the morning'): check('no line: ' + w, r.read(w, now) is None, w)
for w in ('Remind her in the morning', 'Remind in a nice way that they pay', 'remind them about the invoice', 'Reminders are in the menu', 'remind me in 20 minutes'): check('an answer and no order: ' + w, not r.LINE.match(w))
for w in ('remind 2026-12-31 11:18 | x', 'remind in 20 min | x', 'remind in an hour | x', 'remind off | rohan', 'remind all', 'remind done', 'remind again in 10 min', 'remind 2027-01-04 09:00 weekdays | x'): check('an order: ' + w, r.LINE.match(w))

# ---- what they say
for w, want in {'done': None, 'ok thanks': None, 'Okay, got it.': None, 'stop': None, 'later': 600, 'snooze': 600, 'not now': 600, 'remind me again in ten minutes': 600, 'in half an hour': 1800, 'in an hour': 3600, 'after 5 minutes': 300}.items(): q = r.reply(w); check('an answer to it: ' + w, q and q[1] == want and q[0] == ('later' if want else 'done'), q)
for w in ('remind me in 20 minutes to call Rohan', 'what is this', 'open chrome', 'tomorrow', 'okay but later on we go', 'minutes', 'a', '', 'close the window'): check('something else: ' + w, r.reply(w) is None, r.reply(w))
for w in ('show my reminders', 'what reminders do I have', 'my reminders', 'do I have any reminders', 'Jarvis show me all my reminders please'): check('the list: ' + w, r.SHELF.fullmatch(w))
for w in ('remind me tomorrow', 'Jarvis open Reminders', 'open my reminders', 'open reminders app', 'what is a reminder', 'send a reminder to Rohan', 'show the reminder mail'): check('not the list: ' + w, not r.SHELF.fullmatch(w))

# ---- the time in words
for a, want in ((now + 1200, 'in 20 minutes, at 2:40 PM'), (now + 60, 'in 1 minute, at 2:21 PM'), (at(2026, 12, 30, 18), 'at 6:00 PM'), (at(2026, 12, 31, 11, 18), 'tomorrow at 11:18 AM'), (at(2027, 1, 1, 9), 'on Friday at 9:00 AM'), (at(2027, 1, 14, 9), 'on 14 January at 9:00 AM'), (at(2028, 1, 14, 9), 'on 14 January 2028 at 9:00 AM'), (at(2026, 12, 29, 9), 'yesterday at 9:00 AM'), (now - 600, 'at 2:10 PM')): check('in words: ' + want, r.when(a, now) == want, r.when(a, now))

# ---- the list
F = T + 'one.json'; s = r.Shelf(F); a = s.add(now + 60, 'Call Rohan about the invoice', now=now); s.add(now + 60, 'call rohan about the invoice', now=now); check('written twice it is there once', len(s.rows) == 1, s.rows)
b = s.add(at(2026, 12, 31, 9), 'Stand up', 'weekdays', now=now); c = s.add(at(2027, 1, 31, 9), 'Pay the rent', 'month', now=now); check('there again after a restart', r.Shelf(F).rows == s.rows and len(s.rows) == 3); check('only for its owner to read', os.stat(F).st_mode & 0o77 == 0)
check('nothing is due yet', s.due(now) is None); check('and now one is', s.due(now + 61)['id'] == a['id'])
check('found by a word', [x['id'] for x in s.find('the one about rohan')] == [a['id']], s.find('the one about rohan')); check('heard a little wrong', [x['id'] for x in s.find('rohaan invoise')] == [a['id']], s.find('rohaan invoise')); check('nothing like that', s.find('dentist') == []); check('all of them', len(s.find('all')) == 3)
s.later(a['id'], now + 660); check('later: not before its time', s.due(now + 600) is None and s.due(now + 661)['id'] == a['id']); s.done(a['id'], now + 700); check('done: gone', s.get(a['id']) is None)
t = at(2027, 1, 1, 9, 1); s.done(b['id'], t); check('on weekdays: from Friday to Monday', s.get(b['id'])['at'] == at(2027, 1, 4, 9), s.get(b['id']))
s.done(c['id'], at(2027, 1, 31, 10)); check('every month from the 31st: the last of February', s.get(c['id'])['at'] == at(2027, 2, 28, 9)); s.done(c['id'], at(2027, 2, 28, 10)); check('and then the 31st again', s.get(c['id'])['at'] == at(2027, 3, 31, 9), s.get(c['id']))
s.done(b['id'], at(2027, 1, 20, 12)); check('the Mac was off for two weeks: once, and then the next day', s.get(b['id'])['at'] == at(2027, 1, 21, 9))
e = s.add(now + 60, 'Nobody is there', now=now)
for k in range(3): s.unanswered(e['id'], now + 60 + k * 700)
check('nobody answered three times: only in the list', s.get(e['id']).get('missed') and s.due(now + 9e4 - 9e4 + 3000) is None and 'Missed' in s.card(now + 3000), s.card(now + 3000))
s.add(now + 9 * 86400, 'New', now=now + 8 * 86400); check('a missed one goes after a week', s.get(e['id']) is None)
open(F, 'w').write('{broken'); s = r.Shelf(F); check('a broken file is put aside and not lost', s.rows == [] and open(F + '.broken').read() == '{broken')
s = r.Shelf('/nowhere/at/all.json')
try: s.add(now + 60, 'x', now=now); check('nothing is promised that cannot be kept', False)
except OSError: check('', s.rows == [])

# ---- the whole way in Jarvis, with a page that only remembers
spec = importlib.util.spec_from_file_location('jarvis', 'jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j); d = j.d; d.HOME, d.mem.d = T, {}
def forbidden(*a, **k): raise RuntimeError('THE TEST TOUCHED THE REAL SCREEN')
d.stage.ask = d.hands.connect = d.hands.ask = forbidden; d.page = lambda *c: None; j.button = lambda awake: True; j.locked = lambda: away[0]; away = [False]
shows, bells = [], []; real = j.draw; j.SIGNS.draw = lambda *c, wait=0: shows.extend(c); j.bell = lambda: bells.append(1); j.log = lambda *a: None
J = j.Jarvis(); clock, wall = [1e5], [now]; j.clock = lambda: clock[0]; fake = type(time)('time'); fake.__dict__.update(time.__dict__); fake.time = lambda: wall[0]; j.time = fake; J.room.look = lambda: None; J.room.seen.clear(); J.looks.on = ''; J.private = False; J.hold = 0; J.belled = (0, 0); J.offered = 0
card = lambda: next((c for c in reversed(shows) if c['a'] == 'card'), {}); there = lambda: (j.front.what or {}).get('reminder') if j.front.card else None
def goes(s, step=1.1):
    for _ in range(int(s / step) or 1): clock[0] += step; wall[0] += step; J.rings()
def fresh(asleep=False, **k):
    j.REMIND.keep([]); shows.clear(); bells.clear(); J.rung, J.offer, J.off, J.hinted, J.belled, J.asking, J.typing, J.private = None, [], clock[0] - 60 if asleep else 0, None, (0, 0), None, 0, False; J.room.seen.clear(); j.front.card, j.front.what, j.front.under = 0, None, None; return j.REMIND.add(wall[0] + 30, 'Call Rohan', now=wall[0], **k)
row = fresh(); goes(25); check('before its time nothing comes', not there() and not bells); goes(10); check('at its time it comes, with one sound', there() == row['id'] and card()['text'] == 'Call Rohan' and card()['rows'] == ['Done', 'In 10 minutes', 'In an hour'] and card()['keep'] and len(bells) == 1, (there(), card(), bells))
goes(400); check('it stays until they have seen it, and is quiet', there() == row['id'] and len(bells) == 1)
J.told({'ev': 'choice', 'i': 0, 'text': 'Done'}); check('a click on Done', not j.REMIND.rows and not there()); goes(1500); check('and it does not come again', len(bells) == 1)
row = fresh(asleep=True); goes(35); check('asleep it comes as well', there() == row['id'] and len(bells) == 1, there()); J.told({'ev': 'choice', 'i': 1, 'text': 'In 10 minutes'}); check('and a click counts there', not there()); goes(590); check('ten minutes later: not before', not there()); goes(20); check('but then', there() == row['id'] and len(bells) == 2)
J.told({'ev': 'close', 'card': True}); check('its ✕ means seen', not j.REMIND.rows)
row = fresh(); goes(35); j.draw({'a': 'card', 'title': '', 'text': 'an answer', 'bubble': True}); goes(5); check('an answer takes its place: it is not lost', j.REMIND.get(row['id']) and J.rung is None); goes(610); check('and comes again', there() == row['id'] and len(bells) == 2)
row = fresh(); J.room.seen['call'] = clock[0] + 1e4; goes(60); check('on a call: a small sign, no card, no sound', not there() and not bells and sum(c['a'] == 'jarvis' and 'Call Rohan' in c['text'] for c in shows) == 1, shows); J.room.seen.clear(); goes(5); check('after the call: the card', there() == row['id'] and len(bells) == 1)
row = fresh(asleep=True); J.room.seen['call'] = clock[0] + 1e4; goes(60); check('on a call and asleep: nothing that a client could see', not shows and not bells, shows); J.room.seen.clear(); J.looks.on = 'zoom'; goes(5); check('nor while the screen is shared', not shows); J.looks.on = ''; goes(5); check('and then it comes', there() == row['id'])
row = fresh(asleep=True); goes(35); up = there(); J.room.seen['call'] = clock[0] + 1e4; goes(2); check('it stands there asleep and a call begins: it goes at once, also its sign', up == row['id'] and not there() and shows[-1]['a'] == 'jarvis' and shows[-1]['state'] == 'gone', shows[-2:]); goes(900); check('nothing during the call', not there() and len(bells) == 1); J.room.seen.clear(); goes(5); check('and after the call it is there again, not counted as unanswered', there() == row['id'] and not j.REMIND.get(row['id'])['rung'], j.REMIND.get(row['id']))
row = fresh(); J.asking = 'Send it?'; goes(60); check('a question stands there: it waits', not there()); J.asking = None; goes(3); check('and comes after it', there() == row['id'])
row = fresh(); wall[0] += 7200; goes(3); check('the Mac slept: it says when it was due', there() == row['id'] and 'it was due at' in card()['title'], card().get('title'))
row = fresh(); goes(35); J.lay_down = lambda: (setattr(J, 'offer', []), j.draw({'a': 'clear'})); J.open_ears = J.done = J.edge = lambda *a: None; J.present(True); check('the Mac is locked: the card is gone', not there()); J.present(False); goes(3); check('and there again as soon as it is unlocked', there() == row['id'] and len(bells) == 2, (there(), bells))
j.draw({'a': 'clear'}); fresh(); j.draw({'a': 'card', 'title': '', 'text': 'what they read', 'bubble': True}); clock[0] += 2; goes(31); check('it comes over an answer', there()); J.heeds(); check('and the answer is there again', card()['text'] == 'what they read' and j.front.card, card())
# what they say, as it is understood
row = fresh(); goes(33); J.awake = clock[0] + 60; J.eyes.now = {'name': 'Finder', 'title': '', 'url': '', 'items': [], 'window': [0, 0, 900, 700], 'at': clock[0], 'behind': False}
for w, code in (('done', 'reminder'), ('okay thanks', 'reminder'), ('remind me again in 20 minutes', 'reminder'), ('show my reminders', 'reminders')): p = J.think_about(w, True); check('said: ' + w, p and p.code == code, p and p.code)
J.think_about('remind me again in 20 minutes', True).do(); check('and it is put off by that much', abs(j.REMIND.get(row['id'])['again'] - wall[0] - 1200) < 2, j.REMIND.get(row['id'])); check('with no reminder there "done" is nothing for it', (lambda p: not p or p.code != 'reminder')(J.think_about('done', True)))
# the lines, as Claude writes them
def line(rest, **job):
    try: return J.remind_line(rest, job), job.get('tells')
    except d.Trouble as e: return 'FAILED', str(e)
line_ = lambda rest: (lambda job: (J.remind_line(rest, job), job.get('tells')))({})
j.REMIND.keep([]); day = datetime.datetime.fromtimestamp(wall[0]) + datetime.timedelta(1); q = line_(f'{day:%Y-%m-%d} 11:18 | The free videos expire at 12:18 PM'); check('it says when it will come', q[1] == 'I will remind you tomorrow at 11:18 AM ⏰\n- The free videos expire at 12:18 PM', q)
line_('in 20 min | Call Rohan'); q = line('2020-01-01 10:00 | x'); check('a time that is over: Claude is told, with the time now', q[0] == 'FAILED' and 'that time is over' in q[1], q); q = line('off | dentist'); check('nothing like that: Claude is told what there is', 'Call Rohan' in q[1], q)
q = line_('off | rohan'); check('one less', q[1] == 'Taken away: Call Rohan' and len(j.REMIND.rows) == 1, q); q = line('in 20 min | x', along=object()); check('nobody said anything: no reminder', q[0] == 'FAILED' and len(j.REMIND.rows) == 1, q)
check('in what Claude is told it stands once', j.d and __import__('mind').ORDERS.count('\nremind 2026-12-31 11:00 | TEXT') == 1)
print(f'{good} right, {bad} wrong', flush=True); os._exit(bool(bad))
