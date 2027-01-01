#!/usr/bin/python3 -B
"""Does every text of Jarvis stay on the screen, whole, and beside the others? Answers, lists, questions, notes, words by a mark, the sign, the line about the work, the typing field, the help in a call, reminders. On a full page, an empty one, beside a window and where nobody knows what lies there, with small and large letters, on small and large screens, and in other alphabets.
It all happens on the real page in a Chrome that nobody sees, and everything in it is made up. Drawings have a check of their own, board.py.
texts.py: everything. texts.py list note: only what has these words in its name. texts.py -v: also what is measured only to be known. texts.py -p FOLDER: a picture of the end of each part, one size and one screen. -page FOLDER: another page than the one in stage."""
import json, os, re, shutil, subprocess, sys, tempfile, threading
import dom
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, W); import ground
from PIL import Image, ImageDraw
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
if not os.path.exists(CHROME): print('no Chrome here, nothing checked'); sys.exit(0)
args = sys.argv[1:]; where = tempfile.mkdtemp(prefix='tx')
def take(flag, n=1):
    """What stands behind this word of the call, and the word goes."""
    if flag not in args: return None
    i = args.index(flag); out = args[i:i + 1 + n]; del args[i:i + 1 + n]; return out[-1]
shots, loud, page, only = take('-p'), take('-v', 0), take('-page') or W + '/stage', take('-at')
SCREENS = {'air': (1512, 982), 'small': (1280, 800), 'wide': (1920, 1080), 'big': (2560, 1440)}; SIZES = (12, 16, 20, 24, 30)

# ---- what lies on the screen
def words(p, x, y, w, h):
    for b in range(int(y), int(y + h - 12), 26):
        for a in range(int(x), int(x + w - 48), 62): p.rectangle((a, b, a + 48, b + 12), fill=(30, 30, 30))
def scene(kind, sw, sh):
    """The window in front, and how full every part of the screen is."""
    i = Image.new('RGB', (sw, sh), (70, 95, 140)); p = ImageDraw.Draw(i); r = [4, 34, sw - 8, sh - 114]
    if kind == 'beside': r = [30, 60, round(sw * .56), sh - 190]
    if kind == 'middle': r = [round(sw * .22), 120, round(sw * .56), sh - 300]
    x, y, w, h = r; p.rounded_rectangle((x, y, x + w, y + h), 14, fill=(252, 252, 252))
    if kind != 'free': words(p, x + 24, y + 40, w - 40, h - 60)
    p.rectangle((0, 0, sw, 30), fill=(200, 205, 215)); [p.rounded_rectangle((60 + n * 58, sh - 68, 102 + n * 58, sh - 26), 10, fill=(n * 53 % 255, n * 97 % 255, n * 29 % 255)) for n in range(18)]
    file = f'{where}/{kind}-{sw}.png'; i.save(file); return r, ground.ground(file, [0, 0, sw, sh], 1), file

