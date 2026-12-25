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
youtube | place right | place this on the right; move it to the right side; put chrome on the right; right half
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
keynote | the shoot is on Friday not Thursday; the meeting is at five; our rate is fifty thousand per day including the crew; first we talk about the story then the budget; the first edit comes on the fifteenth; you get two rounds of changes; my wife wants blue; my brother wants a darker one; the client is coming at four; it's for my mother
photoshop | my mother is on the left; my brother is cut off; my wife wants a blue one; the background is too busy; it's so busy; this is not nice; it was nice before; the old one is better; the first one was nice; it looks sick he said make it cleaner; that looks good but smaller; it's good but the logo is missing; very good only the text is too big; that green looks bad
resolve | this shot is nice but too long; he laughs so well there keep that; it goes crazy at the end; the music goes mad there; this looks good now the next one; it's fine but darker; nice but the sound is gone; that was good do it again; it's really dark man
milanote | that's nice now the same for the others; these look good but they are too close; this week's cards; the cards for this week; I will do the rest myself but fix this one; the things to do today
notes | this week only; for this week; in one day; we have so many things to do today write them down; I will call them tomorrow put that also; no the one for next week; also my sister wants two tickets
gmail | he wants it this week; tell him this week is packed; say I'm so busy; say it went really well; say we will do it tomorrow; my friend asked for the invoice again; it's for this month; the one from this week
finder | it's good; is it good; this is good right; that's nice but where is it; the one from this week; all from this month; my brother has the same folder; I will do that later first show me the newest
blender | it looks nice but the light is too warm; it's great can you make it rotate; that's cool now render it; the car is so clean make it dirty; looks good from the front turn it around
"""
for row in AFTER.strip().split('\n'): screen, said = row.split(' | '); check('after', screen, 'not:ignore', *said.split('; '), after=True)

# ---- the same words mean another key, or no key at all, in another app
for screen, want in (('youtube', 'do:key cmd -'), ('photoshop', 'do:key cmd -'), ('keynote', 'claude'), ('notes', 'claude')): check('keys', screen, want, 'zoom out', 'zoom out a bit', after=True)

# ---- loose wording: a few words about what came before and then the wish, a change of mind in the middle, a name that comes last or is searched for
LOOSE = """
finder | do:open Google Chrome | okay thank you now open Chrome; no problem open chrome; uh open up uh Chrome; open open Chrome; open Safari no Chrome only
finder | do:open Notes | thanks man open Notes; leave it man it's okay open Notes; drop that and open Notes; open Chrome no no open Notes; open Keynote actually no open Notes; can you open uh that one Notes; bring me the notes app
finder | do:open Blender | forget it open Blender; very nice man thank you now can you open Blender for me; open Photoshop sorry I mean Blender; open that app what's it called Blender; Blender open it; that 3D app Blender can you open that; I wanna open the Blender
finder | do:open WhatsApp | leave it open WhatsApp; okay that's enough for this open WhatsApp; WhatsApp man open; the one with the chats WhatsApp show me; can you just like open the WhatsApp thing; take me to that WhatsApp
finder | do:open instagram | leave that now open Instagram; chuck it open Instagram; open WhatsApp no Instagram; YouTube no no Instagram; Instagram kholo na yaar; I want to go on Instagram for a second
finder | do:open DaVinci Resolve | chalo now open resolve; skip it let's open Resolve; open Blender I mean Resolve; open the editing software DaVinci; resolve the editing app open that
finder | do:open Adobe Photoshop | okay good good now next open Photoshop; open the uh what do you call it Photoshop; what's that called Photoshop open Photoshop; now I need Photoshop
finder | do:open youtube | acha open YouTube; accha ab YouTube kholo; go to that site the video one YouTube; YouTube I want to see YouTube; let me see YouTube
finder | do:open milanote | okay got it open Milanote; forget that whole thing open Milanote; open Photoshop wait not Photoshop Milanote; I want that thing Milanote; I need that board thing Milanote; in Chrome open Milanote; Milanote please
finder | do:open gmail | okay leave this one now go to gmail; go to YouTube no wait Gmail; show me WhatsApp or no show me Gmail; let me check my Gmail once; open the mail Gmail
finder | do:open Keynote | cool thanks open Keynote; there is an app called Keynote open it
finder | do:open Calculator | open it the calculator; there's one app calculator just open that; get me the uh that thing calculator
finder | do:open Calendar | open the calculator sorry the calendar
finder | do:open Photo Booth | open the photos app sorry the photo booth
blender | do:open Adobe Photoshop | forget about that just open Photoshop
youtube | do:scroll down | thank you so much now scroll down; ya ya fine scroll down a bit; scroll up I mean down
youtube | do:scroll up | scroll down no wait up; go down little more sorry up I meant up
youtube | do:media quieter | volume up no no down; louder no quieter; ey too loud too loud
youtube | do:media louder | haan thanks volume up; thanks thanks now little bit louder na I can't hear this guy
youtube | do:media play | super now play the video; okay okay enough now pause the video; bas I've seen enough of this fellow pause it; mute it for a second, or better pause it, somebody is at the door
youtube | do:media next | not bad okay next song; that was the one now next video
youtube | do:media previous | next song no previous one
youtube | do:media mute | okay fine mute it
youtube | do:key cmd [ | great now go back
youtube | do:search goa hotels | search for goa villas no no goa hotels
youtube | do:search dune part three trailer | search dune trailer sorry dune part three trailer
notes | do:minimize | perfect now minimise it
notes | do:minimize all | thats it thats it now minimise everything
notes | do:place right | left side no no right side; put it on the left no right side
notes | do:place left | right side no left
notes | do:key cmd z | good job now undo that
notes | do:key cmd shift z | undo no redo
notes | do:key cmd c | cut this line no no don't cut only copy it
gmail | do:close | nice okay now close this tab
gmail | do:minimize | close Chrome no wait just minimise it
gmail | do:media darker | brightness up sorry down
gmail | do:key cmd - | zoom in sorry zoom out
gmail | do:key cmd [ | close this mail no no don't close just go back
gmail | do:click Refresh | never mind the invoice I'll do that at night hit refresh once
settings | do:media darker | make the screen brighter brighter I'm saying see darker darker my eyes are paining
whatsapp | do:click Priya | leave Rohan open Priya
whatsapp | do:click Vikram | forget Rohan open Vikram's chat
whatsapp | do:click Calls | somebody called me in the afternoon I missed it go to that tab calls
milanote | do:click Shot list | ok nice now open shot list
milanote | do:click Column | add a board here galti se I said board it's column click column
finder | do:click New Folder | make one of those uh what is it new folder
finder | claude | open the second one no the third one; forget it just send that video to Rohan; open Chrome not Safari; open Chrome but not here; put Notes left no right; minimise all but not Chrome; go to movies no pictures; open the invoice no the moodboard; open downloads and show me the last one; search Rohan on WhatsApp; start a call on WhatsApp; open WhatsApp and tell Rohan that the film is ready and then come back here
gmail | claude | forget that what does this mail say; okay leave it can you write a reply to Rohan; next one; go to the next mail; go to that other tab no the first one; new tab no a new window; delete it no no archive it; send it no wait don't send; open the second mail; open the last mail; open the mail from Rohan no the one from Meera
youtube | claude | okay thanks now which one of these is the newest; play the dune one no no the lamp one; pause it no no the other tab is playing; mute that other tab not this one; next one no no go back to that same one; play this in the background; open YouTube but not here in Safari; volume up a little no no not that much; that's enough of this song play the one before that we heard
notes | claude | delete this line no the next one; never mind the first thing just write the second one; write hello no write hi there; write milk no not milk bread; go to the top no the end
photoshop | claude | nice nice now remove the background also; make it red no make it blue; bring it forward no send it back; move it up no down a bit; undo no the last two
keynote | claude | thanks and now make the headline bigger; make the title bigger no no the subtitle; move it to the left no a bit to the right; next slide no previous
resolve | claude | super now cut the clip here; cut it there no no undo that not a cut a fade; next clip no the one before; mute this track no the music track; cut it here no one second before that
whatsapp | claude | perfect now tell Priya that I will come at five; send it to Rohan no to Meera; tell him I'm coming at five no six; call him no don't call text him
instagram | claude | open Meera's profile no her messages; next reel no go back one; go to reels no messages
gmail | not:do | close this no don't close it; take a screenshot no no leave it; I didn't say send
youtube | not:do | mute it no wait don't; don't play the next one; I didn't say next; don't stop the music
finder | not:do | open Chrome no no; open Blender no sorry; don't open Chrome; in document file
finder | ignore | thank you so much for coming yesterday; thanks bro see you tomorrow; leave it bro we'll do it tomorrow; never mind I'll call him later; thank you sir we will send the invoice tomorrow; perfect we will meet at the location then
"""
for row in LOOSE.strip().split('\n'):
    screen, want, said = row.split(' | '); said = said.split('; '); check('loose', screen, want, *said); check('loose', screen, want, *said, after=True)

# ---- out of nowhere, after minutes of silence: a wish may be loose, a complaint or a question, but it is never left alone
WISHES = """
youtube | this one is boring put something else; bro where is that lamp video; the ad is still going skip it na; is there a second part to this; can't hear anything man; what's this song called; I want the subtitles in Telugu; how long is this video; put this at one point five speed; get me to the part where he shows the camera; who made this; I saw a video yesterday about lamps find that; aa next video pettu; koi accha sa gaana laga do; the video is stuck reload it; the sound is not coming; nothing is playing; yeah yeah got it go to the next video; that's enough of this song play the one before
gmail | did Rohan reply; anything new from Priya; this mail is spam get rid of it; how many mails are there from the bank today; I need that invoice PDF from this mail; reply thank you I will check and get back; tell Meera I got the files; is there an attachment in this; what's the meeting link; mark all of these as read; uske mail ka jawab do ki kal milte hain; aa mail open cheyyi; star this one; this font is too tiny for me; Rohan ka payment aaj hi kar do
milanote | I need one more column here for props; where did my notes go; these two should be side by side; that card is in the wrong place; can we make this board public; what is written in the last card; I don't like this colour give me something warmer; this board is a mess clean it up; put a line from this to that; the arrow is pointing at the wrong card
resolve | the sound is too low in this clip; why is it so dark; this clip is too long cut it in half; make it warmer like the sunset one; where is the colour page; how much time is left in the render; go to the place where she starts talking; add a fade at the end; remove the noise from her voice; I can't see the waveform; the timeline is too small; match this with the previous shot; a little darker
photoshop | the background is still there remove it; her face is too dark; the logo should be on the right; I need this in square for Instagram; what font is this; this edge looks bad fix it; I want the old version; that layer is hiding the text; back to the way it was; back one step; a bit bigger
blender | the camera is too close; why is everything grey; make the light softer from the left; the car should face this side; where is the material panel; add a plane under it; copy this lamp five times in a row
whatsapp | what did Mum send; tell Rohan I am ten minutes late; who all have replied in the crew group; send him the location; say happy birthday to Priya; is Vikram online; ask Meera for the lens list; when was the last time I messaged Rahul; reply okay done; Rohan ko bolo main aa raha hoon; say ok no say done
finder | where is the latest render; how big is this folder; I can't find the invoice; which one is the newest file; is my Mac running out of space; this Mac is so slow what is running; connect the headphones; what's the weather in Goa tomorrow; how much is five hundred dollars in rupees; remind me at six to call Vikram; what's on my calendar today; who won the match yesterday; find me a flight to Goa on Friday; my eyes hurt make everything dark; what did I copy last; the thing with the lens list where is it; how do you say thank you in Tamil; Chrome left side Notes right side; screen recording on; update Chrome; is Resolve open
keynote | the title is not in the middle; slide four and five should be swapped; this slide is empty put something nice; I want a picture of a lamp here; how many slides are there; this needs to look more expensive; the animation is too slow
notes | note this down call sheet by Thursday; what was on my shopping list; add batteries to the list; read this out to me; fix the spelling in this; shorten this; turn this into a mail
settings | my mic is not working; the trackpad is too fast; I want bigger icons; make the display warmer at night
instagram | did anybody comment; how many likes did the last one get; reply to her with a heart; this caption is boring write a better one; who is this guy; what song is in this reel; check if Meera saw my story
"""
for row in WISHES.strip().split('\n'): screen, said = row.split(' | '); check('wish', screen, 'not:ignore', *said.split('; '))

# ---- talk that is certainly for somebody else, also right after something was done
TALK = """
resolve | I was telling him the same thing yesterday; so you both take the first car with the lights and I'll come behind with the actors; two minutes I'm coming you people start eating; hello can you hear me ha so I was saying I'll send you the link in ten minutes once it's exported
gmail | our rate is fifty thousand per day including the crew; yes ma'am the final film will be with you by evening after that no changes please; you only told me the client will pay by Friday now you're saying next month
notes | man this week is so packed; I will code it tomorrow; nanna the car keys are on the fridge only next to your tablets; he said he will send the money next week
instagram | he has like two million followers on insta and still no brand deals; that reel went crazy man ten lakh views in one night; she left me on read yaar
keynote | the pitch is on Thursday at their office in Indiranagar; so the first edit will come on the fifteenth and you get two rounds of changes; what is there for dinner; one second sir I'm just opening it in front of me haan now tell me which slide
youtube | this guy explains so well man I learnt everything from him; before we get into it make sure you hit that subscribe button and send this to a friend who's just starting out; Priya can you move the meeting to 4 I have colour till 3 30 haan thank you bye
finder | the minister said the new flyover will open to the public by the end of March; my nephew wants to learn blender also he is in tenth; pass me the charger; did you eat; see you tomorrow
photoshop | hmm this looks nice actually; this looks good; that's perfect now; it's really nice man
"""
for row in TALK.strip().split('\n'): screen, said = row.split(' | '); check('talk', screen, 'ignore', *said.split('; ')); check('talk', screen, 'ignore', *said.split('; '), after=True)

# ---- the words of a command inside something else: a condition, a question about it, a complaint that it was done, a reminder, text that is to be written, somebody else's work. Nothing of that is done at once
INSIDE = """
youtube | if he calls pause the video; when he starts singing turn it up; after this song mute it; pause it when he finishes; stop the video in ten minutes; when I say stop you pause it; whenever an ad comes mute it; every time he talks turn the volume up; next time open it in full screen; play the next one only if it is about lamps; once this is over play the next one; until I come back pause it; while I'm on the phone mute it
youtube | the next song is good; I like the next song; he is playing the next video already; why did you pause it; why did you mute it; who paused it; did you mute it; did you skip the ad; you skipped the best part; you went to the next video but I wanted this one; is it muted or what; the volume up is not working; pause is not working; how do I go full screen; how do I mute only this tab; how to scroll with the keyboard; what does the next button do; should I mute it; can I skip this; is it okay if I pause it
youtube | search how to take a screenshot on windows; search for a video about full screen editing; find a video how to close a deal; play the song next to me; play the song don't stop; look up what undo means; find that song called pause; comment below this video next one please; write in the comments please play the next one
gmail | if the upload is done close this tab; when the mail comes open it; before you close it save the draft; in ten minutes close this tab; tomorrow open this mail again; after lunch open the calendar; as soon as he replies open the mail; don't close it till I say
gmail | did you close the tab; why did you close the tab; you closed the wrong tab; I closed the tab by mistake; I closed it already; who closed my mail; can I close this tab now or is it still uploading; is it okay to close Chrome; should I close this; I don't want to close this; I never said close; what happens if I close this window; do I have to refresh the page; how do I open a new tab; how do I undo send; the refresh is not helping; he said open the mail in Chrome
gmail | tell him to open the file; tell her to close the old project; ask him to scroll down to page two; write that he should open Notes; reply please open the attachment in Chrome; say please go back to version two; write a mail that they should pause the campaign; remind me to close the shop; remind me to open this mail at five; make a note to open the bank account
finder | if Blender is open close it; when the render is done open Resolve; if it's after six open Notes; open Notes when I plug in the disk; open WhatsApp only if Meera has replied; once the copy is done open the folder; every morning open Gmail; from now on open videos in Resolve; next time I say film open Resolve; at five open the calendar; in an hour take a screenshot
finder | did you open Notes; have you opened Blender; should I open Notes or Keynote; why did you open Safari; you opened the wrong app; I already opened Notes; I opened WhatsApp but nothing came; Rohan will open Blender; he told me to open Blender; she never opens WhatsApp; how do I take a screenshot; what is the key for a screenshot; how do I put two windows side by side; what is a screenshot in Telugu; is it bad to close the lid; why does it minimise by itself; do I need to quit Photoshop to update it; which app opens this; what opens when I press this; the screenshot came out black; the last screenshot is wrong; my screenshot folder is full; where did the screenshot go
finder | rename this to open Notes; call this folder full screen; name it next video; type close the door; write open Chrome in the name; search for the file called undo; find the file where I wrote scroll down; make a folder called screenshot; make a file named copy this
photoshop | write pause in the middle; change the text to next week; replace play with pause; name this layer full screen; make the title say open now; the text should say go back; put the word volume on top; the undo is not working; undo took too much away; how do I undo; can you undo or not; the zoom is stuck; why did it zoom out; show me how to zoom in; what does copy merged do
notes | write open Chrome tomorrow; note that I have to close the account; write down undo and redo; add scroll down to the list; note next video is about lamps; write volume up in capital letters; the next line should say go back; did you undo it; why did you undo it; you pasted the wrong thing; I copied it already; what did you copy; paste is not working; I have to copy this by hand
keynote | the next slide is empty; the next slide should be shorter; is the next one better; which one is the next; write go back to the start on this slide; the title should be full screen; the last slide says pause; put play in bold; what if we close with the lamp; we open with the lamp and close with the sea
resolve | when he turns around cut to the next one; if the music starts mute the voice; the next clip is too dark; the next one is better; mute is still on; is this track muted; who muted this; why is it muted; it plays but there is no sound; play it when the render is done; pause for a moment before the title; there should be a pause here; make him pause before he speaks
whatsapp | tell Rohan to open the door; ask Meera to play the next one; write him pause the shoot; reply go back to the hotel; say open the gate; tell him to scroll up in the chat; when he writes back open the chat; if Meera calls mute the Mac; did he open the message; he never opens my messages; why did you open this chat; is the next one from him
milanote | write scroll down on the card; add a card that says next video; the card says close the door; if there is space zoom in; the board should open with the lamp; we close with the sunset; name the board undo
settings | is dark mode on; why is the brightness going down by itself; when it gets dark turn the brightness down; does it sleep when I close the lid; how do I turn the volume up with the keyboard; the volume keys are not working; should I turn it down; what does do not disturb do
instagram | if she replied open the message; why did you go back; the next reel is hers; he always scrolls down so fast; write go back to school as the caption; comment next one please; did you open her profile; I didn't open it
"""
for row in INSIDE.strip().split('\n'): screen, said = row.split(' | '); check('inside', screen, 'not:do', *said.split('; ')); check('inside', screen, 'not:do', *said.split('; '), after=True)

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
