#!/usr/bin/python3 -B
"""The arena: the same small tasks for every helper that works on a screen, with the page as the one that keeps the time.

serve.py [PORT] [FOLDER]     serves the page on 127.0.0.1 only and writes what it reports to FOLDER/RUN.jsonl
serve.py table RUN.jsonl...  one line per task, the runs next to each other"""
import http.server, json, os, sys, threading, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))


class Page(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *_): pass

    def answer(self, body=b'', kind='text/html; charset=utf-8', code=200):
        self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if urllib.parse.urlparse(self.path).path in ('/', '/arena.html'): self.answer(open(HERE + '/arena.html', 'rb').read())
        else: self.answer(b'', code=404)

    def do_POST(self):
        body = self.rfile.read(min(4_000_000, int(self.headers.get('Content-Length') or 0))); where = urllib.parse.urlparse(self.path)
        # Only the page itself may write, and only into its own folder.
        run = ''.join(c for c in (urllib.parse.parse_qs(where.query).get('run') or ['try'])[0] if c.isalnum() or c in '-_')[:60] or 'try'
        if where.path != '/log' or self.headers.get('Origin') not in (f'http://127.0.0.1:{self.server.server_port}', f'http://localhost:{self.server.server_port}'): return self.answer(code=403)
        with self.server.pen, open(f'{self.server.folder}/{run}.jsonl', 'ab') as o: o.write(body)
        self.answer(kind='text/plain')


def serve(port=0, folder='.'):
    s = http.server.ThreadingHTTPServer(('127.0.0.1', port), Page); s.daemon_threads = True; s.pen, s.folder = threading.Lock(), folder; os.makedirs(folder, exist_ok=True); return s


def read(path): return [json.loads(l) for l in open(path) if l.strip()]


def middle(v): v = sorted(v); return v[len(v) // 2] if v else 0


def judge(notes):
    """What one run says about each task: first action, done, wrong clicks, and how the hand moves and types."""
    out, order = {}, []
    for n in notes:
        k = n.get('task')
        if not k: continue
        if k not in out: out[k] = {'first': None, 'done': None, 'how': 'open', 'wrong': 0, 'clicks': 0, 'keys': 0, 'inputs': [], 'moves': [], 'downs': []}; order.append(k)
        o, kind = out[k], n['kind']
        if kind == 'shown': o['shown'] = n['at']
        elif kind == 'first': o['first'] = n['ms']
        elif kind == 'done': o.update(done=n['ms'], how=n['how'], wrong=n['wrong'])
        elif kind == 'mousedown': o['clicks'] += 1; o['downs'].append(n['at'])
        elif kind == 'key': o['keys'] += 1
        elif kind == 'input': o['inputs'].append((n['at'], n['n']))
        elif kind == 'mousemove': o['moves'].append((n['at'], n['x'], n['y']))
        elif kind == 'score': o.update(score=n['perMinute'], reaction=n['reaction'], miss=n['miss'], hits=n['hits'])
        elif kind == 'changed': o['changed'] = n['at']
        elif kind == 'text': o['text'] = n['text']
    for o in out.values():
        # From one press to the next, and how the pointer gets there: jumps have no points in between.
        o['between'] = middle([b - a for a, b in zip(o['downs'], o['downs'][1:])]); d = [sum(1 for t, *_ in o['moves'] if a < t < b) for a, b in zip([o.get('shown', 0)] + o['downs'], o['downs'])]; o['points'] = middle(d)
        typed = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(o['inputs'], o['inputs'][1:]) if b[1] > a[1] and b[0] - a[0] < 1500]; o['speed'] = sum(n for _, n in typed) / max(.001, sum(t for t, _ in typed) / 1000) if typed else 0
    return order, out


def table(paths):
    runs = [(os.path.basename(p)[:-6], *judge(read(p))) for p in paths]; keys = [k for _, order, _ in runs for k in order]; keys = sorted(set(keys), key=keys.index)
    print('task'.ljust(9) + ''.join(name[:34].center(36) for name, *_ in runs)); print(' ' * 9 + ''.join('first   done  wrong clicks points'.center(36) for _ in runs))
    for k in keys:
        line = k.ljust(9)
        for _, _, out in runs:
            o = out.get(k)
            line += ('-' if not o else f'{(o["first"] or 0) / 1000:5.1f} {(o["done"] or 0) / 1000:6.1f}{" " if o["how"] == "done" else "!"} {o["wrong"]:4d} {o["clicks"]:6d} {o["points"]:6d}').center(36)
        print(line)
    for name, _, out in runs:
        for k, o in out.items():
            if 'score' in o: print(f'{name}: {o["score"]:.0f} clicks a minute, {o["reaction"]:.0f} ms average reaction, {o["miss"]} misses')
            if o['speed'] and k == 'write': print(f'{name}: types {o["speed"]:.0f} characters a second: {o.get("text", "")}')
        done = [o for k, o in out.items() if o['how'] == 'done' and k != 'clicks']; print(f'{name}: {len(done)} of {len([k for k in out if k != "clicks"])} done in {sum(o["done"] for o in done) / 1000:.1f} s, first action after {middle([o["first"] or 0 for o in done]) / 1000:.1f} s in the middle, {sum(o["wrong"] for o in out.values())} wrong')


if __name__ == '__main__':
    if sys.argv[1:2] == ['table']: table(sys.argv[2:])
    else:
        s = serve(int(sys.argv[1]) if len(sys.argv) > 1 else 0, sys.argv[2] if len(sys.argv) > 2 else '.'); print(f'http://127.0.0.1:{s.server_port}/', flush=True)
        try: s.serve_forever()
        except KeyboardInterrupt: pass
