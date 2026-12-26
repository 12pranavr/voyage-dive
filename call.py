"""Helps its owner in a sales call. The small app Jarvis Calls hears what the program of the call plays and gives only words, see Far. When it may not, and the notetaker of Wispr Flow runs, that app writes down on this Mac who says what, and this reads along.
Nothing of a call is written to a file or sent away. What to answer to "too expensive" and the like stands in this file, so it is on the screen in the moment it is needed."""
import collections, difflib, glob, json, os, re, threading, time

MEETINGS = os.path.expanduser('~/Library/Application Support/Wispr Flow/meetings/')
_MY = r"(?:my|our|the)"
_SO = r"(?:(?:a|way|very|too|really|quite|so|bit|little|just|also|pretty|still|slightly|on|the|side|kind|of) ){0,5}"
_PRICE = r"(?:price|pricing|prices|rates?|costs?|quote|quotation|offer|amount|charges|fees?|package)"
_WHO = r"(?:boss|partners?|wife|husband|father|dad|brother|mother|family|team|manager|directors?|md|ceo|owner|management|co-?founders?|founders?|board|marketing (?:team|head|manager)|head|seniors?)"

# What the other side says, how that is called on the card, and what to do about it. The first one that fits counts. Every point has to be read in a second, while somebody is waiting for an answer.
TACTICS = {
    'ready': (rf"\b(?:when|how) (?:can|do|shall|should|will|could) (?:we|you|i) (?:start|begin|proceed|go ahead|book|pay)\b|\bwhat(?:'s| is| are) the next steps?\b|\b(?:let'?s|we can|can we|we want to|i want to) (?:do it|start|go ahead|proceed|begin|sign)\b|\b(?:send|share)(?: (?:me|us))? (?:the |your )?(?:invoice|contract|agreement|bank details|payment (?:link|details))\b", 'They are ready. Stop selling',
              'Say: “Great. Shall we start on Monday?”', 'Fix three things: the date, the first payment, who answers for them'),
    'others': (r"\b(?:another|other|different|existing|current|cheaper) (?:agency|agencies|vendors?|company|companies|studios?|freelancers?|production house|quotes?|editors?)\b|\balready (?:have|working with|work with|using|tied up|signed)\b|\bin ?-?house (?:team|editor|guy|person)\b|\b(?:someone|somebody) else (?:is|does|for|who|at)\b|\bcomparing\b|\bcheaper (?:elsewhere|somewhere|option|than you)\b", 'They look at somebody else',
               'Never talk badly about them', 'Ask: “What do you like there? What is missing?”', 'Show the film of yours that is closest to their work', 'Offer one test video, then they compare'),
    'discount': (rf"\bdiscounts?\b|\b(?:best|final|last) (?:price|rate|offer)\b|\bnegotia\w+|\b(?:lower|reduce|decrease|cut|bring down) (?:the |your |this |that )?{_PRICE}\b|\b{_PRICE} (?:down|lower|kam|kadime)\b|\b(?:do|make) it (?:for|in) less\b|\bcome down\b|\b(?:kam|kadime) (?:kar|maa?d)\w*", 'They want it cheaper',
                 'Never just cut. Trade', 'Say: “I can do that if we take one video out.”', 'Then stay quiet and let them answer'),
    'price': (rf"\b(?:expensive|costly|pricey|overpriced|meh[ae]nga|mahanga|dubaari)\b|\b{_PRICE}(?:'s| is| are| was| seems?| looks?| feels?| sounds?)? {_SO}(?:high|much|big|steep)\b|\b(?:it|that|this)(?:'s| is) {_SO}too (?:much|high)\b|\b(?:out of|over|above|beyond|not in|not within) {_MY} budget\b|\b(?:can'?t|cannot|can not|couldn'?t) afford\b"
              r"|\b(?:no|not|don'?t have|do not have|limited|tight|less) (?:(?:that|the|a|enough|so|this|much|any|kind|of) ){0,4}(?:budget|money|funds)\b|\bbudget (?:is|was) (?:(?:very|too|a|bit|little|quite) ){0,3}(?:low|less|tight|small|limited)\b|\b(?:zyada|jaa?sti) (?:hai|ho|lag|ide|aa)\w*", 'They said: too expensive',
              'Stay calm. No discount yet', 'Say: “I hear you. Too much compared to what?”', 'Ask: “What is one new client worth to you?”', 'Then offer less for less | never the same for less'),
    'charge': (rf"\bhow much (?:do|does|will|would|is|are|for|it|you)\b|\bwhat(?:'s| is| are| will be| would be) (?:the |your )?(?:(?:total|final|approximate|rough|exact) )?{_PRICE}\b|\bwhat do you charge\b|\bkitna (?:hai|hoga|lagega|charge|paisa)\b|\beshtu (?:aagut\w+|charge|ide|duddu)\b", 'They ask for the price',
               'First ask: “What should the film do for you?”', 'Then one number, calm | no “just”, no “only”', 'Say what is in it, then stop talking'),
    'decides': (rf"\b(?:ask|check with|talk to|speak (?:to|with)|discuss (?:it |this |that )?with|run (?:it|this) by|confirm with|show (?:it|this) to) {_MY} {_WHO}\b|\bnot (?:my|the only one) (?:decision|call|who decides)\b|\b{_WHO} (?:has|have|needs?|will have) to (?:decide|approve|see|agree)\b|\bneeds? (?:an )?approval\b", 'Somebody else decides',
                'Say: “Makes sense. What will they ask first?”', 'Offer a short call with both of them', 'Give them three points to take along'),
    'think': (r"\b(?:think|thinking) (?:about|over|on) (?:it|this|that)\b|\blet (?:me|us) think\b|\bget back to you\b|\blet you know\b|\b(?:need|give (?:me|us)) (?:some|a little|little|more|a few) (?:time|days)\b|\bsleep on it\b|\bnot (?:so |very |really |100 percent )?(?:sure|convinced)\b", 'They want to think about it',
              'Say: “Sure. What exactly do you want to think about?”', 'Price, trust or timing? | solve that one now', 'Fix the next call: a day and a time'),
    'later': (r"\bnot (?:right )?now\b|\bnot at the moment\b|\bnot the right time\b|\bon hold\b|\b(?:let'?s|maybe|may be|we can|we'll|we will|can we|could we)\b[^.?!]{0,30}\b(?:later|next (?:month|quarter|year)|after (?:the )?(?:diwali|pongal|sankranti|ugadi|holi|new year|festival|season|launch))\b|\b(?:too|very|so|really) busy\b", 'They say: not now',
              'Say: “Fair. What will be different then?”', 'Ask what waiting costs them every month', 'Offer something small now: one video'),
    'trust': (r"\bguarantee\w*\b|\bhow (?:do|can|will) (?:i|we) (?:know|trust|be sure)\b|\bwhat if (?:it|this|that|the)\b[^.?!]{0,30}(?:\bnot\b|n'?t\b|\bfails?\b)|\b(?:any|do you have|show (?:me|us)|some) (?:proof|results?|references?|case stud(?:y|ies)|testimonials?|examples?)\b|\brisky?\b|\bbad experience\b|\bwill (?:it|this) (?:really |actually )?work\b|\bdoes (?:it|this) (?:really |actually )?work\b", 'They are not sure it works',
              'Tell one true story: before, after, one number', 'Say: “Let us start with one video. Then you decide.”', 'Promise only what you can keep'),
    'send': (r"\b(?:send|share|mail|email|e-mail|whatsapp|forward)(?: (?:me|us|it|over|across)){0,2} (?:(?:the|your|some|all|a|more|that|those|on|few) ){0,3}(?:details?|proposal|quote|quotation|pdf|deck|portfolio|information|info|brochure|profile|samples?|presentation|everything|rate card|price list|links?)\b", 'They want it in writing',
             'Say: “Gladly. What must be in it so that you can decide?”', 'Fix the next call before you hang up', 'Send it today: one page, one price'),
    'no need': (r"\bnot interested\b|\b(?:don'?t|do not) (?:really )?(?:need|require) (?:it|this|that|any|a|videos?|more|your)\b|\bno need\b|\bwe(?:'re| are) (?:fine|happy|okay) (?:with|as|for)\b|\b(?:manage|managing|doing) (?:it ourselves|on our own)\b", 'They see no need',
                'Ask: “How do new clients find you today?”', 'Ask: “Are you happy with how many come?”', 'Still no? Thank them and leave the door open'),
}
# The same in Kannada and Hindi, the way ears for English write it down
ALSO = {'price': r"|\b(?:bele|rate|price|duddu) (?:tumba |bahala |swalpa |bahut )?(?:jaa?sti|hecch[ua]|zyada)\b", 'think': r"|\byoch(?:ane|isi|an)\w*|\bsoch(?: ke| kar|te| lete?| lenge)\b",
        'decides': r"|\b(?:partner|palu ?dar\w*|boss|manager|appa|papa|husband|wife)\b(?: \w+){0,2} (?:kel|puch|pooch)\w*"}
