#!/usr/bin/python3 -B
"""Do the title, the words, the drawing and the answer leave each other alone, and does everything stay on the screen? With every size of letters that Jarvis has, and on small and large screens.
Lines as Claude writes them go through the real steps of Jarvis, at the pace at which Claude writes, onto the real page in a Chrome that nobody sees. Four times a second it is measured what lies on what. Everything here is made up, and no picture of the real screen is taken.
board.py: all drawings in checks/drawings/board. board.py tea rainbow: only these. board.py -p FOLDER: a picture of each goes there. board.py -all: every size on every screen. board.py -own: each only with the size and the screen that it was drawn for."""
import contextlib, io, json, os, plistlib, re, shutil, subprocess, sys, tempfile, threading, types
import dom
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True; CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
where = tempfile.mkdtemp(prefix='bo'); os.makedirs(where + '/kept'); os.environ.update(JARVIS_DRY='', JARVIS_KEPT=where + '/kept/', JARVIS_CLIENTS=where + '/clients/')
args = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, W); import jarvis as j, ground
from PIL import Image, ImageDraw
d = j.d; d.HOME = where + '/'; run = subprocess.run
def forbidden(*a, **k): raise d.Stop('THE TEST TOUCHED THE REAL MAC')
d.subprocess = types.SimpleNamespace(Popen=forbidden, run=forbidden, DEVNULL=-3, PIPE=-1); d.hands.connect = forbidden
def take(flag, n=1):
    """What stands behind this word of the call, and the word goes."""
    if flag not in args: return None
    i = args.index(flag); out = args[i:i + 1 + n]; del args[i:i + 1 + n]; return out[-1]
shots, every, quick, folder, page = take('-p'), take('-all', 0), take('-own', 0), take('-from') or W + '/checks/drawings/board', take('-page') or W + '/stage'
SCREENS = {'air': (1512, 982), 'small': (1280, 800), 'wide': (1920, 1080), 'big': (2560, 1440)}; SIZES = (16, 20, 24, 32)

# ---- the lines of Claude become orders for the page, each with its time
now = [1000.]; j.clock = lambda: now[0]; line_up = []; SW = SH = 0
def screen(kind):
    i = Image.new('RGB', (SW, SH), (120, 85, 55)); p = ImageDraw.Draw(i); p.rectangle((0, 0, SW, 32), fill=(165, 230, 240)); p.rounded_rectangle((4, 34, SW - 4, SH - 80), 16, fill=(253, 253, 253))
    if kind == 'full':
        for y in range(70, SH - 100, 26):
            for x in range(30, SW - 60, 62): p.rectangle((x, y, x + 48, y + 12), fill=(30, 30, 30))
    for n in range(24): p.rounded_rectangle((60 + n * 58, SH - 68, 102 + n * 58, SH - 26), 10, fill=(n * 53 % 255, n * 97 % 255, n * 29 % 255))
    return i
kind = ['full']
def ask(op, **q):
    window = [4, 34, SW - 8, SH - 114]
    if op == 'windows': return {'screens': [[0, 0, SW, SH]], 'windows': [{'app': 'Freeform', 'title': 'Untitled', 'rect': window}]}
    if op == 'see': a, k = q.get('area') or window, q['scale']; file = where + '/see.jpg'; i = screen(kind[0]).crop((a[0], a[1], a[0] + a[2], a[1] + a[3])); i.resize((round(a[2] * k), round(a[3] * k))).save(file, quality=90); return {'file': file, 'area': a, 'scale': k, 'pointer': [700, 400]}
    if op == 'focus': return {'label': '', 'role': 'canvas'}
    raise d.Stop('not made up: ' + op)
d.hands.ask = ask; d.scan = lambda *a, **k: {'app': 'Freeform', 'title': 'Untitled', 'window': [4, 34, SW - 8, SH - 114], 'items': [{'n': n + 1, 'role': 'button', 'label': f'Tool {n}', 'rect': [60, SH - 122, 20, 20]} for n in range(20)], 'url': ''}
j.bring = lambda s: None; j.DOCK = where + '/none.plist'; d.page = lambda *c, **k: line_up.extend([now[0], x] for x in c); j.draw = lambda c, *a, **k: line_up.append([now[0], c]); j.pill = lambda *a, **k: None; j.SIGNS.draw = lambda c, *a, **k: line_up.append([now[0], c])
def jarvis():
    J = j.Jarvis(); J.off = 0; J.eyes = types.SimpleNamespace(now=d.scan(), why='', text=lambda: 'the window behind', story=lambda first: ''); J.mind = types.SimpleNamespace(drop=lambda *a: None, ready=lambda *a: None, ask=lambda *a: 1, turns=1, past=[], version=5, ai=True, again=None)
    for n in ('hunt', 'whose', 'before', 'also', 'talk', 'lying', 'others_hear', 'guide', 'brief'): setattr(J, n, lambda *a, n=n, **k: None if n in ('hunt', 'whose', 'others_hear') else '')
    return J
