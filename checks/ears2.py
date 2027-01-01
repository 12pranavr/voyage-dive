"""What the real Claude makes of words that came in pieces, were heard by two ears, or were said right after Jarvis was woken. Only words, made up, and a made-up window without a picture: nothing is done, nothing is read from this Mac.
ears2.py runs all and ears2.py second only one group. Every line is one question and counts toward the limits of the owner's plan (about forty in all)."""
import os, re, sys, time, threading
HERE = os.path.dirname(os.path.abspath(__file__)); os.environ['JARVIS_KEPT'] = __import__('tempfile').mkdtemp() + '/'; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(HERE)); import mind
W = {'youtube': 'IN FRONT: Google Chrome, "YouTube - Google Chrome", https://www.youtube.com/\n1 field "Search" at 600,34\n2 button "Search" at 930,34\n3 link "Home" at 60,100\n4 link "How to fix a puncture" at 385,205',
     'notes': 'IN FRONT: Notes, "Shopping"\n1 button "New Note" at 60,40\n2 textarea "Note body" at 700,400 says "eggs, milk"',
     'finder': 'IN FRONT: Finder, "Downloads"\n1 row "Downloads" at 60,200\n2 icon "cake photos" at 300,200\n3 icon "invoice march.pdf" at 420,200'}
ears = lambda text, tongue='Kannada': f'\nThe same words from the second ears: {tongue} "{text}".'
left = lambda text: f'\nJust before: "{text}" was not finished (they said something new). Done: nothing yet. You were in the middle of it. If the new words do not stop or replace it, finish it as well, even if they were not for you.'
click, bare, back = ', right after they woke you with a click', ', without your name', ', without your name, and what came after it was for somebody else'
SKIP = r'^skip'
SCENES = [     # group, window, how, the first ears, what else stands there, what has to be in the answer, what must not
    ('second', 'youtube', '', 'play the trailer of that film with yes', ears('Play the trailer of that film with Yash.'), 'yash', r'\byes\b'),
    ('second', 'youtube', '', 'search the mileage of the Tata pan', ears('Search the mileage of the Tata Punch.'), 'punch', r'\bpan\b'),
    ('second', 'youtube', '', 'play the title song of the film Jersey', ears('Play the title song of the film Jailer.'), 'jailer', 'jersey'),
    ('second', 'youtube', '', 'find a video about the neck son how much is the boot space', ears('Find a video about the Nexon, how much is the boot space.'), 'nexon', 'neck son'),
    ('second', 'notes', '', 'add two kilos of flower and one pack of east', ears('Add two kilos of flour and one pack of yeast.'), 'flour.*yeast', 'flower'),
    ('second', 'youtube', '', 'search how to shoot a card in the rain', ears('Search how to shoot a car in the rain.'), r'\bcar\b', r'\bcard\b'),
    ('second', 'youtube', '', 'show me a tutorial for blander about water', ears('Show me a tutorial for Blender about water.'), 'blender', 'blander'),
    ('second', 'youtube', '', 'I have done dinner find a song for the end of it', ears('I have a train film, find a song for the end of it.'), 'train|film|cinematic|credits', 'dinner'),
    ('second', 'youtube', '', 'explain me which grid of sandpaper I should take first', ears('Explain me which grit of sandpaper I should take first.'), r'grit|\b\d\d\b', r'\bgrid\b'),
    ('second', 'finder', '', 'so the tailor is standing leather and which needle should he take for it', ears('So the tailor is stitching leather and which needle should he take for it.'), 'needle|leather', SKIP),
    ('first', 'youtube', '', 'search for the railway museum in Mysore', ears('Search for the rail way mew zee um in my sore.'), 'museum.*mysore|mysore.*museum', 'sore.$'),
    ('first', 'finder', '', 'open the cake photos', ears('ಓಪನ್ ದ ಕೇಕ್ ಫೋಟೋಸ್'), 'open|double|2|cake', SKIP),
    ('first', 'youtube', '', 'Nange ondu cycle video torsu', ears('ನನಗೆ ಒಂದು ಸೈಕಲ್ ವಿಡಿಯೋ ತೋರಿಸು'), 'cycl|bicycle', SKIP),
    ('first', 'notes', '', 'idu kelage bread antha bari', ears('ಇದರ ಕೆಳಗೆ ಬ್ರೆಡ್ ಅಂತ ಬರಿ'), 'bread', SKIP),
    ('woken', 'finder', click, 'how are you', '', '^say', SKIP), ('woken', 'youtube', click, 'long time no see', '', '^say', SKIP), ('woken', 'notes', click, 'are you ready', '', '^say', SKIP), ('woken', 'finder', bare, 'mom I am coming in five minutes', '', SKIP, '^say'),
    ('pieces', 'youtube', bare, 'and then the bicycle was standing in the rain all night', left('can you find me a recipe for a mango cake'), 'mango', None),
    ('pieces', 'youtube', bare, 'yeah tell her I am coming down', left('see I want to repair the brakes of my cycle … so find me a good video for that'), 'brake', None),
    ('pieces', 'youtube', '', 'see the thing is I want to make a cake for my sister and she does not like chocolate at all so maybe something with mango in it and it should be ready in one hour can you find me a recipe for that with a picture of how it looks', '', 'mango', SKIP),
    ('pieces', 'youtube', '', 'find me a good video about fixing the brakes of a cycle no no keep it on the table I am coming in five minutes', '', 'brake', SKIP),
    ('talk', 'youtube', '', 'he was telling me that the train was late and then we all went home by bus and mummy had made dosa for everybody so we ate and slept', '', SKIP, '^say'),
    ('talk', 'finder', '', 'the cake was too sweet no I did not like it you ask her also she will tell the same thing and the candles were all broken', '', SKIP, '^say'),
    ('talk', 'notes', '', 'are you coming on Sunday or not tell me now only because I have to book the bus and last time you told me so late', '', SKIP, '^say'),
    ('back', 'youtube', back, 'can you find me a recipe for a mango cake', '', 'mango', SKIP), ('back', 'youtube', back, 'he was telling me that the train was late and then they all went home by bus', '', SKIP, '^say'),
    ('back', 'finder', back, 'did they bring the cake already or is it still in the shop', '', SKIP, None)]