# ---- what is shown. Each part is a list of [wait before it in ms, order]
SHORT = 'Click Share at the top right, then Export.'; THREE = 'Your file is in Downloads.\nIt is 40 MB, so mail will not take it.\nSend a link instead.'
LIST = '# Ten things for the trip\n' + '\n'.join(f'- {a} | {b}' for a, b in (('Passport', 'and a photo of it'), ('Chargers', 'one for each of you'), ('Rain jacket', 'it is the wet month'), ('Good shoes', 'the old town is steep'), ('Sun cream', ''), ('Two books', 'the train takes nine hours'), ('Small bag', 'for the days on foot'), ('Medicine', 'in the bag you carry'), ('Snacks', ''), ('A pen', 'for the forms')))
LONG = '\n'.join(f'This is sentence number {n} of an answer that somebody asked for in full, with every detail that they wanted to know about it.' for n in range(1, 16))
URL = 'It is at https://example.com/a/very/long/address/that-has-no-space-in-it-anywhere-and-goes-on-and-on/index.html?with=more&and=more'
HINDI = 'आपकी फ़ाइल डाउनलोड फ़ोल्डर में है।\nऊपर दाईं ओर शेयर पर क्लिक करें, फिर एक्सपोर्ट चुनें।\nयह लगभग दो मिनट में तैयार हो जाएगी।'; KANNADA = 'ನಿಮ್ಮ ಫೈಲ್ ಡೌನ್‌ಲೋಡ್ ಫೋಲ್ಡರ್‌ನಲ್ಲಿದೆ.\nಮೇಲಿನ ಬಲಭಾಗದಲ್ಲಿರುವ ಹಂಚಿಕೊಳ್ಳಿ ಬಟನ್ ಒತ್ತಿ, ನಂತರ ರಫ್ತು ಆಯ್ಕೆಮಾಡಿ.'; TAMIL = 'உங்கள் கோப்பு பதிவிறக்கங்கள் கோப்புறையில் உள்ளது.\nமேல் வலது மூலையில் உள்ள பகிர் பொத்தானை அழுத்தவும்.'
CALL = '# Say this\n- Say: | “Let us start with one short film, so your team sees how it feels on the page.”\n- Ask | “Who else has to like it before you say yes?”\n- One film first | then the rest\n---\n# Their points\n- Budget | not before spring\n- Launch | second week of March\n- Style | calm, no loud music\n- Team | four people decide\n- Length | under a minute'
AWAKE = {'a': 'jarvis', 'state': 'awake', 'text': 'I am listening', 'small': '', 'dot': False}
def sign(state, text, small=''): return {'a': 'jarvis', 'state': state, 'text': text, 'small': small, 'dot': False}
def parts(r, sw, sh):
    x, y, w, h = r; say = lambda t, **k: {'a': 'card', 'title': 'Notes', 'text': t, 'bubble': True, 'r': r, **k}; full = lambda t, **k: {'a': 'card', 'title': k.pop('title', 'Jarvis'), 'text': t, 'r': r, **k}
    def grows(t, turn, **k): ws = t.split(' '); n = max(3, len(ws) // 9); return [[110, say(' '.join(ws[:i]), more=True, turn=turn, **k)] for i in range(n, len(ws), n)] + [[110, say(t, turn=turn, **k)]]
    note = lambda a, b, t, c=60, e=24, **k: {'a': 'note', 'r': [round(a), round(b), c, e], 'text': t, 'avoid': [], **k}
    near = [(x + w - 70, y + 20), (x + 20, y + 60), (x + w - 70, y + h - 40), (x + 30, y + h - 40), (x + w / 2, y + h / 2)]
    return {
        'answer short': [[0, say(SHORT, turn=1)]],
        'answer three lines': grows(THREE, 2),
        'answer one after the other': grows(SHORT, 3) + [[500, sign('hear', 'and what about the other one, the big file from yesterday')]] + grows(THREE, 4) + [[400, AWAKE]] + grows(LIST, 5),
        'answer long': grows(LONG, 6),
        'answer list': grows(LIST, 7),
        'answer with an address': grows(URL, 8),
        'answer hindi': grows(HINDI, 9), 'answer kannada': grows(KANNADA, 10), 'answer tamil': grows(TAMIL, 11),
        'question two rows': [[0, sign('no', 'Was that for me?', 'say yes, or click')], [50, full('“send it to him and then the other thing as well”', title='', rows=['Yes, do it', 'No, I spoke to somebody else'])]],
        'question nine rows': [[0, full('Which profile?', title='Google Chrome', rows=[f'Profile number {n} with a longer name that goes on' for n in range(1, 10)])]],
        'question long words': [[0, full('Did you mean', title='“open the folder with the summer pictures from the last trip”', rows=['Summer-pictures-from-the-last-trip-final-version-2-with-all-the-edits.folder', 'The other one'])]],
        'reminder': [[0, full('Call the dentist and ask whether Thursday afternoon is still free, or else the week after', title='Reminder, it was due yesterday at 16:30', rows=['Done', 'In ten minutes', 'Tomorrow'], keep=True)]],
        'page title and text': [[0, full(LIST, title='Your workflows')]],
        'note one': [[0, note(x + w * .4, y + h * .4, 'Click here first')]],
        'note at every edge': [[200, note(a, b, t)] for (a, b), t in zip(near, ('This opens the menu', 'Your files are here', 'The last page, and there is more behind it', 'Settings', 'Type the name here and press return'))],
        'note close together': [[200, note(x + w * .45, y + 120 + n * 34, t)] for n, t in enumerate(('The name', 'The date of the trip', 'Who pays for it', 'How many people come', 'Anything else they should know before they go', 'Send'))],
        'note and answer': [[200, note(x + w - 220, y + 90, 'Press this to share it')], [200, note(x + w - 200, y + 200, 'This one saves it')]] + grows(THREE, 12),
        'answer and note': grows(THREE, 13) + [[300, note(x + w - 220, y + 90, 'Press this to share it')], [200, note(x + 60, y + 90, 'And this goes back')]],
        'note with long words': [[0, note(x + w * .7, y + h * .3, 'https://example.com/a/very/long/address/that-has-no-space-in-it')], [200, note(x + w * .2, y + h * .6, HINDI.split('\n')[1])]],
        'note beside a wide thing': [[0, note(x + 40, y + h * .3, 'This whole line is the address of the page', w - 80, 40)], [200, note(x + 40, y + h * .6, 'And this is the field where you type', w - 80, 40)]],
        'mark with words': [[0, {'a': 'ring', 'r': [x + w * .4, y + h * .4, 120, 40], 'text': 'Click here'}], [300, {'a': 'box', 'r': [x + w - 110, y + h - 60, 90, 30], 'text': 'Then this one, at the very end of the page'}]],
        'mark and answer': [[0, {'a': 'ring', 'r': [x + w - 260, y + 110, 120, 40], 'text': 'Share'}]] + grows(THREE, 14),
        'answer and mark': grows(LIST, 15) + [[300, {'a': 'ring', 'r': [x + w - 260, y + 110, 120, 40], 'text': 'Share'}], [300, {'a': 'box', 'r': [x + 40, y + 120, 160, 30], 'text': 'Your files'}]],
        'mark two in a row': [[0, {'a': 'ring', 'r': [x + w * .4, y + h * .4, 80, 30], 'text': 'This one first, and hold it for a second'}], [250, {'a': 'ring', 'r': [x + w * .4 + 110, y + h * .4, 80, 30], 'text': 'This one second, as soon as it turns blue'}]],
        'arrow with words': [[0, {'a': 'arrow', 'r': [x + w - 90, y + 30, 60, 24], 'text': 'The button is here'}], [250, {'a': 'arrow', 'r': [x + 20, y + h - 60, 60, 24], 'text': 'And the other one is down here'}]],
        'task short': [[0, {'a': 'task', 'text': 'Opening Downloads', 'r': r}]],
        'task and answer': [[0, {'a': 'task', 'text': 'Renaming the files of the summer trip, one after the other, and moving them to the new folder', 'r': r}]] + grows(THREE, 16),
        'task and long answer': grows(LIST, 17) + [[200, {'a': 'task', 'text': 'Renaming the files of the summer trip, one after the other', 'r': r}]],
        'sign with much heard': [[0, sign('hear', 'so I was thinking that we could take all the pictures of the trip and put them into one folder and then send the link to everybody who was there')], [200, say(THREE, turn=18)], [300, sign('think', 'so I was thinking that we could take all the pictures of the trip and put them into one folder and then send the link to everybody', 'one moment')]],
        'sign doing and task': [[0, sign('do', 'Moving 240 files to the folder of the trip', 'say stop to end it')], [100, {'a': 'task', 'text': 'Moving the pictures of the second day', 'r': r}], [200, say(THREE, turn=19)]],
        'typing': [[0, say(THREE, turn=20)], [200, {'a': 'type', 'on': True}], [300, {'a': 'task', 'text': 'Opening Downloads', 'r': r}], [300, {'a': '_types', 'text': 'please take all the pictures of the trip and put them into one folder, then make a small version of each, and then send the link to everybody who was there last summer'}], [300, note(x + w * .5, y + 70, 'This is the folder')]],
        'typing and question': [[0, {'a': 'type', 'on': True}], [300, full('Which profile?', title='Google Chrome', rows=['Work', 'Home', 'The one for the trip'])]],
        'call left': [[0, full(CALL, title='Call with Mira', sales=True, keep=True, side='left')], [300, note(x + 60, y + 120, 'Their address')]],
        'call right': [[0, full(CALL, title='Call with Mira', sales=True, keep=True, side='right')], [300, {'a': 'task', 'text': 'Writing down what they want', 'r': r}]],
        'say with choices': [[0, {'a': 'say', 'text': 'Which of these two folders do you mean? Both have the same name.', 'r': [x + w - 120, y + 60, 90, 60], 'choices': ['The one in Documents', 'The one on the desktop', 'Neither']}]],
        'say at the corner': [[0, {'a': 'say', 'text': 'This button down here sends it.', 'r': [x + w - 60, y + h - 40, 50, 30]}]],
        'numbers': [[0, {'a': 'tags', 'items': [{'n': n + 1, 'r': [round(a), round(b), 60, 26], 'label': f'A button with a rather long name, number {n + 1}'} for n, (a, b) in enumerate(near)]}], [100, {'a': '_hot'}]],
        'keys': [[0, {'a': 'keys', 'keys': ['ctrl', 'option', 'cmd', 'shift', 'space'], 'ms': 900}]],
        'everything at once': [[0, sign('do', 'Sorting the pictures of the trip', 'say stop to end it')], [100, {'a': 'task', 'text': 'Moving the pictures of the second day', 'r': r}], [100, note(x + w - 220, y + 90, 'They go in here')], [100, note(x + 200, y + 260, 'These were moved')], [100, {'a': 'ring', 'r': [x + w * .6, y + h * .7, 90, 30], 'text': 'New'}]] + grows(LIST, 21),
    }

# ---- what lies on what, and what is cut
LOOK = '''<script>addEventListener('error',e=>{document.title='ERR '+e.message});(()=>{
const JOBS=%s,SCALE=%s,res=[],nap=ms=>new Promise(r=>setTimeout(r,ms)),box=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]},over=(a,b,m=1)=>Math.min(a[2],b[2])-Math.max(a[0],b[0])>m&&Math.min(a[3],b[3])-Math.max(a[1],b[1])>m,cut=e=>e.textContent.slice(0,20);
/** Everything with words in it that can be seen now: its name, where it stands in the end, and the element. */
function there(){
  const all=[],on=e=>e.classList.contains('on')&&!e.classList.contains('dot');
  for(const id of ['card','jarvis','ask','task','say']){const e=document.getElementById(id);if(!on(e))continue;const [x,y,w,h]=stands(e),l=id==='jarvis'||id==='ask'?x-w/2:x;all.push([id,[l,y,l+w,y+h],e])}
  for(const e of document.querySelectorAll('#things .note:not(.out),#things .word:not(.out)')){const [x,y,w,h]=stands(e);all.push([(e.matches('.word')?'word ':'note ')+cut(e),[x,y,x+w,y+h],e])}
  for(const e of document.querySelectorAll('.tag em'))if(+getComputedStyle(e).opacity>.5)all.push(['name '+cut(e),box(e),e]);
  if(document.getElementById('keys').children.length)all.push(['keys',box(document.getElementById('keys')),null]);return all;
}
/** The words of an element as they are on the screen, line by line. */
function lines(e){const g=document.createRange(),out=[],w=document.createTreeWalker(e,4);while(w.nextNode()){if(w.currentNode.parentElement.closest('.cx,.x,.bar,[hidden]')||!w.currentNode.data.trim())continue;g.selectNodeContents(w.currentNode);out.push(...g.getClientRects())}return out.filter(r=>r.width>1&&r.height>1)}
function look(job,end){
  const all=there(),bad=new Set(),soft=new Set(),w=innerWidth,h=innerHeight;
  all.forEach(([n,a,e],i)=>{
    const out=Math.max(6-a[0],(n==='jarvis'?0:30)-a[1],a[2]-w+6,a[3]-h+6);if(out>0)bad.add(n+' over the edge of the screen by '+Math.round(out));
    all.forEach(([m,b],k)=>{if(k>i&&over(a,b))bad.add(n+' x '+m)});
    if(e&&end){const c=box(e),edge=lines(e).filter(r=>r.left<c[0]-1||r.right>c[2]+1||(n!=='card'&&n!=='ask'&&(r.top<c[1]-3||r.bottom>c[3]+3)));if(edge.length)bad.add('the words run out of '+n);
      if(n==='card')for(const p of e.querySelectorAll('p,.row,h4'))if(p.scrollWidth>p.clientWidth+1)bad.add('a line of the card is cut')}
  });
  // what a mark or a note is about has to be seen
  const c=all.find(a=>a[0]==='card');if(c&&end){for(const s of job.things)if(over(c[1],[s[0],s[1],s[0]+s[2],s[1]+s[3]],3))(job.full||c[2].dataset.side?soft:bad).add('the card hides what is meant');
    if(job.room&&!c[2].dataset.side){let n=0,all=0;for(let y=c[1][1]+6;y<c[1][3];y+=8)for(let x=c[1][0]+6;x<c[1][2];x+=8){all++;const [a,b,p,q]=job.r;n+=x>a+20&&x<a+p-20&&y>b+40&&y<b+q-20}if(n/all>.12)soft.add('the card lies on the words of the window, '+Math.round(100*n/all)+'%%')}}
  return [[...bad],[...soft]];
}
setTimeout(async()=>{
  document.body.dataset.at='begun';
  for(const job of JOBS){
    const during={},moves=[];let last=null,end=[[],[]];
    try{
      await stage.take([{a:'clear',what:'all'}]);await nap(420);if(job.fresh)nest=null;await stage.take([{a:'style',k:SCALE},...(job.ground?[job.ground]:[{a:'ground',at:[0,0],c:1,n:[0,0],lum:'',full:''}]),{a:'jarvis',state:'awake',text:'I am listening',small:'',dot:false}]);
      const clock=setInterval(()=>{for(const b of look(job,false)[0])during[b]=(during[b]||0)+1;const c=there().find(a=>a[0]==='card');if(c){if(last&&Math.hypot(c[1][0]-last[0],c[1][1]-last[1])>6)moves.push(c[1].map(Math.round));last=c[1]}},130);
      for(const [ms,q] of job.steps){if(ms)await nap(ms);if(q.a==='_types'){box2=document.querySelector('#ask textarea');box2.value=q.text;box2.dispatchEvent(new Event('input'))}else if(q.a==='_hot')for(const t of document.querySelectorAll('.tag'))t.classList.add('hot');else stage.take([q])}
      await nap(job.name==='keys'?500:1300);clearInterval(clock);end=look(job,true);
    }catch(e){end[0].push('ERR '+e.message)}
    res.push({name:job.name,end:end[0],soft:end[1],during,moves:moves.length,at:there().map(([n,a])=>[n,a.map(Math.round)])});
    if(job.stop)break;
  }
  document.body.dataset.res=JSON.stringify(res);if(JOBS[JOBS.length-1].stop)setInterval(()=>stage.take([{a:'state'}]),5000);
},40);let box2})()</script>'''
html = open(page + '/overlay.html', encoding='utf-8').read().replace('<script src="pen.js"></script>', '<script>\n' + open(page + '/pen.js', encoding='utf-8').read() + '</script>')
def extra():
    """A Chrome without a window keeps some points of the height for a bar that nobody sees. So many more are asked for, and the page is as high as the screen."""
    f = where + '/probe.html'; open(f, 'w').write('<body onload="document.body.dataset.h=innerHeight">'); out = dom.read([CHROME, '--headless=new', '--disable-gpu', '--no-first-run', f'--user-data-dir={where}/probe', '--window-size=1200,900', '--dump-dom', 'file://' + f]); m = re.search(r'data-h="(\d+)"', out); return 900 - int(m[1]) if m else 0
EXTRA = extra()
def things(steps): return [q['r'] for _, q in steps if q.get('a') in ('note', 'ring', 'box', 'arrow') and q['r'][2] < 400]
def look(name, jobs, size, at, picture=None):
    file = f'{where}/{re.sub("[^a-z0-9]+", "-", name)}'; back = f'background:#f4f4f4 url(file://{picture}) 0 0/100% 100%' if picture else 'background:#f4f4f4'
    with open(file + '.html', 'w', encoding='utf-8') as f: f.write(html.replace('</body>', LOOK % (json.dumps(jobs).replace('</', '<\\/'), size / 16) + '</body>').replace('background:transparent', back, 1).replace("img-src data:", 'img-src data: file:'))
    call = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--allow-file-access-from-files', f'--user-data-dir={file}-profile', f'--window-size={at[0]},{at[1] + (0 if picture else EXTRA)}', f'--virtual-time-budget={20000 if picture else 400000}']
    out = dom.read(call + ['--dump-dom'] + ([f'--screenshot={os.path.abspath(shots)}/{os.path.basename(file)}.png'] if picture else []) + ['file://' + file + '.html']); g = re.search(r'data-res="([^"]*)"', out); shutil.rmtree(file + '-profile', ignore_errors=True)
    return json.loads(g[1].replace('&quot;', '"').replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')) if g else [{'name': 'nothing came', 'end': [out[-200:]], 'soft': [], 'during': {}, 'moves': 0, 'at': []}]

names = [a for a in args if not a.startswith('-')]
KINDS = ('full', 'free', 'beside', 'middle', 'unknown')
def main():
    calls = []
    for s, at in SCREENS.items():
        for kind in KINDS:
            r, g, file = scene('full' if kind == 'unknown' else kind, *at); all = {n: p for n, p in parts(r, *at).items() if not names or any(a in n for a in names)}
            for size in SIZES:
                if only and only != f'{s}-{size}': continue
                jobs = [{'name': n, 'steps': p, 'ground': None if kind == 'unknown' else g, 'things': things(p), 'room': kind == 'beside' and s != 'small', 'full': kind in ('full', 'unknown'), 'r': r} for n, p in all.items()]
                if shots:
                    if only or (s, size) == ('air', 24): calls += [(f'{j["name"]} {kind} {s} {size}', [{**j, 'stop': True}], size, at, file) for j in jobs]
                else: calls.append((f'{s} {size} {kind}', jobs, size, at))
    if shots: os.makedirs(shots, exist_ok=True)
    bad, tell = 0, {}; total = 0
    with ThreadPoolExecutor(7) as pool: shows = list(pool.map(lambda c: look(*c), calls))
    for c, rows in zip(calls, shows):
        for x in rows:
            total += 1; wrong = {**{b: 'at the end' for b in x['end']}, **{b: f'{n} times on the way' for b, n in x['during'].items() if b not in x['end'] and n > 2}}; bad += bool(wrong)
            for b, when in wrong.items(): tell.setdefault((x['name'], re.sub(r'\d+', 'N', b)), []).append(f'{c[0]}{"" if when == "at the end" else " (" + when + ")"}: {b}')
            if loud:
                for b in x['soft']: tell.setdefault((x['name'], '(only to know) ' + re.sub(r'\d+', 'N', b)), []).append(f'{c[0]}: {b}')
                if x['moves'] > 1: tell.setdefault((x['name'], '(only to know) the card changed its place N times'), []).append(f'{c[0]}: {x["moves"]}')
    for (n, b), l in sorted(tell.items()): print(('      ' if b.startswith('(only') else 'BAD   ') + f'{n}: {b}  [{len(l)}x]  {l[0]}' + (f'  ...  {l[-1]}' if len(l) > 1 else ''))
    if '-at-all' in sys.argv: [print(c[0], x['name'], x['at'], x['end']) for c, rows in zip(calls, shows) for x in rows]
    print(f'{total - bad} good, {bad} bad' if bad else f'ALL GOOD, {total} times'); return bad
try: bad = main()
finally: shutil.rmtree(where, ignore_errors=True)
sys.stdout.flush(); os._exit(bool(bad))
