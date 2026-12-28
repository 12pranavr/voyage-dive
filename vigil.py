"""Staying with something that goes on: a game, a way through a program step by step, a render, an answer they wait for.
Here is only what it looks like in few dots, and when the time for the next look has come. Nothing in here sees the screen or asks Claude: jarvis.py does that (Keeper, goes_along)."""
import collections, re

MINUTE = 60.
WAIT = re.compile(r'\W*(?:for |in |again in |another )?(\d+(?:[.,]\d+)?) ?(s|sec|secs|seconds?|m|min|mins|minutes?|h|hrs?|hours?)\b', re.I)
def pause(words):
    """How many seconds "5 min" are. None: no time stands there."""
    m = WAIT.match(words or '')
    if not m: return None
    n = float(m[1].replace(',', '.')) * {'s': 1, 'm': MINUTE, 'h': 60 * MINUTE}[m[2][0].lower()]; return max(3., min(12 * 60 * MINUTE, n))


LINE = re.compile(r'follow +(?:screen|window|end|over|stop|\d+ *, *\d+(?: *(?:to|-|→))? +\d+ *, *\d+)\b', re.I)     # a line of Claude, and not a sentence such as "Follow the arrow"
def read(words):
    """What stands behind `follow`: ('end', what), or (None or the two corners in the picture, what, what to do then)."""
    m = re.match(r'(?:(screen|window)|(end|over|stop)|(\d+) *, *(\d+)(?: *(?:to|-|→))? +(\d+) *, *(\d+))\b\W*(.*)', words.strip(), re.I | re.S)
    if not m: return None
    if m[2]: return 'end', m[7].strip(' ".')
    what, _, then = m[7].partition('|'); at = None if m[1] else [int(m[3]), int(m[4]), int(m[5]), int(m[6])]
    if at: at = [min(at[0], at[2]), min(at[1], at[3]), max(at[0], at[2]), max(at[1], at[3])]
    return at, ' '.join(what.split()).strip(' ".:') or 'this', ' '.join(then.split()).strip(' ".:')


def small(file, box=None, most=128):
    """A picture, or a part of it, in few dots with their colours. None: there is none."""
    try:
        import numpy as np
        from PIL import Image
        with Image.open(file) as i:
            i = i.convert('RGB')
            if box:
                a, b, c, e = max(0, round(box[0])), max(0, round(box[1])), min(i.width, round(box[2])), min(i.height, round(box[3]))
                if c - a < 4 or e - b < 4: return None
                i = i.crop((a, b, c, e))
            k = most / max(i.width, i.height); return np.asarray(i.resize((max(1, round(i.width * k)), max(1, round(i.height * k))), Image.BOX) if k < 1 else i, dtype=np.int16)
    except (OSError, ValueError, TypeError, AttributeError, ImportError): return None


def apart(a, b):
    """Which dots of two pictures are different, and not only a little."""
    return abs(a - b).max(axis=2) > 18


def wider(m, n):
    """The same map with n more dots around each of its places."""
    import numpy as np
    m = np.pad(m, n); out = m.copy()
    for k in range(1, n + 1): out[k:] |= m[:-k]; out[:-k] |= m[k:]
    m = out.copy()
    for k in range(1, n + 1): out[:, k:] |= m[:, :-k]; out[:, :-k] |= m[:, k:]
    return out[n:-n, n:-n]


def plain(words):
    """The words of a window without the numbers in them. A bar that counts up is no news, "Export finished" is."""
    return {re.sub(r'\d+', '#', ' '.join(w.split()).lower()) for w in words if re.search(r'[^\W\d_]{2,}', w)}


