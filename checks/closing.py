# Closing an app and "make it bigger", played on a made-up menu bar. Nothing on the screen is touched.
import contextlib, importlib.util, io, os, sys
sys.dont_write_bytecode = True; os.environ['JARVIS_DRY'] = '1'; os.environ['JARVIS_KEPT'] = __import__('tempfile').mkdtemp() + '/'; sys.argv = ['x']; O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('jarvis', O + '/jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j); d = j.d; bad = 0; d.HOME, d.mem.d = os.environ['JARVIS_KEPT'], {}     # the numbers that its owner had on the screen last stay out of this, and nothing is written over them
j.running = lambda f: f[0] not in off; j.start = lambda f: did.append('front ' + f[0]); j.time.sleep = lambda s: None
def act(line):
    """Answers like Voyage Advance: a menu that is not there comes back with the names that are."""
    global late
    if line.startswith('key'): did.append(line); return
    top, item = [x.replace('\\"', '"') for x in j.re.findall(r'"((?:[^"\\]|\\.)*)"', line)]; bar = bars[0] if len(bars) == 1 or late <= 0 else bars[1]; late -= 1
    def pick(want, names):
        near = [n for n in names if n.lower().startswith(want.lower())]; hit = next((n for n in names if n.lower() == want.lower()), near[0] if len(near) == 1 else None)
        if hit is None: raise d.Trouble('FAILED', f'no menu item "{want}". There is: ' + ', '.join(f'"{n}"' for n in names))
        return hit
    t = pick(top, list(bar)); did.append(f'chose {t} > {pick(item, bar[t])}')
d.act = act; d.run = lambda line: did.append(line)
def check(name, go, want):
    global bad
    try: go()
    except d.Stop as e: did.append(f'says: {e}')
    ok = did == want; bad += not ok; print('ok ' if ok else 'BAD', name, '->', did, '' if ok else f'WANTED {want}'); did.clear()
did, off, late = [], [], 0
wa = {'Apple': ['About This Mac'], '\u200eWhatsApp': ['About WhatsApp', 'Hide WhatsApp', 'Quit WhatsApp'], 'File': ['Close Window']}
chrome = {'Apple': [], 'Chrome': ['About Google Chrome', 'Hide Google Chrome', 'Quit Google Chrome'], 'File': ['Close Tab']}
notes = {'Apple': [], 'Notes': ['Hide Notes', 'Quit Notes', 'Quit and Keep Windows'], 'File': []}
f = lambda n: (n, f'/Applications/{n}.app', True)
bars = [wa]; check('WhatsApp, with the invisible mark in its name', lambda: j.quit_app(f('WhatsApp')), ['front WhatsApp', 'chose \u200eWhatsApp > Quit WhatsApp'])
bars = [{**wa, 'WhatsApp': wa['\u200eWhatsApp']}]; check('WhatsApp', lambda: j.quit_app(f('WhatsApp')), ['front WhatsApp', 'chose WhatsApp > Quit WhatsApp'])
bars = [chrome]; check('Chrome, with a short name in the menu', lambda: j.quit_app(f('Google Chrome')), ['front Google Chrome', 'chose Chrome > Quit Google Chrome'])
bars = [notes]; check('two ways to quit', lambda: j.quit_app(f('Notes')), ['front Notes', 'chose Notes > Quit Notes'])
bars, late = [notes, chrome], 2; check('the app comes late, Chrome is still in front', lambda: j.quit_app(f('Notes')), ['front Notes', 'chose Notes > Quit Notes'])
bars, late = [chrome], 0; check('the app never comes, so nothing else is closed', lambda: j.quit_app(f('Notes')), ['front Notes', 'says: I could not find how to close Notes'])
off = ['Notes']; check('it is not open', lambda: j.quit_app(f('Notes')), ['says: Notes is not open']); off = []
screen = lambda front, w, h: setattr(d.hands, 'ask', lambda **q: {'front': front, 'windows': [{'app': 'Finder', 'rect': [0, 0, 90, 90]}, {'app': front, 'rect': [0, 33, w, h]}], 'screens': [[0, 0, 1512, 982]]})
bars = [chrome]; screen('Google Chrome', 900, 700); check('quit, without a name', lambda: j.quit_app(None), ['chose Chrome > Quit Google Chrome'])
check('make it bigger, a small window', j.bigger, ['place full']); screen('Google Chrome', 1512, 870); check('make it bigger, it is full already', j.bigger, ['key cmd ='])
for words, want in (('make it bigger', 'bigger'), ('make it bigger man', 'bigger'), ('make the window bigger', 'bigger'), ('make the text bigger', 'key cmd ='), ('make it a bit bigger', 'key cmd ='), ('make it smaller', 'key cmd -'), ('close the WhatsApp', 'quit WhatsApp'), ('close it', 'close')):
    p = j.plan(words); ok = p and p.code == want; bad += not ok; print('ok ' if ok else 'BAD', words, '->', p and p.code)
print('ALL GOOD' if not bad else f'{bad} BAD'); sys.stdout.flush(); os._exit(0)
