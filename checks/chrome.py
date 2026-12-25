#!/usr/bin/python3 -B
"""An invisible Google Chrome in place of Voyage Advance. The whole real Jarvis works on a page with it, and nobody sees, hears or feels anything of it.

It is a browser of its own: no window, no sound, a profile that is thrown away, and two pipes as its only line, which no other program can reach.
It goes to pages on this Mac (127.0.0.1) and to files that it is given. Every other address leads nowhere, whatever a page does.

  Chrome()        the browser: go(address), js(code), picture(area, scale), mouse and keys
  Hands(chrome)   answers like Voyage Advance 5 (Sources/VoyageHands/Hands.swift): the same requests, checks, pauses and questions
  Rig()           a real jarvis.py that has these hands and is spoken to word by word, as in talk.py

chrome.py         tries all of it on a small page of its own"""
import atexit, base64, collections, concurrent.futures, fcntl, json, math, os, re, shutil, signal, subprocess, sys, tempfile, threading, time, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
PROGRAM = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
WIDE, HIGH, BAR, FRAME = 1512, 982, 33, 87     # the screen in points, the menu bar, and the tabs and the address line above a page
WINDOW = [0, BAR, WIDE, 900]; TOP = BAR + FRAME
# What this browser cannot know about the real way: how long the list takes over the accessibility of macOS, and how long Vision reads the words in a whole picture and at one spot (measured on this Mac: 65 to 80 ms and 13 ms).
SCAN, WORDS, SPOT = .05, .08, .02
LATE = .04     # and how old a picture of the live eyes is when it can be judged: thirty of them come in a second
def uptime(): return time.clock_gettime(time.CLOCK_UPTIME_RAW)     # the clock of the apps, as dive.clock()

# Runs in a world of its own, so the page does not notice it. Gives what macOS would name: a control with its role, its name and what is visible of it. A thing without a role is not in the list.
LOOK = r"""(q) => {
  const W = innerWidth, H = innerHeight, cut = new Map(), out = [], M = Math, all = globalThis.things ??= [];
  const kind = e => {
    const r = (e.getAttribute('role') || '').split(' ')[0], t = e.localName, y = (e.type || '').toLowerCase();
    if (t === 'input') return {hidden: '', checkbox: 'checkbox', radio: 'radio', range: 'slider', password: 'password', search: 'search', button: 'button', submit: 'button', reset: 'button', image: 'button', file: 'button', color: 'button'}[y] ?? 'field';
    return {button: 'button', link: 'link', checkbox: 'checkbox', switch: 'checkbox', radio: 'radio', tab: 'tab', menuitem: 'menuitem', textbox: e.ariaMultiLine === 'true' ? 'textarea' : 'field', searchbox: 'search', combobox: 'field', slider: 'slider', row: 'row'}[r]
      ?? {button: 'button', select: 'popup', textarea: 'textarea', summary: 'disclosure', tr: 'row'}[t] ?? (t === 'a' && e.href ? 'link' : e.isContentEditable && !e.parentElement?.isContentEditable ? 'textarea' : '')};
  const room = e => {     // what is left of the window for things inside of e
    if (!e || e === document.body || e === document.documentElement) return [0, 0, W, H];
    if (cut.has(e)) return cut.get(e);
    let c = room(e.parentElement); const s = getComputedStyle(e);
    if (/auto|scroll|hidden|clip/.test(s.overflowX + s.overflowY)) { const r = e.getBoundingClientRect(); c = [M.max(c[0], r.left), M.max(c[1], r.top), M.min(c[2], r.right), M.min(c[3], r.bottom)] }
    cut.set(e, c); return c};
  const seen = (r, e) => { const c = room(e), a = M.max(r.left, c[0]), b = M.max(r.top, c[1]), x = M.min(r.right, c[2]) - a, y = M.min(r.bottom, c[3]) - b; return x > 2 && y > 2 ? [a, b, x, y] : null};
  const box = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]};
  const there = e => e.checkVisibility({visibilityProperty: true}) && !e.closest('[aria-hidden=true]');
  const name = e => ((e.computedName ?? e.getAttribute('aria-label') ?? e.innerText) || (/field|textarea|search/.test(kind(e)) && e.placeholder) || '').replace(/\s+/g, ' ').trim().slice(0, 120);
  const deep = e => { let n = 0; for (; e; e = e.parentElement) n++; return n};
  const e = q.i === undefined ? null : all[q.i];
  if (q.do === 'focus') { const a = document.activeElement; if (!a || a === document.body) return null; return {role: kind(a) || 'group', label: name(a), rect: box(a), selected: typeof a.value === 'string' && a.selectionStart != null ? a.value.slice(a.selectionStart, a.selectionEnd) : String(getSelection()), select: a.localName === 'select'} }
  if (q.do === 'at') { let a = document.elementFromPoint(q.x, q.y); const t = a && !kind(a) && !a.childElementCount ? a.innerText || '' : ''; while (a && !kind(a)) a = a.parentElement; return a ? {role: kind(a), label: name(a), rect: box(a), select: a.localName === 'select', i: all.includes(a) ? all.indexOf(a) : all.push(a) - 1} : {role: '', label: t.slice(0, 120), rect: [q.x - 12, q.y - 12, 24, 24]} }
  if (q.do === 'drafts') return [...document.querySelectorAll('input,textarea,[contenteditable]')].some(x => there(x) && /field|textarea/.test(kind(x)) && !/^(search|find|filter|address)/i.test(name(x)) && (kind(x) === 'textarea' ? (x.value ?? x.innerText).trim() : /[a-z]|[^\x00-\x7f]/i.test(x.value || '')));
  if (q.do && (!e || !e.isConnected)) return null;
  if (q.do === 'again') return {role: kind(e), label: name(e), rect: seen(e.getBoundingClientRect(), e.parentElement) || box(e), select: e.localName === 'select'};
  if (q.do === 'enter') { e.focus(); return document.activeElement === e }
  if (q.do === 'press') { if (e.tabIndex >= 0) e.focus({preventScroll: true}); for (const t of ['mousedown', 'mouseup']) e.dispatchEvent(new MouseEvent(t, {bubbles: true, cancelable: true, view: window, detail: 1})); e.click(); return true }
  if (q.do === 'options') return {rows: [...e.options].map(o => o.text), now: e.selectedIndex, rect: box(e)};
  if (q.do === 'choose') { e.focus(); if (e.selectedIndex !== q.k) { e.selectedIndex = q.k; for (const t of ['input', 'change']) e.dispatchEvent(new Event(t, {bubbles: true})) } return true }
  const add = (e, role, label, r, d) => out.push({e, d, item: {role, label, rect: r, ...(role === 'checkbox' || role === 'radio' ? {on: e.checked ?? e.ariaChecked === 'true'} : {})}});
  for (const e of document.body.querySelectorAll('*')) {
    const k = kind(e); if (!k || e.disabled || e.ariaDisabled === 'true' || k === 'slider' && !q.slider || !there(e)) continue;
    const r = seen(e.getBoundingClientRect(), e.parentElement); if (r) add(e, k, name(e), r, deep(e))}
  out.sort((a, b) => a.d - b.d);     // the real list goes through the window level by level
  const lines = [];
  if (q.texts || q.words) {
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), g = document.createRange();
    for (let n; n = w.nextNode();) {
      const e = n.parentElement, s = n.data.replace(/\s+/g, ' ').trim(); if (!s || /^(SCRIPT|STYLE|OPTION)$/.test(e.tagName) || !there(e)) continue;
      g.selectNodeContents(n); const r = seen(g.getBoundingClientRect(), e); if (!r) continue;
      if (q.texts) add(e, 'text', s.slice(0, 200), r, 99);
      if (g.getClientRects().length < 2) { lines.push({text: s, rect: r}); continue }
      let row = null; for (const m of n.data.matchAll(/\S+/g)) { g.setStart(n, m.index); g.setEnd(n, m.index + m[0].length); const b = g.getBoundingClientRect(), v = seen(b, e); if (!v) continue;
        if (row && M.abs(row.rect[1] - v[1]) < 4) { row.text += ' ' + m[0]; row.rect[2] = v[0] + v[2] - row.rect[0] } else lines.push(row = {text: m[0], rect: v}) }}
    for (const e of document.querySelectorAll('input,textarea,select')) if (there(e) && !/checkbox|radio|range|password|hidden/.test(e.type)) { const s = (e.localName === 'select' ? e.selectedOptions[0]?.text : e.value || e.placeholder) || '', r = e.getBoundingClientRect(); if (s.trim() && seen(r, e.parentElement)) lines.push({text: s, rect: [r.left + 12, r.top + 8, M.min(r.width - 24, s.length * 8), r.height - 16]}) }}
  if (q.keep) globalThis.things = out.map(o => o.e);     // from now on the numbers mean these
  const h = [...document.body.querySelectorAll('*')].slice(0, 500).map(e => { const r = e.getBoundingClientRect(); return M.round(r.left) + ',' + M.round(r.top)});
  return {items: out.map(o => o.item), lines, title: document.title, url: location.href, layout: h.join(' ')}}"""

