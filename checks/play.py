#!/usr/bin/python3 -B
"""Does Jarvis play a whole game of chess by itself, to the very end and through all kinds of trouble? The page, the computer player Pip and the program of Claude are made up, and the made-up hands are as strict as the real ones. No microphone, no sound, no mouse, no picture of the real screen.
checks/play.py: every part. checks/play.py drags: only that one. checks/play.py drags 17: the same trouble in another game. checks/play.py real [MOST_MOVES] [FOLDER]: the same page in real time with the real Claude, whose pictures and lines are kept in FOLDER. JARVIS_SRC: another folder with the jarvis.py that is tested."""
import base64, collections, functools, io, json, math, os, queue, random, re, shutil, subprocess, sys, tempfile, threading, time, traceback, types
W = os.environ.get('JARVIS_SRC') or os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True; only = sys.argv[1:]; REAL = only[:1] == ['real']

# ---- the parts. One sentence is said at the beginning, and after that nobody says anything. The numbers are own moves, and lost counts the drags.
SAID, PAUSE, LOOKS, LONG = 'Jarvis play against the bot and win', 12, 1.6, 60     # so long it may sit still at most when it is its turn, so many looks one move may cost when nothing goes wrong, and after so many seconds for one move there is no use in waiting any longer
PARTS = {'drags': {'seed': 2}, 'taps': {'seed': 9, 'taps': True}, 'black': {'seed': 4, 'mine': False},     # nothing goes wrong. taps: two clicks for every move. black: it has the black pieces, and the board is turned round
         'lost': {'seed': 13, 'lost': (3, 4)}, 'first': {'seed': 35, 'lost': (1,)},     # a drag does nothing at all: twice in a row, and right at the first move
         'flash': {'seed': 21, 'flash': 5}, 'box': {'seed': 72, 'box': 4}, 'slow': {'seed': 77, 'slow': 4},     # the square flashes, so two steps in a row are refused. A question lies over the board. Pip thinks for 45 s
         'cut': {'seed': 86, 'cut': (4, 8)},     # the line to Claude breaks off without a word, also when the question is asked once more, and later in the middle of an answer whose drag is done already
         'away': {'seed': 36, 'away': (4, 8)},     # the owner looks at another window for 20 s while Claude thinks, and later for 8 s while Pip does
         'elsewhere': {'seed': 38, 'elsewhere': 5},     # a drag of Jarvis itself opens another page in front of the game
         'mouse': {'seed': 43, 'mouse': 5}, 'promotion': {'seed': 3, 'start': '6k1/p4ppp/1P6/8/8/2N5/5PPP/6K1 w - -'}}     # the owner takes the mouse for a moment. A pawn gets to the last row