TACTICS = {k: (re.compile(v[0] + ALSO.get(k, ''), re.I), v[1], v[2:]) for k, v in TACTICS.items()}

_UNIT = r"(?:k|lakhs?|lacs?|crores?|thousand)"
_MONEY = r"(?:rupees|rs|inr|dollars|bucks)"
_PER = r"(?: (?:per|an?|each|every|for (?:one|an?|each|every)) (?:month|week|year|video|reel|film|ad|shoot|day))?"
_COUNTED = r"(?! ?%| (?:followers?|views?|subscribers?|people|persons?|likes?|users?|customers?|clients?|visitors?|members?|impressions?|times|percent|km|kilometers?|copies|units?|pieces|products?|orders?|employees|reels?|videos?|films?|posts?|shops?|stores?|students?|square)\b)"     # "two lakh followers" is no money
_NUM = r"(?:\d[\d,.]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)"
_DAY = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|may|june|july|august|september|october|november|december|week|month|quarter|year|diwali|pongal|sankranti|ugadi|holi|new year)"
# What is worth a note: a word for it, and what has to be said. Only the words of the other side get onto the card, never something that was made up from them.
FACTS = [('Budget', re.compile(rf"(?:\b(?:rs|inr)\.? ?|[₹$] ?)\d[\d,.]*(?: ?{_UNIT}\b)?(?: {_MONEY}\b)?{_PER}|\b{_NUM}(?: {_NUM})? ?{_UNIT}\b(?: {_MONEY}\b)?{_COUNTED}{_PER}"
                                rf"|\b{_NUM}(?: {_NUM})?(?: ?(?:{_UNIT}|hundred))? {_MONEY}\b{_PER}|\b(?:\d{{1,2}},\d{{2}},\d{{3}}|\d{{1,3}},\d{{3}}|\d{{5}})\b{_COUNTED}{_PER}", re.I)),
         ('Wants', re.compile(rf"\b{_NUM}(?: (?:or|to) {_NUM})? (?:[a-z]+ )?(?:reels?|videos?|films?|ads?|posts?|shoots?|episodes?|shorts?|campaigns?)(?: (?:a|per|every|each) (?:week|month|day|year))?\b", re.I)),
         ('Problem', re.compile(r"\b(?:(?:our|my|the|main|biggest|only) (?:problem|issue|challenge|pain point) (?:is|was)|we(?:'re| are)(?: \w+)? (?:struggling|facing|not getting|not happy)|we (?:don'?t|do not|didn'?t) get) (?P<x>.+)", re.I)),
         ('Needs', re.compile(r"\b(?:we|i)(?:'re| are| am|'m)? (?:(?:also|really|just|mainly|basically|actually|only|now) )*(?:need|want|require|looking for|planning(?: for| on)?|would like)(?: to (?:have|get|make|do|see|create|shoot|show))?(?: (?:some|a|an|the))? (?P<x>.+)", re.I)),
         ('When', re.compile(rf"\b(?:by|before|until|till|from|end of|after|on|in|for)(?: the)?(?: (?:next|this|coming|end of|first|second|last|week of))*(?: the)? {_DAY}\b(?: \d+)?|\bnext {_DAY}\b|\btomorrow\b", re.I)),
         ('Decides', re.compile(rf"\b(?:ask|check with|talk to|speak (?:to|with)|discuss (?:it |this |that )?with|confirm with) (?P<x>{_MY} {_WHO})\b", re.I))]