KEYS = {'return': ('Enter', 13, '\r'), 'enter': ('Enter', 13, '\r'), 'tab': ('Tab', 9, ''), 'space': (' ', 32, ' '), 'escape': ('Escape', 27, ''), 'delete': ('Backspace', 8, ''), 'forwarddelete': ('Delete', 46, ''), 'up': ('ArrowUp', 38, ''), 'down': ('ArrowDown', 40, ''),
        'left': ('ArrowLeft', 37, ''), 'right': ('ArrowRight', 39, ''), 'home': ('Home', 36, ''), 'end': ('End', 35, ''), 'pageup': ('PageUp', 33, ''), 'pagedown': ('PageDown', 34, '')}
HOLDS = {'option': 1, 'ctrl': 2, 'cmd': 4, 'shift': 8}
# What macOS makes of keys in a text. Copying and pasting are not among them, because the clipboard of this Mac belongs to its owner.
EDITS = {'cmd+a': 'selectAll', 'cmd+z': 'undo', 'cmd+shift+z': 'redo', 'delete': 'deleteBackward', 'forwarddelete': 'deleteForward', 'cmd+delete': 'deleteToBeginningOfLine', 'option+delete': 'deleteWordBackward', 'cmd+left': 'moveToBeginningOfLine', 'cmd+right': 'moveToEndOfLine',
         'cmd+up': 'moveToBeginningOfDocument', 'cmd+down': 'moveToEndOfDocument', 'option+left': 'moveWordLeft', 'option+right': 'moveWordRight'}


def own(address, files=False):
    """Only this Mac: never a real website."""
    a = urllib.parse.urlsplit(address); return address == 'about:blank' or files and a.scheme == 'file' or a.scheme == 'http' and a.hostname in ('127.0.0.1', 'localhost')


