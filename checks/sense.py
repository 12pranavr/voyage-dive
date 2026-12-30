# What a sentence means, one rule after the other, on made-up windows with made-up apps (fresh2.py has them). fresh2.py measures how good it is on the whole, this one keeps what has been put right.
# sense.py heard: only the names that were heard wrong. Nothing is done and Claude is not asked.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fresh2
groups = sys.argv[1:]; j, J, decide = fresh2.rig(); bad = good = 0
def check(group, screen, want, *said, after=False):
    """All of these sentences, in this window, have to come out like this. "not:do" means anything but something done at once on this Mac."""
    global bad, good
    if groups and group not in groups: return
    for x in said:
        got, why, _ = decide(screen, x, after); ok = not got.startswith('do:') if want == 'not:do' else got != 'ignore' if want == 'not:ignore' else got.startswith('do:' + want[5:]) if want.startswith('only:') else fresh2.fits(want, got)
        good += ok; bad += not ok
        if not ok: print('BAD', group, '|', screen, '| right after |' if after else '|', x, '| wanted', want, '| got', got, '|', why)

# ---- names and commands that were written down wrong
for want, *said in (('open Google Chrome', 'open crome', 'open krome man', 'launch chrom', 'open crowne'), ('open DaVinci Resolve', 'open da vinci result', 'open davinci result', 'start the vinci resolve', 'open da vinchi resolve', 'open da vinci'),
                    ('open Adobe Photoshop', 'open photo shop', 'launch foto shop', 'open photo shop please', 'switch to photo stop'), ('open WhatsApp', 'open whats up', "open what's up", 'open vats app', 'open watsapp', 'open what sap', 'go to whats up'), ('open Blender', 'open blander', 'open blend her', 'start blinder'),
                    ('open youtube', 'open you tube', 'open u tube', 'go to your tube', 'open the you tube'), ('open instagram', 'open insta gram', 'open instant gram', 'open instagrams'), ('open milanote', 'open mila note', 'open milan note', 'go to me la note', 'open mela note'), ('open gmail', 'open g mail', 'open gee mail', 'open jee mail'),
                    ('open linkedin', 'open link din', 'open linkdin'), ('open netflix', 'open net flicks', 'open net flix'), ('open pinterest', 'open pin interest', 'open printerest'), ('open facebook', 'open face book'), ('open higgsfield', 'open higgs field', 'open hicks field'), ('open Finder', 'open find her'),
                    ('open Keynote', 'open key note'), ('open System Settings', 'open system sitting', 'open system setting'), ('open Safari', 'open safary'), ('open FaceTime', 'open face time'), ('quit WhatsApp', 'close whats up', 'close watsapp'), ('quit Blender', 'close blander', 'quit blend her'), ('quit DaVinci Resolve', 'close da vinci result'),
                    ('minimize', 'mini mise', 'mini mise this', 'mini mice it', 'mini mize this window'), ('minimize all', 'mini mise everything', 'mini mise all the windows'), ('screenshot', 'screen short', 'take a screen short', 'take a screen short of this', 'take a screen shirt'), ('place full', 'full scream', 'make it full scream'), ('scroll down', 'school down', 'scrawl down', 'scroll dawn', 'stroll down a bit'), ('scroll up', 'school up', 'scrawl up'),
                    ('key cmd z', 'undo that', 'undo that undo that', 'undo undo', 'undue that'), ('close', 'clothes this tab', 'clothes this window'), ('media play', 'paws the video')):
    check('heard', 'finder', 'only:' + want if want in ('minimize', 'screenshot', 'close') else 'do:' + want, *said, after=want.startswith(('quit', 'close')))
# Ordinary words are no names. Whatever happens with them, no app is opened and nothing is closed because of them
check('heard', 'finder', 'not:do', 'not', 'message him later', 'I will code it', 'open the contract', 'open the photo shoot', 'open the photo shoot folder', 'open the blender file', 'open the milan pictures', 'open the finest one', 'open the note from yesterday', 'I will note it down', 'open the cloud thing', 'open the folder', 'open the binder', 'open the result', 'open the results',
      'open the link in bio', 'open the link', 'open the key', 'the face of the book', 'go to the shop', 'open the net', 'open the script', 'open the image', 'open the message', 'open the photo', 'open the contact sheet', 'open the canvas', 'go to the notary', 'open the reminder letter', 'close the door', 'close the deal', 'close the shop', 'close the binder', 'close the finer details', 'open the chromatic one',
      'the milan note was good', 'he runs a photo shop', 'what is up with this', 'many mice in the house', 'my school is down the road', 'the screen is short', 'your tube light is broken', 'he will undo that', 'open whatever he sent', 'open what he sent', 'open whats new', 'open contract', 'open the link in', 'show me the photo', 'open that image')

