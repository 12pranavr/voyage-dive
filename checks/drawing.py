#!/usr/bin/python3 -B
"""Does Jarvis see the whole screen with the Dock, and does nothing overlap in what it draws? Everything here is made up: the screen, the windows, the Dock. No picture of the real screen is taken.
The page is drawn by a Chrome of its own that nobody sees, with an empty profile. checks/drawing.py"""
import base64, json, math, os, plistlib, re, shutil, subprocess, sys, tempfile, threading, types
import dom
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True
where = tempfile.mkdtemp(prefix='bd'); os.makedirs(where + '/kept'); os.environ.update(JARVIS_DRY='', JARVIS_KEPT=where + '/kept/', JARVIS_CLIENTS=where + '/clients/')
sys.path.insert(0, W); import jarvis as j, ground, mind
from PIL import Image, ImageDraw, ImageFont
d = j.d; d.HOME = where + '/'; bad = right = 0; run = subprocess.run
def forbidden(*a, **k): raise d.Stop('THE TEST TOUCHED THE REAL MAC')
d.subprocess = types.SimpleNamespace(Popen=forbidden, run=forbidden, DEVNULL=-3, PIPE=-1); d.hands.connect = forbidden
def check(what, ok, more=''):
    global bad, right
    right += bool(ok); bad += not ok
    if not ok: print(f'BAD  {what}\n       {str(more)[:600]}')

# ---- a made-up screen of 1512 x 982 points
SW, SH = 1512, 982
def screen(kind, clock='9:41'):
    i = Image.new('RGB', (SW, SH), (120, 85, 55)); p = ImageDraw.Draw(i); f = lambda s: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', s); dark = kind == 'dark'
    p.rectangle((0, 0, SW, 32), fill=(165, 230, 240)); p.text((20, 8), 'Freeform  File  Edit  View', fill=0, font=f(15)); p.text((1400, 8), clock, fill=0, font=f(15)); p.rounded_rectangle((4, 34, SW - 4, 902), 16, fill=(28, 28, 30) if dark else (253, 253, 253))
    if kind == 'free':
        for y in range(90, 900, 12):
            for x in range(8, SW - 8, 12): p.point((x, y), fill=(232, 232, 232))
    else:
        words = 'The notes about how a small studio plans its films and what every client asks before the first call'.split()
        for y in range(80, 860, 26):
            x, n = (300 if dark else 50), y
            while x < (810 if dark else SW - 150): p.text((x, y), words[n % 19], fill=(225, 225, 225) if dark else (30, 30, 30), font=f(16)); x += p.textlength(words[n % 19], font=f(16)) + 7; n += 3
    for n in range(24): p.rounded_rectangle((60 + n * 58, 914, 102 + n * 58, 956), 10, fill=(n * 53 % 255, n * 97 % 255, n * 29 % 255))
    return i
state = {'title': 'Tattva Gym plan', 'clock': '9:41', 'asked': []}; full = [0, 0, SW, SH]
def ask(op, **q):
    state['asked'].append((op, q))
    if op == 'windows': return {'screens': [full], 'windows': [{'app': 'Freeform', 'title': 'Untitled', 'rect': [4, 34, 1504, 868]}, {'app': 'Google Chrome', 'title': state['title'], 'rect': [100, 80, 900, 600]}]}
    if op == 'see':
        a, k = q.get('area') or [4, 34, 1504, 868], q['scale']; file = where + '/see.jpg'; i = screen('free', state['clock']).crop((a[0], a[1], a[0] + a[2], a[1] + a[3])); i.resize((round(a[2] * k), round(a[3] * k))).save(file, quality=90); return {'file': file, 'area': a, 'scale': k, 'pointer': [700, 400]}
    if op == 'focus': return {'label': '', 'role': 'canvas'}
    raise d.Stop('not made up: ' + op)