class Vigil:
    GAPS, HELPS = (0, 0, 2, 5, 10, 20, 30), (0, 0, 1, 2, 3, 5, 8)     # seconds without a look, after so many looks in a row that brought nothing. Who is helped step by step waits for the next one, so that is quicker
    BEATS, CALM = (10, 20, 45, 90, 180, 300), (60, 120, 240, 300)     # when nothing at all has moved for so many seconds, a task of its own is looked at all the same: soon after a step of its own, and later when it only waits for something
    AGAIN = (.5, 2, 4, 8, 15, 30, 60, 120, 300)     # a look that went wrong is taken again after so many seconds, the one after that a little later, and so on
    MOST, LAST, OUT = 600, 8, 16     # looks, and how many in a row may get stuck, or find no line to Claude, before it lets go
    GAME = re.compile(r'\b(?:games?|match|chess|checkers|draughts|ludo|sudoku|puzzle|quiz|board|cards?|levels?|bots?|moves?|play)\b', re.I)
    def __init__(self, what, words, now, box=None, then='', app='', host='', window=None, who=''):
        self.what, self.words, self.then, self.app, self.host, self.who = what, words, then, app, host, who     # what it is, the wish of its owner in their words, what may be done when the time has come, and where it is
        self.box = [box[0] - window[0], box[1] - window[1], box[2] - box[0], box[3] - box[1]] if box and window else None     # its place inside the window, so that it goes along when that is moved. None: whatever is in front
        self.at = self.since = self.asked = self.stirred = now     # since when it is looked after, since when nothing moves, the last look of Claude, and when something last changed
        self.seen = self.last = self.count = self.size = None; self.now = now     # the picture that Claude has dealt with, the newest one, and how often each dot changed lately
        self.wait = self.due = 0; self.skips = self.asks = self.fails = self.helps = 0; self.told, self.helped = '', 0     # not before, then in any case, and its last help
        self.heard, self.read, self.rows, self.said, self.hidden, self.next = None, None, [], 0, 0, 0     # the words of its window when that lies behind others: those that Claude knows, the newest ones, and since when they stand there like that
        self.free = True     # whether it may look into chats, mails and money pages for that, because it is there
        self.rang = self.card = 0     # since when a look is due, and the card with its last help
        self.did, self.felt, self.before, self.done = 0, True, None, collections.deque(maxlen=40)     # when it did a step of its own there, whether anything looked different after that, the picture right before it, and all its steps so far
        self.landed = 0     # when that step had come to rest
        self.beats = self.ways = self.sought = 0; self.why = self.trouble = self.line = self.left = ''     # looks in a row at a place where nothing moved, looks in a row that had to wait for its owner, the time since which it looked for a window that its own step had covered, why it looks, what went wrong last, what it says about its last step, and what is still to do

    @property
    def rest(self): return .7 if self.box else 1.
    busy, pulse, beat = None, 0, 1.     # while it waits: where something changes that is no news, such as a bar and its number, when it did so last, and how long that mostly takes
    def scale(self, long): return max(.25, min(1, 176 / max(1, long)))     # how small a picture is enough for that

    def part(self, area, k):
        """Its place in a picture of the window that shows `area` of the screen."""
        return [self.box[0] * k, self.box[1] * k, (self.box[0] + self.box[2]) * k, (self.box[1] + self.box[3]) * k] if self.box else None
    def place(self, area): return [area[0] + self.box[0], area[1] + self.box[1], self.box[2], self.box[3]] if self.box else None     # on the screen

    def looked(self, p, now, where=None):
        """The newest picture. `where`: which window it shows, and how large that is: another one is something new."""
        import numpy as np
        old, was, self.last, self.now = self.last, self.now, p, now; other = where != self.size; self.size = where; self.hidden = 0
        if self.seen is None: self.seen = p     # nobody knows better
        if old is None or old.shape != p.shape or other:
            if self.seen is not None and self.seen is not False and (self.seen.shape != p.shape or other and not self.box): self.seen = False     # nothing to compare with, so it counts as changed
            self.count = np.zeros(p.shape[:2]); self.since = now; self.stirred = now; self.busy = None; return
        moved = apart(p, old); self.count = self.count * np.exp(-min(now - was, .6) / 4) + moved     # a clock, a cursor or a film changes again and again, and that is nothing to wait for. A time in which nobody looked does not count
        busy = self.busy if self.busy is not None and self.busy.shape == moved.shape else None
        if busy is not None:
            if (moved & busy).sum() > 1: gap = now - self.pulse; self.beat = 1. if gap > 60 else .7 * self.beat + .3 * min(20, gap); self.pulse = self.stirred = now
            moved = moved & ~busy
        if (moved & (self.count < 3)).sum() > 3: self.since = self.stirred = now
        if not self.felt and self.differs(p, self.before, all_=True): self.felt = True
        if self.felt and self.did and not self.landed and now - self.since >= .3: self.landed = now

    def steps(self, now, words, before=None):
        """It did something there itself. `before`: the place right before that. When it looks just the same afterwards, the step went nowhere, and nobody would ever notice."""
        self.did, self.before, self.felt, self.beats, self.landed = now, before, before is None or before is False, 0, 0; self.done.extend(words)

    @property
    def game(self): return bool(self.GAME.search(f'{self.what} {self.then}'))
    def knows(self, p=None): self.seen = self.last if p is None else p     # Claude has seen that

    def differs(self, p, q=None, all_=False):
        """Whether this picture shows something else than the one that Claude knows."""
        q = self.seen if q is None else q
        if p is None or q is None: return False
        if q is False or q.shape != p.shape: return True
        d = apart(p, q); d = d if all_ or self.count is None or self.count.shape != d.shape else d & (self.count < 3)
        if self.busy is not None and not all_ and self.busy.shape == d.shape: d = d & ~self.busy
        return int(d.sum()) > (10 if self.box else 14)

    def learns(self):
        """It waits for something, and what has just changed was not it. So the rows in which that stands are no news from now on, as long as something goes on in them."""
        a, b = self.seen, self.going
        if self.game or self.did and not self.skips: return     # in a game every square matters, and the first thing that changes after its own step is that step
        if not self.then or a is None or b is None or a is False or a.shape != b.shape: return
        rows = wider(apart(a, b), 2); rows |= rows.any(axis=1)[:, None]     # a bar grows along its rows
        self.busy = rows if self.busy is None or self.busy.shape != rows.shape else self.busy | rows; self.pulse = self.pulse or self.now

    def told_words(self, rows, now):
        """The words of its window, while that lies behind others."""
        new = plain(rows); self.hidden = self.hidden or now; self.rows = rows
        if new != self.read: self.read, self.said, self.stirred = new, now, now
        if self.heard is None: self.heard = new

    def ready(self, now):
        """Why Claude should look now. Empty: there is no reason."""
        if self.due and now >= self.due: return 'time'
        if now < self.wait: return ''     # "in 5 min": where it has a place of its own, that is only the latest. When something is different there it looks before that
        if self.hidden and self.then and self.did and self.sought != self.hidden and self.hidden - self.did < 2 and now - self.hidden > 2.5: return 'gone'     # its own last step brought something else to the front
        if self.hidden: return 'words' if self.then and self.read is not None and self.read != self.heard and now - self.said > 3.5 else ''
        if self.last is None: return ''
        if now - self.now > 2: return ''
        if self.differs(self.last) and now - self.since >= self.rest:
            if self.game and self.did >= self.asked and self.since <= self.landed and now - self.did < 2.6: return ''     # so far that is only its own move, and the answer to it comes in a moment
            return 'changed'
        if self.then and not self.felt and now - self.did > 2.2: return 'nothing'     # that click went nowhere
        if self.then and self.differs(self.last, all_=True):
            if self.busy is not None and self.pulse > self.asked and now - self.pulse > max(4, 3 * self.beat): return 'stands still'     # the bar has come to its end, or it is stuck
            if now - self.asked > (20, 60, 120, 240, 300)[min(self.skips, 4)]: return 'moves on'     # it never comes to rest
        gaps = self.BEATS if self.did else self.CALM; return 'quiet' if self.then and self.due <= now and now - max(self.stirred, self.asked, self.did) > gaps[min(self.beats, len(gaps) - 1)] else ''     # nobody knows why nothing goes on there

    def begins(self, now, why=''): self.why = why; self.asks += 1; self.asked = now; self.had, self.due = self.due, 0; self.going = self.last; self.going_words = self.read

    def ends(self, now, how, rest=None, told=''):
        """What came of a look. 'help', 'skip', 'way': somebody needed it for something else, so it looks once more. 'fail': it could not."""
        if how == 'way': self.wait, self.due = now + .3, self.had; self.ways += 1; return
        if how == 'fail': self.fails += 1; self.ways = 0; self.wait = now + self.AGAIN[min(self.fails, len(self.AGAIN)) - 1]; self.due = self.wait if self.then or self.had else 0; return
        self.beats = self.beats + 1 if how == 'skip' and self.why in ('quiet', 'nothing') else 0; self.fails = self.ways = 0; self.trouble = ''; self.sought = self.hidden or self.sought
        if how == 'skip': self.learns(); self.felt = True
        self.seen = self.going; self.heard = self.going_words if self.going_words is not None else self.heard
        if how == 'help': self.skips, self.wait, self.helps, self.told, self.helped = 0, 0, self.helps + 1, told or self.told, now
        else: self.skips += 1; gaps = self.GAPS if self.then else self.HELPS; self.wait = now + gaps[min(self.skips, len(gaps)) - 1]
        if rest: self.rests(now, rest)
        elif how == 'skip' and self.had > now: self.due = self.had     # it looked before the time was over, and the time still counts
    hand = None     # where its own last step left the mouse
    flow = None     # the workflow that it is doing there (workflows.py)
    going = going_words = None; had = 0; secret = False     # secret: it began while somebody else was on the line, so it is never written down

    def rests(self, now, rest):
        """It looks again at that time. Something on the whole screen, such as a clock, waits for nothing else, for there anything may change."""
        self.due = now + rest; self.wait = max(self.wait, now + min(rest, 5)) if self.box else self.due

    def over(self, now):
        """Why nobody needs this any more. Empty: it goes on."""
        if self.asks >= self.MOST: return f'I looked at it {self.MOST} times now'
        if self.due > now: return ''
        return 'nothing happened there any more' if now - max(self.stirred, self.asked) > (240 if self.then else 40) * MINUTE else ''