# ---- the simple things are done on this Mac at once, however they are said. "~": only right after something, because alone and out of nowhere it can be talk ("play!", "back!", "a bit down" on a set)
PLAIN = """
finder | open Blender | open up blender; can you open blender; blender kholo; blender open karo; get me blender; i want to open blender; okay open blender now; uh open blender man; start blender yaar; go to blender; open the blender
youtube | open DaVinci Resolve | go back to resolve; switch to da vinci; take me to resolve; open that da vinci thing; bring up da vinci resolve; resolve open karo; show me da vinci resolve; open resolve no
resolve | open WhatsApp | whatsapp; whatsapp kholo; open whatsapp bro; check whatsapp; pull up whatsapp; show whatsapp; open my whatsapp
finder | open youtube | take me to youtube; youtube kholo; go to youtube; youtube; show me youtube; open youtube on chrome; open youtube in the browser; uh open youtube once
finder | open insta | go to insta; open instagram; open my instagram; instagram kholo; launch insta
finder | open calculator | calculator; open the calculator; open calculator quickly; I need the calculator; bring the calculator
finder | open Calendar | open my calendar; show me my calendar; open calendar
finder | open System Settings | open settings; open the settings; open system settings; open mac settings
finder | open zoom.us | open zoom; launch zoom
youtube | quit Google Chrome | close chrome; quit chrome; exit chrome; close down chrome; shut chrome; chrome band karo
photoshop | quit Adobe Photoshop | close photoshop; quit photo shop
youtube | close | close this tab; close the tab; close this window; close the window man; close that tab; close tab; close window
youtube | minimize | minimise; minimize it; minimise this; hide this window; hide it; minimize the window; minimise chrome; minimize this thing
finder | minimize all | show desktop; go to the desktop; hide everything; minimise all windows; show me the desktop; minimize all; hide all the windows; desktop dikhao
youtube | place left | put this on the left side; move this window to the left; left half; snap it to the left; put the window on the left; this window left side; keep this on the left; left side
youtube | place right | place this on the right; move it to the right side; right half
youtube | open Google Chrome right | put chrome on the right; move chrome to the right side
youtube | place full | full screen; make it full screen; make this window full screen; maximise; maximize this; go full screen; full screen karo; make it full
youtube | place center | put it in the center; center the window; put this window in the middle
youtube | scroll down | scroll down; go down; scroll; ~little down; ~down; scroll down more; scroll a bit more; ~more down; neeche jao; scroll karo; keep scrolling; go down man; scroll down a little bit please; uh scroll down no; just scroll down; scroll further
youtube | scroll up | scroll up; go up; upar jao; go up a bit; ~up; scroll back up
youtube | scroll down end | go to the bottom; scroll to the end; ~all the way down; scroll all the way down
youtube | scroll up end | go to the top; scroll to the top; ~all the way up; back to the top; go to the start of the page
youtube | media louder | volume up; increase volume; louder; turn it up; make it louder; sound up; raise the volume; volume badhao; increase the sound; more volume; volume thoda badhao; a bit louder; little louder; turn the volume up; put the volume up; increase the volume man; volume up up; increase sound a bit
youtube | media quieter | volume down; reduce the volume; reduce sound; lower the volume; turn it down; decrease volume a bit; less volume; volume kam karo; make it quieter; ~softer; a little quieter; reduce volume; low volume; turn the sound down; it's too loud; too loud; volume down a bit
youtube | media mute | mute; mute it; mute this; mute the mac; unmute; sound off; mute karo; mute the sound; turn off the sound; unmute it
youtube | media play | pause; pause it; pause the video; ~play; resume; play it; stop the video; pause karo; stop playing; continue playing; pause this; resume the video; pause the song; stop the music; play the video; pause the music man
youtube | media next | next song; next video; play the next video; skip this song; next one; play the next one; next track
youtube | media previous | previous song; last song; previous video; play the previous one; go to the previous song
notes | media brighter | increase brightness; brightness up; make the screen brighter; increase the screen brightness; brightness badhao; brighter; increase the brightness; turn up the brightness; brightness thoda badhao
notes | media darker | reduce brightness; brightness down; dim the screen; lower the brightness; reduce the brightness a bit; decrease brightness; make the screen darker; brightness kam karo; screen is too bright
notes | key cmd z | undo; undo it; undo that; undo please; undo karo; undo the last thing; control z; command z
notes | key cmd shift z | redo; redo it; redo that
notes | key cmd c | ~copy; copy this; copy it; copy that; copy karo
notes | key cmd v | ~paste; paste it; paste it here; paste here; paste karo; paste that here
notes | key cmd a | select all; select everything; select all of it; select all the text
youtube | key cmd t | new tab; open a new tab; open new tab; another tab; one more tab; open one more tab; open another tab; new tab kholo
youtube | key cmd [ | go back; ~back; go to the previous page; previous page; go back once; peeche jao; wapas jao; take me back
youtube | key cmd ] | go forward; ~forward
youtube | screenshot | take a screenshot; screenshot this; grab a screenshot; take screenshot; take a screenshot of this; screenshot lo; take a screen grab; capture the screen; take one screenshot; screenshot; take a ss; take a snapshot of the screen
youtube | time | what time is it; what's the time; tell me the time; time kya hua; current time; what is the time now; what's the time man; ~time
youtube | date | what's the date today; what day is it; today's date; which day is today; what's today's date; what date is today
youtube | battery | how much battery; battery percentage; battery left; check the battery; what's my battery; how much battery do i have; how much charge is left; battery kitna hai; what's the battery percentage
finder | search | google best cinema lenses; search best cinema lenses on google; look up arri alexa price; search the web for wedding films; google search for best gimbals; search wedding films on youtube
finder | play | play naatu naatu; play naatu naatu on youtube; put on some lofi; play some lofi beats; play a song by Arijit Singh; play kesariya song
gmail | click Inbox | go to inbox; open the inbox; open inbox; ~inbox
gmail | click Drafts | open drafts; go to my drafts; show me the drafts; ~drafts
gmail | click Compose | ~compose; click compose; click on compose; press compose
instagram | click Reels | open reels; go to reels; ~reels; open the reels
instagram | click Home | go home; go to home; ~home
youtube | click Subscriptions | open subscriptions; go to my subscriptions
youtube | click Watch later | open watch later; go to watch later; open my watch later
youtube | click History | go to history; open history
milanote | click Shot list | open the shot list; open shot list; ~shot list
milanote | click Goa locations | open goa locations; open the goa locations board
whatsapp | click Crew group | open crew group; open the crew group; ~crew group
whatsapp | click Meera | open Meera; open Meera's chat; open the chat with Meera; ~Meera chat; go to Meera
whatsapp | click Archived | open archived; go to archived
settings | click Displays | open displays; go to displays
settings | click Sound | open sound; go to sound; ~sound settings
settings | click Bluetooth | open bluetooth; go to bluetooth
finder | click reel final.mp4 | open reel final; open the reel final
finder | click goa costs.numbers | open goa costs; open the goa costs file
finder | click Desktop or do:folder desktop or do:minimize all | open desktop; go to desktop
keynote | click Add Slide | ~add slide; ~add a slide; click add slide
notes | click New Note | ~new note; ~create a new note; click new note
notes | click Call sheet | open the call sheet; open call sheet; ~call sheet
notes | click Lens list | open the lens list; show me the lens list
"""
for row in PLAIN.strip().split('\n'):
    screen, want, said = row.split(' | '); said = said.split('; ')
    check('plain', screen, 'do:' + want, *[x.strip('~') for x in said], after=True); check('plain', screen, 'do:' + want, *[x for x in said if x[0] != '~']); check('plain', screen, 'not:do', *[x[1:] for x in said if x[0] == '~'])

