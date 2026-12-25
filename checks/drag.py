#!/usr/bin/python3 -B
"""Drags on pages in the invisible Chrome (chrome.py), played by the app's own code (Carry.swift with drag.swift): the way, the pauses, and the way back after a stop.
drag.py [HOW MANY of each kind] [kinds, or all] [MS that macOS needs before it carries a thing of the page] [MS that the page works at every move].
Says for the slow and the quick drag how many arrive and how long one takes. Needs Google Chrome, no network."""
import os, random, shutil, subprocess, sys, tempfile, threading, time
import chrome
ROOT = chrome.ROOT

HEAD = '''<!doctype html><title>Drags</title><style>body{margin:0;font:18px/26px sans-serif;user-select:none}.card{position:absolute;width:150px;height:50px;background:#7ad;touch-action:none}.box{position:absolute;top:420px;width:260px;height:300px;background:#eee}
#words{position:absolute;left:60px;top:60px;width:900px;user-select:text;line-height:34px}.row{position:absolute;left:200px;width:320px;height:44px;background:#cde;border:1px solid #89a;box-sizing:border-box;touch-action:none;transition:top .15s}</style><script>
var log=[],t0=0,t1=0;addEventListener('pointerdown',e=>{t0=e.timeStamp;t1=0},true);addEventListener('pointerup',e=>{t1=e.timeStamp},true);const $=i=>document.getElementById(i);var busy=0;function work(){const e=performance.now()+busy;while(performance.now()<e);}</script>'''
# What pages do, each kind in its usual way of working. `place(n)` puts everything up for one drag and says from where to where, `came()` whether it arrived.
PAGES = {
    # A board with pointer events, as in the arena.
    'board': '''<div id=c class=card></div><script>let f;c.onpointerdown=e=>{f=[e.clientX-c.offsetLeft,e.clientY-c.offsetTop];c.setPointerCapture(e.pointerId)};c.onpointermove=e=>{if(f){work();c.style.left=e.clientX-f[0]+'px';c.style.top=e.clientY-f[1]+'px'}};c.onpointerup=()=>f=null;
var G;function place(r){const a=[40+r()*1200,40+r()*650],b=[100+r()*1300,40+r()*720];c.style.left=a[0]+'px';c.style.top=a[1]+'px';const d=[20+r()*110,8+r()*34];G=[b[0]-d[0],b[1]-d[1]];return[a[0]+d[0],a[1]+d[1],b[0],b[1]]}
function came(){return Math.abs(c.offsetLeft-G[0])<2&&Math.abs(c.offsetTop-G[1])<2}function home(){return came()}</script>''',
    # A board that takes it for a drag after five points, counts from there, and drops into the column under the card.
    'columns': '''<div id=c class=card></div><div class=box style="left:40px"></div><div class=box style="left:420px"></div><div class=box style="left:800px"></div><div class=box style="left:1180px"></div><script>let s,on,G,at,H=[600,120];c.onmousedown=e=>{s=[e.clientX,e.clientY];on=0;at=-1};
addEventListener('mousemove',e=>{if(!s)return;work();if(!on){if(Math.hypot(e.clientX-s[0],e.clientY-s[1])<5)return;on=1;s=[e.clientX,e.clientY]}c.style.left=H[0]+e.clientX-s[0]+'px';c.style.top=H[1]+e.clientY-s[1]+'px'});
addEventListener('mouseup',()=>{if(on){const x=c.offsetLeft+75,y=c.offsetTop+25;at=[...document.querySelectorAll('.box')].findIndex(b=>x>b.offsetLeft&&x<b.offsetLeft+260&&y>420&&y<720)}s=null;c.style.left='600px';c.style.top='120px'});
function place(r){c.style.left='600px';c.style.top='120px';G=Math.floor(r()*4);return[610+r()*130,125+r()*40,130+G*380+r()*80,520+r()*100]}function came(){return at===G}function home(){return at===-1}</script>''',
    # HTML drag and drop: the page only says what may be dragged and dropped, the browser and macOS carry it.
    'html': '''<div id=c class=card draggable=true></div><div class=box style="left:40px"></div><div class=box style="left:420px"></div><div class=box style="left:800px"></div><div class=box style="left:1180px"></div><script>let G,at;c.ondragstart=e=>{e.dataTransfer.setData('text/plain','c');log.push('start')};
document.querySelectorAll('.box').forEach((b,i)=>{b.ondragenter=e=>e.preventDefault();b.ondragover=e=>{work();e.preventDefault()};b.ondrop=e=>{e.preventDefault();if(e.dataTransfer.getData('text/plain')==='c')at=i}});
function place(r){at=-1;c.style.left='600px';c.style.top='120px';G=Math.floor(r()*4);return[610+r()*130,125+r()*40,130+G*380+r()*80,470+r()*200]}function came(){return at===G}function home(){return at===-1}</script>''',
    'slider': '''<input type=range id=c min=0 max=100 style="position:absolute;margin:0"><script>let G;function place(r){const w=200+r()*900,x=60+r()*200,y=60+r()*600,a=Math.floor(r()*101);do G=Math.floor(r()*101);while(Math.abs(G-a)<4);c.style.cssText+=`;left:${x}px;top:${y}px;width:${w}px`;c.value=a;V=a;
const u=v=>x+8+(w-16)*v/100;return[u(a),y+c.offsetHeight/2,u(G),y+c.offsetHeight/2]}var V;function came(){return Math.abs(c.value-G)<=1}function home(){return Math.abs(c.value-V)<=1}</script>''',
    # A list that makes room at once, and moves the others aside in 150 ms. While one is still moving, it is no goal.
    'list': '''<div id=l></div><script>let rows,o,G,f,cur;const draw=()=>o.forEach((e,i)=>{if(e!==cur)e.style.top=100+i*50+'px'});l.onpointerdown=e=>{cur=e.target;f=e.clientY-cur.offsetTop;cur.style.transition='none';cur.style.zIndex=2;l.setPointerCapture(e.pointerId)};
l.onpointermove=e=>{if(!cur)return;work();cur.style.top=e.clientY-f+'px';for(const x of o){if(x===cur)continue;const r=x.getBoundingClientRect();if(Math.abs(r.top-(100+o.indexOf(x)*50))>1)continue;if(e.clientY>r.top&&e.clientY<r.bottom){const i=o.indexOf(x);o.splice(o.indexOf(cur),1);o.splice(i,0,cur);draw();break}}};
l.onpointerup=()=>{if(cur){const c=cur;cur=null;c.style.transition='';c.style.zIndex='';draw()}};var N;function place(r){l.innerHTML='';o=[];for(let i=0;i<9;i++){const e=document.createElement('div');e.className='row';e.textContent='Row '+i;l.append(e);o.push(e)}draw();rows=[...o];const a=Math.floor(r()*9);do G=Math.floor(r()*9);while(G===a);
N=rows[a];A=a;const x=220+r()*280;return[x,122+a*50,x,122+G*50]}var A;function came(){return o.indexOf(N)===G}function home(){return o.indexOf(N)===A}</script>''',
    # The same with a clock of its own: it looks only every 50 ms where the pointer is.
    'clock': '''<div id=l></div><script>let o,G,cur,p,N,A,k;const draw=()=>o.forEach((e,i)=>e.style.top=100+i*50+'px');l.onpointerdown=e=>{cur=e.target;p=null;l.setPointerCapture(e.pointerId);k=setInterval(()=>{if(!p)return;const i=Math.max(0,Math.min(8,Math.floor((p-100)/50)));o.splice(o.indexOf(cur),1);o.splice(i,0,cur);draw()},50)};
l.onpointermove=e=>{if(cur){work();p=e.clientY}};l.onpointerup=()=>{clearInterval(k);cur=null};function place(r){l.innerHTML='';o=[];for(let i=0;i<9;i++){const e=document.createElement('div');e.className='row';l.append(e);o.push(e)}draw();A=Math.floor(r()*9);do G=Math.floor(r()*9);while(G===A);N=o[A];const x=220+r()*280;return[x,122+A*50,x,122+G*50]}
function came(){return o.indexOf(N)===G}function home(){return o.indexOf(N)===A}</script>''',
    'words': '''<div id=words></div><script>const all='Meera wants the red bowl for the kitchen and Rohan brings the long table on Friday while Priya looks for lamps that fit the small room next to the garden and Vikram paints the door again'.split(' ');words.innerHTML=[...all,...all,...all].map(w=>`<span>${w}</span>`).join(' ');
let G;function place(r){getSelection().removeAllRanges();const s=words.children;let a=Math.floor(r()*s.length),b=Math.floor(r()*s.length);if(a>b)[a,b]=[b,a];const p=s[a].getBoundingClientRect(),q=s[b].getBoundingClientRect();G=[...s].slice(a,b+1).map(e=>e.textContent).join(' ');return[p.left+.5,p.top+p.height/2,q.right-.5,q.top+q.height/2]}
function came(){return String(getSelection()).trim()===G}function home(){return String(getSelection())===''}</script>''',
}


