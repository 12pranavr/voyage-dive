"""Helps in a call without being asked. A second line to Claude knows only this one call. Every new piece of the talk goes to it, and it writes what to say now, what to ask back, how to go on, and what matters to the client, with the details.
It runs only while Jarvis is awake, follows a call and its help is not switched off. Nothing of it is written to a file, and nothing of one call ever gets into the next."""
import os, re, threading, time
from call import EMPTY
from mind import Mind

clock = lambda: time.clock_gettime(time.CLOCK_UPTIME_RAW)
ORDERS = os.path.dirname(os.path.abspath(__file__)) + '/live.txt'
ROW = re.compile(r'[\s>*•-]*\b(answer|say|ask|how|point|gone|ok)\b(?:\s*[:|]\s*|\s+|$)(.*)', re.I)
MOST = 10     # so many points fit under an answer
STAYS = re.compile(r'budget|price|decid|deadline|video|film|reel|worr|note', re.I)     # these go last when it gets too many
LATE = 4     # after so many seconds without a word of Claude there is an answer of this Mac


MARKS = '"“”'
def bare(text):
    """Without stars, and without the marks around the whole of it. Those around a part of it stay, or one of two would be missing: “Not my lock.” That is what they said?"""
    text = ' '.join(text.split()).strip(' *`')
    while text and (text[0] in MARKS or text[-1] in MARKS) and len(text.strip(MARKS)) and not any(x in MARKS for x in text.strip(MARKS)): text = text.strip(MARKS + ' *`')
    return '' if not text.strip(MARKS) else text
def words(text): return re.findall(r"[a-z0-9']+", text.lower())


class Board:
    """What stands on the card: what they just said and what to say to it now, and under that what matters to them."""
    def __init__(self): self.wipe()

    def wipe(self): self.title, self.say, self.ask, self.how, self.points, self.coming = '', [], [], [], {}, None; self.count = getattr(self, 'count', 0) + 1     # count: how many answers there were. coming: the title of an answer whose words are still on the way. Until then the one before stays

    def takes(self, line):
        """One line of Claude. Whether something on the card is different now."""
        m = ROW.match(line); what, text = (m[1].lower(), bare(m[2])) if m else ('', '')
        if what == 'answer': self.coming = text; return False
        if what in ('say', 'ask', 'how'):
            if not text: return False
            if self.coming is not None: self.title, self.say, self.ask, self.how, self.coming = self.coming, [], [], [], None; self.count += 1
            rows = getattr(self, what)
            if text in rows or len(rows) >= (1 if what == 'ask' else 2): return False
            rows.append(text); return True
        if what not in ('point', 'gone') or not text: return False
        label, _, more = (x.strip() for x in text.partition('|')); label = next((k for k in self.points if k.lower() == label.lower()), label[:1].upper() + label[1:])
        if what == 'gone': return self.points.pop(label, None) is not None
        if not label or not more or self.points.get(label) == more: return False
        self.points[label] = more     # a point that changes keeps its place
        while len(self.points) > MOST: del self.points[next((k for k in list(self.points)[:-1] if not STAYS.search(k)), next(iter(self.points)))]
        return True

    def card(self, points=None):
        """The text of the card. `points`: what is to stand below, as pairs."""
        rows = list(self.points.items()) if points is None else list(points)
        top = ([f'# {self.title}'] if self.title and (self.say or self.ask or self.how) else []) + [f'- Say | “{x}”' for x in self.say] + [f'- Ask | “{x}”' for x in self.ask] + [f'- How | {x}' for x in self.how]
        return '\n'.join(top + (['---'] if top and rows else []) + (['# Their points'] + [f'- {a} | {b}' for a, b in rows] if rows else []))


class Line(Mind):
    """The same way to Claude as the big one, with other orders."""
    def system(self):
        with open(ORDERS, encoding='utf-8') as f: return f.read()


