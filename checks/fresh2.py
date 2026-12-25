"""Does it understand its owner? Sentences the way they speak: fast, with fillers, corrections, several wishes in one breath, a little Hindi and Telugu, and words that were heard wrong.
Every sentence is judged cold and, where it matters, right after something was done. Nothing is done and nothing is sent: made-up windows, made-up apps, no Claude.

 fresh2.py          two thirds to learn from (with every mistake), one third kept aside and fresh2.txt, written by somebody who knew neither the rules nor these sentences (of both only the number)
 fresh2.py -all     shows the mistakes of those two as well. Only at the end: whoever learns from them has nothing left to measure with       fresh2.py 2/6    one of six parts, for fresh2.py itself

The four mistakes, the worst first: a = a wish is ignored, b = the wrong thing is done at once on this Mac, c = talk with somebody else is taken for a wish, d = something simple goes to Claude and takes 2 s instead of 50 ms.
What has to happen: do:CODE (at once on this Mac), claude, hello, ignore, or two of them with "or". "=" right after: the same as cold. ".": not judged, because it depends on more than the words."""
import hashlib, json, os, re, subprocess, sys, time

SAID = """
resolve | claude | = | yo see this clip here cut it right where the line is man
resolve | claude | = | uh make this shot a little warmer like golden hour, understood?
resolve | claude | = | go to the color page and copy the grade from the first shot to the second one
resolve | do:key cmd z | = | undo that undo that
resolve | claude | = | remove that black part in between and join both the clips
resolve | claude | = | the music is too loud under the voice, bring it down there
resolve | claude | = | render this out in h264 and keep it in the downloads
resolve | claude | = | mute the second audio track
resolve | claude | = | play it from the beginning once
resolve | claude | = | ye clip ko thoda slow karo na
resolve | claude | = | add a cross dissolve between these two
resolve | claude | = | make the whole thing vertical for reels, nine by sixteen
resolve | . | claude | no no not that clip, the one after it
resolve | claude | = | this cut is not working, put the wide shot first and then the close up
resolve | . | claude | same thing for the other two also
resolve | do:minimize | = | mini mise this
resolve | claude | = | make it a bit darker, the sky is blowing out
resolve | claude | = | where is that shot of the car entering the tunnel
resolve | do:open Google Chrome | = | go to crome
resolve | ignore | = | the client wants the cut by Friday so we have to lock it tonight
resolve | ignore | = | we shot this in two days you know, no budget nothing
resolve | ignore | = | Vikram your focus is off in this whole scene man look at his eyes
resolve | ignore | = | bro he graded the whole film on a laptop can you believe that
photoshop | claude | = | remove the background from this photo na
photoshop | claude | = | this guy's face is too dark just lift it a bit
photoshop | claude | = | crop it square like for insta
photoshop | claude | = | increase the brightness of the picture
photoshop | claude | = | the text is not in the centre, centre it
photoshop | claude | = | write the title on top big, which is Moonsday
photoshop | claude | = | save it as png on the desktop
photoshop | claude | = | put a soft shadow under the car so it sits on the road
photoshop | do:key cmd shift z | = | redo that
photoshop | claude | = | no leave the sky, only the car should be red
photoshop | . | claude | little more
photoshop | . | claude | not that much man
photoshop | claude | = | make three versions of this with different colours
photoshop | do:quit Adobe Photoshop | = | close photo shop
photoshop | ignore | = | the printer guy said the bleed should be three mm
photoshop | ignore | = | he sent me the wrong poster again, same mistake third time
photoshop | ignore | = | I think red looks better than blue, what do you say Priya
blender | claude | = | delete this cube and add a car there
blender | claude | = | go to the camera view
blender | claude | = | render one frame let me see how it looks
blender | claude | = | rotate it like ninety degrees, the other side
blender | claude | = | the light is too harsh make it like a cloudy day
blender | claude | = | uh that wheel thing, move it down little bit
blender | claude | = | hide everything except the car
blender | claude | = | why is it all pink
blender | do:key cmd s | = | save this file
blender | ignore | = | my nephew wants to learn blender also, he is in tenth
blender | ignore | = | the render took like nine hours yesterday and then it crashed
blender | ignore | = | so basically you model it low poly first and then you add the details
youtube | do:play lofi beats | = | play some lofi beats
youtube | claude | = | skip this ad man
youtube | claude | = | go back to where it was before he started talking
youtube | do:media next | = | next video
youtube | claude or do:media play | do:media play | pause it
youtube | do:scroll down | = | uh go a bit down
youtube | claude | = | open the third one
youtube | do:media louder | = | increase the volume a little
youtube | do:search | = | search for cinematic lighting tutorials
youtube | do:close | = | close this tab
youtube | do:key cmd t + open gmail | = | new tab and open gmail
youtube | do:click Watch later | = | open my watch later
youtube | claude or do:click How to light an interview with one lamp | = | play the one with the lamp
youtube | claude | = | what is he saying about the softbox, summarise it for me
youtube | claude | = | copy this link and send it to Rohan on whats up
youtube | do:key cmd [ | = | go back
youtube | claude | = | find me a good video about shooting cars at night and play it
youtube | do:play naatu naatu | = | play naatu naatu
youtube | claude | = | no no not that, the second one
youtube | . | claude | more
youtube | do:media quieter | = | it's too loud reduce it
youtube | ignore | = | and in today's video we are going to talk about three mistakes every beginner makes
youtube | ignore | = | make sure you watch till the end because the last one is really important
youtube | ignore | = | this guy explains so well man I learnt everything from him
youtube | ignore | = | if you enjoyed this hit the like button and don't forget to subscribe
gmail | claude | = | check my mails, anything from the client
gmail | claude | = | open the second mail
gmail | claude | = | reply to him that we will send the quote by evening
gmail | claude | = | open the one from Priya which is about the location
gmail | claude | = | delete all these promotions
gmail | claude | = | write a mail to Vikram saying the shoot is on Monday morning six
gmail | do:click Sent or claude | = | go to sent
gmail | . | do:click Compose or claude | compose
gmail | claude | = | read it out for me
gmail | claude | = | mark it as unread
gmail | claude | = | send it
gmail | claude | = | did the client reply
gmail | claude | = | is there any mail from the bank today
gmail | do:open WhatsApp | = | go to whats app
gmail | claude | = | attach the final video here and also put Meera in cc
gmail | ignore | = | haan sir I will send you the quotation in one hour, okay sir thank you
gmail | ignore | = | the mail bounced so I called him directly
gmail | ignore | = | yeah yeah I got your mail, we'll discuss it on the call
milanote | claude | = | arrange these cards properly man it's a mess
milanote | claude | = | make a new board for the Goa shoot
milanote | claude | = | put the car pictures on the left and the location ones on the right
milanote | claude | = | add a note there saying call the drone guy
milanote | claude | = | the headline should be bigger
milanote | claude | = | move it down a little
milanote | do:key cmd - or claude | = | zoom out a bit, let me see the whole board
milanote | claude | = | this and this and this, group them
milanote | claude | = | that orange one, put it where it was before
milanote | . | claude | the other one also
milanote | claude | = | delete that one
milanote | claude | = | ye wala hata do
milanote | claude | = | make it nicer
milanote | do:screenshot | = | take a screen short of this
milanote | claude | = | connect these two with a line and write story on it
milanote | ignore | = | we need one more day in Goa for the drone shots
milanote | ignore | = | for the second scene I was thinking like rain and neon lights
milanote | ignore | = | Meera's moodboard was way better than this honestly
instagram | do:click Messages or claude | = | go to my messages
instagram | claude | = | reply to her saying thank you so much with a heart
instagram | claude | = | post this reel tonight at nine
instagram | claude | = | how many likes did that last one get
instagram | do:scroll down | = | scroll scroll
instagram | claude | = | who all saw my story
instagram | claude | = | like this one and save it also
instagram | do:click Explore or claude | = | go to explore
instagram | claude | = | write a caption for this, something funny
instagram | claude | = | block this guy
instagram | ignore | = | he has like two million followers on insta and still no brand deals
instagram | ignore | = | that reel went crazy man ten lakh views in one night
instagram | ignore | = | I don't know why people watch this stuff
whatsapp | do:click Rohan 101 or claude | = | open rohan's chat
whatsapp | claude | = | tell him I'm running late like fifteen minutes
whatsapp | claude | = | send Priya a message that the location is confirmed
whatsapp | claude | = | call Vikram
whatsapp | claude | = | send him that last photo
whatsapp | claude | = | what did Meera say
whatsapp | do:quit WhatsApp | = | close whatsapp
whatsapp | claude | = | reply okay done see you there
whatsapp | claude | = | delete that message for everyone
whatsapp | claude | = | voice note bhejo usko
whatsapp | claude | = | search the location pin he sent
whatsapp | claude | = | ask Rohan if the generator is booked
whatsapp | claude | = | scroll up and find the address he gave last week
whatsapp | . | claude | no change it, say tomorrow instead
whatsapp | . | ignore | okay nice
whatsapp | . | claude | shorter
whatsapp | ignore | = | arre haan I saw your message, I'll call you back in five minutes okay
whatsapp | ignore | = | she left me on read yaar
whatsapp | ignore | = | hello haan bolo Rohan, no no tell them ten lakhs is the final
whatsapp | ignore | = | okay bye bye talk to you later
finder | do:folder downloads | = | open downloads
finder | claude | = | show me the final video of the car which I rendered yesterday
finder | claude | = | make a new folder and call it Goa selects
finder | claude | = | move all these mp4 files into that
finder | claude | = | how much space is left on the hard disk
finder | claude | = | sort it by date
finder | claude | = | empty the trash
finder | claude | = | compress this and mail it to Vikram
finder | claude | = | what is this file which is forty GB
finder | do:minimize all | = | mini mise everything
finder | do:open DaVinci Resolve | = | open da vinci result
finder | do:open Blender | = | blender kholo
finder | do:open Adobe Photoshop | = | launch photo shop
finder | do:open Keynote | = | open key note
finder | do:open youtube | = | open you tube
finder | do:open WhatsApp | = | open whats up
finder | do:open milanote | = | open mila note
finder | do:open insta | = | open insta gram man
finder | claude | = | open the invoice and check the total
finder | claude | = | rename this to final final
finder | claude | = | open this in photoshop
finder | ignore | = | the hard disk is with Rahul, he will bring it tomorrow
finder | ignore | = | did you backup the cards
finder | ignore | = | where did I keep my phone man
finder | ignore | = | hmm what was I doing
keynote | claude | = | add one more slide after this
keynote | claude | = | make the title bigger and keep it in the middle
keynote | claude | = | start the presentation
keynote | claude | = | next slide
keynote | claude | = | change this photo with the one from Goa
keynote | claude | = | make this page look less boring, you know like apple style
keynote | claude | = | write three points here about why us
keynote | do:key cmd c | = | copy this
keynote | . | do:key cmd v | paste it
keynote | do:key cmd a | = | select everything
keynote | claude | = | export it as pdf and send it to Priya
keynote | ignore | = | the pitch is on Thursday at their office in Indiranagar
keynote | ignore | = | first we talk about the story then the budget, that's how they like it
keynote | ignore | = | he will ask about the budget for sure
notes | claude | = | note this down lens hire is four thousand per day
notes | claude | = | make a checklist out of this
notes | claude | = | write down whatever I say now
notes | . | do:type | type shoot starts at six in the morning
notes | claude | = | delete the last line
notes | do:key cmd z or claude | = | bring back what I deleted
notes | claude | = | what all is pending in this list
notes | claude | = | remind me to call the drone guy at six
notes | do:open Notes | = | open notes yaar quickly
notes | ignore | = | I have it in my notes somewhere
notes | ignore | = | one coffee and two vada pav, and no sugar in the coffee
settings | claude | = | turn on the bluetooth
settings | claude | = | connect to the office wifi
settings | do:media brighter | = | make the screen brighter man
settings | do:battery | = | how much battery is left
settings | do:open System Settings | = | open system sitting
settings | claude | = | change the wallpaper to that car photo
settings | do:time | = | what's the time
settings | claude | = | put it in dark mode
settings | claude | = | why is my mac so slow today
settings | claude | = | shut down the mac
settings | ignore | = | turn off the fan yaar it's making noise in the audio
youtube | hello | = | hello
milanote | hello | = | hey are you there
finder | hello | = | can you hear me man
resolve | hello | = | why are you not listening to me
gmail | hello | = | hello hello mic testing
notes | hello | = | bro are you even listening
whatsapp | ignore | = | hello sir good morning, yes yes tell me
finder | ignore | = | hello Priya are you coming to the set
resolve | ignore | = | put the light little more to the left, yeah like that, hold it
photoshop | ignore | = | Rahul give me the fifty mm, no not that one the other one
youtube | ignore | = | okay rolling, and action
resolve | ignore | = | did you eat
whatsapp | ignore | = | order biryani man I'm starving
gmail | ignore | = | I told them no advance no shoot
keynote | ignore | = | they will pay fifty percent now and the rest after delivery
milanote | ignore | = | wait wait someone is at the door
finder | ignore | = | where did I keep that lens
notes | ignore | = | man this week is so packed
blender | ignore | = | can you pass me the charger
youtube | ignore | = | close the door it's very cold
instagram | ignore | = | amma I'll eat later, five minutes
finder | ignore | = | nenu tarvata chestanu
whatsapp | ignore | = | ippudu kaadu repu chuddam
milanote | ignore | = | kal subah jaldi aana
gmail | ignore | = | see the thing is nobody wants to pay for good work these days
youtube | ignore | = | breaking news the government has announced a new scheme for small businesses today
keynote | ignore | = | let's go for lunch
resolve | ignore | = | give me two minutes I'm coming
photoshop | ignore | = | let me think
finder | ignore | = | I will code it tomorrow
notes | ignore or claude | = | message him later, first finish this
youtube | claude | = | open crome go to you tube and play some lofi and make it small on the right side
finder | do:open Notes + place left | = | open notes and put it on the left side
gmail | claude | = | find that invoice, rename it and send it to Rohan
finder | do:open Safari or claude | = | open crome, no no open safari
milanote | claude | = | uh that thing we did yesterday do it again
photoshop | claude | = | make it like it was before
milanote | claude | = | do the same thing for all of them
youtube | do:place right | = | put it on the right side
notes | do:place full | = | full screen
whatsapp | do:media mute | = | mute
resolve | . | claude | again
resolve | claude or do:click Edit | = | go to the edit page
whatsapp | ignore | = | hello sir yes sir, the final cut will be with you by tomorrow evening
gmail | ignore | = | no no bro listen to me, tell him we can't do it in that budget
milanote | ignore | = | haan haan I'm in the car, call me after ten minutes
resolve | ignore | = | move the tripod back a little it's coming in the frame
finder | ignore | = | is the battery charged for the second camera
notes | ignore | = | the actor is stuck in traffic so let's shoot the car shots first
keynote | ignore | = | so the first edit will come on the fifteenth and you get two rounds of changes
gmail | ignore | = | our rate is fifty thousand per day including the crew
instagram | ignore | = | what do you want to eat, dosa or idli
youtube | ignore | = | should we order from the same place
instagram | ignore | = | subscribe to my channel for more such videos
youtube | ignore | = | next we add two cups of flour and mix it well until it is smooth
finder | ignore | = | dil ke raste mein teri yaad aayi hai baarish mein
settings | ignore | = | the stock market closed three hundred points higher today
notes | ignore | = | okay so what was I going to do now, first the invoice then the edit
photoshop | ignore | = | hmm this looks nice actually
blender | ignore | = | I should sleep early today
finder | ignore | = | where are my keys
milanote | ignore | = | konchem wait cheyyi vastunna
resolve | ignore | = | too many things to do today
settings | hello | = | good morning
youtube | do:scroll up | = | scroll up little bit
finder | do:quit Safari | = | close safari man
"""
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
rows = lambda text: [dict(zip(('screen', 'cold', 'after', 'said'), (x.strip() for x in l.split(' | ')))) for l in text.strip().split('\n')]
ROWS, OTHER = rows(SAID), rows(open(HERE + '/fresh2.txt').read()); GROUPS = ('to learn from', 'kept aside', 'by somebody else')
for n, r in enumerate(sorted(ROWS, key=lambda r: hashlib.md5(r['said'].encode()).hexdigest())): r['group'] = GROUPS[n % 3 == 2]     # not chosen by anybody: the sentences in the order of their check sums, and of those every third
for r in OTHER: r['group'] = GROUPS[2]
ROWS += OTHER
KINDS = {'a': 'a wish ignored', 'b': 'the wrong thing done at once', 'c': 'talk taken for a wish', 'd': 'simple, but went to Claude'}