class Page(chrome.Chrome):
    """Things of the page that macOS would carry: Chrome hands them over here instead."""
    def __init__(self, hand, begin=0):
        self.load, self.over, self.begin, self.gone, self.done = None, False, begin, False, threading.Event(); super().__init__()
        self.hand = subprocess.Popen([hand], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1); threading.Thread(target=self.play, daemon=True).start()

    def told(self, m):
        if m.get('method') != 'Input.dragIntercepted': return
        def begins():
            if not self.gone: self.load = m['params']['data']; self.hand.stdin.write('mac\n')
        threading.Timer(self.begin / 1000, begins).start() if self.begin else begins()

    def play(self):
        """Every event of the hand goes to the page the moment it comes."""
        kinds = {'down': 'mousePressed', 'move': 'mouseMoved', 'up': 'mouseReleased'}
        for l in self.hand.stdout:
            w = l.split(); x, y = (float(v) for v in w[1:3]) if len(w) > 2 else (0, 0)
            if w[0] == 'end': self.ms = float(w[1]); self.done.set(); continue
            if self.load and w[0] != 'down':
                drag = lambda kind: self.send('Input.dispatchDragEvent', type=kind, x=x, y=y, data=self.load)
                if w[0] == 'move':
                    if not self.over: drag('dragEnter'); self.over = True
                    drag('dragOver')
                else: drag('drop')
            if w[0] == 'up': self.gone = True
            if w[0] == 'up' or not self.load: self.send('Input.dispatchMouseEvent', type=kinds[w[0]], x=x, y=y, button='left', buttons=int(w[0] != 'up'), clickCount=1, pointerType='mouse')

    def drag(self, how, a, stop=0):
        self.load, self.over, self.gone = None, False, False; self.done.clear(); self.hand.stdin.write(f'{how} {a[0]} {a[1]} {a[2]} {a[3]} {stop}\n'); assert self.done.wait(20), 'the hand did not come back'; self.js('new Promise(r=>requestAnimationFrame(()=>setTimeout(r,20)))'); return self.ms


