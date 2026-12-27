#!/usr/bin/python3 -B
"""Does Jarvis see the whole screen with the Dock, and does nothing overlap in what it draws? Everything here is made up: the screen, the windows, the Dock. No picture of the real screen is taken.
The page is drawn by a Chrome of its own that nobody sees, with an empty profile. checks/drawing.py"""
import base64, json, os, plistlib, re, shutil, subprocess, sys, tempfile, threading, types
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
    os.remove(j.DOCK); check('no Dock file, no line, no trouble', j.docked() == [])
    # ---- where there is room
    small = lambda kind: (screen(kind).resize((1400, round(SH * 1400 / SW))).save(where + '/g.jpg', quality=90), ground.ground(where + '/g.jpg', full, 1400 / SW))[1]; grounds = {k: small(k) for k in ('free', 'dark', 'full')}; sign = [[SW / 2 - 230, 0, 460, 146]]
    a, b, c = (ground.places(grounds[k], 3, sign) for k in ('free', 'dark', 'full')); check('an empty page: one large place, under the sign', a and a[0][1] >= 144 and a[0][2] > 1300 and a[0][3] > 600, a); check('beside a text: the empty side', b and b[0][0] > 800 and b[0][2] > 400, b); check('a full page: no place', not c, c)
    check('both numbers for every square', all(len(g['lum']) == len(g['full']) == g['n'][0] * g['n'][1] for g in grounds.values())); check('Claude is told where there is room', re.search(r'Free places for a drawing, the largest first: \d+,\d+ size \d+x\d+', t), t[:900])
    # ---- the way through Jarvis
    J = j.Jarvis(); J.off = 0; page, cards = [], []; d.page = lambda *c, **k: page.extend(c); j.draw = lambda c, *a, **k: cards.append(c); j.pill = lambda *a, **k: None; j.SIGNS.draw = lambda c, *a, **k: page.append(c); J.eyes = eyes; J.mind = types.SimpleNamespace(ready=lambda *a: None, ask=lambda *a: 1, turns=1, past=[], version=5, ai=True, again=None)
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
    # ---- no template: Claude draws by itself, and nothing overlaps on the page
    text, html, pen = (open(W + '/' + n, encoding='utf-8').read() for n in ('jarvis.py', 'stage/overlay.html', 'stage/pen.js')); check('no ear anywhere', '👂' not in text and '👂' not in html)
    check('no ready-made pictures and no boxes to fill in', 'DOODLES' not in pen and 'class="step' not in pen and not re.search(r'^(?:board|pic|step) ', mind.ORDERS, re.M) and '{pics}' not in mind.ORDERS)
    html = html.replace('<script src="pen.js"></script>', '<script>\n' + pen + '</script>'); drawn = {n: [x for x in open(f'{W}/checks/drawings/{n}.txt', encoding='utf-8').read().split('\n') if x] for n in ('engine', 'robot', 'rain')}
    LOOK = '''<script>addEventListener('error',e=>{document.title='ERR '+e.message});setTimeout(async()=>{try{await stage.take([{a:'jarvis',state:'awake',text:'I am listening',small:'',dot:false}]);for(const c of %s)await stage.take([c])}catch(e){document.title='ERR '+e.message}
    setTimeout(()=>{const t=[...document.querySelectorAll('.note:not(.out)')],r=t.map(e=>{const [x,y,w,h]=e.at;return {left:x,top:y,right:x+w,bottom:y+h}}),bad=[],w=e=>e.textContent.slice(0,24),hit=(a,c,m=1)=>Math.min(a.right,c.right)-Math.max(a.left,c.left)>m&&Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)>m,sign=document.querySelector('#jarvis').getBoundingClientRect(),pts=[];
    for(const p of document.querySelectorAll('#marks g[data-kind=doodle] path'))for(let i=0,L=p.getTotalLength();i<=L;i+=6)pts.push(p.getPointAtLength(i));
    r.forEach((a,i)=>{r.forEach((c,k)=>{if(k>i&&hit(a,c))bad.push(w(t[i])+' x '+w(t[k]))});if(hit(a,sign))bad.push(w(t[i])+' x the sign');if(a.left<0||a.right>innerWidth||a.top<30||a.bottom>innerHeight-4)bad.push(w(t[i])+' over the edge');if(pts.some(p=>p.x>a.left+2&&p.x<a.right-2&&p.y>a.top+2&&p.y<a.bottom-2))bad.push(w(t[i])+' on a stroke')});
    document.body.dataset.res=JSON.stringify({n:t.length,strokes:document.querySelectorAll('#marks g[data-kind=inks]>path').length,light:t.filter(e=>e.matches('.lit')).length,pads:t.filter(e=>e.matches('.pad')).length,bad,title:document.title})},900)},40)</script>'''
    shows = {}
    def look(name, kind, cmds):
        file = f'{where}/{name}'
        with open(file + '.html', 'w', encoding='utf-8') as f: f.write(html.replace('</body>', LOOK % json.dumps([grounds[kind]] + cmds) + '</body>'))
        out = run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--disable-gpu', '--no-first-run', f'--user-data-dir={file}-profile', f'--window-size={SW},{SH}', '--virtual-time-budget=20000', '--dump-dom', 'file://' + file + '.html'], capture_output=True, text=True, timeout=60).stdout
        g = re.search(r'data-res="([^"]*)"', out); shows[name] = json.loads(g[1].replace('&quot;', '"').replace('&amp;', '&')) if g else {'n': 0, 'strokes': 0, 'light': 0, 'pads': 0, 'bad': ['nothing came'], 'title': (re.search('<title>[^<]*', out) or [''])[0]}
    if os.path.exists('/Applications/Google Chrome.app'):
        todo = []
        for n, lines in drawn.items(): goes(*lines, said='Draw it'); made = [c for c in page if c['a'] in ('line', 'note')]; todo += [(f'{n}-{k}', k, made) for k in grounds]
        for at in range(0, len(todo), 5):
            some = [threading.Thread(target=look, args=t) for t in todo[at:at + 5]]; [t.start() for t in some]; [t.join() for t in some]
        for n, s in sorted(shows.items()): lines = drawn[n.split('-')[0]]; check(f'{n}: nothing overlaps', not s['bad'] and not s['title'].startswith('ERR'), s); check(f'{n}: every stroke and every note is there', s['strokes'] >= sum(x.startswith('sketch') for x in lines) and s['n'] == sum(x.startswith('note') for x in lines), s)
        check('on a full page the words have a ground of their own', all(shows[n + '-full']['pads'] == shows[n + '-full']['n'] for n in drawn), shows); check('on a dark page they are light', any(shows[n + '-dark']['light'] for n in drawn), shows); check('on an empty page they stand free', all(not shows[n + '-free']['pads'] for n in drawn), shows)
finally: shutil.rmtree(where, ignore_errors=True)
print(f'{right} right, {bad} wrong'); sys.stdout.flush(); os._exit(bool(bad))
