"""The two weeks after a call: does the client answer, buy, say no, or go silent, and why? The same made-up client, after a call of the practice room, gets the messages one by one in the middle of a full life.
after.py WORKTREE PEOPLE.json CALLS OUT WAY [ids] [at once]
WAY: 'none' (only the summary), 'usual' (what most people send), or 'ours' (follow.plan of the worktree). Nothing is sent anywhere."""
import datetime, json, os, re, sys, threading, time
W, PEOPLE, CALLS, OUT, WAY = sys.argv[1:6]; IDS = sys.argv[6].split(',') if len(sys.argv) > 6 and sys.argv[6] != 'all' else None; ATONCE = int(sys.argv[7]) if len(sys.argv) > 7 else 6
KEPT = os.path.join(OUT, 'folders') + '/'; os.makedirs(KEPT, exist_ok=True); os.environ['JARVIS_CLIENTS'] = KEPT     # never the real folders
R = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W); sys.dont_write_bytecode = True
import mind, clients, follow
argv, sys.argv = sys.argv, ['room.py', W, R, PEOPLE, OUT, 'nobody']
src = open(R + '/room.py', encoding='utf-8').read().rsplit('\nmain(); os._exit(0)', 1)[0]; room = {'__name__': 'room', '__file__': R + '/room.py'}; exec(compile(src, 'room.py', 'exec'), room); Talker = room['Talker']
NOW = datetime.datetime(2026, 12, 28, 11, 40); PAPERS = open(sorted(p for p in [os.path.join(os.path.dirname(CALLS), '..', 'versions', os.path.basename(CALLS), 'studio.txt')])[0], encoding='utf-8').read()

LIFE = """You are this person, with a full life. Yesterday or some days ago you had a video call with the founder of a small film studio. Now the days go on, and messages arrive. Be as honest as life is, not polite and not helpful to anybody: most people like you have forty other things on the table, forget what is not urgent, put off what feels uncomfortable, and never write "no" when silence is easier. In real life most of such talks end in silence. You only move when something really moves you: a day that is fixed, a worry that is gone, something you can show to the one who decides, or something you can use today.

Who you are and what you really think:
{secret}

The call you had:
{talk}

What you thought right after it:
{debrief}

You will be told what happens, day by day. Each time answer only with JSON:
{"does": "answers" | "wants to answer later" | "does nothing" | "says no" | "agrees", "words": "what you write or say back, or empty", "because": "the true reason, at most 20 words", "thinks": 0-10}
"agrees" means that you really pay, sign, or do the agreed step (come to the meeting with the one who decides). "thinks": how much you still believe that you will do this film with them. You may change your mind in both directions, but only for a reason."""
DAYS = """{day}. {scene} {what}
What do you do, honestly?"""
SCENES = ['You come out of a meeting that went badly, 60 unread messages.', 'You are having lunch at the desk, the phone is beside the plate.', 'You are on the way to a client, in the car.', 'A quiet half hour, for the first time this week.', 'Your boss, or your family, has just asked for something else that is urgent.', 'Somebody in your team is ill, you do two jobs today.', 'Evening, you clear your phone on the sofa.']
USUAL = [(1, 'WhatsApp', 'Hi {first}, thank you for your time yesterday! It was great talking to you. Please find our proposal and portfolio attached. Let me know if you have any questions.'), (4, 'WhatsApp', 'Hi {first}, hope you are doing well! Just following up on our proposal. Did you get a chance to look at it?'), (8, 'E-mail', 'Hi {first}, just checking in on the below. Would love to work with you on this. Let me know your thoughts.'), (14, 'WhatsApp', 'Hi {first}, any update on this? We can also look at the pricing if that helps.')]
END = """Two and a half weeks have gone by. Step out of the role. Only JSON: {"end": "bought" | "still talking" | "clear no" | "silent", "why": "the true reason, at most 25 words", "what_would_have_helped": "one thing the studio could have said, sent or asked, and when, at most 25 words", "annoyed": 0-10}"""

def js(t):
    try: return json.loads(re.search(r'\{.*\}', t, re.S)[0])
    except (TypeError, ValueError): return {'does': 'does nothing', 'words': '', 'because': 'unclear: ' + t[:80], 'thinks': None}

def messages(p, c):
    """(day, way, words) of this way of following up."""
    if WAY == 'none': return [(1, 'E-mail', f'Hi {p["first"]}, thank you for the call. As discussed: {c["debrief"].get("what", "")}')]
    if WAY == 'usual': return [(d, w, t.replace('{first}', p['first'])) for d, w, t in USUAL]
    name = clients.make(p['client']) or p['client']
    for k in p['known']: clients.add(name, k)
    think = mind.Mind(); think.signed = True; clients.studio = lambda most=7000: PAPERS[:most]
    follow.plan(think.once, name, '\n'.join(f'{w}: {t}' for w, t in c['talk']), '', NOW - datetime.timedelta(minutes=5)); out = []
    for s in follow.steps(name): out.append((max(0, (s.day.replace(tzinfo=None) - NOW).days) if s.day else 1, s.way, (f'Subject: {s.subject}\n' if s.subject else '') + s.text))
    return out[:6]

