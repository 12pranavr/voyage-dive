"""Whether somebody only reads aloud what Jarvis has written on the card. The ears write down every word, and words that Jarvis wrote itself are no wish.
Only words are compared here. It costs nothing, and nothing leaves this Mac."""
import difflib, functools, re

ONES = {w: n for n, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
ONES.update({w: 20 + 10 * n for n, w in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split())}); ONES.update(first=1, second=2, third=3, fourth=4, fifth=5)
SOUNDS = {'okay': '', 'ok': '', 'uh': '', 'um': '', 'hmm': '', 'so': '', 'and': '', 'the': '', 'a': '', 'an': '', 'rs': '', 'rupees': '', 'point': '', 'dash': '', 'percent': '', 'dollars': '', 'dollar': '', 'gonna': 'going', 'wanna': 'want', 'cannot': 'can', 'favourite': 'favorite', 'colour': 'color'}     # small words get lost on the way through the ears, so they count for nothing
# Words that ask or order. When one of them is not in the text, somebody wants something, however much of the rest stands there.
ASKS = set('what whats which who whose whom why how hows where when tell show explain describe mean means meaning define give open close play search find google send write type draw sketch doodle make create change translate summarize summarise shorten shorter longer simpler again more about read please can could would will should you your jarvis claude stop wait next continue compare save copy delete remove remember click press go scroll zoom help need want let lets dont not no yes yeah is are does do did'.split())
ORDERS = re.compile(r"\W*(?:(?:so|and|okay|ok|now|please|just|jarvis|hey|yo|then) )*(?:open(?! ?ai\b)|close|go|show|play|search|find|send|write|type|draw|make|create|change|give|tell|read|click|press|tap|scroll|zoom|copy|delete|remove|save|put|move|take|turn|start|stop|pause|next|again|explain|help|let|what|who|which|why|when|where|how|is|are|do|does|did|can|could|will|would|should)\b", re.I)
OFFER = re.compile(r"\b(?:say|tell me|ask(?: me)?(?: for)?|just|or|and)[ :,]{0,3}(?:“([^”\n]{2,40})”|\"([^\"\n]{2,40})\"|‘([^’\n]{2,40})’|(?<!\w)'([^'\n]{2,40})'(?!\w))", re.I)


def words(text):
    """The words as the ears write them: small, without marks, numbers as digits. The ones that get lost on the way are left out."""
    out = []
    for w in re.findall(r"[^\W_]+(?:['’][^\W_]+)*", re.sub(r'(?<=\d),(?=\d{2,3}\b)', '', text.lower())):
        w = re.sub(r"['’](?:s|re|ve|ll|d|m)$", '', w).replace("'", '').replace('’', ''); w = SOUNDS.get(w, w); n = ONES.get(w)
        if n is not None and out and re.fullmatch(r'[2-9]0', out[-1]) and 0 < n < 10: out[-1] = str(int(out[-1]) + n)     # twenty five
        elif w: out += [str(n)] if n is not None else [x for x in re.split(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])', w) if x]     # gpt5 and GPT 5 are the same
    return out


@functools.lru_cache(20000)
def same(a, b):
    """How much one word sounds like the other, from 0 to 1. Short words and numbers have to be the same."""
    if a == b: return 1.
    if min(len(a), len(b)) < 4 or a.isdigit() or b.isdigit(): return 0.
    if a[:4] == b[:4] and abs(len(a) - len(b)) < 4: return .95
    r = difflib.SequenceMatcher(None, a, b).ratio(); return r if r > .72 else 0.


def laid(said, text):
    """Lays the heard words along the text: which of them stand there, one after the other, and at which places. A few words of the text may be left out, and a reader may jump back once."""
    n, m = len(said), len(text); LOST, JUMP = .45, 1.7
    if not n or not m: return []
    last, back = None, []
    for i, w in enumerate(said):
        row, come, best, at = [-9e9] * m, [None] * m, -9e9, None     # best: the best place before this one, a little less with every word in between
        far = max(range(m), key=last.__getitem__) if last else None
        for j, t in enumerate(text):
            k = same(w, t); one = 1
            if not k and i and last and len(w) + len(said[i - 1]) == len(t) > 4 and said[i - 1] + w == t: k, one = 1., 0     # "open ai" for OpenAI: both words are this one
            if not k and j and len(w) > 4 and text[j - 1] + t == w: k = 1.
            if k:
                options = [(-LOST * i, None)]
                if at is not None: options.append((best, at))
                if last: options.append((last[far] - JUMP, far))
                if not one and last[j] > -9e8: options.append((last[j] + LOST, j))
                v, c = max(options, key=lambda o: o[0]); row[j], come[j] = v + k, ('hit', c)
            if last and last[j] - LOST > row[j]: row[j], come[j] = last[j] - LOST, ('lost', j)
            best -= .22
            if last and last[j] > best: best, at = last[j], j
        last = row; back.append(come)
    j = max(range(m), key=last.__getitem__); out = [None] * n
    if last[j] < -9e8: return out
    for i in range(n - 1, -1, -1):
        if j is None or back[i][j] is None: break
        how, c = back[i][j]
        if how == 'hit': out[i] = j
        j = c
    return out


def judge(said, text, last=None, expects=False):
    """'aloud': they read it out, so nobody wants anything. 'maybe': these words stand there, but it can be a wish as well. '': something else. And where in the text they ended.
    `last`: where the last reading ended, when that was a moment ago. `expects`: the text ended with a question, so naming something in it is an answer."""
    raw = [w for w in said.split() if words(w)]; heard, there = words(said), rows(text); flat = [w for r in there for w in r]
    if not heard or not flat or len(heard) > 90: return '', None
    at = laid(heard, flat); hits = [j for j in at if j is not None]
    if not hits: return '', None
    share, end, left = len(hits) / len(heard), hits[-1], [w for w, j in zip(heard, at) if j is None]; n = len(heard)
    if any(w in ASKS for w in left): return '', None
    first = hits[0]; goes_on = last is not None and at[0] is not None and -3 <= first - last <= 6; tight = share == 1 and all(0 <= b - a <= 2 for a, b in zip(hits, hits[1:]))
    begins = set(); k = 0
    for r in there: begins |= {k, k + 1}; k += len(r)
    orders = bool(ORDERS.match(said)) and not goes_on
    if n >= 5 and share >= .7: return ('maybe' if orders and not (n >= 8 and share >= .85) or expects and n < 7 and not goes_on else 'aloud'), end
    if n >= 3 and tight: return ('maybe' if orders or expects and not goes_on or not (goes_on or n > 3 or first in begins) else 'aloud'), end
    if n < 3 and tight: return ('aloud' if goes_on and not expects else 'maybe' if n > 1 or len(raw) > 1 else ''), end
    return ('maybe' if share >= .6 and n > 2 else ''), end


def rows(text):
    """The text of a card in its lines, and what stands behind a | in a line of its own, because the eye goes there anew."""
    return [w for w in (words(x) for l in str(text or '').split('\n') for x in l.split('|')) if w]


def offers(text):
    """The short words that an answer tells them to say, such as “next” in: just say “next” after each move. They are a wish then, whatever else they could mean. Whole sentences are for somebody else, such as a client."""
    found = [next(x for x in m.groups() if x).strip().lower() for m in OFFER.finditer(text or '')]
    return [x for x in dict.fromkeys(found) if len(x.split()) < 5 and not re.search(r'[.?!…,:;]$', x)]
