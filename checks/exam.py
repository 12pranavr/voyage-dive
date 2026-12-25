import json, subprocess, sys, time, re
B = sys.argv[1] if len(sys.argv) > 1 else './brain'
S = {
 'chrome': ('Google Chrome', 'Home - YouTube', "Back, Forward, Reload, Address and search bar, Profile: Voyage, New Tab, Home, Shorts, Subscriptions, Library, History, Watch later, Liked videos, Trending, Music, Gaming, Search, Create, Notifications, V12 engine explained, How to price a biscuit, Relaxing rain sounds, Basketball highlights, Sign out"),
 'whatsapp': ('WhatsApp', 'WhatsApp', "Chats, Calls, Updates, Archived, Starred, Settings, Search, New Chat, Rohan 101, Mum, Voyage Team, Meera, Attach, Compose message, Voice message, Start voice call with Rohan 101, Start video call with Rohan 101"),
 'finder': ('Finder', 'Downloads', "Recents, Applications, Desktop, Documents, Downloads, AirDrop, invoice march.pdf, reel final.mp4, biscuit costs.numbers, voyage-dive, live-whiteboard, Search, Back, Forward, Share, View as icons, New Folder"),
 'freeform': ('Freeform', 'Biscuit business', "New Board, All Boards, Recents, Shared, Favourites, Shapes, Pen, Text Box, Sticky Note, Insert Media, Share, Zoom In, Zoom Out, Delete Board"),
}
Q = [('chrome', 'can you go a little bit down', 'scroll', 'down'), ('chrome', 'uh I want to see the things I saved for later', 'click', 'watch later'), ('chrome', 'open that music thing', 'click', 'music'), ('chrome', 'play the one about the engine', 'click', 'v12'),
 ('chrome', 'take me to instagram', 'open', 'insta'), ('chrome', 'show me what I liked', 'click', 'liked'), ('chrome', 'go to the very end', 'scroll', 'bottom'), ('chrome', 'yo make it louder', 'media', 'louder'), ('chrome', 'I am not able to hear', 'media', 'louder'), ('chrome', 'what is this page about', 'answer', '.'),
 ('chrome', 'yeah so I told him we will do it tomorrow', 'none', ''), ('chrome', 'one more tab', 'key', 'new tab'), ('chrome', 'where can I see my notifications', 'click|answer', 'notif'), ('chrome', 'no go back man', 'key|click', 'back'),
 ('whatsapp', 'open my mum chat', 'click', 'mum'), ('whatsapp', 'call rohan', 'click', 'voice call'), ('whatsapp', 'I want to see rohan on video', 'click', 'video call'), ('whatsapp', 'write hey are you coming today', 'type', 'coming today'), ('whatsapp', 'who are the people here', 'answer', 'rohan|mum'), ('whatsapp', 'go to the team chat', 'click', 'team'),
 ('whatsapp', 'put it in the right side', 'window', 'right'), ('whatsapp', 'I want this in full screen', 'window', 'full'), ('whatsapp', 'send him the file', 'click', 'attach'), ('whatsapp', 'bro did you eat', 'none', ''),
 ('finder', 'open the invoice', 'click|open', 'invoice'), ('finder', 'show me the biscuit costs', 'click|open', 'biscuit'), ('finder', 'I need a new folder', 'click', 'new folder'), ('finder', 'open freeform for me please', 'open', 'freeform'), ('finder', 'I want to edit the video in resolve', 'open', 'resolve'), ('finder', 'get rid of this window', 'window', 'close'), ('finder', 'hide it for now', 'window', 'min|hide'), ('finder', 'what files do I have', 'answer', 'invoice|reel'),
 ('freeform', 'I want to draw', 'click', 'pen'), ('freeform', 'add a small note there', 'click', 'sticky'), ('freeform', 'oh wrong take that back', 'key', 'undo'), ('freeform', 'make it bigger I cannot see', 'click', 'zoom in'), ('freeform', 'find out how much flour costs in Bangalore', 'search', 'flour'), ('freeform', 'start a new one', 'click', 'new board'), ('freeform', 'open youtube and', 'open', 'youtube'), ('freeform', 'hmm okay okay', 'none', '')]
p = subprocess.Popen([B], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1); assert json.loads(p.stdout.readline())['ready']
good, ms, now = 0, [], None
for i, (s, said, do, what) in enumerate(Q):
    a, t, items = S[s]
    p.stdin.write(json.dumps({'screen': f'In front: {a}, window "{t}".\nOn the screen: {items}'}) + '\n'); time.sleep(.3 if s != now else .12); now = s
    p.stdin.write(json.dumps({'id': i, 'said': said}) + '\n'); r = json.loads(p.stdout.readline())
    ok = re.fullmatch(do, r['do']) and (do == 'none' or re.search(what, r['what'], re.I)); good += bool(ok); ms.append(r.get('ms', 0))
    if not ok or '-v' in sys.argv: print('  ' if ok else 'X ', s, '|', said, '->', r['do'], '|', r['what'][:90], '|', r.get('ms'), r.get('why', ''))
ms.sort(); print(f'{good} of {len(Q)} right, middle {ms[len(ms)//2]} ms, slowest {ms[-1]} ms')