# ---- the same words in another window: there Claude looks first, because only somebody who sees the screen can tell
for screen, want, *said in (('photoshop', 'claude', 'make it brighter', 'make it darker', 'make it a bit brighter', 'increase the brightness', 'make it bigger', 'move it to the left', 'put it in the center', 'put it on the right side', 'go back', 'play it'), ('photoshop', 'do:media brighter', 'make the screen brighter', 'increase the screen brightness'), ('photoshop', 'do:place left', 'put this window on the left'),
                            ('resolve', 'do:key space', 'pause it', 'pause the video', 'stop playing', 'resume the video'), ('resolve', 'claude', 'make it louder', 'mute this track', 'mute the music', 'next video', 'make it darker', 'play the interview part', 'play the second clip', 'move it down', 'go back'), ('resolve', 'do:media', 'volume up', 'mute the mac', 'reduce the volume'), ('blender', 'claude', 'make it bigger', 'move it up', 'go back', 'make it darker'),
                            ('milanote', 'claude', 'show me the pictures', 'move it down', 'make it bigger', 'search for the shot list'), ('keynote', 'claude', 'play the video', 'move it to the right', 'make it bigger'), ('whatsapp', 'claude', 'search for Meera', 'play the voice note', 'play the video', 'search the location'), ('notes', 'claude', 'search for the goa recce', 'open a new tab'), ('finder', 'claude', 'play the interview video', 'search for the invoice', 'next one'),
                            ('youtube', 'do:search', 'search for telugu songs', 'search dune trailer'), ('youtube', 'claude', 'save this project', 'skip this'), ('gmail', 'claude', 'search for the invoice from Rohan', 'play the voice note')):
    check('window', screen, want, *said); check('window', screen, want, *said, after=True)