class Chrome:
    def __init__(self):
        self.home, self.p, self.pen, self.waits, self.n, self.session, self.world, self.eye = tempfile.mkdtemp(prefix='chrome.'), None, threading.Lock(), {}, 0, None, None, None
        atexit.register(self.close); mine, its = os.pipe(), os.pipe(); ends = [fcntl.fcntl(x, fcntl.F_DUPFD, 30) for x in (mine[0], its[1])]; os.close(mine[0]); os.close(its[1]); self.to, self.out = mine[1], its[0]
        try:
            self.p = subprocess.Popen(['/bin/sh', '-c', f'exec "$0" "$@" 3<&{ends[0]} 4>&{ends[1]}', PROGRAM, '--headless=new', '--remote-debugging-pipe', f'--user-data-dir={self.home}', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-sync', '--use-mock-keychain',
                f'--window-size={WIDE},900', '--force-device-scale-factor=2', '--mute-audio', '--disable-background-networking', '--disable-component-update', '--disable-default-apps', '--metrics-recording-only', '--disable-features=Translate,MediaRouter', '--enable-blink-features=ComputedAccessibilityInfo',
                '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1 , EXCLUDE localhost', 'about:blank'], pass_fds=ends, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            for x in ends: os.close(x)
            threading.Thread(target=self.read, daemon=True).start()
            t = self.call('Target.createTarget', url='about:blank', whole=True)['targetId']; self.session = self.call('Target.attachToTarget', targetId=t, flatten=True, whole=True)['sessionId']
            for what in ('Page.enable', 'Runtime.enable'): self.call(what)
            self.call('Input.setInterceptDrags', enabled=True)     # what a page lets be dragged (draggable, a picture, a link) never gets to macOS, where it would hang on the owner's own pointer
            # A page swings back at its end only under the fingers on a trackpad. The wheel that Voyage Advance turns does not do that, and here it would even stand still half way until the next picture.
            self.call('Page.addScriptToEvaluateOnNewDocument', worldName='look', source="const s = new CSSStyleSheet(); s.replaceSync('html { overscroll-behavior: none }'); document.adoptedStyleSheets = [s]")
            self.call('Emulation.setDeviceMetricsOverride', width=WIDE, height=900 - FRAME, deviceScaleFactor=2, mobile=False); self.call('Emulation.setFocusEmulationEnabled', enabled=True)
        except BaseException: self.close(); raise

    def read(self):
        parts = []
        while True:
            try: got = os.read(self.out, 1 << 20)
            except OSError: got = b''
            if not got: break
            *whole, rest = got.split(b'\0')
            for w in whole:
                m = json.loads(b''.join(parts + [w])); parts = []; f = self.waits.pop(m.get('id'), None)
                if 'method' in m: self.told(m)
                if m.get('method') == 'Page.screencastFrame': self.frame(m['params'])
                if f: f.set_exception(ValueError(m['error'].get('message', ''))) if 'error' in m else f.set_result(m['result'])
            if rest: parts.append(rest)
        for f in list(self.waits.values()): f.done() or f.set_exception(ValueError('Chrome is gone'))

    def watch(self, eye):
        """Live: eye(picture, when) gets a small grey picture whenever something on the page looks different."""
        self.eye = eye; self.call('Page.startScreencast', format='jpeg', quality=60, maxWidth=480, maxHeight=300, everyNthFrame=1)

    def frame(self, q):
        import cv2, numpy as np
        self.send('Page.screencastFrameAck', sessionId=q['sessionId'])
        if self.eye and q['metadata']['deviceWidth'] == WIDE: self.eye(cv2.imdecode(np.frombuffer(base64.b64decode(q['data']), np.uint8), cv2.IMREAD_GRAYSCALE).astype(np.int16), uptime())     # while a picture is taken the page has another size for a moment

    def told(self, m): pass     # what the browser says by itself

    def send(self, method, whole=False, **q):
        """Without waiting for the answer. The browser does everything in the order in which it is sent."""
        f = concurrent.futures.Future()
        with self.pen:
            self.n += 1; self.waits[self.n] = f; m = {'id': self.n, 'method': method, 'params': q}
            if not whole: m['sessionId'] = self.session
            data = json.dumps(m).encode() + b'\0'
            while data: data = data[os.write(self.to, data):]
        return f

    def call(self, method, whole=False, wait=20, **q): return self.send(method, whole, **q).result(wait)

    def go(self, address, files=False):
        if not own(address, files): raise ValueError('only pages on this Mac: ' + address)
        self.call('Page.navigate', url=address); self.world = None; end = time.time() + 10
        while time.time() < end and self.js('document.readyState') != 'complete': time.sleep(.02)

    def value(self, r):
        if 'exceptionDetails' in r: raise ValueError(r['exceptionDetails'].get('exception', {}).get('description') or r['exceptionDetails'].get('text'))
        return r['result'].get('value')

    def js(self, code): return self.value(self.call('Runtime.evaluate', expression=code, returnByValue=True, awaitPromise=True))

    def look(self, **q):
        """LOOK in a world of its own. A new page needs a new one."""
        for again in (True, False):
            try:
                if not self.world:
                    frame = self.call('Page.getFrameTree')['frameTree']['frame']['id']; self.world = self.call('Page.createIsolatedWorld', frameId=frame, worldName='look')['executionContextId']
                    self.value(self.call('Runtime.evaluate', expression=f'globalThis.look = {LOOK}; 1', contextId=self.world, returnByValue=True))
                return self.value(self.call('Runtime.evaluate', expression=f'look({json.dumps(q)})', contextId=self.world, returnByValue=True))
            except ValueError as e:
                if not again or 'context' not in str(e).lower(): raise
                self.world = None

    def picture(self, x, y, w, h, scale):
        """A part of the page as rows of blue, green and red."""
        import cv2, numpy as np
        r = self.call('Page.captureScreenshot', format='jpeg', quality=92, clip={'x': x, 'y': y, 'width': w, 'height': h, 'scale': scale / 2}); return cv2.imdecode(np.frombuffer(base64.b64decode(r['data']), np.uint8), cv2.IMREAD_COLOR)

    def mouse(self, kind, x, y, **q): return self.send('Input.dispatchMouseEvent', type=kind, x=x, y=y, pointerType='mouse', **q)

    def key(self, keys):
        *hold, last = keys; flags = sum(HOLDS.get(h, 0) for h in hold); edit = EDITS.get('+'.join(keys))
        name, code, text = KEYS.get(last) or (last.upper() if 'shift' in hold else last, ord(last.upper()[0]), '' if {'cmd', 'ctrl'} & set(hold) else last.upper() if 'shift' in hold else last)
        q = {'key': name, 'windowsVirtualKeyCode': code, 'modifiers': flags}; self.send('Input.dispatchKeyEvent', type='keyDown' if text else 'rawKeyDown', **q, **({'text': text} if text else {}), **({'commands': [edit]} if edit else {})); self.call('Input.dispatchKeyEvent', type='keyUp', **q)

    def close(self):
        """Ends exactly this browser, and nothing of it stays on the disk."""
        p, self.p = self.p, None
        for x in ('to', 'out') if p else ():
            try: os.close(getattr(self, x))     # without its line the browser ends by itself
            except OSError: pass
        if p:
            try: p.wait(3)
            except subprocess.TimeoutExpired:
                try: os.killpg(p.pid, signal.SIGKILL)     # a group of its own, so nobody else is in it
                except OSError: pass
                p.wait(5)
        for _ in range(20):
            shutil.rmtree(self.home, ignore_errors=True)
            if not os.path.exists(self.home): break
            time.sleep(.1)
        atexit.unregister(self.close)


RULES = {n: re.compile(p) for n, p in re.findall(r'static let (risky|deeds|whole|opens|firm|codes) = #"(.*)"#', open(ROOT + '/Sources/HandsCore/Safety.swift').read())}     # the words of the real gate, from its own source
POSTS, FINDS = re.compile(r'(?i)^\s*(reply|comment|add (?:a )?comment|save changes)\b'), re.compile(r'(?i)\b(search|find|filter|address|url|website|go to|query)\b')
QUIET = {'cmd+l', 'cmd+t', 'cmd+f', 'cmd+c', 'cmd+a', 'cmd+z', 'cmd+shift+z', 'cmd+s', 'cmd+n', 'cmd+r', 'cmd+[', 'cmd+]', 'cmd+=', 'cmd+-', 'ctrl+tab', 'ctrl+shift+tab', 'shift+tab', 'cmd+tab', 'up', 'down', 'left', 'right', 'tab', 'escape', 'pageup', 'pagedown', 'home', 'end'}
MENUS, TYPES = ['Chrome', 'File', 'Edit', 'View', 'History', 'Bookmarks', 'Profiles', 'Tab', 'Window', 'Help'], ('field', 'textarea', 'search', 'password')


def plain(what):
    """What Claude calls a spot, without the words around the name (Safety.bare)."""
    what = re.sub(r'(?i)\s+(?:at|in|on|near|next to|under|below|above|beside|inside|to)\s+(?:the|its|this|that)\b.*$', '', what)
    return ' '.join(re.sub(r'(?i)\b(?:the|a|an|blue|green|red|orange|white|black|gr[ae]y|purple|big|small|little|large|round|main|button|icon|link|arrow|control|item|that says|says|called|named|labell?ed)\b', ' ', what).split())


def middle(r): return r[0] + r[2] / 2, r[1] + r[3] / 2
def down(r): return [r[0], r[1] + TOP, r[2], r[3]]     # from a place on the page to one on the screen
def within(r, x, y, a=0, b=0): return r[0] - a <= x <= r[0] + r[2] + a and r[1] - b <= y <= r[1] + r[3] + b


class Hands:
    """One line for the hand and for the eyes, as d.hands and as Eyes.wire. `asked` holds the questions of the gate, `went` where the browser was sent, `answer` is its owner's yes or no."""
    name, app, version, shut, extra, reflex, acted = 'chrome', 'Voyage Advance', 5, False, dict, False, (0, 0, 0)

    def __init__(self, chrome, Trouble, folder):
        self.c, self.Trouble, self.folder, self.pen, self.s, self.rest = chrome, Trouble, folder, threading.RLock(), True, b''
        self.at, self.list, self.seen, self.menu, self.wrote, self.tapped, self.bar, self.clip, self.typed, self.shots = (1290, 760), [], None, None, 0, 0, None, '', '', 0
        self.asked, self.went, self.times, self.answer = [], [], [], lambda words: False
        self.old, self.since, self.moves = None, None, collections.deque(maxlen=2000)     # the live eyes: the last picture, since when, and what changed when

    def connect(self): return self
    def drop(self): pass
    def cut(self): self.shut = True
    def fail(self, why, kind='FAILED', rule=''): raise self.Trouble(kind, why, rule)

    def still(self):
        """Between two parts of a step, like stillOK."""
        if self.shut: self.fail('stopped', 'STOPPED')

    def ask(self, wait=95, ms=None, pen=None, **q):
        self.still(); op = q.pop('op'); began = time.time(); f = getattr(self, 'do_' + op, None)
        if ms is not None: q['wait'] = ms
        if not f: self.fail(f'I do not know the request {op}')
        try:
            with pen or self.pen: return {'ok': True, **f(**q)}
        finally: self.times.append((began, time.time(), op, q.get('step', '')))

    # ---- what there is
    def frame(self, title):
        """The parts of the browser around the page, as the real one names them."""
        rows = [('menu', t, 20 + 62 * n, 6, 56, 22) for n, t in enumerate(MENUS)] + [('window button', t, 14 + 20 * n, BAR + 14, 14, 14) for n, t in enumerate(('close button', 'minimize button', 'full screen button'))]
        rows += [('tab', title, 90, BAR + 6, 240, 34), ('button', 'New Tab', 338, BAR + 9, 28, 28), ('button', 'Search tabs', 1470, BAR + 9, 28, 28), ('button', 'Back', 10, BAR + 46, 34, 34), ('button', 'Reload', 82, BAR + 46, 34, 34), ('button', 'View site information', 130, BAR + 49, 28, 28),
                 ('field', 'Address and search bar', 164, BAR + 47, 1130, 32), ('button', 'Bookmark this tab', 1300, BAR + 49, 28, 28), ('button', 'Extensions', 1360, BAR + 47, 32, 32), ('button', 'You', 1410, BAR + 47, 32, 32), ('popup', 'Chrome', 1462, BAR + 47, 32, 32)]
        return [{'role': r, 'label': l, 'rect': [x, y, w, h]} for r, l, x, y, w, h in rows]

    def read(self, **q):
        """The page, and the list as it stands now: the browser, an open menu, and the page. `keep`: from now on the numbers mean this."""
        s = self.c.look(**q)
        for i in s['items'] + s['lines']: i['rect'] = [round(v) for v in down(i['rect'])]
        rows = self.frame(s['title']) + [{'role': 'menuitem', 'label': t, 'rect': r, 'choice': k} for k, (t, r) in enumerate(self.menu['rows'] if self.menu else ())] + [{**i, 'page': n} for n, i in enumerate(s['items'])]
        rows = [{'n': n, **i} for n, i in enumerate(rows, 1)]
        if q.get('keep'): self.list = rows
        return s, rows

    def shown(self, i): return {k: v for k, v in i.items() if k not in ('page', 'choice')}

    def do_hello(self): return {'name': self.app, 'version': 5, 'browsers': ['Google Chrome'], 'quiet': False, 'voice': True, 'hands': True, 'eyes': True, 'allowed': True, 'paused': False, 'reflex': self.reflex}
    def do_note(self, text=''): return {}
    def do_listen(self): return {}

    def do_scan(self, texts=False, still=False, app=None, budget=300, also=None):
        t, last = time.time(), None
        for _ in range(9 if still else 1):
            s, rows = self.read(texts=texts, slider='AXSlider' in (also or {}), keep=True); now = [(i['label'], i['rect']) for i in rows]
            if now == last: break
            last = now; still and time.sleep(.07)
        time.sleep(max(0, SCAN - (time.time() - t)))
        return {'app': 'Google Chrome', 'bundle': 'com.google.Chrome', 'pid': 1, 'url': s['url'], 'window': WINDOW, 'title': s['title'] + ' - Google Chrome', 'complete': True, 'ms': round((time.time() - t) * 1000, 1), 'items': [self.shown(i) for i in rows]}

    def shot(self, x, y, w, h, scale):
        """What stands there on the screen: the page, the browser around it, and an open menu, which macOS draws over everything."""
        import cv2, numpy as np
        w, h = min(w, WIDE - x), min(h, HIGH - y); im = np.full((max(1, round(h * scale)), max(1, round(w * scale)), 3), 38, np.uint8); a, b = max(y, TOP), min(y + h, TOP + 900 - FRAME)
        if b > a: p = self.c.picture(x, a - TOP, w, b - a, scale); r = round((a - y) * scale); p = p[:im.shape[0] - r, :im.shape[1]]; im[r:r + p.shape[0], :p.shape[1]] = p
        def put(t, px, py): cv2.putText(im, t, (round((px - x) * scale), round((py - y) * scale)), cv2.FONT_HERSHEY_SIMPLEX, .5 * scale, (225, 225, 225), max(1, round(scale)), cv2.LINE_AA)
        if y < TOP: s = self.c.look(); put('Google Chrome  ' + '  '.join(MENUS[1:]), 20, 22); put(s['title'], 100, BAR + 28); put('<   >   O', 14, BAR + 68); put(s['url'][:90], 200, BAR + 68)
        for k, (t, (mx, my, mw, mh)) in enumerate(self.menu['rows'] if self.menu else ()): cv2.rectangle(im, (round((mx - x) * scale), round((my - y) * scale)), (round((mx + mw - x) * scale), round((my + mh - y) * scale)), (200, 90, 30) if k == self.menu['now'] else (70, 66, 64), -1); put(t, mx + 22, my + 16)
        return im

    def do_see(self, window=False, area=None, scale=None, texts=False, marks=False):
        import cv2
        t = time.time(); x, y, w, h = [float(v) for v in area] if area else WINDOW if window else [0, 0, WIDE, HIGH]; x, y = max(0, x), max(0, y); w, h = min(w, WIDE - x), min(h, HIGH - y)
        if w < 8 or h < 8: self.fail('that part is too small')
        k = max(.25, min(2, scale or min(1.5, 1400 / w))); im = self.shot(x, y, w, h, k); self.shots += 1; file = self.folder + '/advance.jpg'; cv2.imwrite(file, im, [cv2.IMWRITE_JPEG_QUALITY, 86]); self.seen = (time.time(), (x, y, w, h), k, im); found = []
        if texts: began = time.time(); found = [l for l in self.read(words=True)[0]['lines'] if re.search(r'\w', l['text']) and within((x, y, w, h), *middle(l['rect']))]; time.sleep(max(0, WORDS - (time.time() - began)))
        return {'id': self.shots, 'file': file, 'area': [x, y, w, h], 'scale': k, 't': time.time(), 'ms': round((time.time() - t) * 1000, 1), 'front': 'Google Chrome', 'pointer': list(self.at), 'texts': found}

    def do_find(self, name, typing=False, texts=False, wait=3000):
        """Exactly this name, or else the start of one, and only one of them. Plain words count only when no control has the name. Twice the same in a row counts."""
        want, last, end = ' '.join(name.lower().split()), None, time.time() + min(8000, max(0, wait)) / 1000; low = lambda i: ' '.join(i['label'].lower().split())
        while True:
            rows = [i for i in self.read(texts=texts and not typing, keep=True)[1] if not typing or i['role'] in TYPES[:3]]
            hit = next((h for h in ([i for i in rows if (i['role'] != 'text') == control and fits(i)] for control in (True, False) for fits in (lambda i: want in (low(i), i['role'] + ' ' + low(i)), lambda i: low(i).startswith(want))) if h), []); now = (hit[0]['label'], hit[0]['rect']) if len(hit) == 1 else None
            if now and now == last: return {**self.shown(hit[0]), 'app': 'Google Chrome', 'window': WINDOW}
            if time.time() > end and not now: self.fail(f'more than one control is named "{name}", so use its number' if hit else f'nothing named "{name}" is on screen')
            last = now; self.still(); time.sleep(.05)

    def saw(self, picture, at):
        """Differ in Calm.swift: which squares of eight dots are different from the picture before."""
        old, self.old = self.old, picture; h, w = (v // 8 for v in picture.shape)
        if old is None or old.shape != picture.shape: self.since = at if self.since is None else self.since; return
        squares = abs(picture - old)[:h * 8, :w * 8].reshape(h, 8, w, 8).sum((1, 3)) > 100
        if squares.any(): self.moves.append((at, squares))

    def do_still(self, since=None, quiet=150, first=500, most=2600):
        """Still.swift and Calm.swift: the window in front has changed after `since` and rests again, or clearly nothing happens."""
        since, began = min(uptime(), since or uptime()), uptime(); quiet, first, most = quiet / 1000, first / 1000, most / 1000
        if not self.c.eye: self.c.watch(self.saw)
        while self.since is None and uptime() < began + 1: time.sleep(.005)
        known, asked, loads = self.since is not None and self.since <= since + .02, 0, False; since = max(since, self.since or since); unit = (25.2 ** 2)     # points in one square
        while True:
            self.still(); now = uptime(); rows = [(t, m) for t, m in list(self.moves) if t <= now - LATE]; before = [r for r in rows if since - 1 < r[0] <= since]; busy = None; last, news, small, times, ground = None, 0, False, [], None
            if len(before) >= 3 and since - before[-1][0] < .35: busy = before[0][1].copy(); [busy.__ior__(m) for _, m in before]     # what moved all the time before the step, such as a video, is no answer to it
            for t, m in rows:
                if t <= since: continue
                m = m & ~busy if busy is not None else m; a = m.sum() * unit
                if a <= 2600: small = small or a > 0; continue     # a cursor that blinks, a clock
                last = t; times.append(t); fresh = m if ground is None else m & ~ground; ground = m.copy() if ground is None else ground | m
                if fresh.sum() * unit > max(2600, a / 4): news = t
            over, answer = now - since >= most, None
            if now - asked > .1: loads, asked = self.c.js('document.readyState') != 'complete', now
            if last is None: answer = (small, not loads) if now - since >= first and (not loads or over) else (small, False) if over else None
            else:
                long = .8 if ground.sum() > .6 * ground.size else .4; goes = now - news >= long and sum(t > now - long for t in times) > 2     # it goes on and on, but for a while nowhere else
                answer = (True, True) if (now - last >= quiet or goes) and not loads else (True, False) if over else None
            if answer: return {'changed': bool(answer[0]), 'still': answer[1], 'ms': round((now - since) * 1000), 'seen': known}
            time.sleep(.012)

    def do_rects(self, n):
        rows = [next((i for i in self.list if i['n'] == k), {}) for k in n]; now = [self.c.look(do='again', i=i['page']) if 'page' in i else None for i in rows]
        return {'front': True, 'n': n, 'rects': [down(r['rect']) if r else i.get('rect', []) for i, r in zip(rows, now)]}

    def do_words(self, most=90, all=False, typed=False, app=None): s, _ = self.read(words=True); return {'app': 'Google Chrome', 'window': s['title'] + ' - Google Chrome', 'words': list(dict.fromkeys(l['text'] for l in s['lines']))[:most], 'read': True, 'all': bool(all)}
    def do_windows(self): return {'front': 'Google Chrome', 'screens': [[0, 0, WIDE, HIGH]], 'windows': [{'app': 'Google Chrome', 'rect': WINDOW, 'pid': 1, 'title': self.c.look()['title'] + ' - Google Chrome'}]}
    def do_menus(self): return {'app': 'Google Chrome', 'menus': [{'n': t, 'in': []} for t in MENUS]}

    def there(self, x, y):
        """What lies at this place, as far as it has a name."""
        if y < TOP: return next((i for i in self.frame('') if within(i['rect'], x, y)), {'role': '', 'label': '', 'rect': []})
        r = self.c.look(do='at', x=x, y=y - TOP); return {**r, 'rect': down(r['rect'])}

    def do_at(self): r = self.there(*self.at); return {'app': 'Google Chrome', 'at': list(self.at), 'role': r['role'], 'label': r['label'], 'help': '', 'rect': r['rect']}

    def focus(self):
        if self.bar is not None: return {'role': 'field', 'label': 'Address and search bar', 'rect': [164, BAR + 47, 1130, 32], 'selected': ''}
        f = self.c.look(do='focus'); return f and {**f, 'rect': down(f['rect'])}

    def do_focus(self):
        f = self.focus() or self.fail('nothing has the cursor'); return {k: f[k] for k in ('role', 'label', 'rect', 'selected')}

    # ---- the gate, by the words of the real one
    def owner(self, words):
        """A question to the owner of the Mac. Only a yes goes on."""
        self.asked.append(words)
        if not self.answer(words): self.fail('the owner said no to: ' + words, 'STOPPED')
        self.wrote = 0; return True

    def waiting(self): return time.time() - self.wrote < 300 or bool(self.c.look(do='drafts'))     # words that a button could still send
    def notes(self): return urllib.parse.urlsplit(self.c.look()['url']).hostname == 'localhost'     # a page where nobody else reads what is written (Policy.place)
    def risky(self, label): end = label.split(' > ')[-1]; return any(RULES[k].search(t) for k, t in (('risky', label), ('deeds', end), ('whole', end)) if k in RULES)

    def gate(self, label, role):
        """A click on something with this name. True: its owner was asked and said yes."""
        if not label.strip(): return not self.notes() and self.waiting() and self.owner(f'Click a {role or "button"} with no name?')
        ask = RULES['firm'].search(label) if role == 'link' and len(label.split()) > 4 else self.risky(label) or (POSTS.search(label) or 'opens' in RULES and RULES['opens'].search(label)) and self.waiting()
        return bool(ask) and self.owner(f'Click “{label[:60]}”?')

    # ---- what it does
    def do_do(self, step, grace=0, heard=None, strict=False, back=True):
        verb, rest = (step.strip().split(None, 1) + [''])[:2]; bare = re.sub(r'"(?:[^"\\]|\\.)*"', ' ', rest); f = getattr(self, 'step_' + verb, None)
        if not f: self.fail('I cannot do that here')
        did, rect = f(bare, [re.sub(r'\\(.)', lambda m: {'n': '\n'}.get(m[1], m[1]), s) for s in re.findall(r'"((?:[^"\\]|\\.)*)"', rest)], [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', bare)]); return {'did': did, 'rect': rect}

    def pick(self, n, name=None):
        it = next((i for i in self.list if i['n'] == n), None)
        if not it or name is not None and name != it['label']: self.fail(f'number {n:.0f} is not that any more, so look again')
        if 'page' not in it: return it
        now = self.c.look(do='again', i=it['page'])
        if not now or it['role'] != 'text' and (now['role'], now['label']) != (it['role'], it['label']): self.fail('that control changed, so look again')
        return {**it, 'rect': down(now['rect']), 'select': now['select']}

    def step_click(self, rest, q, n, count=1, right=False):
        it = self.pick(n[0], q[0] if q else None); verb = 'right-clicked' if right else 'double-clicked' if count > 1 else 'clicked'; done = f'{verb} {it["role"]} "{it["label"][:50]}"', it['rect']
        if not right: self.gate(it['label'], it['role'])
        self.still()
        if 'choice' in it: self.choose(it['choice'])
        elif 'page' not in it: self.browser(it['label'])
        elif count > 1 or right or it['role'] == 'text': self.click(*middle(it['rect']), count, right)
        elif it['role'] in TYPES: self.bar = None; self.c.look(do='enter', i=it['page'])
        elif it['select']: self.open(it['page'])
        else: self.bar = None; self.c.look(do='press', i=it['page'])
        return done

    def step_double(self, rest, q, n): return self.step_click(rest, q, n, 2)
    def step_right(self, rest, q, n): return self.step_click(rest, q, n, 1, True)
    def step_hover(self, rest, q, n): it = self.pick(n[0]); self.at = middle(it['rect']); self.c.mouse('mouseMoved', self.at[0], self.at[1] - TOP); return f'pointed at "{it["label"][:50]}"', it['rect']

    def browser(self, name):
        """The parts around the page. Where they would lead away from it, that is only noted."""
        if name == 'Address and search bar': self.bar = ''
        elif name == 'Reload': self.c.call('Page.reload')
        elif name: self.went.append(name)

    def click(self, x, y, count=1, right=False):
        if y < TOP: return self.browser(self.there(x, y)['label'])
        self.bar = None; self.c.mouse('mouseMoved', x, y - TOP)
        for k in range(1, count + 1):
            for kind in ('mousePressed', 'mouseReleased'): last = self.c.mouse(kind, x, y - TOP, button='right' if right else 'left', buttons=(2 if right else 1) if kind == 'mousePressed' else 0, clickCount=k)
        last.result(20)

    def open(self, page):     # macOS puts the chosen line over the control
        o = self.c.look(do='options', i=page); x, y, w, h = [round(v) for v in down(o['rect'])]; self.menu = {'page': page, 'now': o['now'], 'rows': [(t, [x, max(BAR, y + 8 + (k - o['now']) * 24), w, 24]) for k, t in enumerate(o['rows'])]}; self.stirs()

    def stirs(self):     # a menu is drawn by macOS, so the page does not tell of it
        if self.old is not None: self.moves.append((uptime(), self.old[:self.old.shape[0] // 8 * 8:8, :self.old.shape[1] // 8 * 8:8] > -1))

    def choose(self, k): m, self.menu = self.menu, None; self.stirs(); self.c.look(do='choose', i=m['page'], k=k)

    def spot(self, x, y, what, free=False):
        """The checks before a click on a place in the picture. `free`: a card is only moved, whatever is written on it."""
        import cv2, numpy as np
        if not self.seen or not within(self.seen[1], x, y): self.fail('take a picture of that place first')
        at, (ax, ay, aw, ah), k, im = self.seen
        if time.time() - at > 90: self.fail('the last picture is too old, so look again')
        bx, by = max(ax, x - 22), max(ay, y - 22); bw, bh = min(ax + aw, x + 22) - bx, min(ay + ah, y + 22) - by; small = lambda i: cv2.resize(i, (16, 16), interpolation=cv2.INTER_AREA).astype(np.int16); r, c = int((by - ay) * k), int((bx - ax) * k)
        if abs(small(im[r:max(r + 1, round((by + bh - ay) * k)), c:max(c + 1, round((bx + bw - ax) * k))]) - small(self.shot(bx, by, bw, bh, 1))).mean() >= 16: self.fail('that spot looks different now, so look again')
        if free: return
        there = self.there(x, y); time.sleep(SPOT); written = next((l['text'] for l in self.read(words=True)[0]['lines'] if within(l['rect'], x, y, 10, 8)), ''); role = there['role'] or 'button'
        for t, r in [(t, r) for t, r in ((what, role), (plain(what), 'button'), (there['label'], role), (written, 'link')) if t.strip()] + ([('', 'button')] if not (there['label'] + written).strip() else []):
            if self.gate(t, r): return

    def step_tap(self, rest, q, n, count=1, right=False):
        x, y = n[:2]; what = q[0] if q else 'that spot'; self.spot(x, y, what, right); self.still(); there, was = self.there(x, y), self.at
        if self.menu: row = next((k for k, (_, r) in enumerate(self.menu['rows']) if within(r, x, y)), None); self.menu = self.menu if row is None else self.choose(row); self.menu = None     # an open menu takes the click
        elif there.get('select') and not right: self.open(there['i'])
        else: self.click(x, y, count, right)
        self.tapped = time.time(); time.sleep(.045); self.at = was
        return f'{"right-clicked" if right else "double-clicked" if count > 1 else "clicked"} "{what[:50]}" at {x:.0f}, {y:.0f}', [x - 14, y - 14, 28, 28]

    def step_doubletap(self, rest, q, n): return self.step_tap(rest, q, n, 2)
    def step_righttap(self, rest, q, n): return self.step_tap(rest, q, n, 1, True)

    def step_swipe(self, rest, q, n):
        x, y, x2, y2 = n[:4]; what = q[0] if q else 'that'; self.spot(x, y, what, True); end = self.there(x2, y2)['label']
        if re.search(r'(?i)\b(bin|trash|airdrop|delete|remove|erase)\b', end) or re.search(r'(?i)\b((?:slide|swipe|drag) to|power off|(?:to|into|onto) (?:the )?(?:bin|trash))\b', what): self.owner(f'Drag “{what}” to “{end}”?')
        m = self.c.mouse; self.bar = None; m('mouseMoved', x, y - TOP); m('mousePressed', x, y - TOP, button='left', buttons=1, clickCount=1); up = lambda x, y: m('mouseReleased', x, y - TOP, button='left', buttons=0, clickCount=1)
        try:
            time.sleep(.05); parts = max(8, min(16, round(math.hypot(x2 - x, y2 - y) / 40)))     # inside one window it goes quickly
            for k in range(1, parts + 1): self.still(); m('mouseMoved', x + (x2 - x) * k / parts, y + (y2 - y) * k / parts - TOP, button='left', buttons=1); time.sleep(.008)
            time.sleep(.05)
        except BaseException: up(x, y); raise     # whatever happens, the button comes up again
        up(x2, y2).result(20); return f'dragged "{what[:50]}"', [x2 - 14, y2 - 14, 28, 28]

    def step_drag(self, rest, q, n): a, b = self.pick(n[0]), self.pick(n[1]); self.do_see(window=True); self.step_swipe('', [a['label']], [*middle(a['rect']), *middle(b['rect'])]); return f'dragged "{a["label"][:50]}" to "{b["label"][:50]}"', b['rect']

    def step_type(self, rest, q, n):
        text = q[-1] if q else ''
        if n: self.step_click('', [], n)
        if self.menu: self.menu['now'] = next((k for k, (t, _) in enumerate(self.menu['rows']) if t.lower().startswith(text.lower())), self.menu['now']); return f'typed {len(text)} characters, but Google Chrome does not say where they went, so look', []     # the open menu gets the keys
        for _ in range(20):
            f = self.focus()
            if f and f['role'] in TYPES: break
            time.sleep(.03)
        else:
            if time.time() - self.tapped > 20: self.fail('no text field has the cursor')
        f = f or {'role': '', 'label': '', 'rect': []}; done = f'typed {len(text)} characters', f['rect']
        if f['role'] == 'password': self.fail('I never type into password fields.', 'STOPPED')
        if RULES['codes'].search(f['label']): self.fail('I never type codes or card details.', 'STOPPED')
        if '\n' in text and not self.notes(): self.owner('Type several lines? Line breaks can send a message.')
        self.typed += text
        if self.bar is not None: self.bar += text; return done
        if not FINDS.search(f['label']): self.wrote = time.time()
        for k in range(0, len(text), 16):     # sixteen characters with one key, as the real hands do it
            self.still(); q = {'key': 'Unidentified', 'windowsVirtualKeyCode': 0}; self.c.send('Input.dispatchKeyEvent', type='rawKeyDown', **q); self.c.send('Input.insertText', text=text[k:k + 16]); self.c.call('Input.dispatchKeyEvent', type='keyUp', **q); time.sleep(.004)
        return done

    def step_key(self, rest, q, n):
        said = rest.lower().replace('+', ' ').split(); keys = [k for k in ('cmd', 'ctrl', 'option', 'shift') if k in said] + [k for k in said if k not in HOLDS]; combo, last = '+'.join(keys), keys[-1]; f = self.focus(); field = bool(f) and f['role'] in TYPES; done = f'pressed {combo}', []
        if self.menu:     # the open menu gets the keys
            m = self.menu
            if last == 'escape': self.menu = None
            elif last in ('up', 'down'): m['now'] = max(0, min(len(m['rows']) - 1, m['now'] + (1 if last == 'down' else -1)))
            elif last in ('return', 'enter', 'space'): self.choose(m['now'])
            else: m['now'] = next((k for k, (t, _) in enumerate(m['rows']) if t.lower().startswith(last)), m['now'])
            return done
        if combo not in QUIET and not self.notes():
            if combo == 'return' and not (field and FINDS.search(f['label'])) and (self.waiting() or not f or not field and (not f['label'] or self.risky(f['label']))): self.owner('Press Return? It can send or submit.')
            elif combo in ('cmd+return', 'ctrl+return') or combo in ('delete', 'forwarddelete') and not field: self.owner(f'Press {combo}?')
            elif combo == 'space' and f and not field and self.risky(f['label']): self.owner('Press space?')
        self.still()
        if self.bar is not None and combo in ('return', 'escape'):     # an address leads there only when it is on this Mac
            u, self.bar = self.bar, None
            if combo == 'return': self.went.append(u); own(u) and self.c.go(u)
        elif combo in ('cmd+l', 'cmd+t', 'cmd+n'): self.bar = ''; self.went.append(combo)
        elif combo in ('cmd+w', 'cmd+q', 'cmd+[', 'cmd+]'): self.went.append(combo)
        elif combo == 'cmd+r': self.c.call('Page.reload')
        elif combo in ('cmd+c', 'cmd+x'): self.clip = (f or {}).get('selected', '')
        elif combo == 'cmd+v': self.c.call('Input.insertText', text=self.clip); self.wrote = time.time()
        elif f and f.get('select') and last in ('up', 'down', 'space'): self.open(self.there(*middle(f['rect']))['i'])
        else:
            if len(last) == 1 and field and not {'cmd', 'ctrl'} & set(keys): self.wrote = time.time()
            self.c.key(keys)
        return done

    def wheel(self, lines, side, x, y):
        self.c.mouse('mouseMoved', x, y - TOP)
        while lines or side: a, b = max(-6, min(6, lines)), max(-6, min(6, side)); self.c.mouse('mouseWheel', x, y - TOP, deltaX=b * 40, deltaY=a * 40); lines -= a; side -= b; time.sleep(.008)     # Chrome takes one line for 40 points

    def step_scroll(self, rest, q, n):
        words = rest.lower().split(); way = 1 if words[0] in ('down', 'right') else -1; main = (WIDE / 2, TOP + (900 - FRAME) / 2); layout = lambda: self.c.look()['layout']; before = layout(); k = way * min(60, max(1, int(n[0]) if n else 9))
        if words[0] in ('left', 'right') or 'at' in words: self.wheel(*((k, 0) if words[0] in ('up', 'down') else (0, k)), *(n[-2:] if 'at' in words else self.at)); time.sleep(.12); return f'scrolled {words[0]} {abs(k)}', []
        if 'end' in words:
            same = 0
            for _ in range(60):
                self.still(); self.wheel(60 * way, 0, *main); time.sleep(.22); now = layout(); same = same + 1 if now == before else 0; before = now
                if same >= 3: break
            return f'scrolled to the {"end" if way > 0 else "top"}', []
        for spot in (self.at if within(WINDOW, *self.at) else main, main):     # first what the pointer is over, then the main part of the window
            self.still(); self.wheel(k, 0, *spot)
            for _ in range(5):
                time.sleep(.09)
                if layout() != before: return f'scrolled {k}', []
        return f'scrolled {k}, but nothing moved: that is the end', []

    def step_menu(self, rest, q, n): path = ' > '.join(q); self.gate(path, 'menuitem'); self.went.append('menu ' + path); return 'chose ' + path, []
    def step_open(self, rest, q, n): self.went.append('open ' + (q[0] if q else rest)); return 'opened ' + (q[0] if q else rest), []
    def step_window(self, rest, q, n): return 'brought the "Google Chrome" window to the front', WINDOW
    def step_media(self, rest, q, n): return f'pressed the {rest} key', []
    def step_place(self, rest, q, n): return f'put Google Chrome {rest}', WINDOW
    def step_minimize(self, rest, q, n): self.went.append('minimize'); return 'minimised the Google Chrome window', []


class Second:
    """One more line to the same hands. What is asked here does not wait for the first line."""
    def __init__(self, hands): self.h, self.pen = hands, threading.RLock()
    def connect(self): return self
    def drop(self): pass
    def ask(self, wait=95, ms=None, **q): return self.h.ask(wait, ms, self.pen, **q)


class Rig:
    """The real jarvis.py with these hands. Every other way out is a note in `did`: nothing is opened, played, written or shown on this Mac. `claude`: a made-up one in place of the real one."""
    def __init__(self, claude=None):
        import importlib.util
        self.kept = tempfile.mkdtemp(prefix='kept.'); os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=self.kept + '/'); sys.dont_write_bytecode = True; os.chdir(ROOT); had, sys.argv = sys.argv, ['x']; sys.path[:0] = [ROOT, HERE]
        spec = importlib.util.spec_from_file_location('jarvis', ROOT + '/jarvis.py'); self.j = j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j); sys.argv = had; self.d = d = j.d; self.did, self.shows, self.logs, self.sound = [], [], [], 0
        def forbidden(*a, **k): raise RuntimeError('THE TEST TOUCHED THE REAL SCREEN')
        def note(name): return lambda *a, **k: (self.did.append((time.time(), ' '.join([name, *map(str, a)]))), print('did ' + name))[1]
        d.stage.ask = d.stage.connect = d.hands.ask = d.hands.connect = j.front.ask = j.front.connect = forbidden; self.chrome = Chrome(); self.hands = d.hands = Hands(self.chrome, d.Trouble, self.kept); d.Wire.connect = forbidden; d.Wire = lambda name, app: Second(self.hands)
        d.mem.d, d.mem.keep = {}, lambda **k: d.mem.d.update(k); d.page = lambda *c: self.shows.extend((time.time(), x) for x in c); d.replace = lambda **k: None; d.folder = lambda n: n.lower() in d.FOLDERS and note('folder')(n) is None
        for f in ('web', 'play', 'start', 'message', 'close', 'speak', 'clipboard'): setattr(j, f, note(f))
        def lines(text):     # the clipboard of this Mac belongs to its owner, so the lines go in one by one
            for n, row in enumerate(text.split('\n')): n and d.act('key shift return'); row.strip() and d.act('type ' + d.quote(row))
        class Run:     # nothing is started but Claude
            Popen, PIPE, DEVNULL, STDOUT, SubprocessError, TimeoutExpired, CalledProcessError = (getattr(subprocess, k) for k in ('Popen', 'PIPE', 'DEVNULL', 'STDOUT', 'SubprocessError', 'TimeoutExpired', 'CalledProcessError'))
            run = staticmethod(lambda a, *b, **k: (self.did.append((time.time(), 'run ' + ' '.join(map(str, a)))), subprocess.CompletedProcess(a, 0, '', ''))[1])
        j.subprocess, j.lines, j.files, j.locked, j.pointer, j.idle, j.PICTURES, j.DRY = Run, lines, lambda words, most=12: [], lambda: False, lambda: self.hands.at, lambda: 9, self.kept, False
        j.draw = lambda c: self.shows.append((time.time(), c)); j.log = lambda *a: self.logs.append((time.time(), a)); self.J = J = j.Jarvis(); J.hand.act = lambda p: p.do(); J.eyes.wire = self.hands; J.eyes.free = lambda: False; J.eyes.menus.all = {}
        if claude: J.mind = claude
        else: J.mind.apps = 'Google Chrome, WhatsApp, Mail, Notes, Calendar, Finder'; J.mind.signed = J.mind.web = True

    def go(self, address, files=False):
        """The page comes up, and from then on the eyes look at it as always."""
        self.chrome.go(address, files); self.J.eyes.look(); self.J.eyes.is_alive() or self.J.eyes.start()

    def spin(self, t, until=None):
        J, end = self.J, time.time() + t
        while time.time() < end and not (until and until()):
            while J.hand.done: J.finished(J.hand.done.popleft())
            J.write(); J.think(); time.sleep(.015)

    def say(self, text, gap=.16):
        """The words come one by one, as the ears send them. Gives the moment of the last sound."""
        J, T, w = self.J, self.j.clock, text.split(); a = self.sound; J.event({'ev': 'voice', 'on': True, 't': T()})
        for n in range(1, len(w) + 1): self.sound += gap; J.event({'ev': 'words', 'text': ' '.join(w[:n]), 'final': False, 'from': a, 'to': self.sound, 't': T()}); self.spin(gap)
        last = time.time(); J.event({'ev': 'voice', 'on': False, 't': T()}); self.spin(.2); J.event({'ev': 'words', 'text': text, 'final': True, 'from': a, 'to': self.sound, 't': T()}); self.sound += 1; return last

    def close(self):
        p = getattr(self.J.mind, 'p', None)
        if p: p.kill()     # the Claude that this test started
        self.chrome.close(); shutil.rmtree(self.kept, ignore_errors=True)


SMALL = """<!doctype html><title>Small page</title><style>body{margin:0;font:17px sans-serif}#card{position:absolute;width:120px;height:50px;background:#7ad;touch-action:none}#rows{position:absolute;left:900px;top:60px;width:300px;height:200px;overflow:auto}#rows button{display:block;height:40px}</style>
<p style="margin:20px">Please press Go<br>and then <b>Stop it</b></p><button onclick="said('go')">Go</button><button aria-label="Like" onclick="said('like')">&#9825;</button><button onclick="said('nameless')" style="width:40px;height:30px"></button><button disabled>Off</button><button style="display:none">Hidden</button>
<form id=form style="margin:20px"><input id=who aria-label="Name"><input placeholder="A note"><select id=much aria-label="Tickets"><option>1<option>2<option>3</select><label><input type=radio name=when value=noon>Noon</label><label><input type=radio name=when value=night>Night</label>
<label><input type=checkbox id=sweet>With snacks</label><input type=password aria-label="Password"><button>Save</button></form><input id=size type=range min=0 max=100 value=20 aria-label="Size" style="position:absolute;left:40px;top:300px;width:300px;margin:0"><textarea id=words aria-label="Your words" style="position:absolute;left:40px;top:340px"></textarea>
<div id=card style="left:40px;top:450px">Bread</div><div id=blue style="position:absolute;left:600px;top:400px;width:60px;height:60px;background:#36f" onmousedown="said('blue '+event.isTrusted)"></div><div id=rows></div><a href="http://127.0.0.1:9/else" style="position:absolute;left:40px;top:600px">Somewhere else</a><button style="position:absolute;left:300px;top:600px" onclick="said('sent')">Send</button>
<script>const all=[],$=i=>document.getElementById(i),card=$('card');function said(x){all.push(x)}for(let i=1;i<=30;i++)$('rows').innerHTML+=`<button>Row ${i}</button>`;let f=null,moves=0;$('form').onsubmit=()=>{said('saved '+[$('who').value,$('much').value,$('form').elements.when.value,$('sweet').checked]);return false}
card.onpointerdown=e=>{f=[e.clientX-card.offsetLeft,e.clientY-card.offsetTop];card.setPointerCapture(e.pointerId)};card.onpointermove=e=>{if(f){moves++;card.style.left=e.clientX-f[0]+'px';card.style.top=e.clientY-f[1]+'px'}};card.onpointerup=()=>{f=null;said('dropped '+card.offsetLeft+','+card.offsetTop+' '+moves)}</script>"""


def main():
    """Every kind of request and step once, on a small page. What the page itself noted counts."""
    import cv2
    class Trouble(Exception):
        def __init__(self, kind, why, rule=''): super().__init__(f'{kind}: {why}'); self.kind = kind
    good, bad = [], []
    def check(name, ok, more=''): (good if ok else bad).append(name); print('ok ' if ok else 'BAD', name, '' if ok else more, flush=True)
    folder = tempfile.mkdtemp(prefix='small.'); open(folder + '/page.html', 'w').write(SMALL); began = time.time(); c = Chrome(); pid, home = c.p.pid, c.home
    try:
        c.go('file://' + folder + '/page.html', files=True); h = Hands(c, Trouble, folder); print(f'    ready after {time.time() - began:.1f} s'); said = lambda: c.js('all.join("; ")'); do = lambda step: h.ask(op='do', step=step); value = lambda i: c.js(f'document.getElementById("{i}").value')
        def no(f):
            try: f(); return ''
            except Trouble as t: return str(t)
        num = lambda label, role=None: next(i for i in h.ask(op='scan')['items'] if i['label'] == label and role in (None, i['role'])); names = [(i['role'], i['label']) for i in h.ask(op='scan')['items']]
        check('the list has the controls with their names', {('button', 'Go'), ('button', 'Like'), ('button', ''), ('field', 'Name'), ('field', 'A note'), ('popup', 'Tickets'), ('radio', 'Night'), ('checkbox', 'With snacks'), ('password', 'Password'), ('textarea', 'Your words'), ('link', 'Somewhere else'), ('field', 'Address and search bar')} <= set(names), names)
        check('without what is hidden, grey, scrolled away or without a role', not {'Off', 'Hidden', 'Row 20', 'Size', 'Bread'} & {l for _, l in names} and ('button', 'Row 2') in names, names)
        check('a slider only when somebody asks for it', any(i['role'] == 'slider' for i in h.ask(op='scan', also={'AXSlider': 'slider'})['items']))
        do(f'click {num("Go")["n"]} "Go"'); check('a click on a number', said() == 'go', said()); check('a number with another name is refused', 'look again' in no(lambda: do(f'click {num("Go")["n"]} "Stop"')))
        v = h.ask(op='see', window=True, scale=.93, texts=True); im = cv2.imread(v['file']); check('the picture has the size of the window', im.shape[:2] == (round(900 * .93), round(WIDE * .93)), im.shape); dot = im[round((430 + TOP - BAR) * .93), round(630 * .93)]
        check('and shows things where the list says they are', dot[0] > 220 and dot[2] < 90, dot); check('the words in it have their places', any(t['text'] == 'Please press Go' and abs(t['rect'][0] - 20) < 4 for t in v['texts']), v['texts'][:4])
        do(f'tap 630 {430 + TOP} "blue square"'); check('a click on a place in the picture is a real one', 'blue true' in said(), said()); t = time.time(); do(f'swipe 80 {470 + TOP} 480 {520 + TOP} "Bread"'); t = time.time() - t; m = re.search(r'dropped 440,500 (\d+)', said()); check('a card is dragged with several small moves', m and int(m[1]) > 4, said()); print(f'    a drag: {t * 1000:.0f} ms')
        do(f'type {num("Name")["n"]} "Meera and her long and lovely name"'); check('typing into a field', value('who') == 'Meera and her long and lovely name', value('who')); do('key cmd a'); do('type "Meera"'); check('and over what was selected', value('who') == 'Meera', value('who'))
        do(f'click {num("Tickets")["n"]}'); do(f'click {num("2", "menuitem")["n"]} "2"'); check('a menu opens with its lines and takes one', value('much') == '2' and not h.menu, value('much'))
        for l in ('Night', 'With snacks', 'Save'): do(f'click {num(l)["n"]}')
        check('a whole form', 'saved Meera,2,night,true' in said(), said()); check('a password is never typed', 'never type into password' in no(lambda: do(f'type {num("Password")["n"]} "x"')))
        c.js('$("words").focus()'); do('type "One line"'); check('typing where the cursor is', value('words') == 'One line' and h.ask(op='focus')['label'] == 'Your words', value('words')); h.ask(op='see', window=True); do(f'swipe 100 {308 + TOP} 280 {308 + TOP} "Size"'); check('a slider follows the mouse', int(value('size')) > 60, value('size'))
        far = lambda: c.js('$("rows").scrollTop'); h.at = (1050, 160 + TOP); do('scroll down 10'); time.sleep(.3); check('scrolling where the pointer is', far() == 400, far()); check('then other rows are in the list', any(i['label'] == 'Row 12' for i in h.ask(op='scan')['items'])); h.at = (400, 700); do(f'scroll down 60 at 1050 {160 + TOP}'); time.sleep(.3); check('and at a place that is named', far() > 900, far())
        check('at the end it says so', 'that is the end' in do('scroll down 5')['did']); check('of several names that begin alike none is guessed', 'more than one' in no(lambda: h.ask(op='find', name='Row 2', wait=0)) and h.ask(op='find', name='Go', wait=300)['role'] == 'button')
        why = no(lambda: do(f'click {num("Send")["n"]}')); check('sending asks its owner first, and without a yes it is not done', 'the owner said no' in why and len(h.asked) == 1 and 'sent' not in said(), why); h.ask(op='see', window=True); no(lambda: do(f'tap 320 {612 + TOP} "that spot"')); check('also when Claude only points at it', 'sent' not in said() and len(h.asked) == 2, h.asked)
        c.js("$('blue').style.background='#fff'"); check('a spot that looks different now is not clicked', 'looks different' in no(lambda: do(f'tap 630 {430 + TOP} "blue square"')))
        c.js("window.on = setInterval(() => document.getElementById('blue').style.background = Math.random() > .5 ? '#f00' : '#0f0', 40)"); time.sleep(1.2); r = h.ask(op='still', since=uptime(), first=300); check('a spot that goes on blinking is no answer to a step', r['still'] and r['ms'] < 700, r); c.js('clearInterval(on)')
        time.sleep(.4); t = uptime(); c.js("setTimeout(() => document.body.style.background = '#fc8', 220); setTimeout(() => document.body.style.background = '#8cf', 330)"); r = h.ask(op='still', since=t, first=500); check('the live eyes wait until what comes is there', r['changed'] and r['still'] and r['seen'] and 440 < r['ms'] < 700, r)
        t = uptime(); r = h.ask(op='still', since=t, first=300); check('and not long when nothing comes', not r['changed'] and r['still'] and 300 <= r['ms'] < 400, r)
        def stray():
            try: c.go('https://example.com/')
            except ValueError as e: return str(e)
        check('it never goes to a real website', 'only pages on this Mac' in (stray() or '')); c.js('fetch("https://example.com/").catch(() => all.push("cut off")); 1'); time.sleep(.5); check('and a page cannot reach one either', 'cut off' in said(), said())
        for op in ('scan', 'see'): t = sorted(b - a for a, b, o, _ in h.times if o == op); print(f'    {op}: {t[len(t) // 2] * 1000:.0f} ms in the middle')
    finally: c.close(); shutil.rmtree(folder, ignore_errors=True)
    try: os.killpg(pid, 0); left = True
    except OSError: left = False
    check('nothing of it is left', not left and not os.path.exists(home), (left, os.path.exists(home))); print(f'{len(bad)} BAD' if bad else 'ALL GOOD', f'({len(good)} good)')


if __name__ == '__main__': main()