_FILLER = re.compile(r"^(?:(?:uh|um|like|so|and|but|you know|basically|actually|something|maybe|i mean|that|to|for|about|of|okay|ok|yeah|right|just)\b[ ,]*)+", re.I)


def short(text, most=8):
    """The first words of it, up to where a new thought begins."""
    text = re.split(r"(?<!\brs)[.?!;](?!\d)|,? (?:but|because|so that|and then|which|if|since|and (?:we|i|they|it))\b", _FILLER.sub('', text.strip()), 1, re.I)[0].strip(' ,'); w = text.split()
    return ' '.join(w[:most]) + ('…' if len(w) > most else '')


def notes(sentence):
    """What of one sentence is worth a note: (word for it, their words)."""
    out = []
    for word, what in FACTS:
        m = what.search(sentence)
        if not m: continue
        text = short(m['x'] if 'x' in what.groupindex else m[0])
        if len(text) > 2 and not (word == 'Needs' and any(w == 'Wants' for w, _ in out)): out.append((word, re.sub(r'^(?:my|our)\b', 'their', text, flags=re.I)))
    return out


# The ears for a call know Indian English, but not every word that is said here. These they write wrong again and again.
MISHEARD = [(re.compile(a, re.I), b) for a, b in (
    (r"\b(?:lax|lacks|lags)\b(?= (?:per|a|for|every|each|only|total|budget)\b|[.,?!]|$)", 'lakhs'), (r"\b(half|\d+|one|two|three|four|five|six|seven|eight|nine|ten|few|some) (?:lax|lacks|lags)\b", r'\1 lakhs'),
    (r"\b(after|before|by|until|till|around|for) the valley\b", r'\1 Diwali'),
    (r"\b(need|want|make|do|get|give us|give me|take|about|around|only|at least|minimum) for ((?:short |long |small )?(?:reels?|videos?|films?|ads?|posts?|shorts?))\b", r'\1 four \2'),
    (r"\b(\d+|two|three|four|five|six|seven|eight|nine|ten|twelve|few|some|more) (?:reals?|rails|wheels|deals)(?= (?:per|a|every|each|for|and)\b)", r'\1 reels'))]
