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
        got, why, _ = decide(screen, x, after); ok = not got.startswith('do:') if want == 'not:do' else got.startswith('do:' + want[5:]) if want.startswith('only:') else fresh2.fits(want, got)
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
print(f'{good} good, {bad} bad' + ('' if bad else ', ALL GOOD')); sys.stdout.flush(); os._exit(bool(bad))
