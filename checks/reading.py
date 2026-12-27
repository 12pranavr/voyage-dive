#!/usr/bin/python3 -B
"""Does an answer stay while its owner reads it, also aloud, and does everything else still work with it on the screen? The voice, the window and Claude are made up. No microphone, no sound, no screen. checks/reading.py"""
import collections, json, os, re, sys, tempfile, threading, time, types
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True
where = tempfile.mkdtemp(prefix='rd'); os.makedirs(where + '/kept'); os.environ.update(JARVIS_DRY='', JARVIS_KEPT=where + '/kept/', JARVIS_CLIENTS=where + '/clients/')
sys.path.insert(0, W); import aloud, jarvis as j
d = j.d; d.HOME = where + '/'; bad = right = 0
def forbidden(*a, **k): raise d.Stop('THE TEST TOUCHED THE REAL MAC')
d.subprocess = j.subprocess = types.SimpleNamespace(Popen=forbidden, run=forbidden, DEVNULL=-3, PIPE=-1); d.hands.connect = forbidden
def check(what, ok, more=''):
    global bad, right
    right += bool(ok); bad += not ok
    if not ok: print(f'BAD  {what}\n       {str(more)[:700]}', flush=True)

# ---- the words alone
NEWS = '''# AI news of today
- OpenAI releases GPT-6 for everyone | free for three months, 5.6 times faster than before
- Google shows Gemini Live on glasses | it reads what you look at and answers in 25 languages
- Open Chrome and go to Settings | there you switch on the new helper
- A small studio in Bengaluru made a film with 12 people | it won a prize of ₹35,000'''
READ = ['openai releases gpt six for everyone free for three months', 'google shows gemini live on glasses', 'it reads what you look at and answers in twenty five languages', 'a small studio in bangalore made a film with twelve people', 'it won a prize of 35000 rupees', 'free for three months five point six times faster than before',
        'there you switch on the new helper', 'google shows gemini life on glasses it reads what you look and answers in languages', 'ai news of today openai releases gpt 6 for everyone']
WANT = ['what does gemini live do on glasses', 'tell me more about the small studio in bengaluru', 'close it', 'scroll down', 'make it shorter', 'send this to rohan', 'how much is it', 'is it free', 'google shows gemini live on glasses what is that', 'close chrome', 'explain the second one', 'play the durandhar song', 'draw a cookie',
        'i think google is really good at this', 'open whatsapp and send hi to rohan', 'next', 'can you explain gemini live on glasses', 'give me the news about openai', 'and in india', 'thank you', 'who won the prize', 'translate it into kannada', 'open settings', 'call rohan', 'write this down for the client']
for s in READ: check(f'read out: {s}', aloud.judge(s, NEWS)[0] == 'aloud', aloud.judge(s, NEWS))
for s in WANT: check(f'a wish: {s}', aloud.judge(s, NEWS)[0] != 'aloud', aloud.judge(s, NEWS))
for s in ('open chrome', 'google shows', 'open chrome and go to settings'): check(f'nobody can know yet: {s}', aloud.judge(s, NEWS)[0] == 'maybe', aloud.judge(s, NEWS))
end = aloud.judge('google shows', NEWS)[1]; check('two words that go on where the last ones ended', aloud.judge('gemini live', NEWS, end)[0] == 'aloud', aloud.judge('gemini live', NEWS, end)); check('and one', aloud.judge('gemini', NEWS, end)[0] == 'aloud')
check('an answer to a question of Jarvis is no reading', aloud.judge('the short film', 'I can make both.\nDo you want the short film or the long film first?', None, True)[0] == 'maybe'); check('the words that it offers', aloud.offers('- Move the knight\n- Just say “next” after each move, or "again" for the same.') == ['next', 'again'], aloud.offers('Just say “next” after each move, or "again".')); check('a sentence for a client is not offered to its owner', aloud.offers('Say “we can start on Monday with the first film.”') == [])
t = time.time(); aloud.judge(' '.join(READ), '\n'.join([NEWS] * 5)); check('it costs no time', time.time() - t < .15, time.time() - t)

# ---- and in the program itself. Its clock runs eight times as fast.
base, real = 5000., time.monotonic(); FAST = 8; j.clock = d.clock = lambda: base + (time.monotonic() - real) * FAST
page, logs, asked, pressed, prompts, events = [], [], [], [], [], collections.deque()
j.SIGNS.draw = lambda *c, **k: page.extend((j.clock(), x) for x in c); d.page = lambda *c, **k: page.extend((j.clock(), x) for x in c); j.log = lambda *a: logs.append(' | '.join(str(x) for x in a[:2])); j.locked = lambda: False; j.speak = lambda w: None; j.bring = lambda s: None; j.files = lambda words, most=12: []; j.pointer = lambda: (5, 5); j.settle = lambda *a, **k: None
state = {'app': 'Milanote', 'name': 'Milanote', 'title': 'Board', 'url': '', 'bundle': '', 'items': [], 'window': [0, 0, 1400, 900], 'at': 0, 'behind': False}
class View:
    file, open, behind, poor, k, area, frame, seen, used, brings = None, [], False, False, 1, (0, 0, 1400, 900), None, None, False, False
    def __init__(self, eyes, forward=False, blind=''): self.s = dict(state)
    def text(self, most=0): return 'IN FRONT: Milanote'
    def floor(self): return []
    def wall(self): return None
    def now(self): return None
    def around(self, r): return []
