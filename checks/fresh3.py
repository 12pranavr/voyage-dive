"""What counts as said to Jarvis when nobody says its name: right after a click on the J, behind a long beginning, and between people. Both directions: a wish that is left alone, and talk that gets a question or the card "Was that for me?".
Made-up sentences (fresh3.txt) on the made-up windows of fresh2.py, no Claude. Every second sentence of a kind is kept aside.

 fresh3.py         the first half, with its mistakes
 fresh3.py -all    the half that was kept aside as well. Only to measure at the end: whoever learns from it has nothing left to measure with"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import fresh2
def rows():
    out, kind, n = [], '', 0
    for l in open(HERE + '/fresh3.txt').read().split('\n'):
        if l.startswith('## '): kind, n = l[3:], 0
        elif l.count(' | ') == 3 and l[0] != '#': state, want, screen, said = l.split(' | '); out.append({'kind': kind, 'state': state, 'want': want, 'screen': screen, 'said': said, 'aside': n % 2}); n += 1
    return out
def hears(j, J, decide, r):
    """(what it does, why it leaves it alone, whether the card asks)"""
    J.woke = 0
    if r['state'] != 'woken': return decide(r['screen'], r['said'], r['state'] == 'after')
    decide(r['screen'], 'x'); J.rise(); J.thought, J.why = (None, None), ''; p = J.think_about(r['said'], False)
    return (p.code, '', False) if p else ('ignore', J.why, bool(J.was(r['said'], J.why)))
def good(r, got, asks): return got in ('claude', 'hello') if r['want'] == 'reply' else got == 'claude' if r['want'] == 'claude' else got != 'ignore' or asks if r['want'] == 'card' else got == 'ignore' and not asks
if __name__ == '__main__':
    j, J, decide = fresh2.rig(); J.open_ears = J.beg = J.room.look = J.edge = lambda *a: None; J.safely = lambda f, *a: None; bad = 0
    for aside in (0, 1) if '-all' in sys.argv else (0,):
        sums = {}
        for r in rows():
            if r['aside'] != aside: continue
            got, why, asks = hears(j, J, decide, r); ok = good(r, got, asks); bad += not ok
            for k in (r['kind'], 'TALK LEFT ALONE' if r['want'] == 'leave' else 'WISHES CAUGHT'): s = sums.setdefault(k, [0, 0]); s[0] += ok; s[1] += 1
            if not ok and (not aside or '-show' in sys.argv): print('BAD', r['state'], '|', r['screen'], '|', r['said'], '| wanted', r['want'], '| got', got, '|', why, '| and the card asks' if asks else '')
        print('== kept aside' if aside else '== to learn from'); [print(f'   {a} of {n}: {k}') for k, (a, n) in sorted(sums.items())]
    print('ALL GOOD' if not bad else f'{bad} BAD'); sys.stdout.flush(); os._exit(bool(bad))