class Live(threading.Thread):
    def __init__(self, call, brief, shows, cmd=None):
        """`call`: the talk. `brief`: gives what is known about this client and the studio. `shows`: something on the board is new. `cmd`: another program in place of Claude, for tests."""
        super().__init__(daemon=True); self.call, self.brief, self.shows, self.mind, self.board, self.open, self.whose = call, brief, shows, Line(cmd), Board(), False, lambda: ''     # whose: the client of this call
        self.file, self.checked, self.started = '', -99, -99; self.fresh()

    def fresh(self):
        """Nothing of one call gets into the next."""
        self.board.wipe(); self.wish = self.asks = ''; self.sorry = False; self.seen, self.early, self.waits, self.whole, self.judged, self.going, self.question, self.shown = set(), '', False, False, -999, False, False, -1     # seen: rows that went to Claude. early: a sentence that went there before it was finished. waits: they said something that Claude does not know yet. whole: all words of the answer are there, what follows are points. judged: when the last question was sent to which Claude has said all, and be it that there is nothing to add. going: Claude sees that they have not said all yet. question: they asked something in it, so the answer must not wait for long. shown: which answer stands on the card
        self.n, self.at, self.asked, self.gaps, self.missed, self.tried, self.took, self.known, self.covers = None, -999, 0, 0, False, False, None, set(), set()     # n: the question that is being answered. at: when the question was sent whose answer stands there. gaps: how many answers in a row were cut off before a word of them was there. took: seconds until the first line. known: notes of this Mac that Claude has made better ones of

    def run(self):
        while True:
            time.sleep(.06)
            try: self.turn()
            except (OSError, ValueError, RuntimeError) as e: self.n, self.missed = None, True; self.mind.trouble = type(e).__name__; time.sleep(2)     # without Claude there are still the answers of this Mac

    def turn(self):
        c, m, now = self.call, self.mind, clock()
        if not self.open or not c.on:
            if self.n is not None: m.hush(); self.n = None
            if m.p and not c.recent(): m.p.kill()     # the call is long over
            return
        if not m.signed:
            if now - self.checked > 60: self.checked = now; m.check()
            if not m.signed: return
        if c.file != self.file: self.file = c.file; self.fresh()
        if self.n is None:     # a new line is made while nobody waits for it: for the first question, for another client, and when the talk has become long
            if not m.p:
                if now - self.started > 15: self.started = now; m.start()
            elif m.turns and (m.strange(self.who()) or m.turns > 50 and now - self.asked > 20): m.drop()
        self.reads(now)
        with c.pen: rows, saying, notes = [r for r in c.said if r not in self.seen], c.saying, list(c.notes)
        if not m.turns and rows: old = [r for r in rows if r[0] < time.time() - 25]; self.seen.update(old); rows = rows[len(old):]     # said before it came. Claude reads it with the first question, but nobody needs an answer to it any more
        self.sends(rows, saying, notes, now)

    def who(self): return f'({self.file}) {self.whose()}'

    def wants(self, said):
        """Its owner asks by themself what to say now. That goes before everything else."""
        self.wish = said

    def writes(self, now):
        """Whether the words to say are still on the way. Until they are there the card stays as it is. So for all that they said there is one answer, and not first a general one, then a piece and then the whole."""
        if not self.mind.signed or self.mind.trouble: return False
        if self.waits: return now - self.call.moved < 8
        if self.n is None: return False
        return self.at != self.asked and not self.whole and now - self.asked < LATE

    def sees(self):
        """What Claude thinks about their last words. True: they are in the middle of something. False: they are through. None: it does not know yet."""
        return None if self.waits or self.asked not in (self.at, self.judged) else self.going

    # ---- to Claude
    def sends(self, rows, saying, notes, now):
        """What is new goes there as soon as they stop for a moment, so that the answer is there when they turn out to have finished. When they go on after all, nobody has seen that one, and it goes there once more with the rest."""
        if self.early and any(r[1] == 'them' for r in rows):     # the sentence that went there half finished is complete now. It only goes once more when something came to it
            r = next(r for r in rows if r[1] == 'them'); had = words(self.early); new = [w for w in words(r[2]) if w not in had and w not in EMPTY]; self.early = ''
            if not new or len(new) < 3 and self.at == self.asked and not re.search(r'\d', ' '.join(new)): self.seen.add(r); rows.remove(r)
        if self.wish:
            said, self.wish = self.wish, ''
            if self.n is not None and self.took is None and now - self.asked < 4: self.asks = said; return     # an answer is on its way already
            return self.ask(rows, saying, notes, now, wish=said)
        half = saying if saying and not self.early and len(words(saying)) > 2 else ''
        self.waits = bool(set(words(' '.join([r[2] for r in rows if r[1] == 'them'] + [half]))) - EMPTY)
        if not self.waits: return
        if not self.call.rests():     # they go on. So nobody needs what it writes about the first half, unless that stands on the card already, and the line is free for the whole
            if self.n is not None and not (self.at == self.asked and self.shown == self.board.count): self.mind.hush(); self.n, self.missed = None, True
            return
        if self.n is not None:     # it still writes about what came before that. The new one goes first, but not again and again, or nothing would ever come
            if self.took is None and self.gaps > 1: return
            self.gaps += self.at != self.asked; self.missed = True
        self.ask(rows, half, notes, now)

    def ask(self, rows, half, notes, now, again=False, wish=''):
        self.mind.ready(self.who(), True)
        with self.call.pen: first = self.call.said[0][0] if self.call.said else time.time()
        if self.mind.turns: text = f'New (minute {max(1, int((time.time() - first) / 60) + 1)}):\n' + '\n'.join([f'{w}: {t}' for _, w, t in rows] + ([f'them: {half}'] if half else [])) + ('' if not self.missed else '\n(Your last answer was cut off. Write its points too.)' if self.at == self.asked else '\n(Your last answer broke off and nobody saw it. Answer all of it now.)')
        else:
            text = time.strftime('Now it is %A, %-d %B %Y, %H:%M. ') + f'They have talked for {max(0, int((time.time() - first) / 60))} minutes. The call so far (me: the owner, them: the client):\n' + self.call.text(6000)     # so that it knows how much time is left, and which days it can offer
            if self.board.points: text += '\n\nTheir points so far:\n' + '\n'.join(f'{a} | {b}' for a, b in self.board.points.items())
        if wish: text += f'\n\nThe owner asks you: “{wish}” Write a new answer for this moment, also when nothing new was said.'
        about = self.brief() or ''; self.board.coming = None; self.question = '?' in ' '.join([t for _, w, t in rows if w == 'them'] + [half]) or (self.missed or again) and self.question
        self.n = self.mind.ask(text, None, True, self.who(), (about, about) if about else None); self.asked, self.took, self.missed, self.tried, self.asks = now, None, False, again, wish
        self.seen.update(rows); self.early, self.waits, self.whole, self.going, self.covers = half, False, False, False, {n for n in notes if n[0] != 'Note'}

    # ---- and back
    def reads(self, now):
        m = self.mind
        while m.lines:
            n, line = m.lines.popleft()
            if n != self.n: continue
            if line is None:
                if m.trouble and self.at != self.asked: return self.fails(now)     # it broke off before the words to say were there
                if m.trouble: self.missed = True     # they are there, but not all points
                else: self.known |= self.covers; self.judged = self.asked
                self.n = None; self.shows(); continue
            if self.took is None: self.took = now - self.asked
            if line.strip(' .:*').lower() == 'more': self.going = True; continue
            was = self.board.count; self.whole = self.whole or bool(re.match(r'\W*(?:point|gone|plan)\b', line, re.I))     # plan is only for Claude itself: where the call stands and what is still missing
            if self.board.takes(line):
                if self.board.count != was: self.at, self.gaps = self.asked, 0
                self.shows()
        if self.n is not None and m.calm(self.n)[0] > (12 if m.turns < 2 else 6): self.fails(now)     # the first answer of a new line takes longer

    def fails(self, now):
        """The line broke off or hangs: once more on a new one, which gets the whole call. After that it waits for the next thing they say."""
        self.n, self.missed = None, True
        if not self.tried: self.mind.drop(False); self.ask([], '', list(self.call.notes), now, True, self.asks)
        elif self.asks: self.sorry = True     # its owner waits for this one

    # Claude's names for what this Mac calls otherwise
    ALIKE = {'when': 'deadline', 'wants': 'video', 'needs': 'video', 'length': 'video', 'language': 'video', 'style': 'video', 'where': 'use', 'audience': 'use', 'goal': 'use', 'problem': 'worry', 'next': 'next step', 'business': 'in video'}

    def rows(self, notes):
        """What stands under the answer: the points of Claude, and what this Mac noted since then by itself, because that is there at once."""
        its = list(self.board.points.items()); names = {a.lower() for a, _ in its}; there = set(words(' '.join(b for _, b in its)))
        def covered(n): w = words(n[1]); return n[0].lower() in names or n in self.known and (self.ALIKE.get(n[0].lower()) in names or sum(x in there for x in w) * 3 >= 2 * len(w))     # Claude has it too, with more in it
        return its + [n for n in notes if n[0] == 'Note' or not covered(n)]
