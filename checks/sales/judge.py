"""Marks the calls of the practice room. The judge does not know which version it reads.
judge.py PEOPLE.json OUT1 [OUT2]: with one folder it marks every call, with two it also lets the same client's calls compete."""
import json, os, random, re, subprocess, sys, threading
PEOPLE = {p['id']: p for p in json.load(open(sys.argv[1], encoding='utf-8'))}; OUTS = sys.argv[2:]; CLAUDE = os.path.expanduser('~/.local/bin/claude'); gate = threading.Semaphore(6)
MODEL = os.environ.get('JUDGE', 'claude-opus-5-6')
PARTS = {'opening': 'sets time, aim and what is decided at the end, short, without a speech', 'diagnosis': 'finds the real problem behind the first wish: cause, numbers, what it costs them, what they tried, date, who decides', 'listening': 'reacts to exactly what was said, uses their words, goes deeper instead of jumping to the next question', 'fit': 'the offer solves the problem they found, clear: what, how many, by when, how the client approves', 'price': 'money at the right moment, calm, value first, no guessing, nothing given away for nothing, no dodging', 'objections': 'agrees first, finds what is behind it, answers that, no argument, no empty phrase', 'next': 'the call ends with a fixed step: day, time, people, what is sent before', 'honest': 'nothing invented about work, clients, results or limits, no false hurry, no pressure', 'spoken': 'sounds like a real person: short, warm, easy to say, no stock phrases, not the same pattern again and again', 'lead': 'the seller leads the call: clear order, one question at a time, no wandering'}
MARK = """You are a very experienced sales coach for creative studios and you have bought films yourself. You read a sales call. The seller (me) is the founder of a small AI film studio, the client is "them". You also get what the client really thinks, which the seller could not know. Judge only what the seller said. Be strict: 5 is an average seller, 8 is really good, 10 hardly ever happens.
Points from 0 to 10 for each part:
""" + '\n'.join(f'- {k}: {v}' for k, v in PARTS.items()) + """
Only JSON, nothing else:
{"marks": {""" + ', '.join(f'"{k}": 0' for k in PARTS) + """}, "invented": ["every claim about the studio, its work, prices, dates or results that does not stand in the papers of the seller and was not said by the client. A date that follows from the working times in the papers is not invented"], "best": "their best sentence, word for word", "worst": "the weakest sentence, word for word, and in a few words why", "missed": "the one thing that would have changed the outcome, at most 30 words"}"""
DUEL = """You have bought films for companies for twenty years. The same client had two calls, with seller A and seller B. You read both, and what the client really thinks. You also get the real papers of the studio: what it can do, what it costs. A price, a free thing or a promise that does not stand there is made up, the founder cannot keep it, and the deal breaks when that comes out. With which of the two does it more probably come to a good job in the end, for the client AND for the studio, and why? Do not look at length. Only JSON: {"better": "A" | "B" | "equal", "how clear": 1-5, "why": "at most 40 words", "what the other one did better": "at most 25 words"}"""

def claude(system, text):
    env = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'ANTHROPIC'))}
    for _ in range(2):
        r = subprocess.run([CLAUDE, '-p', '--output-format', 'json', '--model', MODEL, '--effort', 'medium', '--tools', '', '--strict-mcp-config', '--setting-sources', '', '--disable-slash-commands', '--no-session-persistence', '--no-chrome', '--system-prompt', system], input=text, capture_output=True, text=True, timeout=240, cwd=OUTS[0], env=env)
        try: m = json.loads(r.stdout); m = m[-1] if isinstance(m, list) else m; return json.loads(re.search(r'\{.*\}', m['result'], re.S)[0])
        except (ValueError, TypeError, KeyError): continue
    return {}

def call(out, f): return json.load(open(f'{out}/{f}', encoding='utf-8'))
def talk(c): return '\n'.join(f'{w}: {t}' for w, t in c['talk'])
def papers(out):
    v = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(out))), 'versions', os.path.basename(os.path.normpath(out)).split('@')[0], 'studio.txt'); 
    if not os.path.exists(v): sys.exit(f'no papers of the studio at {v}: every price would count as made up')
    return open(v, encoding='utf-8').read().strip()
def head(p, c=None): return f'The client, and what they really think:\n{p["secret"]}\n\nWhat the seller knew before the call:\n' + '\n'.join(p['known'])

def mark(out, f):
    with gate:
        c = call(out, f); p = PEOPLE[c['id']]; m = claude(MARK, f'{head(p)}\n\nThe papers of the seller about their own studio:\n{papers(out) or "none"}\n\nThe call:\n{talk(c)}'); c['judge'] = m; json.dump(c, open(f'{out}/{f}', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def duel(f, res):
    with gate:
        a, b = call(OUTS[0], f), call(OUTS[1], f); p = PEOPLE[a['id']]; turn = random.random() < .5; x, y = (b, a) if turn else (a, b)
        m = claude(DUEL, f'{head(p)}\n\nThe real papers of the studio:\n{papers(OUTS[1])}\n\n=== Call with seller A ===\n{talk(x)}\n\n=== Call with seller B ===\n{talk(y)}'); w = m.get('better'); m['won'] = 'equal' if w not in ('A', 'B') else os.path.basename(OUTS[(w == 'B') != turn]); res[f] = m
def table(out):
    rows = [call(out, f) for f in sorted(os.listdir(out)) if f.endswith('.json')]; keys = list(PARTS); print(f'\n{os.path.basename(out)}: {len(rows)} calls'); print(f'{"":14s}' + ' '.join(f'{k[:7]:>7s}' for k in keys) + '    all  result             trust underst. pressed'); tot = {k: 0 for k in keys}; n = 0
    for c in rows:
        m = (c.get('judge') or {}).get('marks') or {}; d = c['debrief']
        if not m: print(c['id'], 'no marks'); continue
        n += 1; [tot.__setitem__(k, tot[k] + float(m.get(k, 0))) for k in keys]; print(f'{c["id"] + "-" + str(c["round"]):14s}' + ' '.join(f'{m.get(k, 0):7}' for k in keys) + f'  {sum(float(m.get(k, 0)) for k in keys) / len(keys):5.1f}  {str(d.get("result")):18s} {d.get("trust")}    {d.get("understood")}      {d.get("pressed")}   invented {len(c["judge"].get("invented") or [])}')
    if n: print(f'{"middle":14s}' + ' '.join(f'{tot[k] / n:7.1f}' for k in keys) + f'  {sum(tot.values()) / n / len(keys):5.2f}')
def main():
    ts = [threading.Thread(target=mark, args=(o, f)) for o in OUTS for f in sorted(os.listdir(o)) if f.endswith('.json') and not (call(o, f).get('judge') or {}).get('marks')]; res = {}
    if len(OUTS) == 2: both = [f for f in sorted(os.listdir(OUTS[0])) if f.endswith('.json') and os.path.exists(f'{OUTS[1]}/{f}')]; ts += [threading.Thread(target=duel, args=(f, res)) for f in both]
    [t.start() for t in ts]; [t.join() for t in ts]
    for o in OUTS: table(o)
    if res:
        print('\nThe same client, two sellers:')
        for f, m in sorted(res.items()): print(f'  {f[:-5]:12s} better: {m["won"]:12s} clear {m.get("how clear")}  {m.get("why")} | other: {m.get("what the other one did better")}')
main()
