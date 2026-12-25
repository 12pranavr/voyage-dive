#!/usr/bin/python3 -B
"""The whole real Jarvis on the arena page with the real Claude, in an invisible Chrome (../chrome.py). Nothing of it is seen or heard on this Mac.

run.py                     all tasks, six minutes at most
run.py press,form,write    only these
run.py ... steps           shows every step as well
run.py ... keep=NAME       keeps the notes: runs/NAME.jsonl from the page, runs/NAME.steps.jsonl from here
run.py show NAME           the table of kept notes once more, with every step

It counts toward its owner's limit of Claude. A full run takes about thirty questions."""
import json, os, shutil, sys, tempfile, threading, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import serve
WISH = 'Jarvis, do what this page says, one task after the other, until it says finished'
SKYDIVE = HERE + '/runs/skydive-1.jsonl'


class Watch:
    """Notes when Jarvis looks, asks, gets a line, does a step and waits. Its own functions do the work, here only the clock goes along."""
    def __init__(self, rig):
        self.rows, j, J = [], rig.j, rig.J; m, new = J.mind, []
        self.time(j, 'settle', 'still'); self.time(j.View, '__init__', 'look'); self.time(J, 'carry', 'step', lambda a: f'{a[0]} {a[1]}'); self.time(m, 'ask', 'ask', lambda a: a[0].split('\n', 1)[0][:400]); self.time(m, 'hush', 'hush')
        put = m.put; m.put = lambda line: (line and self.note('line', line), put(line))[1]
        def loads(l):     # the first sign of life of an answer, and how many tokens it took
            x = json.loads(l); e = x.get('event') or {}
            if e.get('type') == 'message_start': new[:] = [1]
            elif e.get('type') == 'content_block_delta' and new: new.clear(); self.note('token')
            elif x.get('type') == 'result': u = x.get('usage') or {}; self.note('answer', f'{x.get("subtype")} in {(u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)} new, {u.get("cache_read_input_tokens") or 0} kept, out {u.get("output_tokens") or 0}', out=u.get('output_tokens') or 0)
            return x
        sys.modules[type(m).__module__].json = types.SimpleNamespace(loads=loads, load=json.load, dumps=json.dumps)

    def note(self, kind, what='', at=None, **k): now = time.time(); self.rows.append({'kind': kind, 'at': at or now, 'to': now, 'what': what, **k})

    def time(self, owner, name, kind, words=lambda a: ''):
        f = getattr(owner, name)
        def run(*a, **k):
            t, why = time.time(), ''
            try: return f(*a, **k)
            except BaseException as e: why = f'   NO: {e}'[:300]; raise
            finally: self.note(kind, words(a) + why, t)
        run.__dict__.update(getattr(f, '__dict__', {}))     # settle() keeps a time of its own
        setattr(owner, name, run)


def judge(page, rows):
    """For each task, in seconds since it was on the screen: the picture is on its way to Claude, its first line is there, the first action, done. And what the time went into."""
    order, out = serve.judge(page); rows = sorted(rows, key=lambda r: r['at']); end = max([n['at'] / 1000 for n in page] + [0])
    for k in order:
        o = out[k]; a = o['shown'] / 1000; b = a + o['done'] / 1000 if o['done'] else end; asks = [r for r in rows if r['kind'] == 'ask' and a <= r['to'] <= b]; lines = [r['at'] for r in rows if r['kind'] == 'line']; o['long'] = b - a
        o['asked'], o['looks'] = len(asks), sum(r['kind'] == 'look' and a <= r['at'] <= b for r in rows); o['sent'] = asks[0]['to'] - a if asks else None; o['line'] = next((t - a for t in lines if asks and t >= asks[0]['to']), None)
        cut = lambda x, y: max(0, min(b, y) - max(a, x)); o['still'], o['look'], o['steps'] = (sum(cut(r['at'], r['to']) for r in rows if r['kind'] == kind) for kind in ('still', 'look', 'step'))
        o['claude'] = sum(cut(r['at'], next((t for t in lines if t >= r['to']), r['to'])) for r in rows if r['kind'] == 'ask'); o['rest'] = b - a - o['still'] - o['look'] - o['steps'] - o['claude']
    return order, out