def plays(text, size, at):
    """What the page gets for these lines, with the time in milliseconds. {room} and the numbers in the lines are for a picture 1400 wide of a screen of 1512 x 982, and they are fitted to the room that Claude would be told of."""
    global SW, SH
    head, *lines = [x for x in text.split('\n') if x.strip()]; said, screen_, size_, kind[0] = (head.split(' | ') + ['air', '16', 'full'])[:4] if ' | ' in head else (head, '', '0', 'full')
    SW, SH = at; now[0] = 1000.; line_up.clear(); J = jarvis(); times = [float(m[1]) if (m := re.match(r'@([\d.]+) ', x)) else None for x in lines]; lines = [re.sub(r'^@[\d.]+ ', '', x) for x in lines]; begun = times[0] if times else 0; J.owner = [said]; j.View.letters = size / 16; job = {'said': said, 'news': []}
    def written(*a):
        for x, t in zip(lines if SCREENS.get(screen_) == at and int(size_) == size else fitted(lines, J, screen_ and SCREENS[screen_], int(size_) / 16), times): now[0] = now[0] + .09 + len(x) * .0025 if t is None else max(now[0], 1000 + t - begun); yield x
    J.written = written; 
    with contextlib.redirect_stdout(io.StringIO()): J.steps(said, '', False, job, [], [])
    return [[round((t - 1000) * 1000), c] for t, c in line_up]
def room(J, of=None, letters=None):
    """Where Claude may draw on the board, as it is told."""
    global SW, SH
    had = SW, SH, j.View.letters
    if of: (SW, SH), j.View.letters = of, letters
    v = j.View(J.eyes); v.mode = 'board'; m = re.search(r'on the dark board: (\d+),(\d+) size (\d+)x(\d+)', '\n'.join(v.free())); SW, SH, j.View.letters = had; return m and list(map(int, m.groups()))
def fitted(lines, J, of, letters):
    """The same drawing in the room of another screen, or for letters of another size."""
    ROOM, m = (room(J, of, letters) if of else (33, 139, 970, 674)), room(J)
    if not m: return lines
    x, y, w, h = m; k = min(w / ROOM[2], h / ROOM[3]); dx, dy = x + (w - ROOM[2] * k) / 2, y + (h - ROOM[3] * k) / 2
    def one(l):
        verb = l.split(' ', 1)[0]
        if verb not in ('sketch', 'note', 'title', 'label', 'moving'): return l
        if verb == 'moving': return re.sub(r'(slide|travel) (-?\d+),(-?\d+)', lambda m: f'{m[1]} {int(m[2]) * k:.0f},{int(m[3]) * k:.0f}', re.sub(r'(spin|swing) (\d+),(\d+)', lambda m: f'{m[1]} {dx + (int(m[2]) - ROOM[0]) * k:.0f},{dy + (int(m[3]) - ROOM[1]) * k:.0f}', l))
        def spot(m): return f'{dx + (int(m[1]) - ROOM[0]) * k:.0f},{dy + (int(m[2]) - ROOM[1]) * k:.0f}'
        if verb != 'sketch': return re.sub(r'(?<![\d,])(\d+),(\d+)', spot, l, count=1)
        return re.sub(r'(?:(circle \d+,\d+) (\d+)(?:,(\d+))?)|(?<![\d,])(\d+),(\d+)', lambda m: re.sub(r'(\d+),(\d+)', spot, m[1]) + f' {max(3, int(m[2]) * k):.0f}' + (f',{max(3, int(m[3]) * k):.0f}' if m[3] else '') if m[1] else spot((0, m[4], m[5])), l)
    return [one(l) for l in lines]

