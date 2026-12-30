"""What its owner wants to be reminded of, and when. "Remind me tomorrow at 11 that the free videos expire."

reminders.json beside the other notes of Jarvis, only on this Mac. It is there again after a restart, and it counts by the clock of the Mac, so also what was due while the Mac slept comes up, only later.
Nothing in here sees the screen, draws or makes a sound. jarvis.py does that (remind_line, rings, heeds)."""
import calendar, datetime, difflib, json, os, re, threading
import vigil

MOST, LONG, TIMES = 200, 200, 3     # so many at once, so long is one of them, and so often it comes up when nobody answers
AGAIN = 600     # when it comes up again after nobody answered, and what "later" means
WAYS = {'Done': None, 'In 10 minutes': 600, 'In an hour': 3600}     # what stands on its card to press
LINE = re.compile(r'remind +(?:(?:\d{4}-\d\d?-\d\d?[ T,]+\d{1,2}[:.]\d\d|in +(?:\d|an? |half )|off\b)[^|]*\|\s*\S|(?:all|show|list|done|again\b[^|]{0,30})\W*$)', re.I)     # a line of Claude, and not a sentence such as "Remind her in the morning"
SHELF = re.compile(r"(?:(?:ok|okay|so|and|please|jarvis|can you|could you)\b\W*)*(?:(?:show|list|read|see|tell|give|what|which)\b (?:(?:me|us|are|is|all|of|my|the|our|current|active|pending|upcoming)\b ?)*reminders?(?: (?:do|did|have) (?:i|we)\b.{0,12}| (?:are|is) (?:there|set|on|left)\b.{0,10})?|(?:all )?(?:of )?my reminders|(?:do|have) (?:i|we) (?:have |got )?(?:any |some )?reminders?(?: (?:today|tomorrow|left|set))?)(?: (?:now|please|man|bro))*\W*", re.I)
_YES = r"(?:ok|okay|done|got it|thanks|thank you|yes|yeah|yep|noted|seen|cool|fine|great|good|all ?right|right|i know|i saw (?:it|that)|i did (?:it|that)|already done|it(?:'s| is) done|stop(?: it)?|enough|close (?:it|this|that)|clear (?:it|this|that))"
SEEN = re.compile(rf"{_YES}(?:\W+(?:{_YES}|jarvis|man|bro|now|then|already))*\W*", re.I)
SMALL = {w: str(n) for n, w in enumerate('one two three four five six seven eight nine ten eleven twelve'.split(), 1)} | {'fifteen': '15', 'twenty': '20', 'thirty': '30', 'forty': '40', 'fifty': '50', 'sixty': '60'}
LATER = re.compile(r"(?:(?:ok|okay|no|not now|please|jarvis|yes|yeah|and|just)\b\W*)*(?:(?:remind|tell|show|ask) me\b ?|snooze\b(?: (?:it|this|that))? ?)?(?:(?:again|later|once more|that)\b ?)*(?:(?:in|after|for|by|another)\b ?)*(?P<n>\d+|an?|half(?: an?)?)? ?(?P<u>min(?:ute)?s?|hours?|hrs?)?(?: (?:again|later|please|more|man|bro|jarvis))*\W*", re.I)


def seconds(words):
    """How long "20 minutes", "an hour" or "half an hour" is. None: no such time stands there."""
    w = re.sub(r'\b[a-z]+\b', lambda m: SMALL.get(m[0], m[0]), words.lower().strip()); w = re.sub(r'\bhalf an? hour\b', '30 min', w); w = re.sub(r'\b(\d+) and a half hours?\b', lambda m: f'{int(m[1]) * 60 + 30} min', w); w = re.sub(r'\ban? (?=hour|min)', '1 ', w)
    m = re.match(r'(?:for |in |again in |after |another )*(\d+(?:[.,]\d+)?) ?(s(?:ec(?:ond)?s?)?|m(?:in(?:ute)?s?)?|h(?:(?:ou)?rs?)?|d(?:ays?)?|w(?:eeks?)?)\b', w)
    return float(m[1].replace(',', '.')) * {'s': 1, 'm': 60, 'h': 3600, 'd': 86400, 'w': 604800}[m[2][0]] if m else None


def reply(low):
    """What they say to the one on the card: ('done', None), ('later', seconds), or None when it is about something else."""
    low = low.lower().strip(' .,!?')
    if SEEN.fullmatch(low): return 'done', None
    w = re.sub(r'\b[a-z]+\b', lambda m: SMALL.get(m[0], m[0]), low); m = LATER.fullmatch(w)
    if not m or not re.search(r'\b(?:remind|snooze|later|again|minutes?|mins?|hours?|hrs?|not now)\b', w) or bool(m['n']) != bool(m['u']): return None
    return 'later', seconds(re.sub(r'^half(?: an?)?$', 'half an', m['n']) + ' ' + m['u']) if m['n'] else AGAIN


