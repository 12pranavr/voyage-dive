#!/usr/bin/python3 -B
"""What Jarvis does on a page, step by step: its real steps(), carry(), View and settle() in the invisible Chrome (chrome.py), with made-up lines in place of Claude.
steps.py 2/4 runs the second of four parts, steps.py safe only the scenes with that word in their name. Needs Google Chrome, no network and no Claude."""
import collections, contextlib, io, os, re, shutil, sys, tempfile, threading, time
import chrome


class Claude:
    """Plays the lines that are next in the script. {Mango} is the number of the thing with that name in the list it got, {@Mango} its place in the picture. A line may be a function that gets the question."""
    signed = web = True; trouble = part = apps = ''; cost = asked = version = turns = good = 0; p = None
    def __init__(self): self.lines, self.past, self.script, self.told, self.asks, self.wait, self.gap, self.n, self.off = collections.deque(), collections.deque(maxlen=6), collections.deque(), set(), [], .3, .02, 0, 0

    def fill(self, line, words):
        if callable(line): line = line(words)
        def one(m):
            r = re.search(rf'^(\d+) [\w ]+ "{re.escape(m[2])}"(?: on| off)?(?: (\d+),(\d+))?', words, re.M) or re.search(rf'()\b{re.escape(m[2])} (\d+),(\d+)', words)
            return '0' if not r else f'{r[2]} {r[3]}' if m[1] else r[1]
        return re.sub(r'\{(@?)([^}]+)\}', one, line)

    def ready(self, *a, **k): pass
    def ask(self, words, picture=None, stay=False, *a):
        self.n += 1; n = self.n; rows = self.script.popleft() if self.script else ['skip']; self.asks.append((time.time(), words, picture))
        def play():
            time.sleep(self.wait)
            for r in rows(words) if callable(rows) else rows:
                if self.off >= n: break
                self.lines.append((n, self.fill(r, words))); time.sleep(self.gap)
            self.lines.append((n, None))
        threading.Thread(target=play, daemon=True).start()
        if len(self.asks) == 1 and self.during: threading.Timer(self.during[0], self.during[1]).start()     # what happens on the page while the first answer is being written
        return n

    def hush(self): self.off = self.n
    def writing(self, n): return self.part
    def calm(self, n): return 0, True
    def again(self, n): return False
    def drop(self, ahead=True): pass
    def rest(self): pass
    def check(self): return True


class Scene:
    """One Jarvis and one browser for all scenes of this part. Every scene is a page and a script."""
    def __init__(self): self.m = Claude(); self.rig = chrome.Rig(self.m); self.h, self.J, self.j = self.rig.hands, self.rig.J, self.rig.j; self.folder = tempfile.mkdtemp(prefix='steps.')

    def play(self, *a, **k):
        with contextlib.redirect_stdout(io.StringIO()): return self.plays(*a, **k)     # what Jarvis prints is not wanted here

    def plays(self, page, script, most=12, wait=.3, said='Jarvis, do what this page says', gap=.02, during=None):
        m, h = self.m, self.h; m.script = collections.deque(script); m.asks, m.wait, m.gap = [], wait, gap; m.during = during and (during[0], lambda: self.js(during[1])); m.told.clear(); m.lines.clear(); h.asked, h.went, h.times, h.wrote, h.menu, h.typed, self.rig.did, self.rig.logs = [], [], [], 0, None, '', [], []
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


@scene
def changed_wish(s):
    lamps = '<button onclick="said(\'kitchen\')">Kitchen</button><button onclick="said(\'bedroom\')">Bedroom</button>'
    s.play('<h2 id=p>Switch off the lamp in the kitchen.</h2>' + lamps, [['click {Kitchen}'], ['click {Bedroom}']], wait=1.2, during=(.6, 'p.textContent="No, stop: only the one in the bedroom!"'))
    m = s.m; check('a wish that is written anew while Claude writes: the answer to the old one is thrown away', s.noted() == ['bedroom'] and len(m.asks) == 2 and 'only the one in the bedroom' in m.asks[1][1] + ' '.join(s.h.do_words()['words']) and 'the words in the window changed' in m.asks[1][1], (s.noted(), len(m.asks)))
    s.play('<h2>Switch off the lamp in the kitchen.</h2>' + lamps + '<p id=q>0 seconds have gone by</p><p id=r>Saving</p><canvas id=c width=300 height=100></canvas><script>let k=0;setInterval(()=>{q.textContent=++k+" seconds have gone by";r.textContent=k%2?"Saving":"Saved";const g=c.getContext("2d");g.fillStyle=`hsl(${k*40} 90% 50%)`;g.fillRect(0,0,300,100)},100)</script>', [['click {Kitchen}'], ['click {Bedroom}']], wait=1.2)
    check('numbers that count, one new word and a video are no reason to ask again', s.noted() == ['kitchen'] and len(m.asks) == 1, (s.noted(), len(m.asks)))
    s.play('<h2 id=p>The first of many different lines of text</h2>' + lamps + '<script>const w="apple river stone cloud window garden letter mountain".split(" ");let k=0;setInterval(()=>p.textContent=[0,1,2,3].map(i=>w[(k+i*3)%8]+w[k++%8]).join(" "),150)</script>', [['click {Kitchen}']] * 9, wait=1, most=20)
    check('where the words never stand still it asks once more, and then it does it all the same', s.noted() == ['kitchen'] and len(m.asks) == 2, (s.noted(), len(m.asks)))


