# How Skydive works, measured on this Mac

## First run

25 December 2026, 11:15, Skydive at its default speed, by voice, on `arena.html` in Chrome. The notes of the page are in `runs/skydive-1.jsonl`.

| task | first action | done | wrong |
|---|---|---|---|
| press a button | 13.4 s | 13.6 s | 0 |
| fill in a form | 1.0 s | 6.2 s | 0 |
| change a poster | 0.9 s | 1.4 s | 0 |
| sort six cards | 1.9 s | 4.5 s | 0 |
| "the dog from last weekend" | 0.7 s | 0.8 s | 0 |
| find the red envelope further down | 0.6 s | 3.2 s | 0 |
| write a sentence | 0.5 s | 1.7 s | 0 |
| the wish changes halfway | 0.4 s | 1.7 s | 2 |
| blue square, 60 s | 0.8 s | 120 clicks, 490 ms each, no miss | 0 |

It pressed Start by itself and then did nothing for 13.4 s. Why is not known: the recording of the screen is black.

What its hands do:
- From a new screen to its first movement: 0.4 to 0.9 s, in the middle 0.7 s. That is one look and one thought.
- Several steps of one thought follow each other every 90 to 170 ms (poster: swatch, slider and sun within 0.4 s).
- The pointer glides in about 9 small steps. A trip takes 20 ms for 70 points and 90 ms for 470 points. It presses 5 ms after it has arrived and lets go after 33 ms.
- A drag takes 65 to 140 ms, with 6 to 12 points on the way.
- It types with real keys, one every millisecond, 0.4 s after the click into the field.
- It scrolls 527 points at a time and looks after each, about every half second.
- When the wish changed after 0.9 s, it had pressed the old one already, and pressed it once more 0.7 s after the change.

## Second run, 11:20, with a recording of the screen

| task | first action | done | wrong |
|---|---|---|---|
| press a button | 0.6 s | 0.7 s | 0 |
| fill in a form | 2.1 s | 9.7 s | 0 |
| change a poster | 1.8 s | 2.2 s | 0 |
| sort six cards | 2.0 s | 4.4 s | 0 |
| "the dog from last weekend" | 1.6 s | 1.8 s | 0 |
| find the red envelope further down | 1.1 s | 4.0 s | 0 |
| write a sentence | 1.2 s | 2.4 s | 0 |
| the wish changes halfway | 0.7 s | 2.2 s | 2 |
| blue square, 10 s | 0.8 s | 102 clicks a minute, 572 ms each, no miss | 0 |

All eight tasks in 27.4 s, the first action in the middle after 1.6 s.

What its owner sees:
- A small blue flower at the top in the middle. Under it a short title of the whole job ("Record and take test") that shimmers while it works, with a stop button.
- One short line per task at the left edge of the window, white on black, typed letter by letter: "Choose dark blue, enlarge the headline then drag the sun to the right", "Sort each card into kitchen, office or trip", "Last weekend was Dec 19-20. The dog is on ...". The next one takes its place.
- Its own pointer, a rounded arrow. A drawing of the owner's pointer stays where it was, while the real one travels and comes back.
- A line that trails behind the hand while it drags.
- It went on working while its owner talked with somebody else.
- Both runs together, with the listening in between, took 8 % of the trial (38 % to 30 %).

## Third recording, 11:23: eight wishes in everyday words

103 seconds, spoken freely, one after the other. The names are made up here. Times count from the end of what was said, if nothing else stands there.

| what was said | what it did | time |
|---|---|---|
| "I will give you some tasks, you have to do them accordingly. Understood?" | a note: "Understood. Ready for your tasks." | 1.3 s |
| "make some doodle on this" | a smiling cloud, a sun and a star by hand on the empty part of the window, 3 s of drawing. It stays until the next step | 4.4 s to the first stroke |
| "minimise all the tabs until I see my wallpaper" | put the first window away before the sentence was over, then one after the other through the menu. It hung in an open menu for 10 s. After 19 s three windows were away and the wallpaper was still not to be seen. "okay okay, forget it" | never |
| "now I need to send this film, the mooncar full v4 final, to Rohan in WhatsApp" ... "as a document file" | found the file and copied it, pressed the wrong symbol in the Dock (a film editor opened), found WhatsApp with Spotlight, looked for the person, plus menu, file window, preview. "Checking this action for safety" stood there twice. Sent without a question | 33.5 s |
| "okay thank you, now open Claude" | in front | 0.65 s |
| "now stop the screen recording and upload it here" | opened the bar of the recording, checked for safety, the recording ended | 4 s, the rest is not in the film |

What follows for Jarvis:
- All windows aside is one step of the system and not one step per window.
- A small wish right after "thank you" or "forget it" has to work without the name.
- A drawing on the screen is one of the first things people try.
- Its slowest part was finding WhatsApp and the chat. Both have a direct way.

## Jarvis on the same page: not on the real screen

These runs are not a fair race yet. Skydive's times come from the real screen of this Mac. Jarvis ran in an invisible Chrome (`checks/chrome.py`), with made-up hands and eyes in place of Voyage Advance, and its sentence was handed to it as text, not spoken.

| real | made up |
|---|---|
| the whole program: `jarvis.py`, `mind.py`, `dive` | the hands: mouse and keys go into the invisible Chrome, with the pauses of the Swift code of that time (still the slow drag) |
| Claude Opus 5.6 and the time it needs | the eyes: list and picture come out of Chrome, a look takes 0.2 s there. How long macOS needs for the same window is not measured |
| the page and its notes | the ears and the sign under the notch: nothing was heard, nothing was drawn |

Seconds until done, wrong presses in brackets:

| task | Skydive 1 | Skydive 2 | Jarvis 1 (11:26) | Jarvis 2 (12:01) |
|---|---|---|---|---|
| press a button | 13.6 | 0.7 | 1.8 | 1.3 |
| fill in a form | 6.2 | 9.7 | 6.2 | 1.9 |
| change a poster | 1.4 | 2.2 | 3.5 | 3.3 |
| sort six cards | 4.5 | 4.4 | 7.8 | 6.4 |
| "the dog from last weekend" | 0.8 | 1.8 | 1.7 | 1.4 |
| find the red envelope further down | 3.2 | 4.0 | 20.5 | 8.0 |
| write a sentence | 1.7 | 2.4 | 2.6 | 2.3 |
| the wish changes halfway | 1.7 (2) | 2.2 (2) | 3.6 (2) | 2.7 (0) |
| all eight | 33.0 | 27.4 | 47.7 | 27.3 |
| blue square, clicks a minute | 120 | 102 | 24 | 23 |

What the second run says:
- The sum is level with Skydive's second run (27.4 s), but that run lost 9.7 s in the form. Against the better of its two times Skydive is quicker in seven of the eight tasks, only the form goes to Jarvis. Its better times add up to 20.1 s: that is the number to beat.
- In the changed wish Skydive pressed the old button twice in both runs, Jarvis not once in the second.
- Of the 27.3 s about 14.6 s are waiting for Claude (11 questions), 9.9 s the steps, 2.9 s waiting for the page to rest and 2.9 s looking. Some of it happens at the same time.
- From pressing to letting go a drag took 0.69 s, Skydive's in the middle 0.12 s. In poster and sort the steps cost more time than Claude does. The envelope took 15 looks and 3 questions.
- Clicking blue squares one by one is four to five times slower than Skydive as long as Claude is asked about each.

The notes are in `runs/jarvis-1.jsonl` and `runs/jarvis-2.jsonl`, every step in the files beside them. `run.py show NAME` prints where the time went. `run.py keep=NAME steps` does it again and counts toward the owner's weekly limit.
