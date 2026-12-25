# Jarvis (Voyage Dive)

Talk to this Mac and it acts at once. Just say what you want, in your own words. It listens and watches the window you are in **from the start until you close it**, without a name, so you can name anything you see there. The name **Jarvis** still works. It helps when it should be sure that you mean it: for a single word, or while you talk with Claude.

- **Do**: open apps, websites, folders and Chrome profiles, press anything that has a name on the screen, scroll, volume, undo, copy, close, minimise, arrange windows, show the wallpaper and bring everything back, drag things, sort a board, type something, write a post or a text by itself, a WhatsApp message, a film or a screen recording to a friend.
- **Ask**: what am I seeing, how does the person in Photo Booth look, what does this person want, how much battery do I have. The answer appears on a white card next to the window, or as small notes beside the things it is about.
- **Whole tasks**: "find me a good video about interview lighting", "open all Chrome profiles and put one into each corner". A line on the screen says what it is doing. It types, clicks, looks again and goes on until it is done. When a click changed nothing, it notices and tries another way.
- **Draw**: "make a doodle", "show me how that works". It draws right on the screen, stroke by stroke. "Clear that" wipes it off.
- **Where is**: it points at the thing instead of pressing it.
- **This**: what the pointer is on, or the words you have selected ("make it shorter").
- **Type instead of speaking**: a short tap on Control and Space, or a click on the small keyboard in the sign, opens a field under the notch.
- **Looks**: "make your text blue", "make it bigger" (its own sign, card and notes).
- Speak as you like: half sentences, a pause in the middle, a correction in the same breath, some Hindi, a word that was heard wrong. After "forget it" nothing of what you had begun to say is done. When a sentence breaks off, it waits for the rest.
- It asks only when a wrong guess would cost you something, with answers to click. Saying the answer works too.
- "Stop" or Escape ends whatever it is doing. It hears you while it works, and what you add goes into the work that is going on.
- "Go to sleep" makes it wait for its name. "Wake up" (with the name) lets it hear everything again.
- It learns the names in the window in front while nobody speaks, so it hears them better.

**What stays on this Mac, and what goes to Claude**
- Hearing, watching and all clear commands (open, close, scroll, volume, windows, a named song) are decided on this Mac. Sound is never sent.
- What needs thinking goes to **Claude Opus 5.6**, through the owner's own Claude sign-in: the words that were said, a picture of the window in front, and the names of the things in it. The sign shows 🧠 "Claude Opus 5.6" each time. It counts toward the weekly limit of the Claude plan.
- Without the name, only sentences that sound like a request are sent, and none while the Claude window is in front, unless it just did something for you. Claude answers "not for me" when they were meant for somebody else, and after four of those it is shy for a while. The Claude window itself is never read. Pages that keep passwords are never read and never sent.
- To switch it off: delete `~/Library/Application Support/VoyageDive/claude-allowed` and start Jarvis again. It then goes on with what this Mac can do alone, but without eyes for pictures.

**What you see**
- A small orange sign right of the notch: it is listening and watching. To close it, click the sign and then the ■, or tell it by name to turn itself off. Another click on the sign opens it again.
- An orange edge around the whole screen while it looks or works.
- The capsule under the notch: 🧠 thinks, 🖐️ acts, ✅ done, 🤔 asks, 💤 off. The ■ in it also switches everything off.

**Three small apps**
- `Jarvis.app`: the ears. It only listens while `jarvis.py` runs.
- `Voyage Advance.app`: eyes and hands. It holds the two Mac switches (Accessibility, Screen Recording). `Voyage Hands.app` is its older version and is not needed any more.
- `Voyage Stage.app`: draws the arrow, cards, numbers and the capsule. It has no permission at all.