j.View = View
class Claude:
    """Plays the lines that are next in the script."""
    signed = web = True; trouble = part = apps = ''; cost = n = good = turns = version = 0; told = set(); pen, p = threading.Lock(), None; ai = True
    def __init__(self): self.lines, self.past, self.script = collections.deque(), collections.deque(maxlen=6), collections.deque()
    def ready(self, *a, **k): pass
    def ask(self, words, picture=None, stay=False, *a):
        self.n += 1; prompts.append(words); asked.append(j.clock()); n, rows = self.n, self.script.popleft() if self.script else ['skip']
        def play():
            time.sleep(.4 / FAST)
            for r in rows: self.lines.append((n, r))
            self.lines.append((n, None))
        threading.Thread(target=play, daemon=True).start(); return n
    def hush(self): self.lines.clear()
    def writing(self, n): return ''
    def calm(self, n): return 0, True
    def again(self, n): return False
    def drop(self, ahead=True): pass
    def rest(self): pass
    def check(self): return True
J = j.Jarvis(); J.mind = M = Claude(); J.off = 0; J.eyes.now, J.eyes.words, J.eyes.allowed = dict(state), [], True; J.eyes.story = lambda first: ''; J.guide = lambda v: ''; J.brief = lambda who: ''; J.second = False
J.room.look = lambda *a: None; d.hands.ask = lambda **q: {} if q.get('op') == 'words' else forbidden()
def act(p):
    if p.code in ('claude', 'card away', 'leave it', 'choice') or 'claude' in p.code: return p.do()
    pressed.append(p.code); print(p.code)
J.hand.act = act; at = [100.]
def spin(t, until=lambda: False):
    end = j.clock() + t
    while j.clock() < end and not until():
        J.eyes.now['at'] = j.clock()
        while events: J.told(events.popleft())
        while J.hand.done: J.finished(J.hand.done.popleft())
        J.write(); J.think(); time.sleep(.002)
def say(text, after=2.6, gap=.2):
    """Word by word, the way the ears report it. How long the quiet lasts after the last word, and when that word was heard."""
    a = at[0]; J.event({'ev': 'voice', 'on': True, 't': j.clock()}); w = text.split()
    for n in range(1, len(w) + 1): at[0] += gap; J.event({'ev': 'words', 'text': ' '.join(w[:n]), 'final': False, 'from': a, 'to': at[0], 't': j.clock()}); spin(gap)
    t = j.clock(); J.event({'ev': 'voice', 'on': False, 't': t}); spin(.2); J.event({'ev': 'words', 'text': text, 'final': True, 'from': a, 'to': at[0], 't': j.clock()}); at[0] += .5; spin(after); return t
def card(): return (j.front.what or {}).get('text', '') if j.front.card else ''
def gone(since=0): return [c for t, c in page if t >= since and c['a'] == 'clear' and c.get('what', 'all') in ('all', 'card')]
def signs(since=0): return [c['text'] for t, c in page if t >= since and c['a'] == 'jarvis']
def fresh(text=NEWS, wish='Jarvis give me AI updates of today'):
    """An answer lies there, and it has been quiet for a moment."""
    J.hand.stop(); spin(.6); J.done(); J.awake = J.near = J.hold = J.other = J.shy = J.crowd = J.asks = J.tidy = J.ink = 0; J.offer, J.asking, J.left, J.lies = [], None, None, None; J.skips.clear(); J.unanswered, J.missed = [0, 0], (-99, ''); J.offered_words = {}; J.readout = (-99, None, 0); j.front.card, j.front.what, j.front.under = 0, None, None; j.front.gone = j.front.put_away = -99; M.lines.clear(); M.script.clear(); J.small, J.did = ('', 0), (-99, '', '')
    rows = text.split('\n'); M.script.append(['say ' + rows[0], *rows[1:]]); say(wish, 3); ok = card() == text
    if not ok: check('the answer lies there', False, (card(), prompts[-1:], logs[-3:]))
    for x in (page, logs, asked, pressed, prompts): x.clear()
    return j.clock()