REPLY = {'usual': """You are the founder of a small film studio and answer a client on the phone, quickly, between two things, the way most busy people do: friendly, two or three lines. Only the message.""",
         'ours': """You write the answer of the founder of a small film studio to a message of a client after a call. It goes out word for word: only the message, at most 45 words, natural spoken English, no emojis, no stock phrases. First answer what they asked or said, with the facts from the papers and the call, straight and in the first words. Then the smallest next step that is still open, with a day and an hour, as one question. If they put it off: take away what is in the way, or make the step smaller. If it sounds like a no, make the no easy. Never a discount, never a promise that is not in the papers; what nobody knows stands in [brackets]. What they told you about the one who decides comes first: give them one thing to show to that person."""}
def reply(p, c, log):
    think = mind.Mind(); think.signed = True; talk = '\n'.join(f'{w}: {t}' for w, t in c['talk']); since = '\n'.join(f'{d}, founder ({w}): {t}\n{d}, client: {a.get("words") or "(nothing)"}' for d, w, t, a in log)
    try: return (think.once(REPLY[WAY], f'The papers of the studio:\n{PAPERS}\n\nWhat is known about the client:\n' + '\n'.join(p['known']) + f'\n\nThe call:\n{talk}\n\nThe messages since then:\n{since}\n\nWrite the answer to the last message of the client.') or '').strip()
    finally: think.p and think.p.kill()

def run(p, f):
    c = json.load(open(f'{CALLS}/{f}', encoding='utf-8')); d = {k: v for k, v in c['debrief'].items() if k not in ('best_moment',)}; name = f[:-5]; seed = sum(map(ord, name))
    all_ = messages(p, c); who = Talker(LIFE.replace('{secret}', p['secret']).replace('{talk}', '\n'.join(f'{"founder" if w == "me" else "you"}: {t}' for w, t in c['talk'])).replace('{debrief}', json.dumps(d, ensure_ascii=False))); log = []
    try:
        for i, (day, way, words) in enumerate(all_):
            when = NOW + datetime.timedelta(day); a = js(who.ask(DAYS.format(day=f'{when:%A, %-d %B}, {("10:10", "13:20", "16:45", "19:30")[(seed + i) % 4]}', scene=SCENES[(seed + 3 * i) % len(SCENES)], what=f'This {way} from the founder arrives' + (' (you have not answered the one before)' if i and log and log[-1][3]['does'] in ('does nothing', 'wants to answer later') else '') + f':\n"""\n{words}\n"""'))); log.append((f'{when:%-d %b}', way, words, a))
            if a['does'] in ('says no', 'agrees'): break
            talked = 0
            while a['does'] == 'answers' and talked < 3 and WAY != 'none':     # a person talks to a person now: the founder answers within the hour, in the way that is tested
                talked += 1; back = reply(p, c, log); a = js(who.ask(DAYS.format(day=f'{when:%A, %-d %B}, one hour later', scene='The phone is in your hand.', what=f'The founder writes back:\n"""\n{back}\n"""'))); log.append((f'{when:%-d %b}', 'reply', back, a))
            if a['does'] in ('says no', 'agrees') or talked: break
        e = js(who.ask(END))
    finally: who.end()
    out = {'id': p['id'], 'call': name, 'way': WAY, 'days': log, 'end': e}; json.dump(out, open(f'{OUT}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    last = log[-1][3] if log else {}; print(f'{name:14s} {len(log)} of {len(all_)} messages, then: {last.get("does"):22s} | end: {e.get("end"):13s} | annoyed {e.get("annoyed")} | {e.get("why")} | would have helped: {e.get("what_would_have_helped")}', flush=True); return out

def main():
    os.makedirs(OUT, exist_ok=True); people = {p['id']: p for p in json.load(open(PEOPLE, encoding='utf-8'))}; gate = threading.Semaphore(ATONCE); ts, got = [], []
    def one(f):
        with gate:
            for _ in (0, 1):
                try: got.append(run(people[json.load(open(f'{CALLS}/{f}'))['id']], f)); return
                except Exception as e: print(f, 'broke off:', type(e).__name__, str(e)[:160], flush=True)
    for f in sorted(os.listdir(CALLS)):
        if re.fullmatch(r'[\w-]+-\d+\.json', f) and (not IDS or f[:-5] in IDS or f.rsplit('-', 1)[0] in IDS): t = threading.Thread(target=one, args=(f,)); t.start(); ts.append(t); time.sleep(.3)
    [t.join() for t in ts]; n = len(got) or 1; first = [g for g in got if any(d[3]['does'] in ('answers', 'agrees', 'says no') for d in g['days'])]
    print(f'\n{WAY}: {len(got)} clients | reacted: {len(first)} | ' + ', '.join(f'{k}: {sum(g["end"].get("end") == k for g in got)}' for k in ('bought', 'still talking', 'clear no', 'silent')) + f' | annoyed {sum(float(g["end"].get("annoyed") or 0) for g in got) / n:.1f}', flush=True)
main(); os._exit(0)