def one(r, out):
    group, window, how, said, more, want, never = r; m = mind.Mind(); m.web = True; m.version, m.ai = 5, False; lines = []; began = time.time(); first = None
    try:
        m.start(False); n = m.ask(f'They said{how}: "{said}"{more}\n{W[window]}')
        while time.time() - began < 60:
            if not m.lines: time.sleep(.02); continue
            k, line = m.lines.popleft()
            if k != n: continue
            if line is None: break
            first = first or time.time() - began; lines.append(line.strip())
    finally: m.p and m.p.kill()
    text = '\n'.join(x for x in lines if x); ok = bool(re.search(want, text, re.I | re.M | re.S)) and not (never and re.search(never, text, re.I | re.M)); out.append((group, ok, said, text, first or 0, m.trouble, m.cost))
if __name__ == '__main__':
    if not os.path.exists(mind.YES): sys.exit('its owner has not said yes to Claude, so nothing is asked')
    out, all_ = [], [r for r in SCENES if not sys.argv[1:] or r[0] in sys.argv[1:]]
    for k in range(0, len(all_), 6):
        ts = [threading.Thread(target=one, args=(r, out)) for r in all_[k:k + 6]]; [t.start() for t in ts]; [t.join() for t in ts]
    for g, ok, said, text, first, why, _ in sorted(out): print('ok ' if ok else 'BAD', g, '|', said[:70], '|', text.replace('\n', ' / ')[:200], f'| {first:.1f} s', why)
    print(f'{sum(o[1] for o in out)} of {len(out)} right, first line after {sorted(o[4] for o in out)[len(out) // 2]:.1f} s in the middle, API value {sum(o[6] for o in out):.2f} dollars'); sys.stdout.flush(); os._exit(0)