# ---- what cannot be taken back is never done here because of a guess, not even right after something. Claude sees it, and then Voyage Advance asks for a yes
decide.add('sending', 'Google Chrome', 'New Message - Gmail', 'https://mail.google.com/mail/u/0/', 'button:Compose, link:Inbox, link:Drafts, button:Send, button:Discard draft, button:Attach files, button:Delete, button:Archive, button:Report spam, textarea:Message Body')
decide.add('chatting', 'WhatsApp', 'WhatsApp', '', 'button:Chats, button:Rohan 101, button:Meera, textarea:Compose message, button:Send, button:Voice call, button:Video call, button:Delete chat, button:Block Rohan 101')
decide.add('posting', 'Google Chrome', 'Create new post - Instagram', 'https://www.instagram.com/', 'button:Share, button:Post, button:Discard, button:Delete, link:Log out, button:Follow, button:Cancel')
decide.add('buying', 'Google Chrome', 'Cart - Amazon', 'https://www.amazon.in/cart', 'button:Proceed to Buy, button:Place your order, button:Pay now, button:Delete, button:Save for later, link:Sign Out')
decide.add('leaving', 'System Settings', 'General', '', 'button:Shut Down, button:Restart, button:Erase All Content, button:Log Out, button:Reset, button:Turn Off, button:Install, row:General')
for screen, *said in (('sending', 'send', 'send it', 'yes send it', 'send that', 'okay send', 'click send', 'send the mail', 'delete', 'delete it', 'delete this mail', 'discard it', 'discard the draft', 'send it to Rohan', 'report spam'), ('chatting', 'send', 'send it', 'send this', 'call', 'call him', 'call Rohan', 'video call', 'start a video call', 'delete', 'delete this chat', 'block him', 'block Rohan', 'click on send', 'voice call', 'hit send'),
                      ('posting', 'share', 'share it', 'post', 'post it', 'post this now', 'okay post it', 'click post', 'press share', 'delete it', 'discard', 'log out', 'log me out'), ('buying', 'buy', 'buy it', 'buy this', 'pay', 'pay now', 'pay it', 'place the order', 'place your order', 'order it', 'proceed', 'proceed to buy', 'delete it', 'sign out', 'click pay now'),
                      ('leaving', 'shut down', 'shut down the mac', 'shut it down', 'restart', 'restart the mac', 'restart it', 'erase everything', 'erase all content', 'log out', 'reset', 'reset it', 'turn it off', 'turn off', 'install', 'install it', 'click restart'), ('notes', 'delete', 'delete it', 'delete this note', 'share it', 'click delete'), ('finder', 'delete the invoice', 'delete it', 'empty the trash', 'empty the bin', 'delete everything', 'share the invoice')):
    check('critical', screen, 'not:do', *said); check('critical', screen, 'not:do', *said, after=True)

