#!/usr/bin/python3 -B
"""Does Jarvis see the whole screen with the Dock, and does nothing overlap in what it draws? Everything here is made up: the screen, the windows, the Dock. No picture of the real screen is taken.
The page is drawn by a Chrome of its own that nobody sees, with an empty profile. checks/board.py"""
import base64, json, os, plistlib, re, shutil, subprocess, sys, tempfile, threading, types
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True
where = tempfile.mkdtemp(prefix='bd'); os.makedirs(where + '/kept'); os.environ.update(JARVIS_DRY='', JARVIS_KEPT=where + '/kept/', JARVIS_CLIENTS=where + '/clients/')
sys.path.insert(0, W); import jarvis as j, board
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
    os.remove(j.DOCK); check('no Dock file, no line, no trouble', j.docked() == [])
    # ---- what Claude writes becomes a board
    for line, want in (('board 4+3 HOW IT WORKS | Example: a cookie', {'n': [4, 3], 'title': 'HOW IT WORKS', 'grey': 'Example: a cookie'}), ('board 3 at 700,400 Plan', {'n': [3], 'at': [700, 400]}), ('step blue 1. EXAMPLES | Collect & label | many photos', {'title': 'EXAMPLES', 'words': 'Collect & label', 'color': 'blue'}),
                       ('step green Test | "No, cat": it learns | It says "dog"', {'words': '"No, cat": it learns', 'grey': 'It says "dog"'}), ('side Good to know | TRAIN: teaches | TEST: checks', {'title': 'Good to know', 'rows': [['TRAIN', 'teaches'], ['TEST', 'checks']]}), ('side TRAIN: teaches | TEST: checks', {'title': '', 'rows': [['TRAIN', 'teaches'], ['TEST', 'checks']]}),
                       ('label 60,33 Air and fuel | squeezed', {'x': 60, 'y': 33, 'text': 'Air and fuel', 'grey': 'squeezed'}), ('loop green again and again', {'color': 'green', 'text': 'again and again'}), ('foot "Keep it simple."', {'text': 'Keep it simple.'}), ('pic Cookie', {'name': 'cookie'})):
        c = board.cmd(*line.split(' ', 1)); check(line, c and all(c.get(k) == w for k, w in want.items()), c)
    check('lines that say nothing', all(board.cmd(*x) is None for x in (('ink', 'something'), ('board', 'HOW IT WORKS'), ('label', 'Piston'), ('side', ''), ('pic', ''))))
    check('a sentence that begins with such a word is no board', not board.OPENS.match('Board meetings are on Monday') and board.OPENS.match('board 4 HOW') and board.OPENS.match('board more')); check('enough doodles lie ready', len(board.doodles()) > 75, len(board.doodles()))
    # ---- the way through Jarvis
    J = j.Jarvis(); J.off = 0; page, cards = [], []; d.page = lambda *c, **k: page.extend(c); j.draw = lambda c, *a, **k: cards.append(c); j.pill = lambda *a, **k: None; j.SIGNS.draw = lambda c, *a, **k: page.append(c); J.eyes = eyes; J.mind = types.SimpleNamespace(ready=lambda *a: None, ask=lambda *a: 1, turns=1, past=[], version=5, ai=True, again=None)
    for n in ('hunt', 'whose', 'before', 'also', 'talk', 'lying', 'others_hear', 'guide', 'brief'): setattr(J, n, lambda *a, n=n, **k: None if n in ('hunt', 'whose', 'others_hear') else '')
    def goes(*lines, said='How does it work'):
        page.clear(); cards.clear(); acts, told, job = [], [], {'said': said, 'news': []}; J.owner = [said]; J.written = lambda *a: iter(lines); J.steps(said, '', False, job, acts, told); return acts, told
    acts, told = goes('board 3 BAKING | One cookie', 'step blue MIX | Flour', 'pic bag', 'ink nothing here', 'step orange BAKE | Heat', 'say Heat does the work.'); kinds = [c['a'] for c in page]
    check('a board goes out line by line, and first the ground', kinds == ['clear', 'ground', 'board', 'step', 'pic', 'step', 'foot'], kinds); check('its last sentence is no card', not told and not any(c['a'] == 'card' for c in cards), (told, cards)); check('the ground has both numbers for every square', len(page[1]['lum']) == len(page[1]['full']) == page[1]['n'][0] * page[1]['n'][1])
    check('and it stays for a while', J.ink - j.clock() > 300)
    acts, told = goes('Board meetings are on Monday.', 'step by step you get there'); check('an answer stays an answer', len(told) == 2 and not any(c['a'] == 'board' for c in page), told)
    acts, told = goes('ring 40,840 1360,890 Your Dock', said='Can you see my Dock'); r = next((c for c in page if c['a'] == 'box'), {}).get('r') or [0] * 4; check('the outline lies round the Dock', abs(r[0] - 43) < 3 and abs(r[1] - 907) < 3 and abs(r[2] - 1425) < 4 and abs(r[3] - 54) < 4, (r, acts))
    # ---- no ear, and nothing overlaps on the page
    text, html = open(W + '/jarvis.py', encoding='utf-8').read(), open(W + '/stage/overlay.html', encoding='utf-8').read(); check('no ear anywhere', '👂' not in text and '👂' not in html)
    html = html.replace('<script src="board.js"></script>', '<script>\n' + open(W + '/stage/board.js', encoding='utf-8').read() + '</script>')
    LONG = ['board 4+3 HOW TO TRAIN AN AI | Example: teach a model to tell cats from dogs', 'step blue EXAMPLES | Collect & label | many varied examples', 'pic photos', 'step purple LEARN | Guess, compare, adjust | repeat across batches', 'pic network', 'step orange CHECK | Tune on unseen data | keep some data separate', 'pic check', 'step green USE | Deploy and monitor | watch real mistakes', 'pic monitor',
            'row INSIDE THE LOOP | The model changes a little after every batch', 'step PREDICT | Cat, 70 % sure | from the picture only', 'pic cat', 'step MEASURE | How wrong was it? | the error', 'pic falling', 'step ADJUST | Turn the small knobs | millions of weights', 'pic gear', 'loop the next batch', 'side TRAIN: teaches the model | VALIDATE: guides choices | TEST: the final honest check', 'foot More good examples beat a cleverer model.']
    WIDE = ['board 5 WHY A CLIENT GOES SILENT AFTER THE PROPOSAL AND WHAT HELPS | Kavya got a price for one film on Monday and has not answered since'] + sum([[f'step {h} | A caption of several words here | A grey line that is rather long, with one concrete example in it', 'pic ' + p] for h, p in (('UNDERSTANDING', 'chat'), ('PRICE', 'money'), ('COMMUNICATION', 'phone'), ('DECISION', 'people'), ('CALENDAR', 'calendar'))], []) + ['foot One question and one day in the calendar do more than ten long mails.']
    ONE = ['board 1 A PISTON | Like a foot on a pedal', 'step blue INSIDE', 'ink rect 70,10 60,70 4 | fill orange rect 74,30 52,22 3 | green line 100,52 118,96 | circle 100,100 22 | red line 100,10 100,2'] + [f'label {x},{y} {w} | what it does here' for x, y, w in ((100, 3, 'Spark plug'), (72, 20, 'Cylinder'), (80, 40, 'Piston'), (110, 76, 'Rod'), (118, 104, 'Crankshaft'), (128, 60, 'Cooling water'))] + ['foot Small bangs push it down.']
    BARE = ['board 3 THREE DAYS', 'step TODAY | Ring Rohan', 'step TOMORROW | Send the price', 'step FRIDAY | Ask for the yes']
    circles = [{'a': 'line', 'p': [[300 + 200 * n + 70 * j.math.cos(a / 6), 420 + 70 * j.math.sin(a / 6)] for a in range(39)], 'color': '#1668dc', 'w': 3.4, 'ms': 60, 'delay': 0} for n in range(5)] + [{'a': 'note', 'r': [296 + 200 * n, 416, 8, 8], 'text': w, 'avoid': [], 'keep': True} for n, w in enumerate(('Collect many examples', 'The model guesses', 'It is corrected', 'Again, a thousand times', 'Then you use it'))]
    LOOK = '''<script>addEventListener('error',e=>{document.title='ERR '+e.message});setTimeout(async()=>{try{await stage.take([{a:'jarvis',state:'awake',text:'I am listening',small:'',dot:false}]);for(const c of %s)await stage.take([c])}catch(e){document.title='ERR '+e.message}
    setTimeout(()=>{const b=document.querySelector('.board'),q=(e,...s)=>[...e.querySelectorAll(s.join())].filter(e=>e.offsetHeight),t=b?q(b,'h2','.gl','h3','h4','strong','small','.pic','.foot','.side div','.lb>div','.loop span'):q(document,'.note'),r=e=>{if(e.matches('.pic,.note'))return e.getBoundingClientRect();const g=document.createRange();g.selectNodeContents(e);return g.getBoundingClientRect()},bad=[],w=e=>(e.textContent||'pic').slice(0,24),hit=(a,c,m=2)=>Math.min(a.right,c.right)-Math.max(a.left,c.left)>m&&Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)>m;
    for(let i=0;i<t.length;i++)for(let j=i+1;j<t.length;j++)if(!t[i].contains(t[j])&&!t[j].contains(t[i])&&hit(r(t[i]),r(t[j])))bad.push(w(t[i])+' x '+w(t[j]));
    const sign=document.querySelector('#jarvis').getBoundingClientRect(),pts=[];for(const p of document.querySelectorAll('#marks path'))for(let i=0,L=p.getTotalLength();i<=L;i+=6){const a=p.getPointAtLength(i);pts.push(a)}
    for(const e of b?[b]:t){const a=e.getBoundingClientRect();if(hit(a,sign))bad.push('the sign');if(a.left<0||a.right>innerWidth||a.top<30||a.bottom>innerHeight-4)bad.push('over the edge '+[a.left,a.top,a.right,a.bottom].map(Math.round));if(!b&&pts.some(p=>p.x>a.left+2&&p.x<a.right-2&&p.y>a.top+2&&p.y<a.bottom-2))bad.push(w(e)+' on a stroke')}
    document.body.dataset.res=JSON.stringify({n:t.length,kind:b?b.className:'',font:b?parseFloat(b.style.fontSize):0,bad,title:document.title})},120)},40)</script>'''
    shows = {}
    def look(name, kind, cmds):
        file = f'{where}/{name}'; i = screen(kind); k = 1400 / SW; i.resize((1400, round(SH * k))).save(file + '.jpg', quality=90); cmds = [board.ground(file + '.jpg', full, k)] + cmds
        with open(file + '.html', 'w', encoding='utf-8') as f: f.write(html.replace('</body>', LOOK % json.dumps(cmds) + '</body>'))
        out = run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--disable-gpu', '--no-first-run', f'--user-data-dir={file}-profile', f'--window-size={SW},{SH}', '--virtual-time-budget=20000', '--dump-dom', 'file://' + file + '.html'], capture_output=True, text=True, timeout=60).stdout
        g = re.search(r'data-res="([^"]*)"', out); shows[name] = json.loads(g[1].replace('&quot;', '"').replace('&amp;', '&')) if g else {'n': 0, 'bad': ['nothing came: ' + (re.search('<title>[^<]*', out) or [''])[0]], 'font': 0, 'kind': '', 'title': ''}
    made = lambda lines: [dict(board.cmd(*x.split(' ', 1)), **({'near': [700, 400]} if x.startswith('board') else {})) for x in lines]
    if os.path.exists('/Applications/Google Chrome.app'):
        todo = [(f'{n}-{k}', k, made(x)) for n, x in (('long', LONG), ('wide', WIDE), ('one', ONE), ('bare', BARE)) for k in ('free', 'dark', 'full')] + [('notes-free', 'free', circles)]
        for at in range(0, len(todo), 5):
            some = [threading.Thread(target=look, args=t) for t in todo[at:at + 5]]; [t.start() for t in some]; [t.join() for t in some]
        for n, s in sorted(shows.items()): check(f'{n}: nothing overlaps', not s['bad'] and s['n'] > 2 and not s['title'].startswith('ERR'), s); check(f'{n}: it can be read', n.startswith('notes') or s['font'] >= 10, s)
        check('on a dark ground the letters are light', all(' dk' in shows[n + '-dark']['kind'] or 'solid' in shows[n + '-dark']['kind'] for n in ('long', 'wide', 'one', 'bare')), shows); check('where nothing is free a white sheet lies under it', all('solid' in shows[n + '-full']['kind'] for n in ('long', 'one')), shows)
finally: shutil.rmtree(where, ignore_errors=True)
print(f'{right} right, {bad} wrong'); sys.stdout.flush(); os._exit(bool(bad))