# ---- the time
def clocked(at): return datetime.datetime.fromtimestamp(at).strftime('%-I:%M %p')
def when(at, now):
    """That time in words: "at 5:30 PM", "tomorrow at 9:00 AM", "on Friday at 9:00 AM"."""
    a, n = datetime.datetime.fromtimestamp(at), datetime.datetime.fromtimestamp(now); days = (a.date() - n.date()).days
    if 0 <= at - now < 90 * 60: m = max(1, round((at - now) / 60)); return f'in {m} minute{"s" * (m > 1)}, at {clocked(at)}'
    day = '' if not days else 'tomorrow ' if days == 1 else 'yesterday ' if days == -1 else f'on {a:%A} ' if 1 < days < 7 else f'on {a.day} {a:%B} ' + (f'{a.year} ' if a.year != n.year and days > 300 else '')
    return f'{day}at {clocked(at)}'


EVERY = {'day': 'every day', 'weekdays': 'on weekdays', 'week': 'every week', 'month': 'every month'}
def often(words):
    """day, weekdays, week, month, or '' for once."""
    w = words.lower()
    if re.search(r'\bweek ?days?\b|\bworking days?\b|\bmon\w* (?:to|-) fri', w): return 'weekdays'
    m = re.search(r'\b(?:every|each) (day|morning|evening|night|noon|week|month|(?:mon|tues|wednes|thurs|fri|satur|sun)day)\b|\b(daily|weekly|monthly)\b', w)
    return '' if not m else {'daily': 'day', 'weekly': 'week', 'monthly': 'month', 'week': 'week', 'month': 'month'}.get(m[1] or m[2], 'week' if (m[1] or '').endswith('day') and m[1] != 'day' else 'day')


def following(at, every, now, day=None):
    """The next time after `now` of one that comes again and again. A month without a 31st has it on its last day."""
    a = datetime.datetime.fromtimestamp(at); day = day or a.day
    while a.timestamp() <= now:
        if every == 'month':
            y, m = a.year + a.month // 12, a.month % 12 + 1; a = a.replace(year=y, month=m, day=min(day, calendar.monthrange(y, m)[1]))
        else: a += datetime.timedelta(7 if every == 'week' else 1)
        while every == 'weekdays' and a.weekday() > 4: a += datetime.timedelta(1)
    return a.timestamp()


def read(rest, now):
    """What stands behind `remind`: ('all',), ('done',), ('again', seconds), ('off', words) or ('new', time, text, how often). None: that is no such line. A time that is over is a ValueError."""
    head, _, text = (x.strip() for x in rest.partition('|')); low = head.lower().strip(' .:'); text = ' '.join(text.split()).strip(' "“”')
    if re.fullmatch(r'(?:all|show|list)', low): return ('all',)
    if low == 'done': return ('done',)
    if low.startswith('again'): return 'again', seconds(low[5:].strip()) or AGAIN
    if re.match(r'off\b', low): return ('off', text or head[3:].strip()) if text or head[3:].strip() else None
    m = re.match(r'(\d{4})-(\d\d?)-(\d\d?)[ T,]+(\d{1,2})[:.](\d\d)(?::\d\d)?(?: *([ap])\.?m\b\.?)?(.*)', head, re.I); s = None if m else seconds(low)
    if not text or not (m or s): return None
    if s: return 'new', now + s, text, often(low)
    h = int(m[4]); h = h % 12 + 12 * (m[6].lower() == 'p') if m[6] and h < 13 else h
    try: at = datetime.datetime(int(m[1]), int(m[2]), int(m[3]), h, int(m[5])).timestamp()
    except (ValueError, OverflowError): raise ValueError('there is no such day or time')
    every = often(m[7])
    if every == 'weekdays' and datetime.datetime.fromtimestamp(at).weekday() > 4: at = following(at, every, at)
    if at <= now - 60 and every: at = following(at, every, now)
    if at <= now - 60: raise ValueError(f'that time is over, because now it is {datetime.datetime.fromtimestamp(now):%Y-%m-%d %H:%M}')
    if at > now + 5 * 366 * 86400: raise ValueError('that is more than five years away')
    return 'new', at, text, every


