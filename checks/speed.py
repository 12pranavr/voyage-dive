# Warm answers with and without a picture, and an interrupt. Only my own drawings, nothing from the owner's screen.
import sys, time, os, json, threading
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import mind
from PIL import Image, ImageDraw, ImageFont
f = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n)
im = Image.new('RGB', (1400, 900), (15, 15, 15)); g = ImageDraw.Draw(im); g.rectangle((300, 14, 900, 54), fill=(35, 35, 35)); g.text((320, 22), 'Search', fill=(170, 170, 170), font=f(22)); T = ['V12 engine explained', 'How to price a biscuit', 'Relaxing rain sounds', 'Dhurandhar title track', 'Camera moves for beginners', 'Goa in 4K']
L = ['1 field "Search" 600,34', '2 button "Search" 930,34', '3 link "Home" 60,100', '4 link "Shorts" 60,150', '5 link "Subscriptions" 60,200']
for i, t in enumerate(T):
    x, y = 200 + (i % 3) * 400, 100 + (i // 3) * 380; g.rectangle((x, y, x + 370, y + 210), fill=(60 + i * 25, 90, 160 - i * 20)); g.text((x, y + 225), t, fill='white', font=f(22)); L.append(f'{6 + i} link "{t}" {x + 185},{y + 105}')
for i, t in enumerate(('Home', 'Shorts', 'Subscriptions')): g.text((20, 90 + i * 50), t, fill='white', font=f(20))
im.save(B := os.path.dirname(os.path.abspath(__file__)) + '/page.jpg', quality=80); print('picture', os.path.getsize(B) // 1024, 'KB')
S = 'App in front: Google Chrome | YouTube | page www.youtube.com | picture 1400 x 900\n' + '\n'.join(L)
m = mind.Mind(); m.web = True; m.signed = True; raw = []
def turn(words, pic=None, stop=None, show=True):
    t = time.time(); n = m.ask(words, pic); first = None; got = []
    while time.time() - t < 30:
        if stop and time.time() - t > stop: stop = None; m.p.stdin.write(json.dumps({'type': 'control_request', 'request_id': 'r1', 'request': {'subtype': 'interrupt'}}) + '\n'); m.p.stdin.flush(); print(f'  interrupt sent at {time.time() - t:.2f}')
        while m.lines:
            k, l = m.lines.popleft(); first = first or time.time() - t
            if l is None: print(f'  first line {first:.2f} s, end {time.time() - t:.2f} s | {got} {m.trouble}', flush=True); return
            got.append(l)
        time.sleep(.005)
    print('  no end', got)
m.start(); time.sleep(4)
for w, p in (('They said: "open the second video"\n' + S, B), ('They said: "which of these is about cooking"\n' + S, B), ('They said: "play that Durandar one"\n' + S, None), ('They said: "go to my subscriptions"\n' + S, B), ('They said: "find me something about lighting for interviews"\n' + S, None)): print(w.split('\n')[0], '(picture)' if p else ''); turn(w, p)
print('interrupt:'); turn('They said: "tell me in ten long lines what a V12 engine is"', stop=1.4); print('process still there:', m.p and m.p.poll() is None); turn('They said: "open the rain one"\n' + S)
m.p.kill()