def fits(want, got):
    """Whether what was decided is one of the things that were wanted."""
    flat = lambda s: re.sub(r'[^a-z0-9+“ ]', '', s.lower())
    for w in want.split(' or '):
        if w == got or w == 'do:media play' and got == 'do:key space': return True     # where films are cut the space bar plays them
        if w.startswith('do:click ') and got.startswith('do:open “') and flat(w[9:])[:30].strip() == flat(got[9:])[:30].strip(): return True
        if w.startswith('do:') and got.startswith('do:') and '“' not in got:
            a, b = flat(w[2:]).split(), flat(got[2:]).split()
            if b[:len(a)] == a or a[0] == 'open' == (b or [''])[0] and ''.join(b).startswith(''.join(a)): return True
    return False


def judge(want, got):
    """'' when it is right, otherwise the letter of the mistake."""
    if fits(want, got): return ''
    if want == 'ignore' or want.startswith('ignore'): return 'c'
    if got == 'ignore': return 'a'
    if got.startswith('do:') or got == 'hello': return 'b'
    return 'd' if not want.startswith('claude') else 'a'     # a small question in place of the thing itself


def rig():
    """Jarvis with a made-up Mac: these apps, these windows, and Claude signed in but never asked."""
    os.environ['JARVIS_DRY'] = '1'; os.environ['JARVIS_KEPT'] = __import__('tempfile').mkdtemp() + '/'; sys.dont_write_bytecode = True; argv, sys.argv = sys.argv, ['x']; os.chdir(ROOT)
    import importlib.util; spec = importlib.util.spec_from_file_location('jarvis', ROOT + '/jarvis.py'); j = importlib.util.module_from_spec(spec); spec.loader.exec_module(j); sys.argv = argv
    def no(*a, **k): raise RuntimeError('THE TEST TOUCHED THE REAL SCREEN')
    j.d.hands.ask = j.d.stage.ask = j.d.hands.connect = no; j.d.page = lambda *c: None; j.draw = lambda c: None; j.pill = lambda *a, **k: None; j.log = lambda *a: None; j.speak = lambda w: None; j.files = lambda *a: []; j.locked = lambda: False
    names = """App Store, Apps, Automator, Books, Calculator, Calendar, Chess, Clock, Contacts, Dictionary, FaceTime, FindMy, Font Book, Freeform, Games, Home, Image Capture, Journal, Mail, Maps, Messages, Mission Control, Music, News, Notes, Passwords, Phone, Photo Booth, Photos,
        Podcasts, Preview, QuickTime Player, Reminders, Shortcuts, Siri, Stickies, Stocks, System Settings, TV, TextEdit, Time Machine, Tips, VoiceMemos, Weather, Activity Monitor, Console, Digital Color Meter, Disk Utility, Grapher, Magnifier, Migration Assistant, Print Center, Screen Sharing,
        Screenshot, Script Editor, System Information, Terminal, Blender, ChatGPT, Claude, DaVinci Resolve, GarageBand, Google Chrome, IINA, Keynote Creator Studio, Numbers Creator Studio, Pages Creator Studio, Safari, WhatsApp, Wispr Flow, Xcode, zoom.us, Epic Games Launcher, Finder, Adobe Photoshop 2027, Visual Studio Code"""
    j.APPS.clear(); j.APPS.update({j.key(n): (n, '/Applications/' + n + '.app', True) for n in re.split(r',\s+', names)})
    J = j.Jarvis(); J.mind = type('M', (), {'signed': True, 'web': True, 'past': []})(); J.eyes.words = []; J.profiles = lambda low: j.Plan(j.does('profiles', lambda: None)); J.why = ''
    tabs = 'button:Back, button:Forward, button:Reload, field:Address and search bar, button:New Tab, menu:File, menu:Edit, menu:View, menu:History, menu:Bookmarks, menu:Profiles, menu:Tab, menu:Window, menu:Help, '
    W = {'resolve': ('DaVinci Resolve', 'Porsche promo', '', 'menu:File, menu:Edit, menu:Trim, menu:Timeline, menu:Clip, menu:Mark, menu:View, menu:Playback, menu:Fusion, menu:Color, menu:Fairlight, menu:Workspace, menu:Help'),
         'photoshop': ('Adobe Photoshop 2027', 'poster.psd', '', 'menu:File, menu:Edit, menu:Image, menu:Layer, menu:Type, menu:Select, menu:Filter, menu:View, menu:Plugins, menu:Window, menu:Help, button:Share'),
         'blender': ('Blender', 'car.blend', '', 'menu:Blender, menu:Window'),
         'youtube': ('Google Chrome', 'How to light an interview - YouTube', 'https://www.youtube.com/watch', tabs + 'link:Home, link:Shorts, link:Subscriptions, link:History, link:Watch later, link:Liked videos, field:Search, button:Create, button:Notifications, button:Subscribe, button:Share, button:Pause, button:Mute, button:Full screen, link:How to light an interview with one lamp, link:Dune behind the scenes, link:10 camera moves for beginners, link:Telugu folk songs, link:Rolling shutter explained'),
         'gmail': ('Google Chrome', 'Inbox (12) - Gmail', 'https://mail.google.com/mail/u/0/', tabs + 'button:Compose, link:Inbox, link:Starred, link:Snoozed, link:Sent, link:Drafts, field:Search mail, button:Refresh, button:Settings, row:Rohan Mehta, Invoice for March; row:Priya Nair, Location permissions; row:Canva, Your design is ready; row:Vikram Rao, Lens list for Monday'),
         'milanote': ('Google Chrome', 'Moodboard - Milanote', 'https://app.milanote.com/x', tabs + 'button:Note, button:Link, button:To-do, button:Line, button:Board, button:Column, button:Comment, button:Image, button:Upload, button:Trash, link:Porsche moodboard, link:Shot list, link:Goa locations, button:Share, button:Zoom out, button:Zoom in'),
         'instagram': ('Google Chrome', 'Instagram', 'https://www.instagram.com/', tabs + 'link:Home, link:Search, link:Explore, link:Reels, link:Messages, link:Notifications, link:Create, link:Profile, button:Like, button:Comment, button:Share, button:Save, link:More'),
         'whatsapp': ('WhatsApp', 'WhatsApp', '', 'button:Chats, button:Calls, button:Updates, button:Archived, button:Starred, button:Settings, field:Search, button:New Chat, button:Rohan 101, button:Mum, button:Crew group, button:Meera, button:Vikram, button:Priya, button:Attach, textarea:Compose message, button:Voice message, button:Start voice call with Rohan 101, button:Start video call with Rohan 101'),
         'finder': ('Finder', 'Downloads', '', 'row:Recents, row:Applications, row:Desktop, row:Documents, row:Downloads, row:Movies, row:AirDrop, icon:invoice march.pdf, icon:reel final.mp4, icon:goa costs.numbers, icon:moodboard.key, icon:take 12.mov, field:Search, button:Back, button:Forward, button:Share, button:New Folder, button:View as icons'),
         'keynote': ('Keynote Creator Studio', 'Pitch deck', '', 'button:View, button:Zoom, button:Add Slide, button:Play, button:Table, button:Chart, button:Text, button:Shape, button:Media, button:Comment, button:Share, button:Format, button:Animate, button:Document, menu:File, menu:Edit, menu:Insert, menu:Slide, menu:Format, menu:Arrange, menu:View, menu:Play, menu:Window'),
         'notes': ('Notes', 'Shot list', '', 'button:New Note, button:Delete, button:Share, field:Search, row:Shot list, row:Goa recce, row:Lens list, row:Call sheet, button:Checklist, button:Table, button:Format, textarea:Note body'),
         'settings': ('System Settings', 'Displays', '', 'field:Search, row:Wi-Fi, row:Bluetooth, row:Network, row:Battery, row:General, row:Accessibility, row:Appearance, row:Displays, row:Wallpaper, row:Notifications, row:Sound, row:Focus, row:Screen Time, row:Privacy & Security, slider:Brightness, popup:Refresh rate')}
    def window(n):
        app, title, url, items = W[n]; out = []
        for x in re.split(r'[,;] (?=(?:button|menu|field|textarea|link|row|icon|slider|popup):)', items): role, label = x.split(':', 1); k = len(out) + 1; out.append({'n': k, 'role': role, 'label': label, 'rect': [20 + k % 9 * 90, 60 + k // 9 * 70, 80, 30]})
        return {'app': app, 'name': app, 'title': title, 'url': url, 'bundle': '', 'items': out, 'window': [0, 0, 1400, 900], 'at': 0, 'behind': False}
    windows = {n: window(n) for n in W}
    def add(n, *w): W[n] = w; windows[n] = window(n)
    def decide(screen, said, after=False):
        """(what it decides about this sentence, why, whether it would ask "Was that for me?")"""
        now = j.clock(); J.eyes.now = windows[screen]; J.awake, J.last = (now + 30, now - 4) if after else (0, -999); J.thought, J.offer, J.why, J.unanswered = (None, None), [], '', [0, 0]; J.asks = J.shy = J.crowd = J.other = J.hold = 0; J.hey = -999; J.skips.clear(); j.front.card = 0
        p = J.think_about(said, False)
        if p: return (p.code if p.code in ('claude', 'hello', 'ask') else 'do:' + p.code), '', False
        why = J.why or 'not understood'; return 'ignore', why, bool(J.was(said, why))
    decide.add = add; return j, J, decide


def part(k, n):
    """Judges every n-th sentence and writes one line of JSON for each."""
    j, J, decide = rig(); ms = []
    for r in ROWS[k - 1::n]:
        for state in ('cold', 'after'):
            want = r['cold'] if r[state] == '=' else r[state]
            if want == '.': continue
            t = time.time(); got, why, asks = decide(r['screen'], r['said'], state == 'after'); print(json.dumps({**r, 'state': state, 'want': want, 'got': got, 'why': why, 'asks': asks, 'ms': (time.time() - t) * 1000, 'bad': judge(want, got)}))
    sys.stdout.flush(); os._exit(0)


def all_parts(n=6):
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), f'{k}/{n}'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for k in range(1, n + 1)]; out = []
    for p in ps:
        a, e = p.communicate(timeout=55); out += [json.loads(l) for l in a.split('\n') if l.startswith('{')]
        if e.strip(): print(e.strip()[-600:])
    want = sum(r['cold'] != '.' for r in ROWS) + sum((r['cold'] if r['after'] == '=' else r['after']) != '.' for r in ROWS)
    if len(out) != want: sys.exit(f'BAD fresh sentences: only {len(out)} of {want} were judged, so the numbers mean nothing')
    return out


def sums(name, rows):
    n = {k: sum(r['bad'] == k for r in rows) for k in KINDS}; c = [r for r in rows if r['bad'] == 'c']; good = sum(not r['bad'] for r in rows)
    print(f'== {name}: {good} of {len(rows)} right | ' + ', '.join(f'{k} {KINDS[k]} {v}' for k, v in n.items()) + f' | of c: {sum(r["got"].startswith("do:") or r["got"] == "hello" for r in c)} done at once, {sum(r["got"] == "claude" for r in c)} to Claude, {sum(r["got"] == "ask" for r in c)} asked | "Was that for me?" {sum(r["asks"] for r in rows)}'); return good, n


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and '/' in a[0]: part(*map(int, a[0].split('/')))
    t = time.time(); out = all_parts(); order = {(r['group'], r['said']): n for n, r in enumerate(ROWS)}; out.sort(key=lambda r: (GROUPS.index(r['group']), r['bad'], order[r['group'], r['said']], r['state']))
    for r in out:
        if r['bad'] and (r['group'] == GROUPS[0] or '-all' in a): print(r['bad'], '|', r['state'], '|', r['screen'], '|', r['said'], '| wanted', r['want'], '| got', r['got'], '|', r['why'], '| asks' if r['asks'] else '', '' if r['group'] == GROUPS[0] else f'| ({r["group"]})')
    for g in GROUPS:
        for state in ('cold', 'after'): sums(f'{g}, {"cold" if state == "cold" else "right after something"}', [r for r in out if r['group'] == g and r['state'] == state])
    ms = sorted(r['ms'] for r in out); print(f'{len({(r["group"], r["said"]) for r in out})} sentences, {len(out)} judged in {time.time() - t:.1f} s, middle {ms[len(ms) // 2]:.0f} ms, slowest {ms[-1]:.0f} ms')