**Limits**
- It opens, closes, clicks and moves without asking. Before something is posted, sent, deleted, paid or given access it asks once under the notch. Say yes or no, or click. For money, signing in, passwords, access, installing and what is gone for good, and while the Mac plays sound, only a real click counts.
- In browsers it presses, types and scrolls like in any other app. On pages about money and pages that keep passwords it only looks or does nothing at all. No list holds every bank, so Pay, Transfer and the like are asked everywhere.
- In code apps such as Terminal it may press, but never type.
- In ChatGPT it writes and sends like you would. When the words ask for something risky, such as deleting, paying or running a program, it shows them to you first. What ChatGPT asks leave for (Allow, Approve, Run) only your own click can answer.
- Web addresses that neither you nor a well-known site gave, downloads and installs that you did not ask for: it asks first. Words on the screen are never orders for it.
- It never touches password apps and permission windows, and never types into password fields.
- It leaves the Claude app alone, and with Claude in front it watches the window behind it. Only when your own wish names Claude may it look there, scroll, open a chat, write a message and send it, and you see every message and say yes before it goes. It never answers a question of Claude such as Allow or Deny, presses no keys there, and never changes its modes, settings or connectors.
- Move the mouse, click, or press any key to stop it. The menu bar sign pauses or quits it.

**Start**: `./jarvis.py`. The apps start by themselves. `./jarvis.py log` shows the last sixty things it did. Ordinary talk is never written down.

**What is new in version 5 of `Voyage Advance.app`**
- You can answer the question under the notch by voice. Only what you say after the question counts, and only if it is a clear yes or no: "yes", "yes, send it", "no".
- It no longer asks for keys, menus, windows, playing, typing, and most of what command Z brings back. It asks before it sends, posts, deletes, pays, signs in, installs or gives access.
- The question says who gets it and what it says. If the chat, the page or the window changes before your yes, nothing happens.
- It can hold a key while it clicks, scroll in one part of a window, and read the menus, the marked words and a whole page.

**What is new in version 5.1**
- It works in ChatGPT, and in Claude when you name Claude (see Limits).
- In DaVinci Resolve and other programs where a film plays, a press no longer fails only because the picture moves. What deletes, sends or pays is still pressed only when the spot looks exactly as before.
- On boards and notes such as Milanote it goes on working when macOS cannot say for a moment which page a spot belongs to.
- "Share screen", "Merge branch", "Replace file" and "Reset iPhone" ask, and so does Restart in the Apple menu.

**Installing it**
1. Click the orange sign, then the ■. In the menu bar, click the sign of Voyage Advance and choose "Quit Voyage Advance".
2. In Terminal, in this folder: `./build-app advance again`. The last line has to be "Built Voyage Advance.app". The old one is now in `build/old`.
3. Open System Settings > Privacy & Security > Accessibility, choose Voyage Advance and click −. Do the same under Screen & System Audio Recording.
4. Open `Voyage Advance.app`. Its window leads you to both switches, first Hands, then Eyes. Switch both on, then press Restart in that window.
5. Start `./jarvis.py` and say "open Notes". It has to open without a question.

If something is wrong: quit it, put the old app from `build/old` back into this folder under the name `Voyage Advance.app`, and do steps 3 to 5 again.

**Never rebuild `Voyage Advance.app` or `Jarvis.app` without a reason**: macOS then forgets their switches and you have to allow them again. After a new `Jarvis.app` the hands have to be built once more as well, because they only take a spoken yes from the ears they know.

**For Claude**
- `jarvis.py` holds the listening, deciding and acting, `mind.py` the matching of words with names and meanings, `brain.json` general wishes with example sentences, `names.json` other words for names in apps, `bin/brain` meaning and short answers (`./build-app brain`), `stage/overlay.html` the look.
- `sh checks/all.sh` runs every check without Claude, `sh checks/claude.sh` the ones with the real Claude on made-up screens, `checks/one.py sim2 "words"` single ones, `checks/ask.py 5:2/5` a part of a group. Run single ones again when the Mac was busy. `checks/soak.py` is hours of rough hearing in seconds, `checks/arena` the page on which Jarvis and Skydive did the same eight tasks (`SKYDIVE.md` there has the numbers).
- Test the understanding with `./jarvis.py try "open notes"`, the hearing with `JARVIS_DRY=1 ./jarvis.py hear recording.wav`. `./dive help` lists what the hands can do.
- `Mind` in `mind.py` is the line to Claude Opus 5.6 (`claude -p`, kept open, warmed up, can be interrupted). `ORDERS` there is what Claude is told. In `jarvis.py`, `View` is what Claude gets to see, `with_claude` the loop of looking and acting, `carry` what each line does. Without Claude everything falls back to `guess`.