d.hands.ask = ask; thing = {'n': 1, 'role': 'button', 'label': 'Zoom Out', 'rect': [60, 860, 20, 20]}
d.scan = lambda *a, **k: {'app': 'Freeform', 'title': 'Untitled', 'window': [4, 34, 1504, 868], 'items': [dict(thing, n=n + 1, label=f'Tool {n}') for n in range(20)], 'url': ''}
j.bring = lambda s: None; eyes = types.SimpleNamespace(now=d.scan(), why='', text=lambda: 'the window behind', story=lambda first: '')
with open(where + '/dock.plist', 'wb') as f: plistlib.dump({'persistent-apps': [{'tile-data': {'file-label': n}} for n in ('Safari', 'Maps', 'Notes')], 'recent-apps': [{'tile-data': {'file-label': 'Pages'}}], 'persistent-others': [{'tile-data': {'file-label': 'Downloads'}}]}, f)
j.DOCK = where + '/dock.plist'

try:
    # ---- it sees the whole screen
    v = j.View(eyes); see = next(q for op, q in state['asked'] if op == 'see'); t = v.text()
    check('the picture is of the whole screen', see.get('area') == [0, 0, SW, SH] and 'window' not in see, see); check('Claude is told so, and where the window is', 'whole screen' in t and 'at 4,31 size 1392x804' in t, t[:400])
    check('the Dock is named in its order', 'Dock, from its beginning: Finder, Safari, Maps, Notes | Pages, Freeform, Google Chrome | Downloads, Trash' in t, t[:900])
    x, y = v.spot(100, 930); bx, by = v.back(x, y); check('a spot in the Dock is found again', abs(bx - 100) < 1 and abs(by - 930) < 1, (bx, by))
    a = j.dots(v.file, v.frame); state['clock'] = '9:42'; b = v.now(); check('the clock in the menu bar is no change of the window', a is not None and b is not None and j.calm(a, b))
    state['title'] = 'Passwords'; v2 = j.View(eyes); check('with a password window behind it only the window in front is seen', v2.how == {'window': True} and v2.frame is None and 'whole screen' not in v2.text(), v2.how); state['title'] = 'Kavya, chat'
    v2.mode = 'board'; t = '\n'.join(v2.free()); v = j.View(eyes); check('and the dark board hangs there all the same, because it needs only the size of the screen', v2.wall() == v.wall() and v2.wall() and re.search(r'on the dark board: \d+,\d+ size \d{3,4}x\d{3}', t), (v2.wall(), t))
    small = v.slate(v.wall()); j.View.letters = 1.5; large = v.slate(v.wall()); told = '\n'.join((setattr(v, 'mode', 'board'), v.free())[1]); j.View.letters = 1; check('large letters leave less room for the drawing, and Claude is told', large[2] < small[2] and large[1] > small[1] and 'five notes at the most' in told, (small, large, told))
    os.remove(j.DOCK); check('no Dock file, no line, no trouble', j.docked() == [])
    # ---- where there is room
    small = lambda kind: (screen(kind).resize((1400, round(SH * 1400 / SW))).save(where + '/g.jpg', quality=90), ground.ground(where + '/g.jpg', full, 1400 / SW))[1]; grounds = {k: small(k) for k in ('free', 'dark', 'full')}; sign = [[SW / 2 - 230, 0, 460, 146]]
    a, b, c = (ground.places(grounds[k], 3, sign) for k in ('free', 'dark', 'full')); check('an empty page: one large place, under the sign', a and a[0][1] >= 144 and a[0][2] > 1300 and a[0][3] > 600, a); check('beside a text: the empty side', b and b[0][0] > 800 and b[0][2] > 400, b); check('a full page: no place', not c, c)
    check('both numbers for every square', all(len(g['lum']) == len(g['full']) == g['n'][0] * g['n'][1] for g in grounds.values())); check('Claude is told where there is room', re.search(r'Free places for a drawing, the largest first: \d+,\d+ size \d+x\d+', t), t[:900])
    # ---- the way through Jarvis
    J = j.Jarvis(); J.off = 0; page, cards = [], []; d.page = lambda *c, **k: page.extend(c); j.draw = lambda c, *a, **k: cards.append(c); j.pill = lambda *a, **k: None; j.SIGNS.draw = lambda c, *a, **k: page.append(c); J.eyes = eyes; J.mind = types.SimpleNamespace(drop=lambda *a: None, ready=lambda *a: None, ask=lambda *a: 1, turns=1, past=[], version=5, ai=True, again=None)
    for n in ('hunt', 'whose', 'before', 'also', 'talk', 'lying', 'others_hear', 'guide', 'brief'): setattr(J, n, lambda *a, n=n, **k: None if n in ('hunt', 'whose', 'others_hear') else '')
    def goes(*lines, said='How does it work'):
        page.clear(); cards.clear(); acts, told, job = [], [], {'said': said, 'news': []}; J.owner = [said]; J.written = lambda *a: iter(lines); J.steps(said, '', False, job, acts, told); return acts, told
    acts, told = goes('title 300,150 HOW A COOKIE IS BORN | one tray', 'sketch orange circle 560,470 150,140', 'doing Drawing a cookie', 'sketch brown fill circle 510,420 16', 'sketch thick blue 720,470 800,430 880,470', 'sketch thin black 700,300 710,270 690,240', 'note 560,470 Happy cookie | it smiles', 'note 600,300 12 minutes | in the oven', 'say Heat does the work.'); kinds = [c['a'] for c in page]
    check('first the ground and only once, then stroke by stroke', [k for k in kinds if k != 'clear'] == ['ground', 'note', 'line', 'line', 'line', 'line', 'note', 'note'], kinds); strokes, notes = [c for c in page if c['a'] == 'line'], [c for c in page if c['a'] == 'note']
    check('the pen is as thick as before', [s['w'] for s in strokes] == [4.5, 4.5, 8, 2.5], [s['w'] for s in strokes]); check('only a filled shape is scribbled full', [bool(s.get('fill')) for s in strokes] == [False, True, False, False], strokes); check('one stroke after the other', all(a['delay'] + a['ms'] + a.get('fill', 0) <= b['delay'] + 40 for a, b in zip(strokes, strokes[1:])), [(s['delay'], s['ms'], s.get('fill')) for s in strokes])
    check('the words belong to the drawing', all(n.get('keep') for n in notes) and [bool(n.get('big')) for n in notes] == [True, False, False] and notes[2]['text'].startswith('12 minutes'), notes); check('no line about the work in a drawing', not any(c['a'] == 'task' and c.get('text') for c in cards), cards); check('and it stays for a while', J.ink - j.clock() > 300)
    acts, told = goes('Title and end card are missing.', 'title 7 is the best one.'); check('an answer stays an answer', len(told) == 2 and not any(c['a'] == 'note' for c in page), told)
    acts, told = goes('note 30,40 Rohan | waits for the price', said='What is new'); n = next((c for c in page if c['a'] == 'note'), {}); check('a note without a drawing is one line', n.get('text') == 'Rohan: waits for the price' and not n.get('keep'), n)
    acts, told = goes('ring 40,840 1360,890 Your Dock', said='Can you see my Dock'); r = next((c for c in page if c['a'] == 'box'), {}).get('r') or [0] * 4; check('the outline lies round the Dock', abs(r[0] - 43) < 3 and abs(r[1] - 907) < 3 and abs(r[2] - 1425) < 4 and abs(r[3] - 54) < 4, (r, acts))
    # ---- without a picture the dark board hangs there as well, also as the very first wish and with nothing after it
    def first(*lines, said='open the blackboard', **now): J.eyes.now = {**d.scan(), **now}; J.ink, J.pieces, J.grid = 0, {}, None; views.clear(); acts, told = goes(*lines, said=said); J.eyes.now = d.scan(); return acts, [c for c in page if c['a'] not in ('clear', 'ground')]
    views, seen_by = [], J.mind.ask; J.mind.ask = lambda words, *a: views.append(words) or 1; usual, scanned, wall = ask, d.scan, v.wall(); j.View.letters = 1.5; full_wall = v.wall()
    def without(f): d.hands.ask = f; return first('board')
    acts, drawn = first('board', behind=True); check("the board hangs there though Claude's own window lies in front", [c['a'] for c in drawn] == ['board'] and drawn[0]['r'] == full_wall and not any('did not work' in a for a in acts), (acts, drawn)); check('and Claude is told at once what room it has there, in points of the screen', 'on the dark board: 36,246 size 878x632' in views[0], views[0][-700:])
    acts, drawn = first('board', 'sketch red circle 400,500 60', 'note 400,500 The sun', 'say There it is.', behind=True); check('what is drawn on it lies where Claude put it', [c['a'] for c in drawn] == ['board', 'line', 'note'] and abs(sum(p[0] for p in drawn[1]['p']) / len(drawn[1]['p']) - 400) < 8 and abs(drawn[2]['r'][0] - 396) < 1, (acts, drawn))
    acts, drawn = first('sketch red circle 400,500 60', said='draw me the sun', behind=True); check('a drawing without a picture of the page begins with the board by itself', [c['a'] for c in drawn] == ['board', 'line'], (acts, drawn))
    acts, drawn = first('sketch red 100,100 200,200', said='draw it straight on my page, only doodles', behind=True); check('but doodles lie on the page, so there it looks first', 'did not work' in acts[0] and len(views) == 2 and len(drawn) == 1, (acts, drawn))
    def closed(*a, **k): raise d.Trouble('FAILED', f'Finder {j.NO_WINDOW}')
    d.scan = closed; J.eyes.now = None; J.ink, J.pieces = 0, {}; acts, told = goes('board', said='open the blackboard'); check('and when every window is closed', [c['a'] for c in page if c['a'] != 'clear'] == ['board'] and not any('did not work' in a for a in acts), (acts, page)); d.scan = scanned
    size, j.screen, asks = j.screen, lambda: (0, 0, 1512, 982), []; d.hands.ask = lambda op, **q: asks.append(op) or usual(op, **q); j.Sight.off = True; acts, drawn = first('board'); j.Sight.off = False; d.hands.ask, j.screen = usual, size; check('and while it may not look, and then nobody is asked for the windows', [c['a'] for c in drawn] == ['board'] and drawn[0]['r'] == full_wall and not asks, (acts, drawn, asks))
    def no_picture(op, **q):
        if op == 'see': raise d.Trouble('FAILED', 'no picture came')
        return usual(op, **q)
    acts, drawn = without(no_picture); check('and when no picture comes', [c['a'] for c in drawn] == ['board'] and drawn[0]['r'] == full_wall, (acts, drawn))
    d.scan = lambda *a, **k: {**scanned(), 'window': [1400, 34, 1504, 868]}; acts, drawn = without(usual); check('and when the window in front is pushed almost off the screen', [c['a'] for c in drawn] == ['board'] and drawn[0]['r'] == full_wall, (acts, drawn)); d.scan = scanned
    def small_one(op, **q): return {**usual(op, **q), 'screens': [[0, 0, 640, 480]]} if op == 'windows' else usual(op, **q)
    try: without(small_one); why = ''
    except d.Stop as t: why = str(t)
    check('only a screen that is too small has no board', 'no room for a board' in why and not any(c['a'] == 'board' for c in page), (why, page)); d.hands.ask, J.mind.ask, j.View.letters = usual, seen_by, 1; J.ink, J.pieces = 0, {}
    # ---- what moves, and the dark board
    acts, told = goes('board', 'moving slide 0,100', 'sketch blue 400,300 500,300', 'moving spin 450,650', 'sketch red circle 450,650 40', 'still', 'wait 3', 'sketch white dot 700,300', 'sketch what is this', 'sketch green 700,300 800,300', 'note 700,300 Air | goes in', 'moving travel 60,0 slow each', 'sketch white 700,400 720,400', 'say Round and round.', said='How does an engine work, on a black board'); kinds = [c['a'] for c in page if c['a'] not in ('ground', 'clear')]
    check('board first, then the parts, each alive when it is drawn', kinds == ['board', 'part', 'line', 'alive', 'part', 'line', 'alive', 'line', 'line', 'note', 'part', 'line', 'alive'], (kinds, acts)); lines, alive = [c for c in page if c['a'] == 'line'], [c for c in page if c['a'] == 'alive']
    check('only the strokes of a part belong to it', [bool(s.get('part')) for s in lines] == [True, True, False, False, True] and [s.get('part') for s in lines if s.get('part')] == [a['id'] for a in alive], [s.get('part') for s in lines]); check('a part begins when its last stroke is there', all(a['delay'] >= s['delay'] + s['ms'] - 60 for a, s in zip(alive, [s for s in lines if s.get('part')])), [(a['delay'], s['delay'], s['ms']) for a, s in zip(alive, lines)])
    check('how far and round what, in points of the screen', abs(alive[0]['dy'] - 100 / 1400 * SW) < 2 and abs(alive[1]['x'] - 450 / 1400 * SW) < 2 and alive[2]['kind'] == 'travel' and alive[2]['each'] and alive[2]['pace'] == 'slow', alive); check('between two steps the pen rests', lines[2]['delay'] - lines[1]['delay'] > 2900, [s['delay'] for s in lines])
    n = next(c for c in page if c['a'] == 'note'); check('a word comes with its part', n['delay'] > 2900, n); check('one stroke that nobody can read ends nothing', told == ['Round and round.'] and not any('did not work' in a for a in acts), acts)
    acts, told = goes('Still waiting for the price.', 'Moving on, two films are open.', 'Board meeting is on Friday.'); check('an answer that begins with such a word stays an answer', len(told) == 3 and not any(c['a'] in ('board', 'part', 'calm', 'line', 'alive') for c in page), (told, [c['a'] for c in page]))
    J.ink = j.clock() + 99; acts, told = goes('still', said='Stop the movement'); check('they want it to stand still', [c['a'] for c in page] == ['calm'], page); check('all of it may be drawn when they did not say the name', {'moving', 'still', 'board'} <= j.DRAWS)
    v = j.View(eyes); had = v.ground; v.ground = grounds['full']; t = '\n'.join(v.free()); check('a full screen: begin with the board', 'begin a drawing with the line board' in t and re.search(r'on the dark board: \d+,\d+ size \d{3,4}x\d{3}', t), t); v.ground = grounds['free']; t = '\n'.join(v.free()); check('a free page: the board only when they want it', 'begin a drawing with' not in t and 'on the dark board' in t, t); x, y, w, h = v.wall(); check('it hangs between menu bar and Dock', y > 34 and y + h < SH - 78 and w > SW - 60, (x, y, w, h))
    # ---- "dark board" and "only doodles" are two ways, and their words decide
    for said, want in (('explain it on the dark board', 'board'), ('how does an engine work using dark board', 'board'), ('use the black board', 'board'), ('with animation on a dark plate', 'board'), ('only doodles please', 'doodle'), ('explain rain with doodles', 'doodle'), ('draw me a doodle of a robot', 'doodle'), ('a doodle that moves', 'doodle, moving'), ('no dark board, only the doodle', 'doodle'), ('no doodles, take the dark board', 'board'), ('how does an engine work', ''), ('open the board meeting notes', ''), ('take the dark board away and use doodles', 'doodle'), ('take the dark board', 'board'), ('no doodles, just tell me', ''), ('when I say dark board use the dark board with animation', 'board')): check(f'"{said}": {want or "neither"}', j.drawn_how(said) == want, j.drawn_how(said))
    kinds = lambda: [c['a'] for c in page if c['a'] not in ('ground', 'clear')]; mix = ('sketch blue 400,300 500,300', 'moving spin 450,650', 'sketch red circle 450,650 40', 'still', 'note 700,300 Air | goes in', 'say Round and round.')
    J.ink, J.pieces, J.grid = 0, {}, None; goes(*mix, said='How does an engine work, using dark board'); check('dark board: it hangs there first, although Claude forgot it, and the parts move', kinds()[0] == 'board' and kinds().count('board') == 1 and 'alive' in kinds(), kinds())
    J.ink, J.pieces, J.grid = 0, {}, None; goes('board', *mix, said='How does an engine work, using dark board'); check('and only once', kinds().count('board') == 1 and kinds()[0] == 'board', kinds())
    J.ink, J.pieces, J.grid = 0, {}, None; goes('sketch new', *mix, said='explain an engine on the dark board'); check('and behind the first stroke', kinds()[0] == 'board', kinds())
    J.ink, J.pieces, J.grid = 0, {}, None; goes('board', *mix, said='How does an engine work, only the doodles'); check('only the doodles: no board, and nothing moves', not {'board', 'part', 'alive', 'calm'} & set(kinds()) and kinds().count('line') == 2, kinds())
    J.ink, J.pieces, J.grid = 0, {}, None; goes('board', *mix, said='draw a doodle of an engine that moves'); check('a doodle that moves: no board, but it moves', 'board' not in kinds() and 'alive' in kinds(), kinds())
    J.ink, J.pieces, J.grid = 0, {}, None; goes('board', *mix, said='How does an engine work'); check('nothing said about it: Claude decides', kinds()[0] == 'board' and 'alive' in kinds(), kinds())
    J.ink, J.pieces, J.grid = 0, {}, None; goes('say It is on Friday.', said='when is the board meeting, on the dark board'); check('without a drawing no empty board', 'board' not in kinds(), kinds())
    J.ink, J.pieces, J.grid = 0, {}, None; acts, told = goes('sketch new orange 330,190 250,165 212,92', 'say Click there.', said='where do I click'); check('"sketch new" and its first stroke may stand in one line', kinds() == ['line'] and told == ['Click there.'], (kinds(), acts, told))
    v = j.View(eyes); had = v.ground
    for mode, there, gone in (('board', 'the dark board', 'on white'), ('doodle', '', 'dark board')):
        v.ground, v.mode = grounds['full'], mode; t = '\n'.join(v.free()); check(f'{mode}: Claude hears only of its own places', (there in t) and gone not in t, t)
    v.mode, v.ground = '', had; J.ink, J.pieces, J.grid = 0, {}, None
    # ---- pieces: what has a name moves, changes or goes, and everything else stays
    J.ink = 0; kinds = lambda: [c['a'] for c in page if c['a'] != 'ground']; board = ('sketch new', 'grid blue 200,160 800,760 10x10 numbers', 'piece snake 27 to 11', 'sketch thick green #27 #25-10,8 #11', 'piece red pawn', 'sketch fill red circle 150,740 14', 'piece blue pawn', 'sketch fill blue circle 185,740 14', 'label red 150,765 You', 'label blue 185,765 Me', 'say Say roll.')
    acts, told = goes(*board, said='draw a snake and ladder'); check('the board, its numbers and the pieces', kinds() == ['line'] * 22 + ['label'] + ['line'] * 3 + ['label'] * 2 and len(J.pieces) == 4, (kinds(), list(J.pieces))); many = next(c for c in page if c['a'] == 'label'); spots = {t: (x, y) for x, y, t in many['all']}
    check('100 squares, counted from the lower left, to and fro', len(spots) == 100 and spots['1'][0] == spots['20'][0] < spots['10'][0] == spots['11'][0] and spots['1'][1] > spots['11'][1] > spots['100'][1] and spots['100'][0] == spots['1'][0], {k: spots[k] for k in ('1', '10', '11', '20', '100')})
    snake = next(c for c in page if c['a'] == 'line' and c.get('own') == 'snake 27 to 11'); check('a snake ends on its squares', math.dist(snake['p'][0], J.square(27)) < 1.5 and math.dist(snake['p'][-1], J.square(11)) < 1.5, (snake['p'], J.square(27)))
    check('You and Me belong to their own pawns', [c.get('own') for c in page if c['a'] == 'label'][1:] == ['red pawn', 'blue pawn'], [c.get('own') for c in page if c['a'] == 'label']); check('in the first drawing nothing is wiped for sketch new', 'clear' not in kinds())
    acts, told = goes('sketch more', 'move red pawn #1 #4', 'say You threw a 4.', said='roll'); g = next((c for c in page if c['a'] == 'glide'), {}); check('one throw moves one pawn and draws nothing', kinds() == ['glide'] and J.on_square('red pawn') == 4, (kinds(), J.on_square('red pawn'))); check('square by square', len(g.get('to', [])) == 4 and len(g['ms']) == 4, g)
    acts, told = goes('move red pawn +2', 'move blue pawn #6', said='roll'); check('without sketch more as well, and two on one square stand beside each other', kinds() == ['glide', 'glide'] and J.on_square('red pawn') == J.on_square('blue pawn') == 6 and abs(J.pieces['red pawn']['box'][0] - J.pieces['blue pawn']['box'][0]) > 12, (kinds(), J.pieces['red pawn']['box'], J.pieces['blue pawn']['box'])); check('the second waits for the first', page[-1]['delay'] > 400, page[-1])
    v = j.View(eyes); t = J.lies_there(v, False); check('Claude is told what lies there', 'squares #1 to #100, 10 in a row' in t and 'red pawn on square 6' in t and 'snake 27 to 11' in t and 'how you drew it' not in t, t); t = J.lies_there(v, True); check('in a new talk it gets every line again', 'piece snake 27 to 11\nsketch' in t and 'grid blue' in t and '(it stands at' in t, t[-600:])
    acts, told = goes('sketch more', 'note red pawn: Bitten | back to the start', 'piece blue pawn', 'sketch fill purple circle #6 14', said='make the blue pawn purple'); check('words of a piece take the place of its old ones, a piece drawn anew that of the old one', kinds() == ['rub', 'note', 'rub', 'line'] and page[-1]['own'] == 'blue pawn' and page[1 + kinds().index('note')]['own'] == 'red pawn', [(c['a'], c.get('own')) for c in page])
    acts, told = goes('sketch more', 'erase snake 27 to 11', said='remove the snake'); check('one piece goes, the rest stays', kinds() == ['rub'] and 'snake 27 to 11' not in J.pieces and 'red pawn' in J.pieces and J.grid, (kinds(), list(J.pieces))); 
    try: goes('erase dragon', said='remove the dragon'); why = ''
    except d.Stop as t: why = str(t)     # said three times over, because the made-up Claude never learns
    check('a piece that is not there is told, with the names', 'has no piece "dragon"' in why and 'red pawn' in why, why)
    for said, wiped in (('can you explain me more better way', True), ('Explain how a rainbow works', True), ('what is a black hole', True), ('add a crown to it', False), ('colour it green', False)):
        J.ink, J.pieces = j.clock() + 99, {'sun': {'box': [1, 2, 3, 4], 'lines': []}}; goes('sketch red 300,300 400,300', said=said); check(f'"{said}": the old drawing ' + ('goes' if wiped else 'stays'), ('clear' in kinds()) == wiped, kinds())
    J.ink = 0; goes('sketch new', 'sketch black circle 300,300 5 / 340,300 5 / 380,300 6,4', 'sketch orange 200,200 260,200 / 200,240 260,240'); check('several strokes in one line, circles as well', [len(c['p']) > 9 for c in page if c['a'] == 'line'] == [True] * 3 + [False] * 2, [len(c['p']) for c in page if c['a'] == 'line'])
    J.ink = 0; goes('sketch new', 'piece axes', 'sketch black 150,200 150,700 900,700', 'piece february', 'sketch blue 400,450 500,450 500,700 400,700 400,450', 'label blue 450,430 7 lakh'); check('the words over a bar belong to the bar', page[-1].get('own') == 'february', page[-1])
    acts, told = goes('Piece of advice: call on Monday.', 'Move the meeting to Friday.', 'Label the files first.', 'Erase nothing before that.', said='What now'); check('sentences that begin like that stay an answer', len(told) == 4, told)
    J.pieces, J.ink, J.drawn, J.inked = {'blue circle': {'box': [1, 2, 3, 4], 'lines': []}, 'sun': {'box': [1, 2, 3, 4], 'lines': []}}, j.clock() + 99, 1, j.clock(); low = 'remove the blue circle'; check('"remove the blue circle" is only about that piece', bool(j.WIPE.fullmatch(low)) and any(w in n.split() for n in J.pieces for w in low.split()[2:]))
    for n, busy, left in ((0, False, 0), (0, True, 1), (1, False, 1)):
        J.pieces, J.grid, J.ink, J.inked = {'sun': {'box': [1, 2, 3, 4], 'lines': []}}, None, j.clock() + 99, j.clock() + (5 if busy else -5); J.told({'ev': 'works', 'n': n}); check(f'{n} drawings left, {"still drawing" if busy else "at rest"}: ' + ('kept' if left else 'forgotten'), len(J.pieces) == left and bool(J.ink) == bool(left), (J.pieces, J.ink))
    s = j.Stops.__new__(j.Stops); one = j.View(eyes); one.kept = b''; j.Stops.__init__(s, [one, one], 'down 12', one); check('several stops of a page can be read, with the Dock', 'New in picture 2' in s.text())
    # ---- no template: Claude draws by itself, and nothing overlaps on the page
    text, html, pen = (open(W + '/' + n, encoding='utf-8').read() for n in ('jarvis.py', 'stage/overlay.html', 'stage/pen.js')); check('no ear anywhere', '👂' not in text and '👂' not in html)
    check('no ready-made pictures and no boxes to fill in', 'DOODLES' not in pen and 'class="step' not in pen and not re.search(r'^(?:pic|step) ', mind.ORDERS, re.M) and '{pics}' not in mind.ORDERS)
    html = html.replace('<script src="pen.js"></script>', '<script>\n' + pen + '</script>'); drawn = {n: [x for x in open(f'{W}/checks/drawings/{n}.txt', encoding='utf-8').read().split('\n') if x] for n in ('engine', 'robot', 'rain')}
    LOOK = '''<script>addEventListener('error',e=>{document.title='ERR '+e.message});setTimeout(async()=>{try{await stage.take([{a:'jarvis',state:'awake',text:'I am listening',small:'',dot:false}]);for(const c of %s)await stage.take([c])}catch(e){document.title='ERR '+e.message}
    setTimeout(()=>{const t=[...document.querySelectorAll('.note:not(.out)')],r=t.map(e=>{const [x,y,w,h]=e.at;return {left:x,top:y,right:x+w,bottom:y+h}}),bad=[],w=e=>e.textContent.slice(0,24),hit=(a,c,m=1)=>Math.min(a.right,c.right)-Math.max(a.left,c.left)>m&&Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)>m,sign=document.querySelector('#jarvis').getBoundingClientRect(),pts=[];
    for(const p of document.querySelectorAll('#marks g[data-kind=doodle] path'))for(let i=0,L=p.getTotalLength();i<=L;i+=6)pts.push(p.getPointAtLength(i));
    r.forEach((a,i)=>{r.forEach((c,k)=>{if(k>i&&hit(a,c)&&!(t[i].due>performance.now()&&t[k].due>performance.now()))bad.push(w(t[i])+' x '+w(t[k]))});if(hit(a,sign))bad.push(w(t[i])+' x the sign');if(a.left<0||a.right>innerWidth||a.top<30||a.bottom>innerHeight-4)bad.push(w(t[i])+' over the edge');if(pts.some(p=>p.x>a.left+2&&p.x<a.right-2&&p.y>a.top+2&&p.y<a.bottom-2))bad.push(w(t[i])+' on a stroke')});
    document.body.dataset.res=JSON.stringify({n:t.length,strokes:document.querySelectorAll('#marks g[data-kind=inks]>path').length,light:t.filter(e=>e.matches('.lit')).length,pads:t.filter(e=>e.matches('.pad')).length,bare:t.filter(e=>!e.matches('.pad')&&lies(e.at)?.full>.02).length,bad,title:document.title})},900)},40)</script>'''
    shows = {}
    def look(name, kind, cmds):
        file = f'{where}/{name}'
        with open(file + '.html', 'w', encoding='utf-8') as f: f.write(html.replace('</body>', LOOK % json.dumps([grounds[kind]] + cmds) + '</body>'))
        out = dom.read(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--disable-gpu', '--no-first-run', f'--user-data-dir={file}-profile', f'--window-size={SW},{SH}', '--virtual-time-budget=20000', '--dump-dom', 'file://' + file + '.html'])
        g = re.search(r'data-res="([^"]*)"', out); shows[name] = json.loads(g[1].replace('&quot;', '"').replace('&amp;', '&')) if g else {'n': 0, 'strokes': 0, 'light': 0, 'pads': 0, 'bad': ['nothing came'], 'title': (re.search('<title>[^<]*', out) or [''])[0]}
    if os.path.exists('/Applications/Google Chrome.app'):
        todo = []
        for n, lines in drawn.items(): goes(*lines, said='Draw it'); made = [c for c in page if c['a'] in ('line', 'note')]; todo += [(f'{n}-{k}', k, made) for k in grounds]
        for at in range(0, len(todo), 5):
            some = [threading.Thread(target=look, args=t) for t in todo[at:at + 5]]; [t.start() for t in some]; [t.join() for t in some]
        for n, s in sorted(shows.items()): lines = drawn[n.split('-')[0]]; check(f'{n}: nothing overlaps', not s['bad'] and not s['title'].startswith('ERR'), s); check(f'{n}: every stroke and every note is there', s['strokes'] >= sum(x.startswith('sketch') for x in lines) and s['n'] == sum(x.startswith('note') for x in lines), s)
        check('on a full page the words have a ground of their own', all(shows[n + '-full']['pads'] and not shows[n + '-full']['bare'] for n in drawn), shows); check('on a dark page they are light', any(shows[n + '-dark']['light'] for n in drawn), shows); check('on an empty page they stand free', all(not shows[n + '-free']['pads'] for n in drawn), shows)
finally: shutil.rmtree(where, ignore_errors=True)
print(f'{right} right, {bad} wrong'); sys.stdout.flush(); os._exit(bool(bad))
