#!/usr/bin/python3 -B
"""What Jarvis does on a page, step by step: its real steps(), carry(), View and settle() in the invisible Chrome (chrome.py), with made-up lines in place of Claude.
steps.py 2/4 runs the second of four parts, steps.py safe only the scenes with that word in their name. Needs Google Chrome, no network and no Claude."""
import collections, contextlib, io, os, re, shutil, sys, tempfile, threading, time
import chrome


class Claude:
    """Plays the lines that are next in the script. {Mango} is the number of the thing with that name in the list it got, {@Mango} its place in the picture. A line may be a function that gets the question."""
    signed = web = True; trouble = part = apps = ''; cost = asked = version = turns = 0; p = None
    def __init__(self): self.lines, self.past, self.script, self.told, self.asks, self.wait, self.gap, self.n, self.off = collections.deque(), collections.deque(maxlen=6), collections.deque(), set(), [], .3, .02, 0, 0

    def fill(self, line, words):
        if callable(line): line = line(words)
        def one(m):
            r = re.search(rf'^(\d+) [\w ]+ "{re.escape(m[2])}"(?: on| off)?(?: (\d+),(\d+))?', words, re.M) or re.search(rf'()\b{re.escape(m[2])} (\d+),(\d+)', words)
            return '0' if not r else f'{r[2]} {r[3]}' if m[1] else r[1]
        return re.sub(r'\{(@?)([^}]+)\}', one, line)

    def ask(self, words, picture=None, stay=False):
        self.n += 1; n = self.n; rows = self.script.popleft() if self.script else ['skip']; self.asks.append((time.time(), words, picture))
        def play():
            time.sleep(self.wait)
            for r in rows:
                if self.off >= n: break
                self.lines.append((n, self.fill(r, words))); time.sleep(self.gap)
            self.lines.append((n, None))
        threading.Thread(target=play, daemon=True).start(); return n

    def hush(self): self.off = self.n
    def rest(self): pass
    def check(self): return True


class Scene:
    """One Jarvis and one browser for all scenes of this part. Every scene is a page and a script."""
    def __init__(self): self.m = Claude(); self.rig = chrome.Rig(self.m); self.h, self.J, self.j = self.rig.hands, self.rig.J, self.rig.j; self.folder = tempfile.mkdtemp(prefix='steps.')

    def play(self, *a, **k):
        with contextlib.redirect_stdout(io.StringIO()): return self.plays(*a, **k)     # what Jarvis prints is not wanted here

    def plays(self, page, script, most=12, wait=.3, said='Jarvis, do what this page says', gap=.02):
        m, h = self.m, self.h; m.script = collections.deque(script); m.asks, m.wait, m.gap = [], wait, gap; m.told.clear(); m.lines.clear(); h.asked, h.went, h.times, h.wrote, h.menu, h.typed, self.rig.did, self.rig.logs = [], [], [], 0, None, '', [], []
        open(self.folder + '/page.html', 'w').write('<!doctype html><title>Page</title><style>body{font:18px sans-serif;margin:30px}button{margin:8px;padding:8px}</style>' + page + '<script>window.all=window.all||[];function said(x){all.push([Math.round(performance.now()),x])}</script>')
        self.rig.go('file://' + self.folder + '/page.html', files=True); self.rig.say(said); self.rig.spin(1, lambda: self.J.hand.busy()); self.rig.spin(most, lambda: not self.J.hand.busy()); self.rig.spin(.1); return self

    def noted(self): return [x for _, x in self.rig.chrome.js('all')]
    def js(self, code): return self.rig.chrome.js(code)
    def close(self): self.rig.close(); shutil.rmtree(self.folder, ignore_errors=True)


SCENES, good, bad = [], [], []
def scene(f): SCENES.append(f); return f
def check(name, ok, more=''): (good if ok else bad).append(name); print('ok ' if ok else 'BAD', name, '' if ok else f'\n       got {more}', flush=True)


@scene
def quick_looks(s):
    s.play('''<p id=p>Press One</p><button onclick="said('one');p.textContent='Press Two';this.textContent='Two';this.onclick=()=>said('two')">One</button>''', [['click {One}', 'look'], ['click {Two}']])
    a = [t for t, *_ in s.m.asks]; done = next((b for _, b, o, step in s.h.times if o == 'do'), 0); check('after a click that shows its effect at once, the next picture is on its way within 0.6 s', s.noted() == ['one', 'two'] and a[1] - done < .6, (s.noted(), len(a) > 1 and round(a[1] - done, 2)))
    s.play('''<p id=p>Press One</p><button id=b onclick="said('one');setTimeout(()=>{p.textContent='Press Two';b.textContent='Two';b.onclick=()=>said('two')},300)">One</button>''', [['click {One}', 'look'], ['click {Two}']])
    check('what comes a third of a second later is still in that picture', s.noted() == ['one', 'two'] and '"Two"' in s.m.asks[1][1], s.noted())
    s.play('''<p>Press One</p><button id=b onclick="said('one');b.textContent='Two';let k=0,t=setInterval(()=>{b.style.marginLeft=(k+=20)+'px';if(k>=300)clearInterval(t)},30);b.onclick=()=>said('two')">One</button>''', [['click {One}', 'look'], ['tap {@Two} Two']])
    check('what slides in is only looked at when it has arrived', s.noted() == ['one', 'two'], (s.noted(), [w[-300:] for _, w, _ in s.m.asks][1:2]))
    s.play('''<p>Press One</p><canvas id=c width=600 height=300></canvas><button id=b onclick="said('one');b.textContent='Two';b.onclick=()=>said('two')">One</button><script>let k=0;setInterval(()=>{const g=c.getContext('2d');g.fillStyle=`hsl(${k+=40} 90% 50%)`;g.fillRect(0,0,600,300)},40)</script>''', [['click {One}', 'look'], ['click {Two}']])
    a = [t for t, *_ in s.m.asks]; done = next((b for _, b, o, step in s.h.times if o == 'do'), 0); check('beside a video that never stands still it does not wait longer than a second', s.noted() == ['one', 'two'] and a[1] - done < 1, (s.noted(), len(a) > 1 and round(a[1] - done, 2)))


def main(args):
    k, n = map(int, args[0].split('/')) if args and re.fullmatch(r'\d+/\d+', args[0]) else (1, 1); todo = [f for f in SCENES if not args or n > 1 or args[0] in f.__name__][k - 1::n]
    if not todo: return print('ALL GOOD (0 good)')
    if not os.path.exists(chrome.PROGRAM): return print('there is no Google Chrome here, so nothing was tried\nALL GOOD (0 good)')
    s = Scene()
    try:
        for f in todo:
            try: f(s)
            except Exception as e: check(f.__name__.replace('_', ' '), False, f'{type(e).__name__}: {e}')
    finally: s.close()
    print(f'{len(bad)} BAD' if bad else 'ALL GOOD', f'({len(good)} good)')


if __name__ == '__main__': main(sys.argv[1:])