def later(t): global base; base += t; J.sounded = j.clock(); spin(1.5)     # the clock jumps on
try:
    t = fresh(); check('the answer lies there', card() == NEWS, card()); later(100); later(100); check('nobody says anything for minutes: it stays', card() == NEWS and not gone(), gone())
    check('the program counts the same time as the page', j.lasts(j.front.what) == 600 and j.lasts({'text': 'x' * 900}) == 900 and j.lasts({'text': 'x', 'rows': ['Yes']}) == 90 and j.lasts({'keep': True}) > 1e8); check('the page gets it again when it was loaded anew', j.standing() == [j.front.what])
    # ---- reading it out
    for gap in (.2, .45):
        for s in READ:
            t = fresh() if s is READ[0] else j.clock(); say(s, 2, gap); check(f'read aloud, it stays: {s} ({gap})', card() == NEWS and not gone(t) and not asked and not pressed, (gone(t), prompts, pressed, logs)); prompts.clear(); asked.clear()
    check('Jarvis does not even say that it heard something', not any(s in x.lower() for x in signs(t) for s in ('hear', 'bengaluru', 'get that')), signs(t)); check('and it is looked up only once for every answer', sum('read the answer aloud' in l for l in logs) <= 1, logs)
    t = fresh(); say(' '.join(READ[:4]), 2, .16); check('all of it in one breath', card() == NEWS and not gone(t) and not asked, (gone(t), prompts))
    t = fresh(); M.script.append(['skip']); say('google shows', 1.9); say('gemini live', .8); say('on glasses', 2.5); check('with long stops between a few words', card() == NEWS and not gone(t) and not pressed, (gone(t), pressed, prompts)); check('Claude is told that they may only read', all('perhaps they only read it out' in p for p in prompts), prompts); check('and nobody hears "I did not get that"', not any('get that' in s for s in signs(t)), signs(t))
    # ---- and what is meant for it
    t = fresh(); M.script.append(['say Gemini Live tells you what stands in front of you.']); last = say('what does Gemini Live do on the glasses', 3); check('the next question is answered', card().startswith('Gemini Live tells'), (card(), prompts)); check('the old answer lies there until the new one takes its place', not gone(t), gone(t)); check('and the question is as quick as ever', asked and asked[0] - last < .75, asked and asked[0] - last)
    t = fresh(); say(READ[1], .5); M.script.append(['say It costs nothing for three months.']); say('is it free', 3); check('a question right after reading', card().startswith('It costs nothing'), (card(), prompts))
    t = fresh(); M.script.append(['skip']); say('mummy I am coming in five minutes', 3); check('words for somebody in the room leave it there', card() == NEWS and not gone(t), (gone(t), prompts))
    t = fresh(); say('Jarvis scroll down', 2); check('scrolling leaves it there', card() == NEWS and pressed and not gone(t), (pressed, gone(t)))
    t = fresh(); say('Jarvis open Notes', 2); check('another app takes it away', not card() and pressed == ['open Notes'], (pressed, card()))
    t = fresh(); say('close it', 2); check('"close it" is about the card, and about nothing else', not card() and not pressed and gone(t), (pressed, card()))
    t = fresh(); events.append({'ev': 'close'}); spin(.5); check('a click on the cross', not card())
    t = fresh(); M.script.append(['click 4']); J.carry, was = (lambda verb, rest, v, job: pressed.append(verb) or f'{verb} {rest}'), J.carry; say('Jarvis press the blue button on the page', 3); J.carry = was; check('Claude does something on the page: then the card does not lie in the way', not card() and pressed == ['click'], (pressed, card()))
    t = fresh(); M.script.append(['remember they like short answers']); J.carry = lambda verb, rest, v, job: pressed.append(verb) or f'{verb} {rest}'; say('Jarvis remember that I like short answers', 3); J.carry = was; check('something that changes nothing on the screen leaves it there', card() == NEWS and pressed == ['remember'], (pressed, card()))
    # ---- words that the answer offers
    t = fresh('Hold the shift key.\nSay “next tip” and you get another one.', 'Jarvis give me a tip for this board'); M.script.append(['say Use the arrow keys.']); say('next tip', 3); check('"next tip" means what the answer said, and not the next song', not pressed and card().startswith('Use the arrow'), (pressed, card(), prompts))
    t = fresh(); say('Jarvis next', 2.5); check('without that it is what it always was', 'media' in ' '.join(pressed) or prompts, (pressed, prompts))
    # ---- a small question over the answer
    def quiet(): J.awake = J.near = 0; J.last = -999     # a while ago
    t = fresh(); quiet(); say('tell Rohan the food is ready', 2); check('a small question may lie over it', bool(J.offer) and 'food' in card(), (J.offer, card(), prompts, logs)); spin(14, lambda: card() == NEWS); check('nobody answers it: the answer is there again', card() == NEWS and not J.offer, card())
    quiet(); say('tell Rohan the food is ready', 2); say('no', 2); check('and after a no as well', card() == NEWS, (card(), J.offer, logs))
    t = fresh('I can make both.\nDo you want the short film or the long film first?', 'Jarvis make me a film'); M.script.append(['say Then the short one.']); say('the short film', 3.2); check('an answer to its question is no reading', card().startswith('Then the short'), (card(), prompts))
    t = fresh(); j.front.card -= 590; check('after ten minutes that nobody looked at it, it may go', j.standing() and (setattr(j.front, 'card', j.front.card - 20) or not j.standing()))
except Exception:
    import traceback; traceback.print_exc(); bad += 1
finally:
    import shutil; shutil.rmtree(where, ignore_errors=True)
print(f'{right} right, {bad} wrong', flush=True); os._exit(bool(bad))