@scene
def menu_in_a_form(s):
    s.play('''<form id=f><input aria-label="Name" id=who><select aria-label="Tickets" id=much><option>1<option>2<option>3<option>12</select><button>Save</button></form><script>f.onsubmit=()=>{said(who.value+' '+much.value);return false}</script>''', [['type {Name} Meera', 'type {Tickets} 2', 'click {Save}']])
    check('a line of a menu is chosen in the same answer as the rest of the form', s.noted() == ['Meera 2'] and len(s.m.asks) == 1, (s.noted(), len(s.m.asks), [x[-1] for x in s.rig.logs]))
    s.play('''<select aria-label="Tickets" id=much><option>1<option>2</select>''', [['type {Tickets} 7', 'look'], ['key escape']]); check('what is not in it is said, and nothing is chosen', s.js('much.value') == '1' and len(s.m.asks) == 2 and 'did not work' in s.m.asks[1][1], (s.js('much.value'), [w[:200] for _, w, _ in s.m.asks]))


@scene
def what_is_not_there(s):
    s.play('<button>One</button>', []); t = time.time()
    try: s.j.d.find('Zebra crossing', wait=600); got = 'found it'
    except s.j.d.Trouble as e: got = str(e)
    took = next(b - a for a, b, o, _ in reversed(s.h.times) if o == 'find'); check('something that is not there is looked for as long as was asked, and no longer', 'nothing named' in got and .5 < took < 1.5, (got, round(took, 2)))


def rows(n, high=440, extra=''): return f'<h2>Open the red letter</h2><div id=box style="height:{high}px;width:600px;overflow:auto;border:1px solid">' + ''.join(f'<button style="display:block;width:560px;height:48px;margin:4px" onclick="said({k})"{extra}>Letter {k}</button>' for k in range(1, n + 1)) + '</div>'
def found(name, how):     # what Claude writes when it has seen the thing in one of the pictures
    def answer(words):
        k = next((k for k in range(8, 0, -1) if f'New in picture {k}:' in words and re.search(rf'"{name}"', words.split(f'New in picture {k}:')[1].split('New in picture')[0])), 0); m = re.search(rf'^(\d+) button "{name}"(?: on| off)? (\d+),(\d+)', words.split(f'New in picture {k}:')[-1], re.M); return [f'page {k}', f'click {m[1]}' if how == 'click' else f'tap {m[2]} {m[3]} red letter'] if m else ['say not there']
    return answer
@scene
def several_pages(s):
    m = s.m; s.play(rows(64), [['scroll down 11 at {@Letter 5} x7'], found('Letter 47', 'click')], said='Jarvis, open the red letter further down'); pictures = m.asks[1][2]
    check('several stops of a long list go to Claude in one question, and one of them comes back', s.noted() == [47] and len(m.asks) == 2 and isinstance(pictures, list) and len(pictures) > 4 and all(p[:2] == b'\xff\xd8' for p in pictures), (s.noted(), len(m.asks), type(pictures), [x[-1] if isinstance(x, tuple) else x for x in s.rig.logs], m.asks[-1][1][:700]))
    took = m.asks[1][0] - next(a for a, _, o, step in s.h.times if o == 'do'); check('a stop takes no longer than 0.6 s', took / len(pictures) < .6, round(took / len(pictures), 2))
    for how in ('tap', 'click'): s.play(rows(64), [['scroll down 11 at {@Letter 5} x3'], found('Letter 20', how)]); check(f'the way back with a {how}', s.noted() == [20], (s.noted(), s.js('box.scrollTop'), [x[1] for x in s.rig.logs]))
    for name in (40, 35, 31): s.play(rows(44), [['scroll down 11 at {@Letter 5} x7'], found(f'Letter {name}', 'tap')]); check(f'also when the last scroll was shorter, because the list ends there ({name})', s.noted() == [name], (s.noted(), s.js('box.scrollTop'), [x[1] for x in s.rig.logs], len(m.asks[1][2])))
    s.play(rows(5), [['scroll down 11 at {@Letter 3} x6'], ['click {Letter 2}']]); check('a list that does not move at all is said to end there', s.noted() == [2] and 'there it ends' in m.asks[1][1] and len(m.asks[1][2]) < 4, (s.noted(), len(m.asks[1][2]), m.asks[1][1][:200]))