# ---- the page, and what lies on what there
LOOK = '''<script>addEventListener('error',e=>{document.title='ERR '+e.message});(()=>{
const ways=new WeakMap(),way=p=>{const d=p.getAttribute('d'),w=ways.get(p);if(w&&w.d===d)return w.l;const l=[];for(let i=0,L=p.getTotalLength();i<=L;i+=7){const a=p.getPointAtLength(i);l.push([a.x,a.y])}ways.set(p,{d,l});return l},     // the points of a stroke are measured once and then only moved along with it
  seen={bad:{},moves:{},last:{}},box=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]},name=e=>e.id||(e.matches('.big')?'TITLE ':'')+e.textContent.slice(0,22),over=(a,b,m)=>Math.min(a[2],b[2])-Math.max(a[0],b[0])>m&&Math.min(a[3],b[3])-Math.max(a[1],b[1])>m;
function look(end){
  const t=performance.now(),on=e=>e&&e.classList.contains('on')&&!e.classList.contains('dot'),words=[...document.querySelectorAll('.note:not(.out)')].filter(e=>!(e.due>t-400)&&e.style.visibility!=='hidden'),all=words.map(e=>[name(e),e.at&&e.matches('.free')?[e.at[0],e.at[1],e.at[0]+e.at[2],e.at[1]+e.at[3]]:box(e)]),bad=new Set(),hung=document.querySelector('#marks g[data-kind=board] rect'),wall=hung?box(hung):null,pts=[];
  for(const id of ['card','jarvis','ask','task']){const e=document.getElementById(id);if(on(e)){const [x,y,w,h]=stands(e);all.push([id,id==='card'?[x,y,x+w,y+h]:box(e)])}}
  for(const p of document.querySelectorAll('#marks g[data-kind=inks] path')){if(p.light||p.style.visibility==='hidden')continue;const half=p.style.strokeDasharray?parseFloat(p.style.strokeDasharray):1e9,m=p.getScreenCTM();if(end||half>1e8)for(const [x,y] of way(p))pts.push([m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f])}
  all.forEach(([n,a],i)=>{
    if(a[0]<4||a[1]<(n==='jarvis'?0:28)||a[2]>innerWidth-4||a[3]>innerHeight-4)bad.add(n+' over the edge of the screen by '+Math.round(Math.max(4-a[0],28-a[1],a[2]-innerWidth+4,a[3]-innerHeight+4)));
    else if(wall&&!['jarvis','ask','task'].includes(n)&&(a[0]<wall[0]-1||a[1]<wall[1]-1||a[2]>wall[2]+1||a[3]>wall[3]+1))bad.add(n+' over the edge of the board');
    all.forEach(([m,b],k)=>{if(k>i&&over(a,b,1))bad.add(n+' x '+m)});
    const hit=pts.filter(p=>p[0]>a[0]+2&&p[0]<a[2]-2&&p[1]>a[1]+2&&p[1]<a[3]-2).length;if(hit>1)bad.add(n+' on the drawing')});
  const off=pts.filter(p=>p[0]<0||p[1]<24||p[0]>innerWidth||p[1]>innerHeight).length;if(off>2)bad.add('the drawing over the edge');
  for(const [n,a] of all){const l=seen.last[n];if(l&&n!=='jarvis'&&Math.hypot(a[0]-l[0],a[1]-l[1])>6)(seen.moves[n]??=[]).push(Math.round(t)+': '+l.map(Math.round)+' > '+a.map(Math.round));seen.last[n]=a}
  for(const b of bad)seen.bad[b]=(seen.bad[b]||0)+1;return [...bad];
}
setTimeout(async()=>{const list=%s,t0=performance.now();let end=[];
  try{await stage.take([{a:'style',k:%s},{a:'jarvis',state:'awake',text:'I am listening',small:'',dot:false}]);
    const clock=setInterval(()=>look(false),250);
    for(const [t,c] of list){const left=t-(performance.now()-t0);if(left>0)await new Promise(r=>setTimeout(r,left));await stage.take([c])}
    const last=Math.max(0,...list.map(([t,c])=>t+(c.delay||0)+(c.ms||0)+(c.fill||0)+(String(c.text||'').length*12)));await new Promise(r=>setTimeout(r,Math.max(0,last-(performance.now()-t0))+2200));clearInterval(clock);setInterval(()=>stage.take([{a:'state'}]),5000);end=look(true)
  }catch(e){document.title='ERR '+e.message+e.stack}
  const fonts=[...document.querySelectorAll('.note.free:not(.out)')].map(e=>[name(e),Math.round(parseFloat(getComputedStyle(e).fontSize)*10)/10]);
  document.body.dataset.res=JSON.stringify({end,during:seen.bad,moves:seen.moves,fonts,leads:[...document.querySelectorAll('.note.free')].filter(e=>e.lead).map(e=>Math.round(Math.hypot(e.lead[0][0]-e.lead[1][0],e.lead[0][1]-e.lead[1][1]))),at:seen.last,title:document.title});
},40)})()</script>'''
html = open(page + '/overlay.html', encoding='utf-8').read().replace('<script src="pen.js"></script>', '<script>\n' + open(page + '/pen.js', encoding='utf-8').read() + '</script>')
def extra():
    """A Chrome without a window keeps some points of the height for a bar that nobody sees. So many more are asked for, and the page is as high as the screen."""
    f = where + '/probe.html'; open(f, 'w').write('<body onload="document.body.dataset.h=innerHeight">'); out = dom.read([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', f'--user-data-dir={where}/probe', '--window-size=1200,900', '--dump-dom', 'file://' + f]); m = re.search(r'data-h="(\d+)"', out); return 900 - int(m[1]) if m else 0
EXTRA = extra()
def look(name, orders, size, at, long=0):
    """One drawing on one screen. The page's clock runs until its last word stands and was measured, and a little longer. Only when nothing came, once more with a long time."""
    file = f'{where}/{name}'
    with open(file + '.html', 'w', encoding='utf-8') as f: f.write(html.replace('</body>', LOOK % (json.dumps(orders).replace('</', '<\\/'), size / 16) + '</body>').replace('background:transparent', 'background:#f4f4f4', 1))
    call = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', f'--user-data-dir={file}-profile', f'--window-size={at[0]},{at[1] + (0 if shots else EXTRA)}', f'--virtual-time-budget={long or int(max([0] + [t + c.get("delay", 0) + c.get("ms", 0) + c.get("fill", 0) + 12 * len(str(c.get("text", ""))) for t, c in orders if all(isinstance(c.get(k, 0), (int, float)) for k in ("delay", "ms", "fill"))]) + 6000)}']
    out = dom.read(call + ['--dump-dom'] + ([f'--screenshot={os.path.abspath(shots)}/{name}.png'] if shots else []) + ['file://' + file + '.html']); g = re.search(r'data-res="([^"]*)"', out); shutil.rmtree(file + '-profile', ignore_errors=True)
    if not g and not long: return look(name, orders, size, at, 120000)
    return json.loads(g[1].replace('&quot;', '"').replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')) if g else {'end': ['nothing came ' + out[-200:]], 'during': {}, 'moves': {}, 'title': '', 'fonts': [], 'leads': [], 'at': {}}

def main():
    texts = {n[:-4]: open(f'{folder}/{n}', encoding='utf-8').read() for n in sorted(os.listdir(folder)) if n.endswith('.txt') and (not args or n[:-4] in args)}; todo, shows = [], {}
    if shots: os.makedirs(shots, exist_ok=True)
    for n, text in texts.items():
        for s, at in SCREENS.items():
            for size in SIZES:
                own = (text.split('\n')[0].split(' | ') + [''] * 3)[1:3] == [s, str(size)]
                if every or own or quick is None and (s == 'air' or size == 24): todo.append((f'{n}-{s}-{size}', plays(text, size, at), size, at))
    def work():
        while todo:
            try: t = todo.pop(0)
            except IndexError: return
            shows[t[0]] = look(*t)
    some = [threading.Thread(target=work) for _ in range(6)]; [t.start() for t in some]; [t.join() for t in some]; bad = 0
    for n, s in sorted(shows.items()):
        jumps = {k: v for k, v in s['moves'].items() if len(v) > 1 or k.startswith(('TITLE', 'card'))}; s['during'] = {k: v for k, v in s['during'].items() if v > 1 or k in s['end']}; wrong = s['end'] or s['during'] or s['title'].startswith('ERR'); bad += bool(wrong)     # a quarter of a second is the time in which words make room for a new stroke
        print(('BAD ' if wrong else 'ok  ') + n + (f'\n       at the end: {s["end"]}' if s['end'] else '') + (f'\n       on the way: {s["during"]}' if s['during'] else '') + (f'\n       {s["title"]}' if s['title'].startswith('ERR') else '') + (f'\n       went elsewhere: {jumps}' if jumps and '-v' in sys.orig else ''))
    print(f'{len(shows) - bad} good, {bad} bad' if bad else f'ALL GOOD, {len(shows)} drawings'); return bad
sys.orig = list(args); args = [a for a in args if not a.startswith('-')]
try: bad = main()
finally: shutil.rmtree(where, ignore_errors=True)
sys.stdout.flush(); os._exit(bool(bad))
