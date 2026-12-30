import json, re, sys, time, importlib.util
sys.dont_write_bytecode = True; sys.argv = ['x'] + sys.argv[1:]
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('jarvis', ROOT + '/jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j); j.d.HOME, j.d.mem.d = __import__('tempfile').mkdtemp() + '/', {}     # the numbers that its owner had on the screen last stay out of this, and nothing is written over them
src = open(ROOT + '/checks/exam.py').read(); g = {}; exec(src[src.index('S = {'):src.index('p = subprocess')], g); S, Q = g['S'], g['Q']
codes = {'scroll down': 'scroll down 12', 'scroll up': 'scroll up 12', 'top': 'scroll up end', 'bottom': 'scroll down end', 'louder': 'media louder', 'quieter': 'media quieter', 'mute': 'media mute', 'play': 'media play', 'next': 'media next', 'brighter': 'media brighter', 'darker': 'media darker', 'hide all': 'minimize all', 'left': 'place left', 'right': 'place right', 'full': 'place full', 'undo': 'key cmd z', 'copy': 'key cmd c', 'paste': 'key cmd v', 'select all': 'key cmd a', 'new tab': 'key cmd t', 'back': 'key cmd ['}
old = {('scroll', 'down'): 'scroll down', ('scroll', 'bottom'): 'bottom', ('media', 'louder'): 'louder', ('key', 'new tab'): 'new tab', ('key', 'undo'): 'undo', ('window', 'right'): 'right', ('window', 'full'): 'full', ('window', 'close'): 'close', ('window', 'min|hide'): 'minimize'}
def scan(n): a, t, i = S[n]; return {'app': a, 'title': t, 'bundle': '', 'items': [{'n': k + 1, 'label': x, 'role': 'button', 'rect': [0, 0, 9, 9]} for k, x in enumerate(i.split(', '))]}
quick = j.Quick(); scans = {n: scan(n) for n in S}
def answer(screen, said, called=True):
    p = j.plan(said)
    if p and (called or not p.named): return 1, 'rule', p.code
    if p: return 0, 'none', ''
    o = j.guess(said, scans[screen], quick)
    if not o: return 0, 'none', ''
    s, k, w = o[0]
    if k == 'plan': return s, 'rule', w.code
    if not called and k in ('click', 'show') and not (j.WANTS.search(said) or len(said.split()) < 4): return 0, 'none', ''
    return s, k, w['label'] if isinstance(w, dict) else w[1] if isinstance(w, tuple) and w[0] == 'site' else w[1][0] if isinstance(w, tuple) else w
def judge(kind, want, sure, k, w, floor):
    w = str(w or ''); low = w.lower()
    if kind == 'none': return k == 'none' or sure < floor
    if sure < floor: return None     # it asks instead of guessing
    if kind == 'click': return k in ('click', 'show') and low == want.lower() or k == 'rule' and (low == 'click ' + want.lower() or low.startswith('click ') and j.key(low[6:]) in j.key(want)) or want == 'Back' and 'key cmd [' in (k, w) or want == 'Search' and k in ('search', 'key cmd f') or (want, w) in (('Zoom In', 'key cmd ='), ('Zoom Out', 'key cmd -')) or want == 'Forward' and 'key cmd ]' in (k, w) or want == 'Applications' and (k == 'apps' or 'folder' in low)
    if kind == 'ask': return k in ('ask', 'show', 'numbers')
    if want == 'search': return k == 'search' or k == 'rule' and low.startswith('search')
    if want.startswith('open '): return k == 'open' and j.key(want[5:]) in j.key(w) or k == 'rule' and low.startswith('open') and j.key(want[5:]) in j.key(w)
    c = codes.get(want, want); return c in (k, w) or k == 'rule' and w.startswith(c.rsplit(' ', 1)[0] if c.startswith('scroll') and 'end' not in c else c) or want == 'new tab' and w == 'New Tab' or want == 'back' and w == 'Back' or want == 'full' and k == 'click' and w == 'Zoom In'
def run(name, qs, show, floor=.5):
    good = asks = 0; ms = []; t = time.time()
    for s, said, kind, want in qs:
        t0 = time.time(); a = answer(s, said, kind != 'none'); ms.append((time.time() - t0) * 1000); r = judge(kind, want, *a, floor); good += r is True; asks += r is None
        if show and r is not True: print('?' if r is None else 'X', s, '|', said, '| wanted', kind, want, '| got', round(float(a[0]), 2), a[1], str(a[2] or '')[:40])
    ms.sort(); print(f'== {name}: {good} of {len(qs)} right, {asks} it would ask about, {len(qs) - good - asks} wrong; middle {ms[len(ms) // 2]:.0f} ms, worst {ms[-1]:.0f} ms')
first = []
for s, said, do, what in Q:
    if do == 'none': first.append((s, said, 'none', ''))
    elif do == 'answer': first.append((s, said, 'ask', ''))
    elif do == 'search': first.append((s, said, 'do', 'search'))
    elif do == 'open': first.append((s, said, 'do', 'open ' + what))
    elif do == 'type': continue
    elif (do, what) in old: first.append((s, said, 'do', old[do, what]))
    else: first.append((s, said, 'click', next(x for x in S[s][2].split(', ') if re.search(what.replace('call', r'call.*'), x, re.I)) if what != 'min|hide' else ''))
new = json.load(open(ROOT + '/checks/fresh.json'))
if __name__ == '__main__': run('first set', first, True); run('new, to learn from', new[::2], True); run('new, kept aside', new[1::2], '-all' in sys.argv)