# ---- the list
class Shelf:
    def __init__(self, file): self.file, self.pen, self.rows = file, threading.RLock(), []; self.load()

    def load(self):
        try:
            with open(self.file, encoding='utf-8') as f: rows = json.load(f)
            self.rows = [r for r in rows if isinstance(r, dict) and isinstance(r.get('at'), (int, float)) and isinstance(r.get('text'), str) and isinstance(r.get('id'), int)]
        except FileNotFoundError: pass
        except (OSError, ValueError, TypeError):     # it cannot be read. It is put aside and not written over, because somebody counts on what is in it
            try: os.replace(self.file, self.file + '.broken')
            except OSError: pass

    def keep(self, rows):
        """First onto the disk and then into the head, so that nothing is promised that a restart would forget."""
        new = self.file + '.new'
        with os.fdopen(os.open(new, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w', encoding='utf-8') as f: json.dump(rows, f, ensure_ascii=False)
        os.replace(new, self.file); self.rows = rows

    def add(self, at, text, every='', now=0):
        with self.pen:
            text = text if len(text) <= LONG else text[:LONG - 1].rstrip() + '…'; same = next((r for r in self.rows if r['text'].lower() == text.lower() and abs(r['at'] - at) < 60 and r['every'] == every and not r.get('missed')), None)
            if same: return same
            rows = [r for r in self.rows if not (r.get('missed') and now - r['at'] > 7 * 86400)]
            if len(rows) >= MOST: raise ValueError(f'there are {MOST} reminders already')
            row = {'id': max((r['id'] for r in self.rows), default=0) + 1, 'at': at, 'text': text, 'every': every, 'day': datetime.datetime.fromtimestamp(at).day, 'again': 0, 'rung': 0}; self.keep(rows + [row]); return row

    def get(self, id): return next((r for r in self.rows if r['id'] == id), None)
    def change(self, id, **new):
        with self.pen: self.keep([{**r, **new} if r['id'] == id else r for r in self.rows]); return self.get(id)

    def due(self, now):
        """The one that has waited longest for its time."""
        return min((r for r in self.rows if not r.get('missed') and (r.get('again') or r['at']) <= now), key=lambda r: r.get('again') or r['at'], default=None)

    def done(self, id, now):
        """They have seen it. One that comes again and again waits for its next time."""
        with self.pen:
            r = self.get(id)
            if r and r['every']: return self.change(id, at=following(r['at'], r['every'], now, r.get('day')), again=0, rung=0)
            self.keep([x for x in self.rows if x['id'] != id])

    def later(self, id, at): return self.change(id, again=at, rung=0, missed=False)
    def unanswered(self, id, now):
        """Its card went away and nobody said or pressed anything. It comes up again, but not for ever: then it only stands in the list as missed."""
        r = self.get(id)
        if not r: return
        if r.get('rung', 0) + 1 < TIMES: return self.change(id, again=now + AGAIN, rung=r.get('rung', 0) + 1)
        return self.done(id, now) if r['every'] else self.change(id, missed=True, again=0)

    def find(self, words):
        """Those that these words mean. The words may differ a little, because they were heard and not read."""
        if re.fullmatch(r'\W*(?:all|everything|all of them|all (?:my |the )?reminders)\W*', words, re.I): return list(self.rows)
        parts = lambda t: [w for w in re.findall(r"[^\W_]+", t.lower()) if w not in ('the', 'a', 'an', 'to', 'my', 'of', 'for', 'at', 'on', 'in', 'about', 'reminder', 'remind', 'me', 'one', 'that', 'is', 'and')]
        want = parts(words); near = lambda w, t: any(w == x or len(w) > 3 and difflib.SequenceMatcher(None, w, x).ratio() > .78 for x in t)
        marks = [(sum(near(w, parts(r['text']) + parts(when(r['at'], r['at'] - 9e6))) for w in want) / len(want), r) for r in self.rows] if want else []; best = max((m for m, _ in marks), default=0)
        return [r for m, r in marks if m == best] if best >= .5 else []

    def off(self, ids):
        with self.pen: self.keep([r for r in self.rows if r['id'] not in ids])

    def told(self, r, now): return f'{when(r["at"], now)}' + (f', {EVERY[r["every"]]}' if r['every'] else '')
    def card(self, now):
        """The list, as it stands on the card."""
        rows = sorted(self.rows, key=lambda r: (not r.get('missed'), r.get('again') or r['at']))
        if not rows: return 'No reminders yet.\nSay: remind me tomorrow at 10 to call Rohan.'
        up = lambda t: t[:1].upper() + t[1:]
        return '\n'.join(f'- {"Missed " if r.get("missed") else ""}{(lambda t: t if r.get("missed") else up(t))(when(r.get("again") or r["at"], now))}{", " + EVERY[r["every"]] if r["every"] else ""} | {r["text"]}' for r in rows[:12]) + (f'\n- And {len(rows) - 12} more' if len(rows) > 12 else '')