def put_right(text):
    for a, b in MISHEARD: text = a.sub(b, text)
    return text


NEVER = -10 ** 6
class Call(threading.Thread):
    """Follows the call that is going on right now, if there is one."""
    def __init__(self, folder=MEETINGS):
        super().__init__(daemon=True); self.folder, self.open = folder, False     # open: only while Jarvis is awake it reads along
        self.pen = threading.Lock(); self.forget()

    def forget(self):
        self.file, self.at, self.node, self.changed, self.began = '', 0, 0, -999, 0     # which notes, how far they were read, and when something was last added
        self.till = {}     # up to when each side was heard, so that no line counts twice, however the file is written
        self.said, self.news, self.notes, self.told = collections.deque(maxlen=900), collections.deque(maxlen=12), [], {}     # (when, who, words), what happened since somebody asked, what the other side wants, and when each piece of advice was last given
        self.theirs, self.line = collections.deque(maxlen=8), ''     # the last pieces of the other side, and their sentence that has no end yet
        self.own, self.saying, self.past = False, '', NEVER     # whether Jarvis hears this call by itself, what they are saying right now, and up to where that has brought advice already

    @property
    def on(self): return bool(self.file) and time.time() - self.changed < 90     # also when nobody speaks for a while

    def recent(self): return bool(self.said) and time.time() - self.changed < 2400

    def run(self):
        while True:
            time.sleep(.5 if self.on else 2.5)
            if not self.open: continue
            try: self.look()
            except (OSError, ValueError, KeyError, TypeError, AttributeError): pass     # a form of these notes that this does not know. Then there is no help, and nothing else breaks

    def newest(self):
        """The notes that somebody is writing at this moment."""
        now, found = time.time(), []
        for f in glob.glob(self.folder + '*/live.ndjson'):
            try: found.append((os.path.getmtime(f), f))
            except OSError: pass
        at, f = max(found, default=(0, '')); return f if now - at < 20 else ''

    def look(self):
        if self.own and self.on and (any(w == 'them' for _, w, _ in list(self.said)) or not self.flows(self.newest())): return     # it hears this one by itself. Never both, or every sentence would count twice. Only when Flow hears them and it does not, Flow counts from then on
        if self.own or not self.on:
            f = self.newest()
            if not f: return
            if f != self.file:
                with self.pen: self.forget(); self.file, self.began = f, time.time()
        s = os.stat(self.file); first = not self.node; fresh = self.node != s.st_ino or s.st_size < self.at     # just found, or written anew as a whole, which Flow does at least at the end
        if not fresh and s.st_size == self.at: return
        with open(self.file, 'rb') as o: o.seek(0 if fresh else self.at); raw = o.read()
        end = raw.rfind(b'\n') + 1; rows = []
        for l in raw[:end].split(b'\n'):
            try: r = json.loads(l) if l.strip() else {}
            except ValueError: continue
            who = r.get('speaker') if isinstance(r, dict) else None
            if isinstance(who, dict) and str(r.get('text') or '').strip(): rows.append(((r.get('endEpochMs') or 0) / 1000 or (0 if fresh else time.time()), 'them' if who.get('source') == 'system' else 'me', ' '.join(str(r['text']).split()), (r.get('startEpochMs') or 0) / 1000))
        with self.pen:
            if fresh: self.said.clear()
            self.node, self.at, self.changed = s.st_ino, end if fresh else self.at + end, s.st_mtime
            for when, who, text, start in rows:
                self.said.append((when, who, text)); last = self.till.get(who, 0); self.till[who] = max(last, when)
                if not first and (not fresh or when > last) and time.time() - when < 30: self.hears(when, who, text, start)     # what was said before it came, or while it slept, is known, but nobody needs an answer to that any more

    def flows(self, f):
        """Whether something of the other side stands in these notes since the call began."""
        if not f: return False
        with open(f, 'rb') as o: o.seek(max(0, os.path.getsize(f) - 20000)); rows = o.read().split(b'\n')
        for l in rows[-60:]:
            try: r = json.loads(l) if l.strip() else {}
            except ValueError: continue
            if isinstance(r, dict) and isinstance(r.get('speaker'), dict) and r['speaker'].get('source') == 'system' and (r.get('endEpochMs') or 0) / 1000 > self.began + 1: return True
        return False

    # ---- when Jarvis hears it by itself
    def begins(self, name):
        """A call begins, or the same one goes on after a short break."""
        now = time.time()
        with self.pen:
            if self.file != name: self.forget(); self.file, self.began, self.own = name, now, True
            self.changed = now

    def lives(self):
        """It is still going on, also when nobody says anything."""
        if self.own: self.changed = time.time()

    def adds(self, who, text, start=0, sure=1):
        """Somebody has said this. Of a language that they do not know, the ears make some English words and are not sure of them. So nothing of that becomes a note."""
        text, now = put_right(text), time.time()
        with self.pen:
            if not self.own: return
            self.changed = now; self.said.append((now, who, text))
            if who == 'them': self.saying = ''
            if who == 'me' or sure >= .62: self.hears(now, who, text, start)
            else: self.advise(now, text.replace(',', '')); self.ends(); self.theirs.append((now, text.replace(',', ''))); self.past = NEVER     # it hears single words there, with a comma behind each

    def catches(self, text):
        """What they are saying right now. The ears may still change it, but for advice it is enough, because there every second counts."""
        with self.pen:
            if self.own: self.saying = put_right(text); self.changed = time.time(); self.advise(self.changed, self.saying)

    def mark(self, text=''):
        """A note that its owner wants. Without words of their own it is what the other side said last. Gives back what was noted."""
        with self.pen:
            text = ' '.join(text.split()[:14]) or short(self.saying or next((t for _, who, t in reversed(self.said) if who == 'them'), ''), 12)
            if text: self.notes = ([n for n in self.notes if n[1].lower() != text.lower()] + [('Note', text)])[-6:]; self.news.append(('note', 'Note'))
            return text

    # ---- what it means
    def advise(self, when, text):
        """What to do about what they just said. While a sentence still grows, only what comes behind the last advice brings a new one, so the card does not jump."""
        before = ' '.join(t for w, t in self.theirs if when - w < 12); both = (before + ' ' + text).strip(); own = len(both) - len(text)
        for kind, (what, *_) in TACTICS.items():
            if when - self.told.get(kind, -999) < 100 or kind == 'ready' and when - self.began < 300: continue
            m = next((m for m in what.finditer(both) if m.end() > len(before) and m.start() - own >= self.past), None)
            if m: self.told[kind] = when; self.past = m.end() - own; self.news.append(('advice', kind)); break

    def hears(self, when, who, text, start=0):
        """One more piece of the talk. The pieces of Flow are only a few words long, so they are read together with the ones just before."""
        if who == 'me':
            if len(text.split()) > 5: self.theirs.clear()     # an answer was given
            return self.ends()
        self.advise(when, text)
        if self.theirs and start and start - self.theirs[-1][0] > 1.6: self.ends()     # a pause ends a sentence as well
        self.theirs.append((when, text)); self.past = NEVER; self.line = (self.line + ' ' + text).strip()
        if text[-1] in '.?!' or len(self.line.split()) > 34: self.ends()

    def ends(self):
        """A sentence of the other side is complete: what of it is worth a note?"""
        line, self.line = self.line, ''
        for word, text in notes(line) if len(line.split()) > 2 else ():
            new = set(text.lower().strip('…').split()); old = next((n for n in self.notes if n[0] == word and (word in ('Decides',) or len(new & set(n[1].lower().strip('…').split())) * 2 >= len(new))), None)     # said once more, perhaps better
            if old and (old[1].lower() == text.lower() or word != 'Budget' and len(old[1]) >= len(text)): continue     # of a budget the last word counts
            if old: self.notes[self.notes.index(old)] = (word, text)
            else: self.notes = (self.notes + [(word, text)])[-6:]
            self.news.append(('note', word))

    def text(self, most=2400):
        """The last part of the talk, one row for each time somebody spoke."""
        rows = []
        with self.pen: said = list(self.said) + ([(0, 'them', self.saying)] if self.saying else [])     # also the sentence that they are in the middle of
        for _, who, text in said:
            if rows and rows[-1][0] == who: rows[-1][1] += ' ' + text
            else: rows.append([who, text])
        out = []
        for who, text in reversed(rows):
            most -= len(who) + len(text) + 3
            if most < 0: left = len(text) + most; out.append(f'{who}: … {text[-left:]}' if left > 40 and not out else '…'); break     # never more than that, however long one of them talks
            out.append(f'{who}: {text}')
        return '\n'.join(reversed(out))