def main():
    many, kinds, begin, busy = [*sys.argv[1:], *('30', 'all', '0', '0')[len(sys.argv) - 1:]][:4]; many, begin, busy, kinds = int(many), int(begin), int(busy), list(PAGES) if kinds == 'all' else kinds.split(',')
    folder = tempfile.mkdtemp(prefix='drag.'); hand = os.environ.get('HAND') or folder + '/hand'; bad = 0
    try:
        if 'HAND' not in os.environ: subprocess.run(['nice', '-n', '15', 'swiftc', '-O', '-wmo', '-swift-version', '5', '-parse-as-library', ROOT + '/Sources/HandsCore/Carry.swift', ROOT + '/checks/drag.swift', '-o', hand], check=True)
        if len(kinds) > 1:     # each kind in a browser of its own, side by side
            sys.exit(any([p.wait() for p in [subprocess.Popen([sys.executable, '-B', __file__, str(many), k, str(begin), str(busy)], env={**os.environ, 'HAND': hand}) for k in kinds]]))
        kind, p = kinds[0], Page(hand, begin); open(folder + '/page.html', 'w').write(HEAD + PAGES[kind]); p.go('file://' + folder + '/page.html', files=True); p.js(f'busy={busy}'); said = []
        def place(r): p.js(f'window.seed={r.random()};window.R=()=>seed=(seed*16807+.137)%1'); return p.js('place(R)')
        for how in os.environ.get('HOW', 'slow quick').split():
            r, came, ms = random.Random(int(os.environ.get('SEED', 7))), 0, []
            for n in range(many): ms.append(p.drag(how, place(r))); came += bool(p.js('came()'))
            said.append(f'{how} {came} of {many}, {sorted(ms)[many // 2]:.0f} ms'); bad += how == 'quick' and came < many * .97
        r, back, tries = random.Random(9), 0, min(many, 24)
        for n in range(tries): a = place(r); p.js("Array.isArray(window.G)&&(G=[c.offsetLeft,c.offsetTop])"); p.drag('quick', a, 1 + n % 9); back += bool(p.js('home()'))
        bad += kind not in ('list', 'clock') and back < tries     # a row of a list that is still moving stays where it is
        print(f'{"BAD" if bad else "ok "} {kind:8} {" ".join(f"{x:26}" for x in said)} stopped half way: {back} of {tries} back at the start', flush=True)
    finally:
        if 'p' in locals(): p.hand.kill(); p.close()
        shutil.rmtree(folder, ignore_errors=True)
    sys.exit(bool(bad))


if __name__ == '__main__': main()