MUST = {'lost': ('lost 3', 'lost 4'), 'first': ('lost 1',), 'flash': ('flash', 'flash again'), 'box': ('box', 'box away'), 'slow': ('slow',), 'cut': ('cut', 'cut again', 'cut late'), 'away': ('away', 'away again'), 'elsewhere': ('elsewhere', 'back'), 'mouse': ('mouse',), 'promotion': ('queen',)}     # the trouble that really has to have happened, otherwise the part has shown nothing
if not only:     # every part in a process of its own, six at a time
    from concurrent.futures import ThreadPoolExecutor
    run = lambda n: subprocess.run([sys.executable, '-B', os.path.realpath(__file__), n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout.strip().split('\n'); right = bad = 0
    with ThreadPoolExecutor(6) as six:
        for n, out in zip(PARTS, six.map(run, PARTS)): a = re.fullmatch(r'(\d+) right, (\d+) wrong', out[-1]); right += int(a[1]) if a else 0; bad += int(a[2]) if a else 1; print('\n'.join(out[:-1] if a else [f'{n}: broke off'] + out), flush=True)
    print(f'{right} right, {bad} wrong'); sys.exit(bool(bad))

# ---- chess. A position is (men, white, castling, passing): 64 letters from a8 to h1, whether white is to move, which kings may still castle on which side, and the square behind a pawn that has just gone two steps.
START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -'
NAME = lambda q: 'abcdefgh'[q % 8] + str(8 - q // 8)
def position(text):
    men, side, castling, passing = text.split()[:4]
    return ''.join('.' * int(c) if c.isdigit() else c for c in men if c != '/'), side == 'w', castling.strip('-'), None if passing == '-' else 'abcdefgh'.index(passing[0]) + 8 * (8 - int(passing[1]))
def ways(q, steps, far):
    """The squares that lie in each of these directions, one row for every direction."""
    out = []
    for dc, dr in steps:
        c, r, row = q % 8 + dc, q // 8 + dr, []
        while 0 <= c < 8 and 0 <= r < 8:
            row.append(r * 8 + c); c += dc; r += dr
            if not far: break
        if row: out.append(row)
    return out
STRAIGHT, SLANTED = [(1, 0), (-1, 0), (0, 1), (0, -1)], [(1, 1), (1, -1), (-1, 1), (-1, -1)]; JUMPS = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
RAYS = {m: [ways(q, s, f) for q in range(64)] for m, s, f in (('R', STRAIGHT, 1), ('B', SLANTED, 1), ('Q', STRAIGHT + SLANTED, 1), ('K', STRAIGHT + SLANTED, 0), ('N', JUMPS, 0))}
HITS = {True: [[q + 8 + e for e in (-1, 1) if q // 8 < 7 and 0 <= q % 8 + e < 8] for q in range(64)], False: [[q - 8 + e for e in (-1, 1) if q // 8 > 0 and 0 <= q % 8 + e < 8] for q in range(64)]}     # from where a white, or a black, pawn hits this square
def hit(men, q, white):
    """Whether white (or black) hits this square."""
    p, n, b, r, k, u = 'PNBRKQ' if white else 'pnbrkq'
    for s in HITS[white][q]:
        if men[s] == p: return True
    for (s,) in RAYS['N'][q]:
        if men[s] == n: return True
    for (s,) in RAYS['K'][q]:
        if men[s] == k: return True
    for kind, one in (('B', b), ('R', r)):
        for row in RAYS[kind][q]:
            for s in row:
                m = men[s]
                if m != '.':
                    if m == one or m == u: return True
                    break
    return False
def goes(p):
    """All moves as the pieces go, also those that leave the own king in check: (from, to, what a pawn becomes)."""
    men, white, castling, passing = p; own = str.isupper if white else str.islower; out = []
    for q in range(64):
        m = men[q]
        if m == '.' or not own(m): continue
        M = m.upper()
        if M == 'P':
            on, home, last = (-8, 6, 0) if white else (8, 1, 7); t = q + on
            if men[t] == '.':
                out += [(q, t, x) for x in 'QNRB'] if t // 8 == last else [(q, t, '')]
                if q // 8 == home and men[t + on] == '.': out.append((q, t + on, ''))
            for t in HITS[not white][q]:
                if men[t] != '.' and not own(men[t]) or t == passing: out += [(q, t, x) for x in 'QNRB'] if t // 8 == last else [(q, t, '')]
            continue
        for row in RAYS[M][q]:
            for t in row:
                if men[t] == '.': out.append((q, t, '')); continue
                if not own(men[t]): out.append((q, t, ''))
                break
        if M == 'K':
            for side, free, over, to in (('K', (q + 1, q + 2), (q, q + 1), q + 2), ('Q', (q - 1, q - 2, q - 3), (q, q - 1), q - 2)):
                if (side if white else side.lower()) in castling and all(men[s] == '.' for s in free) and not any(hit(men, s, not white) for s in over): out.append((q, to, ''))
    return out
def after(p, m):
    men, white, castling, passing = p; a, b, up = m; men = list(men); one = men[a]; men[a] = '.'; kind = one.upper()
    if kind == 'P' and b == passing: men[b + (8 if white else -8)] = '.'
    if kind == 'K' and abs(a - b) == 2: r, t = (b + 1, b - 1) if b > a else (b - 2, b + 1); men[t], men[r] = men[r], '.'
    men[b] = (up if white else up.lower()) if up else one
    for q, c in ((60, 'KQ'), (4, 'kq'), (63, 'K'), (56, 'Q'), (7, 'k'), (0, 'q')):
        if q in (a, b): castling = ''.join(x for x in castling if x not in c)
    return ''.join(men), not white, castling, (a + b) // 2 if kind == 'P' and abs(a - b) == 16 else None
def fine(p, m): men, white = after(p, m)[:2]; return not hit(men, men.index('k' if white else 'K'), white)     # the king of the one who moved
def moves(p): return [m for m in goes(p) if fine(p, m)]
def checked(p): men, white = p[:2]; return hit(men, men.index('K' if white else 'k'), not white)
def ended(p): return '' if any(fine(p, m) for m in goes(p)) else 'checkmate' if checked(p) else 'stalemate'     # how the game stands. Empty: it goes on
def san(p, m):
    """The move the way it stands in the list."""
    (a, b, up), men = m, p[0]; kind = men[a].upper(); takes = men[b] != '.' or kind == 'P' and b == p[3]; q = after(p, m)
    if kind == 'K' and abs(a - b) == 2: out = 'O-O' if b > a else 'O-O-O'
    elif kind == 'P': out = (NAME(a)[0] + 'x' if takes else '') + NAME(b) + ('=' + up if up else '')
    else: same = [x for x in moves(p) if x[1] == b and x[0] != a and men[x[0]] == men[a]]; out = kind + ('' if not same else NAME(a)[0] if all(x[0] % 8 != a % 8 for x in same) else NAME(a)[1] if all(x[0] // 8 != a // 8 for x in same) else NAME(a)) + 'x' * takes + NAME(b)
    return out + ('' if not checked(q) else '#' if ended(q) else '+')
WORTH = {'P': 100, 'N': 320, 'B': 330, 'R': 500, 'Q': 900, 'K': 0, '.': 0}; VALUE = {**WORTH, **{m.lower(): -w for m, w in WORTH.items()}}
def pip(p, seed):
    """The computer player on that page. It is weak: it takes what costs nothing, and otherwise it moves anything."""
    men, white = p[:2]; r = random.Random(f'{seed} {p}'); lot = moves(p); worth = lambda q: WORTH[men[q].upper()]
    gifts = [m for m in lot if men[m[1]] != '.' and (worth(m[1]) > worth(m[0]) or not hit(after(p, m)[0], m[1], not white))]
    return max(gifts, key=lambda m: (worth(m[1]), m)) if gifts and r.random() < .7 else r.choice(lot)
far = lambda a, b: max(abs(a % 8 - b % 8), abs(a // 8 - b // 8))
def mates(p): return next((m for m in moves(p) if ended(after(p, m)) == 'checkmate'), None)
def best(p, been=()):
    """What the made-up Claude plays: mate when there is one, otherwise its own move and the worst answer to it, and near the end whatever leaves the other king no room. `been`: how the board stood before."""
    m = mates(p)
    if m: return m
    men, white = p[:2]; sign = 1 if white else -1; top = -1e9; few = sum(x.isalpha() and x.upper() not in 'PK' and x.isupper() != white for x in men) < 3
    for m in moves(p):
        q = after(p, m); now = q[0]; lot = moves(q); s = sign * sum(map(VALUE.get, now))
        if not lot: s = -500     # stalemate
        s -= max([0] + [abs(VALUE[now[b]]) + 800 * bool(up) - (abs(VALUE[now[a]]) if hit(after(q, (a, b, up))[0], b, white) else 0) for a, b, up in lot if now[b] != '.' or up]); s -= 70 * list(been).count(q[0])
        a, b, up = m; kind = men[a].upper(); king, his = now.index('K' if white else 'k'), now.index('k' if white else 'K'); ahead = (a // 8 - b // 8) * sign
        s += 12 * checked(q) + (6 * ahead + 9 * (b in (27, 28, 35, 36)) if kind == 'P' and a % 8 in (2, 3, 4) else 0) + (10 * (a // 8 == (7 if white else 0)) + 4 * (3 - far(b, 27)) if kind in 'NB' else 0) + 40 * (kind == 'K' and abs(a - b) == 2) - 15 * (kind == 'K' and abs(a - b) != 2 and not few) - 8 * (kind == 'Q' and not few)
        if few: s += 14 * max(abs(his % 8 - 3.5), abs(his // 8 - 3.5)) - 5 * far(king, his) - 6 * sum(1 for x in lot if x[0] == his) + 5 * ahead * (kind == 'P')
        if lot and len(lot) < 5 and all(mates(after(q, r)) for r in lot): s += 5000
        if s > top: top, pick = s, m
    return pick

# ---- Jarvis, with nothing of the real Mac around it. Its clock runs FAST times as fast.
where = tempfile.mkdtemp(prefix='pl') + '/'; os.makedirs(where + 'kept'); os.environ.update(JARVIS_DRY='', JARVIS_KEPT=where + 'kept/', JARVIS_CLIENTS=where + 'clients/')
sys.path.insert(0, W); import jarvis as j, mind
from PIL import Image, ImageDraw, ImageFont
import numpy as np
d = j.d; d.HOME = where; bad = right = 0; page, logs, refused, measured, questions, wrong = [], [], [], [], [], []; out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def forbidden(*a, **k): wrong.append(f'it wanted something of the real Mac: {str(a)[:160]}'); raise d.Stop('THE TEST TOUCHED THE REAL MAC')
d.subprocess = j.subprocess = types.SimpleNamespace(Popen=forbidden, run=forbidden, DEVNULL=-3, PIPE=-1); d.hands.connect = d.Wire.connect = forbidden
def check(what, ok, more=''):
    global bad, right
    right += bool(ok); bad += not ok
    if not ok: out(f'BAD  {what}' + (f'\n       {str(more)[:900]}' if more else ''))
FAST = 1 if REAL else 8; base, real, wall = 5000., time.monotonic(), time.time(); clock = j.clock = d.clock = lambda: base + (time.monotonic() - real) * FAST
class Watch:
    def __getattr__(self, n): return getattr(time, n)
    def sleep(self, s): time.sleep(s / FAST)
    def time(self): return wall + clock() - base
j.time = mind.time = nap = Watch(); j.select = types.SimpleNamespace(select=lambda r, w, x, t=0: (nap.sleep(t), ([], [], []))[1])

# ---- the page as it looks on the screen
SW, SH = 1512, 982; RECT, NOTES = [0, 34, 1512, 868], [310, 128, 900, 640]; BX, BY, S = 236, 164, 82     # the screen, the window of the browser, that of another program, and the board: its corner and one square
F = functools.lru_cache(None)(lambda n, b=False: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial' + ' Bold' * b + '.ttf', n)); GLYPHS = functools.lru_cache(None)(lambda n: ImageFont.truetype('/System/Library/Fonts/Apple Symbols.ttf', n))
Shot = collections.namedtuple('Shot', 'app page p last picked promo box flash slide names over mine been')     # everything that can be seen, and with it everything that Claude can know
KINDS = {'K': 'king', 'Q': 'queen', 'R': 'rook', 'B': 'bishop', 'N': 'knight', 'P': 'pawn'}; MENU = ('Play', 'Puzzles', 'Learn', 'Train', 'Watch', 'Community', 'News', 'Search'); BUTTONS = ('New Game', 'Hint', 'Undo', 'Resign')
BOXES = {'still': ((414, 396, 300, 166), (('Continue', (494, 494, 140, 46), True),)), 'end': ((414, 384, 300, 190), (('New Game', (434, 504, 126, 46), True), ('Rematch', (570, 504, 126, 46), False)))}
PAGES = {'game': ('Play Chess Against the Computer', 'https://www.chess.example/play/computer'), 'books': ('Ten Books About Chess Openings', 'https://www.books.example/chess-openings')}
def cell(q, mine): c, r = q % 8, q // 8; return (c, r) if mine else (7 - c, 7 - r)     # where a square lies on the board that one sees
def middle(q, mine): c, r = cell(q, mine); return BX + c * S + S / 2, BY + r * S + S / 2
def column(b, mine): return [(BX + cell(b, mine)[0] * S, BY + r * S, S, S) for r in range(4)]     # queen, knight, rook, bishop: what a pawn can become
def figure(p, x, y, m, n=76):
    white = m.isupper(); p.text((x, y), '♚♛♜♝♞♟'['KQRBNP'.index(m.upper())], fill=(249, 249, 249) if white else (46, 43, 41), font=GLYPHS(n), anchor='mm', stroke_width=2, stroke_fill=(60, 57, 54) if white else (16, 15, 14))
@functools.lru_cache(None)
def tile(m, dark, how, mark):
    """One square: the piece on it, yellow for the last move and for what is picked, red when it flashes, and the letters on its edge."""
    i = Image.new('RGB', (S, S), {'': ((235, 236, 208), (115, 149, 82)), 'yellow': ((245, 246, 130), (185, 202, 67)), 'red': ((235, 125, 106), (211, 108, 80))}[how][dark]); p = ImageDraw.Draw(i); ink = ((115, 149, 82), (235, 236, 208))[dark]
    if mark[:1].isdigit(): p.text((5, 3), mark[0], fill=ink, font=F(15, True))
    if mark[-1:].isalpha(): p.text((S - 6, S - 4), mark[-1], fill=ink, font=F(15, True), anchor='rs')
    if m != '.': figure(p, S // 2, S // 2 + 1, m)
    return i
@functools.lru_cache(None)
def spots(ring):
    """The grey dot on a square where the picked piece can go, or the ring round one that it can take."""
    i = Image.new('L', (4 * S, 4 * S), 0); p = ImageDraw.Draw(i); r = 2 * S if ring else 2 * S / 3; p.ellipse((2 * S - r, 2 * S - r, 2 * S + r, 2 * S + r), fill=36)
    if ring: r -= 30; p.ellipse((2 * S - r, 2 * S - r, 2 * S + r, 2 * S + r), fill=0)
    return i.resize((S, S), Image.LANCZOS)
def frame(title, address):
    """The menu bar, the browser around the page, and the Dock."""
    i = Image.new('RGB', (SW, SH), (92, 118, 150)); p = ImageDraw.Draw(i); p.rectangle((0, 0, SW, 34), fill=(222, 226, 232)); x = 22
    for n, t in enumerate('Chrome File Edit View History Bookmarks Profiles Tab Window Help'.split()): p.text((x, 9), t, fill=(20, 20, 20), font=F(14, n == 0)); x += p.textlength(t, font=F(14, n == 0)) + 22
    p.rectangle((0, 34, SW, 902), fill=(255, 255, 255)); p.rectangle((0, 34, SW, 74), fill=(222, 225, 230)); p.rectangle((0, 74, SW, 114), fill=(248, 249, 250))
    for n, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))): p.ellipse((18 + 20 * n, 48, 30 + 20 * n, 60), fill=c)
    p.rounded_rectangle((96, 42, 396, 84), 10, fill=(248, 249, 250)); p.text((116, 50), title[:38], fill=(30, 30, 30), font=F(13)); p.text((410, 46), '+', fill=(70, 70, 70), font=F(20))
    for n, t in enumerate('←→↻'): p.text((24 + 36 * n, 82), t, fill=(80, 80, 80), font=GLYPHS(24))
    p.rounded_rectangle((140, 80, 1290, 108), 14, fill=(232, 235, 239)); p.text((160, 86), address.replace('https://www.', ''), fill=(40, 40, 40), font=F(14))
    p.rounded_rectangle((330, 912, 1182, 974), 16, fill=(196, 204, 214))
    for n in range(14): p.rounded_rectangle((344 + 60 * n, 920, 390 + 60 * n, 966), 11, fill=((66, 133, 244), (52, 168, 83), (240, 160, 40), (220, 70, 60), (120, 90, 200), (40, 160, 190), (90, 90, 96))[n % 7])
    return i
@functools.lru_cache(None)
def table():
    """What stands still on the page of the game."""
    i = frame(*PAGES['game']); p = ImageDraw.Draw(i); p.rectangle((0, 114, SW, 902), fill=(48, 46, 43)); p.rectangle((0, 114, 150, 902), fill=(38, 37, 34)); p.text((20, 132), 'Chess', fill=(255, 255, 255), font=F(24, True))
    for n, t in enumerate(MENU): p.text((24, 190 + 46 * n), t, fill=(214, 212, 208), font=F(17, True))
    p.rounded_rectangle((932, 128, 1476, 884), 8, fill=(38, 37, 34)); p.text((956, 146), 'Play vs Computer', fill=(255, 255, 255), font=F(20, True)); p.line((932, 184, 1476, 184), fill=(60, 58, 54), width=2)
    for n, t in enumerate(BUTTONS): p.rounded_rectangle((950 + 130 * n, 828, 1066 + 130 * n, 866), 7, fill=(62, 60, 56)); p.text((1008 + 130 * n, 847), t, fill=(226, 224, 220), font=F(15, True), anchor='mm')
    for y, name, c in ((128, 'Pip (250)', (110, 170, 90)), (828, 'You', (150, 150, 160))): p.rounded_rectangle((BX, y, BX + 30, y + 30), 4, fill=c); p.text((BX + 40, y + 6), name, fill=(255, 255, 255), font=F(17, True))
    return i
@functools.lru_cache(None)
def books():
    """The page of another site, where nobody wanted to go."""
    i = frame(*PAGES['books']); p = ImageDraw.Draw(i); p.text((180, 160), PAGES['books'][0], fill=(30, 30, 30), font=F(34, True))
    for n in range(8): p.rectangle((180, 240 + 78 * n, 236, 304 + 78 * n), fill=((170, 90, 70), (70, 110, 160), (90, 140, 90), (190, 150, 60))[n % 4]); p.text((260, 246 + 78 * n), f'{n + 1}. Openings, volume {n + 1}', fill=(30, 60, 140), font=F(20, True)); p.text((260, 276 + 78 * n), 'What to play in the first ten moves, and why.', fill=(90, 90, 90), font=F(15))
    return i
def result(s): return 'Draw' if s.over != 'checkmate' else 'You won!' if s.p[1] != s.mine else 'Pip won'
@functools.lru_cache(4)
def picture(s):
    """The whole screen in this state."""
    if s.page != 'game': return books()
    i = table().copy(); p = ImageDraw.Draw(i); men = s.p[0]; targets = {m[1] for m in moves(s.p) if m[0] == s.picked} if s.picked is not None else ()
    if s.promo: men = men[:s.promo[0]] + '.' + men[s.promo[0] + 1:]
    for q in range(64):
        c, r = cell(q, s.mine); at = BX + c * S, BY + r * S; how = 'red' if q == s.flash else 'yellow' if q in (s.last or ()) or q == s.picked else ''
        i.paste(tile('.' if s.slide and q == s.last[1] else men[q], (q % 8 + q // 8) % 2 == 1, how, (str(8 - q // 8) if c == 0 else '') + ('abcdefgh'[q % 8] if r == 7 else '')), at)
        if q in targets: i.paste((0, 0, 0), at, spots(men[q] != '.'))
    if s.slide: (x, y), (x2, y2) = (middle(q, s.mine) for q in s.last); figure(p, x + (x2 - x) * s.slide / 4, y + (y2 - y) * s.slide / 4 + 1, men[s.last[1]])     # on its way
    for n, t in list(enumerate(s.names))[max(0, (len(s.names) + 1) // 2 - 22) * 2:]:
        y = 200 + (n // 2 - max(0, (len(s.names) + 1) // 2 - 22)) * 27; p.text((1010 + 120 * (n % 2), y), t, fill=(240, 240, 236), font=F(16, True)); n % 2 or p.text((956, y), f'{n // 2 + 1}.', fill=(140, 138, 132), font=F(16))
    if s.promo:
        for (x, y, w, h), m in zip(column(s.promo[1], s.mine), 'QNRB'): p.rectangle((x, y, x + w, y + h), fill=(255, 255, 255), outline=(200, 200, 200)); figure(p, x + w / 2, y + h / 2 + 1, m if s.mine else m.lower())
    if s.box:
        (x, y, w, h), buttons = BOXES[s.box]; p.rounded_rectangle((x - 1, y - 1, x + w + 1, y + h + 1), 12, fill=(150, 150, 150)); p.rounded_rectangle((x, y, x + w, y + h), 12, fill=(255, 255, 255))
        for n, t in enumerate(('Are you still there?', 'Your game is waiting for you.') if s.box == 'still' else (result(s), 'by ' + s.over)): p.text((x + w / 2, y + 34 + 32 * n), t, fill=(110, 110, 110) if n else (40, 40, 40), font=F(17 if n else 25, not n), anchor='mm')
        for t, (a, b, c, e), green in buttons: p.rounded_rectangle((a, b, a + c, b + e), 8, fill=(129, 182, 76) if green else (226, 226, 226)); p.text((a + c / 2, b + e / 2), t, fill=(255, 255, 255) if green else (60, 60, 60), font=F(17, True), anchor='mm')
    if s.app != 'Google Chrome':     # another program lies in front of it
        x, y, w, h = NOTES; p.rounded_rectangle((x - 1, y - 1, x + w + 1, y + h + 1), 12, fill=(120, 120, 120)); p.rounded_rectangle((x, y, x + w, y + h), 12, fill=(255, 253, 244)); p.text((x + 40, y + 60), 'Shopping for Sunday', fill=(30, 30, 30), font=F(28, True))
        for n, t in enumerate(('Milk and bread', 'Two lemons', 'Rice', 'A new lamp for the desk')): p.text((x + 40, y + 120 + 40 * n), t, fill=(60, 60, 60), font=F(20))
    return i

# ---- what happens on that page
class Site:
    app, page, box, over = 'Google Chrome', 'game', '', ''; picked = promo = last = flash = None; hand, slid, owner, stopped, own, drags, worst, calm, takes = (700, 500), -9, 0, -9, 0, 0, 0, 0, 0     # hand: where the mouse is. owner: until when its owner moves it, and stopped: when the hands last gave way to them. calm and takes: how long it sits still now, and how long this move takes
    def __init__(self, seed, start=START, mine=True, **plan):
        self.p, self.seed, self.mine, self.plan, self.pen = position(start), seed, mine, plan, threading.RLock(); self.names, self.been, self.later, self.times, self.did = [], [self.p[0]], [], [], set(); self.turn = self.free = self.sign = clock()     # since when it is its turn, since when nothing is in the way, and when anybody last did anything for it
        if not mine: self.move(pip(self.p, seed))
    def soon(self, s, do): self.later.append((clock() + s, do))
    def tick(self):
        """What happens there by itself, each at its time."""
        with self.pen:
            for x in sorted((x for x in self.later if x[0] <= clock()), key=lambda x: x[0]): self.later.remove(x); x[1]()
    def shot(self):
        with self.pen: self.tick(); n = int((clock() - self.slid) / .08); return Shot(self.app, self.page, self.p, self.last, self.picked, self.promo, self.box, self.flash, n + 1 if 0 <= n < 3 else 0, tuple(self.names), self.over, self.mine, tuple(self.been))
    def once(self, what): new = what not in self.did; self.did.add(what); return new
    def set(self, **k): vars(self).update(k)
    def leaves(self, s, at):
        """Its owner takes the mouse and looks at another program for so many seconds."""
        self.once('away' if s > 10 else 'away again'); self.set(app='Notes', hand=at); self.soon(s, lambda: self.set(app='Google Chrome', hand=(at[0] + 90, 300), free=clock()))
    def move(self, m):
        """Somebody has moved, and now it is the turn of the other one."""
        now, own, r = clock(), self.p[1] == self.mine, random.Random(f'{self.seed} {len(self.names)}'); self.names.append(san(self.p, m)); self.p = after(self.p, m); self.been.append(self.p[0]); self.set(last=m[:2], slid=now, picked=None, promo=None, over=ended(self.p))
        if own:
            self.own += 1; self.times.append(now - self.turn); m[2] and self.once('queen'); self.own == self.plan.get('slow') and self.once('slow')
            if self.own + 1 in self.plan.get('away', ())[1:]: self.soon(.8, lambda: self.leaves(8, (640, 940)))
        if REAL: out(f'{self.own}. {self.names[-1]}, {self.times[-1]:.1f} s after the move before, with look {len(questions)}' if own else f'   {self.names[-1]}')
        if self.over: self.turn = now; self.soon(.9, lambda: self.set(box='end'))
        elif own: self.soon(45 if self.own == self.plan.get('slow') else r.uniform(1, 3), lambda: self.move(pip(self.p, self.seed)))
        else:
            self.turn = now
            if self.own + 1 == self.plan.get('box'): self.soon(.7, lambda: self.set(box='still')); self.once('box')
    def square(self, x, y): c, r = int((x - BX) // S), int((y - BY) // S); return (r * 8 + c if self.mine else 63 - r * 8 - c) if 0 <= c < 8 and 0 <= r < 8 else None
    def goes(self, a, b):
        """A piece is put down on another square. When that is no legal move, it jumps back."""
        lot = [m for m in moves(self.p) if m[:2] == (a, b)] if self.p[1] == self.mine else []; self.picked = None
        if len(lot) > 1: self.promo = a, b
        elif lot: self.move(lot[0])
    def press(self, x, y):
        """A click, wherever it lands."""
        inside = lambda r: r[0] <= x < r[0] + r[2] and r[1] <= y < r[1] + r[3]; q = self.square(x, y)
        if self.app != 'Google Chrome' or self.page != 'game': return
        if self.box:
            hit_ = next((t for t, r, _ in BOXES[self.box][1] if inside(r)), '')
            if hit_ == 'Continue': self.box = ''; self.once('box away')
            elif hit_: wrong.append(f'it pressed {hit_}')
        elif self.promo:
            (a, b), n = self.promo, next((n for n, r in enumerate(column(self.promo[1], self.mine)) if inside(r)), None); self.promo = None
            if n is not None: self.move((a, b, 'QNRB'[n]))
        elif q is None:
            if 828 <= y <= 866 and x >= 950: wrong.append(f'it pressed {BUTTONS[min(3, int(x - 950) // 130)]}')
        elif self.picked is not None and any(m[:2] == (self.picked, q) for m in moves(self.p)): self.goes(self.picked, q)
        else: self.picked = q if self.picked != q and self.p[1] == self.mine and self.p[0][q] != '.' and self.p[0][q].isupper() == self.mine else None
    def drag(self, x, y, x2, y2):
        a, b = self.square(x, y), self.square(x2, y2)
        if self.app != 'Google Chrome' or self.page != 'game' or self.box or self.promo or a is None or b is None: return
        self.drags += 1
        if self.drags in self.plan.get('lost', ()): self.once(f'lost {self.drags}'); return     # it did not take it
        if self.own + 1 == self.plan.get('elsewhere') and self.once('elsewhere'): self.page = 'books'; return     # it landed on an advert
        self.goes(a, b)

# ---- the hands. They look at a spot once more before they press it, as Voyage Advance does (Hands.swift: spot, Eyes.swift: same and apart).
FILE, serve, states, truth = where + 'see.jpg', threading.RLock(), {}, {}; newest = None     # newest: the last picture that anybody took, whoever it was and however small it is
def ask(shut, op='', **q):
    s = site.shot(); front = RECT if s.app == 'Google Chrome' else NOTES; title, url = PAGES[s.page]
    if shut: raise d.Stop('stopped')
    if op == 'see': return see(s, front, **q)
    if op == 'windows': return {'front': s.app, 'screens': [[0, 0, SW, SH]], 'windows': [{'app': 'Notes', 'title': 'Shopping for Sunday', 'rect': NOTES, 'pid': 2}] * (s.app == 'Notes') + [{'app': 'Google Chrome', 'title': title, 'rect': RECT, 'pid': 1}]}
    if op == 'words': return {'app': q.get('app') or s.app, 'words': ['Shopping for Sunday', 'Milk and bread', 'Two lemons'] if (q.get('app') or s.app) == 'Notes' else [title, *MENU, 'Pip (250)', 'You', *s.names] if s.page == 'game' else [title, 'What to play in the first ten moves, and why.']}
    if op == 'focus': return {'label': '', 'role': 'web area'}
    if op == 'hello': return {'seen': True}
    if op == 'scan': return scan()
    wrong.append('not made up: ' + op); raise d.Stop('not made up: ' + op)
def see(s, front, window=False, area=None, scale=1, texts=False, **q):
    """A picture of the screen, or of a part of it. It takes the place of the one before, whoever asked for it."""
    global newest
    with serve:
        a = [int(v) for v in area or (front if window else (0, 0, SW, SH))]; k = max(.25, min(2, scale)); i = picture(s).crop((a[0], a[1], a[0] + a[2], a[1] + a[3])); i = i.resize((int(a[2] * k), int(a[3] * k)), Image.BILINEAR) if k != 1 else i
        b = io.BytesIO(); i.save(b, 'JPEG', quality=86); b = b.getvalue(); newest = i, a, k, clock(); states[hash(b)] = s, a, k
        with open(FILE + '.part', 'wb') as f: f.write(b)
        os.replace(FILE + '.part', FILE); return {'file': FILE, 'area': a, 'scale': k, 'pointer': list(pointer()), 'front': s.app, **({'texts': []} if texts else {})}
def apart(a, b): a, b = (np.asarray(i.resize((16, 16), Image.BICUBIC), dtype=float) for i in (a, b)); return abs(a - b).mean()     # measured against Eyes.apart on drawn pages: this way of making it small is the nearest one
def guard(x, y):
    """Is the spot still the one in the newest picture? Compared are 44 x 44 points around it, in that picture at its own size and as it is now."""
    with serve:
        why = far_ = None; i, a, k, at = newest or (None, (0, 0, 0, 0), 1, 0)
        if not (a[0] <= x < a[0] + a[2] and a[1] <= y < a[1] + a[3]): why = 'take a picture of that place first'
        elif clock() - at >= 90: why = 'the last picture is too old, so look again'
        else:
            e = math.floor(max(a[0], x - 22)), math.floor(max(a[1], y - 22)), math.ceil(min(a[0] + a[2], x + 22)), math.ceil(min(a[1] + a[3], y + 22)); f = [(v - a[n % 2]) * k for n, v in enumerate(e)]; f = math.floor(f[0] + 1e-6), math.floor(f[1] + 1e-6), math.ceil(f[2] - 1e-6), math.ceil(f[3] - 1e-6)
            s = site.shot(); far_ = apart(i.crop(f), picture(s).crop(e))
            if far_ >= 16: why = 'that spot looks different now, so look again'
            elif s.app == 'Notes' and not (NOTES[0] <= x < NOTES[0] + NOTES[2] and NOTES[1] <= y < NOTES[1] + NOTES[3]): why = 'that spot belongs to another app, not Notes'
        if why: measured.append(f'{clock() - began:.1f} s, move {site.own + 1}: at {x:.0f},{y:.0f} {why}' + (f' ({far_:.1f} from 0 to 255, and the newest picture was {k:.2f} of its size)' if far_ else '')); raise d.Trouble('FAILED', why)
def act(line, rect=None, grace=0):
    """One step of the hands."""
    d.hands.extra(); m = re.match(r'(?:with (\w+) )?(\w+) ?(.*)', line, re.S); verb, rest = m[2], m[3]; site.sign = clock()
    if d.hands.shut: raise d.Stop('stopped')
    if clock() - site.stopped < 2: raise d.Trouble('STOPPED', 'the owner took over a moment ago')
    if verb == 'click': i = next((i for i in scan()['items'] if str(i['n']) == rest.split(' ')[0]), None); verb, rest = 'tap', f'{i["rect"][0] + i["rect"][2] / 2} {i["rect"][1] + i["rect"][3] / 2}' if i else ''
    at = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', rest.split('"')[0])]
    if verb == 'key':
        nap.sleep(.12)
        if re.search(r'cmd \[|cmd left', rest) and site.app == 'Google Chrome' and site.page != 'game': site.page = 'game'; site.once('back')
    elif verb in ('tap', 'swipe') and len(at) >= 2 + 2 * (verb == 'swipe'):
        guard(*at[:2]); nap.sleep(.15)     # its mouse glides there
        if verb == 'swipe' and site.own + 1 == site.plan.get('mouse') and site.once('mouse'): site.set(owner=clock() + 2.5, stopped=clock(), free=clock() + 2.5); raise d.Trouble('STOPPED', 'the owner moved the mouse')
        nap.sleep(.1 if verb == 'tap' else .45)
        with site.pen: site.tick(); site.hand = tuple(at[-2:]); site.press(*at[:2]) if verb == 'tap' else site.drag(*at[:4])
    else: raise d.Trouble('FAILED', f'{verb} is not made up here')
    site.sign = clock(); print(f'did {line}'); return {'did': line, 'rect': rect}
def scan(*a, **k):
    """What has a name in the window in front."""
    nap.sleep(.15); s = site.shot(); game = s.page == 'game'; rows = [('button', 'Back', (20, 82, 24, 24)), ('button', 'Forward', (56, 82, 24, 24)), ('button', 'Reload', (92, 82, 24, 24)), ('field', 'Address and search bar', (140, 80, 1150, 28)), ('button', 'New Tab', (404, 46, 22, 22))]
    rows += [('link', t, (24, 188 + 46 * n, 100, 22)) for n, t in enumerate(MENU)] + [('button', t, (950 + 130 * n, 828, 116, 38)) for n, t in enumerate(BUTTONS)] + [('button', t, r) for t, r, _ in BOXES[s.box][1] if s.box] if game and s.box else [('link', t, (24, 188 + 46 * n, 100, 22)) for n, t in enumerate(MENU)] + [('button', t, (950 + 130 * n, 828, 116, 38)) for n, t in enumerate(BUTTONS)] if game else [('link', f'{n + 1}. Openings, volume {n + 1}', (260, 246 + 78 * n, 260, 24)) for n in range(8)] + [('link', t, (700 + 90 * n, 130, 80, 20)) for n, t in enumerate(('Home', 'Books', 'Authors', 'Shop', 'About'))]
    if s.app == 'Notes': rows = [('button', t, (330 + 56 * n, 140, 40, 24)) for n, t in enumerate('New Delete Lock Table List Photo Share Search Folders Pin Format Link Sort View Undo'.split())]
    return {'app': s.app, 'title': PAGES[s.page][0] if s.app != 'Notes' else 'Shopping for Sunday', 'window': list(RECT if s.app != 'Notes' else NOTES), 'url': PAGES[s.page][1] if s.app != 'Notes' else '', 'bundle': '', 'items': [{'n': n, 'role': r, 'label': t, 'rect': list(at)} for n, (r, t, at) in enumerate(rows, 1)]}
def pointer(): return site.hand if clock() > site.owner else (400 + int(clock() * 40) % 300, 300 + int(clock() * 25) % 200)
j.SIGNS.draw = d.page = lambda *c, **k: page.extend((clock(), x) for x in c); j.log = lambda *a: logs.append(f'{clock() - began:.1f} s  ' + ' | '.join(str(x) for x in a[:2])); j.speak = lambda w: None; j.bring = lambda s: None; j.files = lambda words, most=12: []; j.docked = lambda *a: []; j.microphones = lambda: []; j.showing = lambda: 0; j.locked = lambda: False; j.pointer = pointer; j.idle = lambda: max(0, clock() - site.owner)
d.hands.ask = lambda wait=95, ms=None, **q: ask(d.hands.shut, **q); d.act, d.scan = act, scan; d.hands.version, d.hands.ai = 5, True

# ---- Claude. Everything of mind.py is the real one, only the program behind it is made up. It sees the picture that it got, and nothing else.
light, popen = mind.light, subprocess.Popen; mind.about = lambda: ''; keep = os.path.expanduser('~/Library/Application Support/VoyageDive/brain.npz'); os.path.exists(keep) and shutil.copy(keep, where); mind.HOME = where     # nothing about the real owner
def seen(file):
    """The picture that goes to Claude, and with it what it shows."""
    raw = open(file, 'rb').read(); own = where + 'claude.jpg'; open(own, 'wb').write(raw); small = light(own); truth[hash(small)] = states.get(hash(raw)); truth['last'] = small; return small
mind.light = seen
def answer(words, shot):
    """What Claude writes, in the coordinates of its picture."""
    s, area, k = shot; r = random.Random(f'{site.seed} {len(questions)}'); spot = lambda x, y, n=5: f'{round((x - area[0]) * k) + r.randint(-n, n)},{round((y - area[1]) * k) + r.randint(-n, n)}'; mid = lambda b: spot(b[0] + b[2] / 2, b[1] + b[3] / 2)
    if s.app != 'Google Chrome': return ['skip'], None
    if s.page != 'game': return ['key cmd [', 'doing I go back to the game, my last drag had opened another page'], None
    if s.over: return ['say ' + ('You won, checkmate.' if result(s) == 'You won!' else result(s))] + ['follow end'] * bool(J.vigils), None
    if s.box: return [f'tap {mid(BOXES[s.box][1][0][1])} Continue', 'doing I press Continue, so that the game goes on'], None
    if s.promo: return [f'tap {mid(column(s.promo[1], s.mine)[0])} the queen', 'doing The pawn becomes a queen'], None
    follow = [] if J.vigils else [f'follow {spot(BX, BY, 0)} {spot(BX + 8 * S, BY + 8 * S, 0)} the chess game | play the best move by yourself until the game is over']
    if s.p[1] != s.mine: return follow or ['skip'], None
    m = best(s.p, s.been); a, b = m[:2]; kind = KINDS[s.p[0][a].upper()]; name = f'{"white" if s.mine else "black"} {kind}'; at, to = spot(*middle(a, s.mine)), spot(*middle(b, s.mine))
    return ([f'tap {at} {name} {NAME(a)}'] * (s.picked != a) + [f'tap {to} {NAME(b)}'] if site.plan.get('taps') else [f'drag {at} {to} {name} {NAME(a)} to {NAME(b)}']) + (follow or [f'doing {kind.capitalize()} to {NAME(b)}, that is the best square']), a
class Program:
    """The program of Claude. The questions come to it as they come to the real one, and its answer goes back in the same small pieces."""
    def __init__(self): self.back, self.todo, self.code, self.stops, self.off = queue.Queue(), queue.Queue(), None, False, set(); self.stdin, self.stdout = self, iter(self.back.get, None); threading.Thread(target=self.work, daemon=True).start()
    def write(self, text):
        if self.code is not None: raise BrokenPipeError('it has ended')
        m = json.loads(text); q = m.get('request') or {}
        if m['type'] == 'user': self.todo.put(m)
        elif q.get('subtype') == 'interrupt': self.stops = True
        else: self.off.add(q.get('message_uuid'))
    def flush(self): pass
    def poll(self): return self.code
    def wait(self, timeout=None): return self.code
    def kill(self, code=-9):
        if self.code is None: self.code = code; self.back.put(None)
    terminate = kill
    def tell(self, **m): self.code is None and self.back.put(json.dumps(m) + '\n')
    def text(self, t): self.tell(type='stream_event', event={'type': 'content_block_delta', 'delta': {'type': 'text_delta', 'text': t}})
    def rests(self, s, u):
        """It thinks for so long. False: it was called off meanwhile."""
        end = clock() + s
        while clock() < end and self.code is None and not self.stops and u not in self.off: time.sleep(.002)
        return self.code is None and not self.stops and u not in self.off
    def work(self):
        while self.code is None:
            m = self.todo.get(); u = m['uuid']; self.stops = False
            if u in self.off: self.tell(type='command_lifecycle', command_uuid=u, state='cancelled'); continue
            self.tell(type='command_lifecycle', command_uuid=u, state='started'); done = self.answers(u, m['message']['content'])
            self.tell(type='result', is_error=not done, subtype='success' if done else 'error_during_execution', total_cost_usd=0); self.tell(type='command_lifecycle', command_uuid=u, state='completed' if done else 'cancelled')
    def answers(self, u, content):
        words = content[-1]['text']; raw = next((base64.b64decode(c['source']['data']) for c in content if c['type'] == 'image'), None)
        if 'only a test of the line' in words: self.rests(.8, u); self.text('skip'); self.tell(type='stream_event', event={'type': 'content_block_stop'}); return True
        shot = truth.get(hash(raw)); lines = []; questions.append((clock(), words, shot, lines)); site.sign = clock(); n = shot[0].own + 1 if shot and hasattr(shot[0], 'own') else len(shot[0].names) // 2 + 1 if shot else 0; plan = site.plan
        if not shot: wrong.append('Claude got no picture'); rows, a = ['skip'], None
        else:
            if shot[2] < .5: wrong.append(f'Claude got a tiny picture, {shot[2]:.2f} of its size')
            rows, a = answer(words, shot)
        if n == plan.get('away', (0,))[0] and a is not None and site.once('away comes'): site.soon(1, lambda: site.leaves(20, (640, 940)))
        if n == plan.get('cut', (0,))[0] and (site.once('cut') or site.once('cut again')): self.rests(1, u); self.kill(1); return False     # it ends without a word
        if not self.rests(random.Random(f'{site.seed} {len(questions)}').uniform(1.8, 2.6), u): return False
        self.tell(type='stream_event', event={'type': 'message_start'})
        for k, line in enumerate(rows):
            if k and not self.rests(.3, u): return False
            if line.startswith('drag') and n == plan.get('flash') and (site.once('flash') or site.once('flash again')): site.flash = a if site.flash is None else None     # the picture that it has just answered to is not true any more
            lines.append(line); site.sign = clock(); self.text(line + '\n')
            if k == 0 and n == plan.get('cut', (0, 0))[1] and line.startswith('drag') and site.once('cut late'): self.rests(1, u); self.kill(1); return False     # the drag is done already
        self.tell(type='stream_event', event={'type': 'content_block_stop'}); return True
if not REAL: mind.subprocess = types.SimpleNamespace(Popen=lambda args, **k: popen(args, **k) if args[0].endswith('/bin/brain') else Program(), run=forbidden, PIPE=-1, DEVNULL=-3)     # bin/brain is the small model that is part of macOS

# ---- Jarvis plays
began = clock(); site = Site(**{**PARTS.get(only[0], PARTS['drags']), **({'seed': int(only[1])} if only[1:] and not REAL else {})}) if REAL or only[0] in PARTS else sys.exit(f'there is no part {only[0]}'); noise = sys.stdout = io.StringIO()
J = j.Jarvis(); M = J.mind; J.off = 0; J.cover = J.coach = J.quick.looks = J.room.look = lambda *a: None; J.eyes.menus.live = J.eyes.menus.text = lambda *a: ''; J.brief = lambda who: None; J.second = False     # cover and coach are for calls
M.version, M.web, M.ai, M.signed = 5, True, True, True; J.keeper.wire.ask = J.eyes.wire.ask = lambda wait=95, ms=None, **q: ask(False, **q)
class Bell(threading.Event):
    def wait(self, s=None): return super().wait(s and s / FAST)
J.eyes.wake = Bell(); J.eyes.start(); J.keeper.start()
J.hand.act = lambda p: p.do() if p.code in ('claude', 'card away', 'leave it', 'choice') else wrong.append(f'it did something else: {p.code}'); jobs, at = [], [100.]
def spin(t, until=lambda: False):
    """The rounds of Jarvis for so many seconds, and beside them a watch on how long it sits still while it is its turn."""
    end = clock() + t
    while clock() < end and not until():
        site.tick(); J.turn(); job = J.hand.job
        if job and (not jobs or jobs[-1][0] is not job): jobs.append([job, 0])
        for x in jobs[-2:]:     # what came of its steps
            done = list(x[0].get('acts') or []); refused.extend(f'{clock() - began:.1f} s, move {site.own + 1}: {a}' for a in done[x[1]:] if re.search('did not work|was not done', a)); x[1] = len(done)
        now = clock(); need = site.app == 'Google Chrome' and now > site.owner and (bool(J.vigils) if site.over else site.p[1] == site.mine) and bool(questions)
        site.calm, site.takes = (max(0, now - max(site.turn, site.free, site.sign)), now - max(site.turn, site.free, questions[0][0])) if need else (0, 0); site.worst = max(site.worst, site.calm)
    return until()
def say(text, gap=.2):
    a = at[0]; J.event({'ev': 'voice', 'on': True, 't': clock()}); w = text.split()
    for n in range(1, len(w) + 1): at[0] += gap; J.event({'ev': 'words', 'text': ' '.join(w[:n]), 'final': False, 'from': a, 'to': at[0], 't': clock()}); spin(gap)
    J.event({'ev': 'voice', 'on': False, 't': clock()}); spin(.2); J.event({'ev': 'words', 'text': text, 'final': True, 'from': a, 'to': at[0], 't': clock()}); at[0] += .5
def told(): return any('won' in str(c.get('text')) for _, c in page if c.get('a') == 'card')
def over(): return bool(site.over) and told() and not J.vigils and not J.hand.busy()
left = [0]     # since when nobody looks after the game any more
def stuck():
    """Why there is no use in waiting any longer. Empty: it goes on."""
    left[0] = 0 if J.vigils or J.hand.busy() or not questions else left[0] or clock()
    return f'it sits still for {site.calm:.0f} s' if site.calm > 40 else f'one move takes longer than {LONG} s' if site.takes > LONG else 'it let the game go' if left[0] and clock() - left[0] > 6 else 'something in between went wrong' if len(wrong) > 5 else ''

def play(name):
    """One whole game."""
    spin(.5); say(SAID); t = clock(); spin(1200, lambda: over() or stuck()); why = '' if over() else stuck() or f'it is not over after {clock() - t:.0f} s'; n, plain = max(1, site.own), name in ('drags', 'taps', 'black'); took = site.times[1:] or [0]
    wrong.extend(sorted({l.split('trouble: ')[-1] if 'trouble: ' in l else l for l in noise.getvalue().split('\n') if 'trouble: ' in l or 'staying with it: ' in l}))
    out(f'{name}: {site.own} moves, {len(questions)} looks, {sum(took) / len(took):.1f} s on average and {max(took):.1f} s at most from the move of Pip to the answer, {site.worst:.1f} s the longest pause, {len(refused)} steps refused, ' + (f'won by {site.over}' if site.over and site.p[1] != site.mine else 'not won') + (f', {why}' if why else ''))
    check(f'{name}: the game gets to its end', site.over == 'checkmate' and site.p[1] != site.mine, why); check(f'{name}: it tells the end and stays no longer with it', over(), why); check(f'{name}: it never sits still for longer than {PAUSE} s', site.worst <= PAUSE, f'{site.worst:.1f} s'); check(f'{name}: nothing went wrong in between', not wrong, wrong[:6])
    if plain: check(f'{name}: at most {LOOKS} looks for one move', len(questions) <= LOOKS * n + .01, f'{len(questions)} looks for {site.own} moves'); check(f'{name}: no step is refused', not refused)
    elif not why: check(f'{name}: that trouble did come', all(x in site.did for x in MUST[name]) and (name != 'flash' or len(refused) == 2), (sorted(site.did), refused))
    if bad:
        out('  refused: ' + ('\n           '.join(refused[-4:]) or 'nothing')); measured and out('  the hands: ' + '\n             '.join(measured[-3:])); out('  its log: ' + '\n           '.join(x[:260] for x in logs[-7:]))
        for t, w, s, lines in questions[-2:]: out(f'  Claude was told at {t - began:.1f} s: {" ".join(w.split())[:1100]}\n  and wrote: {" / ".join(lines) or "nothing"}')
        out('  what it printed: ' + '\n           '.join(x[:200] for x in noise.getvalue().strip().split('\n')[-5:]))

def in_real():
    """The same page with the real Claude, in real time. Nothing is decided here: one looks at the pictures and the lines."""
    most = int(only[1]) if len(only) > 1 else 200; folder = only[2] if len(only) > 2 else tempfile.mkdtemp(prefix='play-'); few = int(os.environ.get('PLAY_QUESTIONS') or 999); os.makedirs(folder, exist_ok=True); rows, ask_, put = {}, M.ask, M.put     # PLAY_QUESTIONS: never more questions than this, for whoever only tries it out
    if not M.check(): out('Claude is not signed in here'); return
    def write(n): q = rows[n]; open(f'{folder}/{n:03d}.txt', 'w').write('\n'.join(q['lines']) + f'\n\n---- {q["took"]}. It was told:\n{q["words"]}\n')
    def asks(words, picture=None, *a, **k):
        if len(questions) >= few: raise d.Stop('that were all questions')
        truth['last'] = b''; t = clock(); lines = []; questions.append((t, words, None, lines)); site.sign = t; n = ask_(words, picture, *a, **k); rows[n] = {'lines': lines, 'words': words, 'at': t, 'took': 'nothing came'}; truth['last'] and open(f'{folder}/{n:03d}.jpg', 'wb').write(truth['last']); write(n); return n
    def puts(p, n, line):
        put(p, n, line); site.sign = clock()
        if n in rows and line is not None: rows[n]['lines'].append(line); rows[n]['took'] = f'the last line after {clock() - rows[n]["at"]:.1f} s'; write(n)
    M.ask, M.put = asks, puts; spin(6, lambda: M.asked > 0); say(SAID); t = clock(); spin(900, lambda: over() or site.own >= most and not J.hand.busy() or len(questions) >= few and not J.hand.busy() or stuck()); took = site.times[1:] or [0]
    out(f'{site.own} moves, {len(questions)} looks in {clock() - t:.0f} s, {sum(took) / len(took):.1f} s on average and {max(took):.1f} s at most from the move of Pip to the answer, {site.worst:.1f} s the longest pause, {len(refused)} steps refused' + (f', {result(site.shot())}' if site.over else '') + (f', {stuck()}' if stuck() else '') + f'. Pictures and lines: {folder}'); [out('  ' + x) for x in refused + measured + wrong + logs[-6:]]

try: in_real() if REAL else play(only[0])
except Exception: traceback.print_exc(file=sys.__stdout__); bad += 1
p = M.p; p and p.terminate(); shutil.rmtree(where, ignore_errors=True); REAL or out(f'{right} right, {bad} wrong'); sys.__stdout__.flush(); os._exit(bool(bad))