# ---- right after something was done nearly everything is for it: what is wrong with it, what comes next, which one was meant, also with other people, days, food or money in it. Nothing of this may be taken for talk
AFTER = """
photoshop | he is cut off on the left; she should be in the middle; he looks too dark; the guy on the left is too big; her face is not visible; his hand is cut; the car is too close to the edge; the door should be open a little; the chair is floating; move the chair a little back; the light is too harsh; the light should come from the left; the client wants the logo bigger; the client said the logo should be bigger; they want it in blue; he wants the text in yellow; my wife says the blue one is better; nobody can read that; he should smile; her eyes should be open; more light on his face; less light on the wall; no the one with the umbrella; what if we put the title on the top; what if it is red; we can make it darker also; the lady with the bag has to go; remove the bike behind her; close his eyes; open her mouth a little; the food looks cold
blender | turn on the lights in the scene; the door should be closed; close the door of the car; move the bike behind the car; the lights are too strong; he is standing inside the wall; bring the chair to the table; shift the fan a little up; the rain is too heavy
keynote | we need the text in the middle; we need one more slide; it was better before; yesterday's version was better; use the one from yesterday; the one from last week; the budget is ten lakhs not twelve; fifty thousand per day; for three days; three days not two; the location is Goa; the crew is twelve people; add the crew also; and the lights and the camera; and lunch for ten people; also the food cost; food for twelve people; hotel for two nights; what about the drone; the shoot is on Friday not Thursday; make it Friday; tomorrow at five; not tomorrow, on Friday; at ten not at nine; his name is spelled wrong; my number is wrong there; put the generator and the diesel also there; write lunch and dinner separately; the client will not understand this; they already know that, make it shorter; people will get bored, remove the second part
resolve | with the drone shot at the end; first the car then the door; when he turns; where she laughs; till he closes the door; the part where he opens the door; the shot with the bike; before the rain starts; no the take where she cries; cut when he sits down; he is speaking too fast here; you can hear the fan there; the fan noise is still there; remove the fan noise; his voice is too low; her voice is not clear; one more take after this; the camera is shaking there; we need the interview after that; he says it twice, keep the second one; she looks at the camera, cut before that; the boy comes in too late; nobody is speaking there, make it shorter
gmail | not Rohan, Vikram; no no Meera; Meera also; also Priya; the second mail from Priya; the one Rohan sent; what does he want; did he reply; who sent it; when is the shoot; how much did we pay; how much is the total; is that the full amount; what did he say; what does she want; say that we come on Monday; and thank him for the food; tell him also that the client has paid; and say sorry for yesterday; that the shoot is tomorrow; what is his number; is there something from the client; call him sir; write sir and not bro; he is a doctor not a lawyer; same thing for Priya
finder | you missed one; you forgot the last one; you did the wrong one; you put it in the wrong folder; that's not what I said; I told you the second one; I said left not right; I said the other one; I meant the one below; I want the red one; why is it so slow; how long will it take; are you done; did you do it; did you save it; what did you do; what happened; where did it go; where is it; where is my video; where did you put it; is it done; can you do it faster; can you see it; I can't see it; I don't see it; I don't like it; I like the first one; I liked the old one more; which one is better; what do you think; you choose; you decide; as you like; go ahead; yes do that; okay do it; now the next one; same for the others; another one like this; leave it like that; your answer was wrong; how are you going to do that; will you remember this; you know which one; I think you can do it better; we don't need that; we can do it later; I will do it myself; I have to send it today; it has to be ready by Friday; everyone should be able to open it; the files from the shoot; everything from yesterday; the ones he sent today
whatsapp | ye nahi wo wala; wo dusra wala; thoda aur upar; abhi bhi zyada hai; aur thoda neeche; nahi nahi left mein; ye galat hai; pehle jaisa kar do; idi kaadu adi; inka konchem paina; adi kadu pakkana undi; wo wala nahi ye wala; usko bhi bhej do; haan wahi wala; ye bhi kar do; ek aur
"""
for row in AFTER.strip().split('\n'): screen, said = row.split(' | '); check('after', screen, 'not:ignore', *said.split('; '), after=True)

# ---- the same words mean another key, or no key at all, in another app
for screen, want in (('youtube', 'do:key cmd -'), ('photoshop', 'do:key cmd -'), ('keynote', 'claude'), ('notes', 'claude')): check('keys', screen, want, 'zoom out', 'zoom out a bit', after=True)

# ---- "more", "again" and "too much" right after a small command
def then(screen, first, want, *said, late=5):
    global good, bad
    if groups and 'more' not in groups: return
    for x in said:
        decide(screen, first, True); J.small = (J.small[0], J.small[1] - late); got = decide(screen, x, True)[0]; ok = not got.startswith('do:') if want == 'not:do' else got.startswith('do:' + want); good += ok; bad += not ok
        if not ok: print('BAD more |', screen, '|', first, '>', x, '| wanted', want, '| got', got)
then('youtube', 'scroll down', 'scroll down', 'more', 'a bit more', 'again', 'once more', 'keep going', 'little more man', 'and again', 'aur'); then('youtube', 'volume up', 'media louder', 'more', 'a little more', 'again', 'even more'); then('youtube', 'volume up', 'media quieter', 'too much', "that's too much", 'a bit less')
then('youtube', 'scroll down', 'scroll up', 'too much'); then('notes', 'undo that', 'key cmd z', 'again', 'once more', 'one more time'); then('notes', 'undo that', 'key cmd shift z', 'too much'); then('youtube', 'next video', 'media next', 'again', 'one more'); then('youtube', 'open notes', 'not:do', 'more', 'again', 'too much'); then('youtube', 'arrange the pictures', 'not:do', 'more', 'too much')
print(f'{good} good, {bad} bad' + ('' if bad else ', ALL GOOD')); sys.stdout.flush(); os._exit(bool(bad))