def show(page, rows, every=False):
    order, out = judge(page, rows); sky = serve.judge(serve.read(SKYDIVE))[1] if os.path.exists(SKYDIVE) else {}; f = lambda v: '    -' if v is None else f'{v:5.1f}'
    print('           since it was on the screen     |                        | what the time went into            | Skydive\ntask        sent  line first  done         | looks asked steps wrong | still  look Claude steps  rest | first  done')
    for k in order:
        o, s = out[k], sky.get(k, {}); n = sum(r['kind'] == 'step' and o['shown'] / 1000 <= r['at'] <= o['shown'] / 1000 + o['long'] for r in rows); ms = lambda v: None if v is None else v / 1000
        print(f'{k:10} {f(o["sent"])} {f(o["line"])} {f(ms(o["first"]))} {f(o["long"])} {"" if o["how"] == "done" else o["how"]:8}| {o["looks"]:5} {o["asked"]:5} {n:5} {o["wrong"]:5} | {f(o["still"])} {f(o["look"])}  {f(o["claude"])} {f(o["steps"])} {f(o["rest"])} | {f(ms(s.get("first")))} {f(ms(s.get("done")))}' + (f'   {o["hits"]} hits, {o["score"]:.1f} a minute, {o["miss"]} missed (Skydive {s.get("score", 0):.0f})' if 'score' in o else ''))
    small = [k for k in order if k != 'clicks']; good = [k for k in small if out[k]['how'] == 'done']; both = [k for k in good if sky.get(k, {}).get('done')]
    print(f'{len(good)} of {len(small)} done in {sum(out[k]["long"] for k in good):.1f} s' + (f' (Skydive took {sum(sky[k]["done"] for k in both) / 1000:.1f} s for these)' if both else '') + f', {sum(out[k]["wrong"] for k in small)} wrong')
    wait = [(r, next((x['at'] for x in rows if x['kind'] == 'token' and x['at'] > r['to']), None), next((x['at'] for x in rows if x['kind'] == 'line' and x['at'] > r['to']), None)) for r in rows if r['kind'] == 'ask']; mid = lambda v: sorted(v)[len(v) // 2] if v else 0
    print(f'{len(wait)} questions. In the middle: {mid([t - r["to"] for r, t, _ in wait if t]):.2f} s to the first sign of an answer, {mid([l - r["to"] for r, _, l in wait if l]):.2f} s to the first line, {mid([r["out"] for r in rows if r["kind"] == "answer"]):.0f} tokens in an answer; a look takes {mid([r["to"] - r["at"] for r in rows if r["kind"] == "look"]):.2f} s, standing still {mid([r["to"] - r["at"] for r in rows if r["kind"] == "still"]):.2f} s, a step {mid([r["to"] - r["at"] for r in rows if r["kind"] == "step"]):.2f} s')
    if not every: return
    zero = min(n['at'] for n in page) / 1000; page = [{'at': n['at'] / 1000, 'to': n['at'] / 1000, 'kind': '   PAGE', 'what': f'{n["kind"]} {n.get("task") or ""} {n.get("say") or n.get("what") or n.get("how") or ""}'} for n in page if n['kind'] in ('shown', 'done', 'wrong', 'changed', 'finished', 'miss')]
    for r in sorted(rows + page, key=lambda r: r['at']): print(f'{r["at"] - zero:7.2f} {r["to"] - r["at"]:5.2f} {r["kind"]:8} {r["what"][:330]}')


def main(args):
    if args[:1] == ['show']: p = f'{HERE}/runs/{args[1]}'; return show(serve.read(p + '.jsonl'), serve.read(p + '.steps.jsonl'), True)
    import chrome
    keep = next((a[5:] for a in args if a.startswith('keep=')), ''); most = float(next((a[5:] for a in args if a.startswith('most=')), 360)); only = next((a for a in args if '=' not in a and a != 'steps'), ''); folder = tempfile.mkdtemp(prefix='arena.'); s = serve.serve(0, folder); threading.Thread(target=s.serve_forever, daemon=True).start(); rig = None
    notes = lambda: serve.read(folder + '/run.jsonl') if os.path.exists(folder + '/run.jsonl') else []; over = lambda: any(n['kind'] == 'finished' for n in notes())
    try:
        rig = chrome.Rig(); watch = Watch(rig); J = rig.J; J.mind.version = rig.hands.version; J.mind.start()     # as in real use, where it knows the hands long before the first wish
        def owner(words):     # looks up, reads it and decides. A button that nobody can name is harmless here, everything else is not
            time.sleep(2); yes = 'with no name' in words; watch.note('question', f'{words} -> {"yes" if yes else "no"}'); return yes
        rig.hands.answer = owner; rig.go(f'http://127.0.0.1:{s.server_port}/?run=run' + (f'&only={only}' if only else '')); rig.spin(12, lambda: not J.mind.open); end = time.time() + most; again = 0
        watch.note('said', WISH, time.time()); rig.say(WISH)
        while time.time() < end and not over():
            rig.spin(1, lambda: not J.hand.busy())
            if J.hand.busy() or over(): continue
            rig.spin(2.5, over)     # it ended before the page did. Then its owner says so, and that is counted
            if over() or J.hand.busy(): continue
            if again == 3: break
            again += 1; watch.note('said', 'Jarvis, go on'); rig.say('Jarvis, go on')
        rig.spin(4, lambda: not J.hand.busy()); J.hand.stop(); rig.spin(1); time.sleep(.6); page = notes(); rows = watch.rows
        for t, a in rig.logs: rows.append({'kind': 'log', 'at': t, 'to': t, 'what': ' | '.join(str(x) for x in a[:2])[:300]})
        show(page, rows, 'steps' in args); print(f'its owner had to say go on {again} times; questions to its owner: {[r["what"] for r in rows if r["kind"] == "question"] or "none"}; other ways out: {rig.hands.went or "none"}; API value {J.mind.cost:.2f} $')
        for what, got in ((('.jsonl', page), ('.steps.jsonl', rows)) if keep else ()):
            with open(f'{HERE}/runs/{keep}{what}', 'w') as o: o.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in got)
    finally:
        rig and rig.close(); s.shutdown(); shutil.rmtree(folder, ignore_errors=True)


if __name__ == '__main__': main(sys.argv[1:])