class Far(threading.Thread):
    """Hears the other side of a call, with the small app Jarvis Calls. The sound comes from inside the Mac, so headphones make no difference, and nobody has to start a notetaker.
    The line is open only as long as Jarvis wants it: awake, in a call, and with its help not switched off. When it closes, the app hears nothing any more, and a while later it ends itself."""
    NOT = ['com.anthropic', 'in.voyage', 'com.openai', 'com.electron.wispr-flow', 'com.apple.speech', 'com.apple.VoiceOver']     # whose sound is never the other side, when everything is heard

    def __init__(self, call, wire, app):
        super().__init__(daemon=True); self.call, self.wire, self.app = call, wire, app     # wire: makes a line to that app. app: where it lies
        self.who, self.name, self.line, self.names, self.given = '', '', None, [], ''     # the program of the call, which call that is, the line while it hears, words that it should know, and the call that it left to Flow
        self.leave, self.state, self.speaks, self.spoke, self.asked, self.wrong, self.heard, self.doubted, self.last = '', {}, False, 0, False, '', '', 0, (None, False)     # what macOS says about its permission, what the app last told about itself, whether they speak, when that last changed, whether macOS's question is there, the last trouble, the call of which something was heard, and how often it had doubts
        self.deaf, self.mark, self.anew, self.still = 0, 0, 0, 15     # for how many seconds they have spoken without a single word coming, from when that counts, when the engine was last started again for it, and after how many seconds without any sign the app counts as stuck

    def there(self): return os.path.isdir(self.app)

    def wants(self, who, name=''):
        """From now on it hears that program, or nothing."""
        if (who, name) != (self.who, self.name): self.who, self.name = who, name; self.close()

    def close(self):
        w, self.line, self.speaks = self.line, None, False
        if w: w.cut()

    def run(self):
        while True:
            if self.who and self.there():
                try: self.follow(self.who, self.name)
                except Exception as e: self.who and self.tells(f'{type(e).__name__}: {str(e)[:120]}')     # an app that ended, or does not answer. It is tried again in a moment
                w, self.line, self.speaks = self.line, None, False
                if w: w.drop()
            time.sleep(15 if self.who and self.leave == 'no' else 1.5 if self.who else .3)

    def tells(self, what):
        """For whoever looks for a fault later. Never a word of the talk."""
        if what != self.wrong: self.wrong = what; print(f'{time.strftime("%H:%M:%S")} the call: {what}', flush=True)

    def asks(self, first=lambda: None):
        """Brings up macOS's own question whether this app may hear what the Mac plays. Only its owner can answer that. True: it was asked just now. `first` is done right before, and with False it is not asked now."""
        if self.asked or not self.there(): return False
        self.asked, w, new = True, self.wire(), False
        try:
            self.leave = w.ask(op='hello', wait=5).get('leave', '')
            if self.leave == 'not asked' and first() is not False: new = True; self.tells('macOS asks its owner for the sound'); self.leave = w.ask(op='ask', wait=600).get('leave', ''); self.tells('the sound is ' + {'yes': 'allowed'}.get(self.leave, 'not allowed')); self.leave == 'yes' and w.ask(op='quit', wait=5)     # begun afresh, the yes counts for certain
        except Exception as e: self.tells(f'macOS was not asked, {type(e).__name__}')
        w.drop(); self.asked = False; return new

    def follow(self, who, name):
        w = self.wire()
        try:
            for i in range(3):
                h = w.ask(op='hello', wait=5); self.leave, mine = h.get('leave', ''), h.get('mine', True)
                if mine: break
                time.sleep(.3)
            if not mine: self.given = name; w.drop(); return self.tells('it gives those words only to the Jarvis that Jarvis Start runs, and that is not this one. So I read what Flow writes')
            if self.leave in ('no', 'not asked'): w.drop(); return self.tells('no permission for the sound yet')
            names = [str(p.get('name') or '') for p in w.ask(op='programs', wait=5).get('programs') or []]
            w.ask(op='names', names=self.names[:300], wait=5); w.ask(op='listen', wait=5, **{'apps': begin(who, names), 'not': self.NOT})
        except Exception: w.drop(); raise
        if (who, name) != (self.who, self.name): return w.drop()     # it was over before it began
        self.line, self.doubted, self.deaf = w, 0, 0; self.call.begins(name); since = sign = time.time()
        while (who, name) == (self.who, self.name) and self.line is w:
            e = w.line(.5); self.call.lives()
            if not self.call.own: self.given = name; return self.tells('Flow hears it and I do not, so I read what Flow writes')
            if isinstance(e, dict): sign = time.time(); self.event(e, name)
            elif time.time() - sign > self.still: self.does('quit'); return self.tells('it was stuck, so it starts again')     # it says how it is every five seconds
            if self.unheard() > 25 and time.time() - self.anew > 180: self.anew = self.mark = time.time(); self.deaf = 0; self.tells('they speak and no words come, so its engine starts again'); self.does('again')
            if self.heard != name and self.doubted < 3 and time.time() - since > 25 * (self.doubted + 1): self.doubted += 1; self.doubts()

    def does(self, op, **q):
        """One request on a line of its own, because the other one only brings what is heard."""
        w = self.wire()
        try: return w.ask(op=op, wait=5, **q)
        except Exception as e: self.tells(f'{op} did not work, {type(e).__name__}'); return {}
        finally: w.drop()

    def unheard(self): return self.deaf + (time.time() - max(self.mark, self.spoke) if self.speaks else 0)     # so many seconds of speaking without a word of it

    def event(self, e, name):
        kind = e.get('ev')
        if kind == 'words':
            text, sure = ' '.join(str(e.get('text') or '').split()), e.get('sure', -1)
            if not text: return
            self.deaf, self.mark = 0, time.time()
            if self.heard != name: self.heard = name; self.tells('the first words of the other side are there')
            if e.get('final'): self.call.adds('them', text, e.get('from') or 0, sure if sure >= 0 else 1)
            else: self.call.catches(text)
        elif kind == 'voice':
            if self.speaks and not e.get('on'): self.deaf = self.unheard()
            self.speaks, self.spoke = bool(e.get('on')), time.time()
        elif kind == 'state':
            self.state = e; self.tells(('hears ' + (e.get('way') or 'nothing yet') if e.get('on') else 'waits for its program') + (', it plays' if e.get('plays') else ', it plays nothing') + (', sound comes' if e.get('flows') else ', no sound comes') + f', {e.get("rate", 0):.0f} Hz' + (f', opened {e["opens"]} times' if e.get('opens', 0) > 1 else '') + (', ' + str(e['trouble'])[:90] if e.get('trouble') else ''))

    def doubts(self):
        """Not a word so far. Is it quiet over there, or does it listen in the wrong place? When the Mac plays something and the program of the call seems silent, it listens to everything from now on."""
        w = self.wire()
        try:
            r = w.ask(op='compare', seconds=3, wait=9); a, b = r.get('all') or 0, r.get('apps') or 0; self.tells(f'not a word yet. Loudness of everything {a:.4f}, of its program {b:.4f}')
            if a > .003 and b < .0004: w.ask(op='tune', ways=['all', 'all clock'], wait=5)
        except Exception as e: self.tells(f'could not compare, {type(e).__name__}')
        w.drop()

    def close_by(self): return bool(self.line) and (self.speaks or time.time() - self.spoke < 1.2)     # they speak, or did a moment ago

    def theirs(self, said):
        """Whether these words only came out of the loudspeaker, because the other side has just said the same. The ears of Jarvis leave out what the Mac plays, but not always all of it. What a client says is never a wish or a yes."""
        if not self.line: return False
        same = said, len(self.call.said), self.call.saying, self.speaks, int(time.time())     # the same question comes fifty times a second
        if self.last[0] != same: self.last = same, self.echoes(said)
        return self.last[1]

    def echoes(self, said):
        now, mine = time.time(), re.findall(r"[a-z0-9']+", put_right(said).lower())
        with self.call.pen: other = re.findall(r"[a-z0-9']+", ' '.join([t for w, who, t in list(self.call.said)[-8:] if who == 'them' and now - w < 9] + [self.call.saying]).lower())
        if not mine or not other or len(mine) < 3 and not self.close_by() and now - self.spoke > 3: return False
        return sum(b.size for b in difflib.SequenceMatcher(None, mine, other, False).get_matching_blocks()) >= .75 * len(mine)


def begin(who, names):
    """How the names of all programs begin that belong to the one with the microphone. A browser plays through helpers, and macOS gives those a name of their own."""
    who = {'com.apple.safari': 'com.apple.WebKit', 'com.apple.facetime': 'com.apple.avconferenced'}.get(who.lower(), who); first = '.'.join(who.split('.')[:3])
    same = sorted({n[:len(first)] for n in names if n.lower().startswith(first.lower())} | {first})
    return same + (['org.mozilla'] if 'mozilla' in first.lower() else [])
