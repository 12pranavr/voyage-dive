# What the independent review of 25 December 2026 found, one case each, so that it never comes back. Nothing is done, and Claude is not asked.
import os, re, sys, threading, time, types
os.environ['JARVIS_DRY'] = '1'; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import jarvis as j; j.d.HOME, j.d.mem.d = __import__('tempfile').mkdtemp() + '/', {}     # the numbers that its owner had on the screen last stay out of this, and nothing is written over them
bad = good = 0
def check(what, ok, got=''):
    global bad, good
    good += bool(ok); bad += not ok; ok or print('BAD', what, '| got', got)
def took(do): t = time.time(); out = do(); return out, time.time() - t
code = lambda c: (lambda p: p and p.code)(j.plan(c))

# 1 talk in the room is no press: a thing whose name was only said, without the name of Jarvis and without a verb
s = {'items': [{'label': n, 'role': 'button', 'rect': [0, 0, 9, 9]} for n in ('Sounds good', 'Yes, I am interested', 'Add to cart', 'Next page', 'Save all', 'Check out', 'Watch later', 'Subscribe')]}
for x in ('sounds good', 'yes I am interested', 'add to cart', 'next page', 'save all', 'check out'): check('talk in the room: ' + x, j.plainly(x, s, False) is None, j.plainly(x, s, False))
for x in ('Sounds good', 'add to cart', 'next page', 'watch later'): check('said to Jarvis: ' + x, (j.plainly(x, s) or {}).get('label', '').lower() == x.lower(), j.plainly(x, s))
for x, want in (('click sounds good', 'Sounds good'), ('open watch later', 'Watch later'), ('press next page', 'Next page')): check('with a verb: ' + x, (j.plainly(x, s, False) or {}).get('label') == want, j.plainly(x, s, False))

# 2 an app that is known by name and is not on this Mac
kept = dict(j.APPS); [j.APPS.pop(k) for k in list(j.APPS) if 'photoshop' in k or 'davinci' in k]
for x in ('open photoshop', 'open photo shop', 'close photoshop', 'open resolve', 'switch to da vinci result', 'open Photoshop and minimise everything'): p, s_ = took(lambda: j.plan(x)); check('an app that is not there: ' + x, p is None and s_ < .5, (p and p.code, s_))
j.APPS.update(kept)

# 3 a stroke with commas between its spots
line = re.search(r"m = re\.match\((r'\(#\[0-9a-f\].+?)', rest\.rstrip\((.+?)\), re\.I\)", open(j.__file__).read()); check('the pattern of a stroke is found', line)
if line:
    pattern, off = eval(line[1] + "'"), eval(line[2])
    for x in ('yellow 300,200, 310,207, 320,214, 330,221, 340,228, 350,235, 360,242, 370,249, 380,256, 390,263, 400,270, 410,277.', 'yellow ' + ', '.join(f'{k},{k}' for k in range(4000)) + ' and so on', 'white 1,2 3,4', 'red circle 30,40 12', 'blue 5,6', '10,20 30,40; 50,60'):
        m, s_ = took(lambda: re.match(pattern, x.rstrip(off), re.I)); check('a stroke: ' + x[:40], s_ < .2 and bool(m) == ('so on' not in x), (bool(m), s_))

# 5 the small model that cannot start
b = object.__new__(j.Brain); b.well = False
try: b.looks(); ok = True
except Exception as e: ok = e
check('the small model never started', ok is True, ok)

# 8 a browser that is named and is not in front, 9 what is no app, 10 talk about the noise
real, j.app = j.app, lambda said: (('Google Chrome', '/x', True), True) if said in ('chrome', 'google chrome', 'browser') else real(said)
for x, want in (('close the tab in chrome', 'open Google Chrome + close'), ('paste it in chrome', 'open Google Chrome + key cmd v'), ('scroll down in the browser', 'open Google Chrome + scroll down 12'), ('open youtube in chrome', 'open youtube'), ('close the tab', 'close'), ('scroll down', 'scroll down 12')): check(x, code(x) == want, code(x))
j.app = real
for k, n in (('chatgpt', 'ChatGPT'), ('textedit', 'TextEdit'), ('reminders', 'Reminders'), ('claude', 'Claude'), ('blender', 'Blender')): j.APPS.setdefault(k, (n, '/x/' + n, True))
for x in ('end the chat', 'end the text', 'end the renders', 'close the cloud', 'end the call', 'kill the music'): check('no app is closed: ' + x, not (code(x) or '').startswith('quit '), code(x))
for x, want in (('kill blender', 'quit Blender'), ('close claude', 'quit Claude')): check(x, code(x) == want, code(x))
for x in ('it is so loud here', 'very loud', 'so loud'): p = j.plan(x); check('talk about the noise: ' + x, p is None or p.named, p and p.code)
p = j.plan('it is too loud'); check('too loud is a wish', p and p.code == 'media quieter' and not p.named, p and p.code)
for x in ('Format the card?', 'Merge the two layers?', 'Leave the meeting?', 'Block this number?', 'Wipe the disk?'): check('may be asked: ' + x, j.GRAVE.search(x))

# 28 Dec 2026: "interact with Claude/ChatGPT" opened Chrome, because the running Voyage Advance (version 5) sends no "ai" in its hello, so the website orders were used. Hands from version 5 on can write in the apps, so the flag is derived from the version too.
import mind
root = os.path.dirname(j.__file__)
for where in ('jarvis.py', 'dive'):
    src = open(os.path.join(root, where)).read()
    check(f'{where} turns the AI apps on for version 5', "h.get('ai')) or h.get('version', 4) >= 5" in src)
check('version 5 hands write in the apps, even with no ai in the hello', (bool({'version': 5}.get('ai')) or {'version': 5}.get('version', 4) >= 5) is True)
check('so the orders are the ones with hands in the apps', 'open to you like any other app' in mind.orders(5, True) and 'but not write' not in mind.orders(5, True))
check('older hands still go to the website', 'but not write' in mind.orders(4, False))
for x in ('interact with claude', 'talk to claude', 'ask claude what it thinks'): check('for Claude the app: ' + x, bool(j.TO_AI.match(x)), x)

print(f'== found: {good} good, {bad} bad'); sys.exit(bool(bad))
