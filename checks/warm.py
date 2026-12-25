# How fast the first line comes: right after the start with the warming word, and in a running talk, with a long list and a picture of 1400 or 1000.
import sys, time, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import mind
from PIL import Image
O = os.path.dirname(os.path.abspath(__file__)); kind = sys.argv[1]; pic = O + '/page.jpg'
if kind == '1000': pic = O + '/page1000.jpg'; Image.open(O + '/page.jpg').resize((1000, 643)).save(pic, quality=80)
if kind == 'none': pic = None
L = [f'{n + 1} link "{t} number {n} with a longer name as on a real page" {200 + n % 5 * 200},{100 + n * 6}' for n, t in enumerate(['Relaxing rain', 'Biscuit prices', 'Camera moves', 'Goa in 4K', 'Interview light'] * 25)]
S = 'App in front: Google Chrome | YouTube | page www.youtube.com | picture 1400 x 900\nThings in the window:\n' + '\n'.join(L)
m = mind.Mind(); m.web = m.signed = True; m.start(); time.sleep(5); out = []
for w in ('open the third rain video', 'which of these are about light', 'go to the camera one at the bottom', 'scroll down a bit and open the first one there', 'open the Goa film'):
    t = time.time(); n = m.ask(f'They said: "{w}"\n{S}', pic); first = None
    while time.time() - t < 25:
        while m.lines:
            k, l = m.lines.popleft()
            if k != n: continue
            first = first or time.time() - t
            if l is None: break
        else: time.sleep(.005); continue
        break
    out.append(round(first, 2)); time.sleep(.5)
print(kind, 'first line after', out, 'middle', sorted(out)[2], 'cost', round(m.cost, 4), m.trouble); m.p.kill()