@scene
def what_became_of_it(s):
    """What Claude hears of a step that did nothing, or that was never done."""
    told = lambda k: s.m.asks[k][1] if len(s.m.asks) > k else ''
    s.play('<button onclick="said(1)">One</button><button onclick="said(2)">Two</button>', [['click 9999', 'click {One}', 'click {Two}'], ['click {Two}']])
    check('the lines after one that failed are not done, and Claude hears that', s.noted() == [2] and 'The lines you wrote after that one were not done either' in told(1), (s.noted(), told(1)[:400]))
    s.play('<button onclick="said(1)">One</button>', [['click {One}', 'click 9999'], ['skip']]); check('when it was the last line, nothing is said of others', 'did not work' in told(1) and 'not done either' not in told(1), told(1)[:400])
    s.play('<p>All of it</p>', [['scroll down 12', 'look'], ['say That is all.']]); check('a page that is at its end is said to be there', 'scroll down 12, but nothing moved, because that is its end' in told(1), told(1)[:300])
    s.play('<p>All of it</p>' + '<p>and more</p>' * 90, [['scroll down 12', 'look'], ['say That is all.']]); check('and one that goes on is not', 'After your last lines: scroll down 12. ' in told(1), told(1)[:300])
    s.play('<button id=b tabindex=-1 style="outline:none;border:0;background:#eee" onmousedown="event.preventDefault()">Pad</button>', [['tap {@Pad} Pad', 'type - Kavya'], ['say It takes no words.']]); check('words that no field took, and that stand nowhere, are noticed', len(s.m.asks) == 2 and 'looks exactly as it did before' in told(1), (len(s.m.asks), told(1)[:300], s.h.times[-3:]))
    s.play('<input aria-label="Name">', [['type {Name} Kavya'], ['say I looked again.']]); check('and words that do need no second look', len(s.m.asks) == 1, len(s.m.asks))
    s.play('''<div style="position:relative"><canvas id=c width=600 height=300></canvas><button id=b onclick="said('stopped');clearInterval(t)" style="position:absolute;left:200px;top:100px;width:120px;background:none;border:0">Pause</button></div><script>let k=0;const t=setInterval(()=>{const g=c.getContext('2d');g.fillStyle=`hsl(${k+=70} 90% ${30+k%50}%)`;g.fillRect(0,0,600,300)},40)</script>''', [['tap {@Pause} Pause']] * 2 + [lambda words: ['click {Pause}' if 'hardly ever gets through' in words else 'tap {@Pause} Pause']] * 8, most=25)
    check('on something that moves by itself it soon takes another way than its place', s.noted() == ['stopped'] and len(s.m.asks) == 3, (s.noted(), len(s.m.asks), [w[:200] for _, w, _ in s.m.asks][-1]))


@scene
def a_long_job(s):
    page = '<h2>Press the number that is asked for</h2><p id=p>1</p>' + ''.join(f'<button onclick="go({k})">{k}</button>' for k in range(1, 41)) + '<script>let n=1;function go(k){if(k===n){said(k);p.textContent=++n}}</script>'
    s.play(page, [y for k in range(1, 9) for y in ([f'click {{{k}}}', 'look'], ['click 9999', 'look'])] + [['say all eight']], wait=.05, most=40)
    check('failures between steps that work end nothing', s.noted() == list(range(1, 9)) and len(s.m.asks) == 17 and 'NOT DONE' not in str(s.rig.logs), (s.noted(), len(s.m.asks), str(s.rig.logs)[-300:]))
    s.play(page, [['click 9999', 'look']] * 9, wait=.05, most=20); told = [s.rig.j.ANOTHER_WAY in a[1] for a in s.m.asks]; check('five one after the other do, and after the second it is told to find another way', told == [False, False, True, False, False] and 'NOT DONE' in str(s.rig.logs), (told, str(s.rig.logs)[-300:]))
    s.play(page, [[f'click {{{k}}}', 'look'] for k in range(1, 41)], wait=.05, most=100); left = s.rig.J.left
    check('forty steps in one go, and nobody has to say "go on"', len(s.noted()) == 40 and not left, (len(s.noted()), str(s.rig.logs)[-300:], left))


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
