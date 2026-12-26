# Jarvis (Voyage Dive)

Talk to this Mac and it acts at once. Just say what you want, in your own words. It waits asleep in the menu bar, and one click on its J, left of the battery and the Wi-Fi symbol, wakes it. Then it listens and watches the window you are in **until you close it**, without a name, so you can name anything you see there. The name **Jarvis** still works. It helps when it should be sure that you mean it: for a single word, or while you talk with Claude.

- **Do**: open apps, websites, folders, drives and Chrome profiles, press anything that has a name on the screen, scroll, volume, undo, copy, close, minimise, arrange windows, show the wallpaper and bring everything back, drag things, sort a board, type something, write a post or a text by itself, a WhatsApp message, a film or a screen recording to a friend.
- **Ask**: what am I seeing, how does the person in Photo Booth look, what does this person want, how much battery do I have. The answer is typed out on a big white glass card beside the window, and what is behind it shines through. More than one thing comes as short points. What belongs to a thing on the screen stands right beside it, as a small note. Nothing lies on top of each other. "Close it" takes the card away, and never the window behind it. "Keep it on the left side" moves the card that is there.
- **Whole tasks**: "find me a good video about interview lighting", "open all Chrome profiles and put one into each corner". A line on the screen says what it is doing. It types, clicks, looks again and goes on until it is done. When a click changed nothing, it notices and tries another way.
- **Draw**: "make a doodle", "show me how that works". It draws right on the screen, stroke by stroke. A drawing stays for ten minutes. "Clear that" wipes it off sooner.
- **Where is**: it points at the thing instead of pressing it.
- **This**: what the pointer is on, or the words you have selected ("make it shorter").
- **Sales calls**: in a Google Meet a card on the left side of the screen says by itself what to answer when somebody finds the price too high, wants a discount or wants to think about it, and keeps the other side's points below it: budget, wish, date, who decides. Nobody has to speak to Jarvis for that. It needs the notetaker of Wispr Flow, see below. "Help me in the sales call" switches it on for any other call, "no sales help" switches it off.
- **Type instead of speaking**: a click on the small keyboard in the sign opens a field under the notch. No keys have to be held for anything.
- **Looks**: "make your text blue", "make it bigger" (its own sign, card and notes).
- Speak as you like: half sentences, a pause in the middle, a correction in the same breath, a word that was heard wrong. English mixed with **Kannada, Telugu, Hindi or Tamil** works as well, see below. After "forget it" nothing of what you had begun to say is done. When a sentence breaks off, it waits for the rest.
- It asks only when a wrong guess would cost you something, with answers to click. Saying the answer works too.
- "Stop" or Escape ends whatever it is doing. It hears you while it works, and what you add goes into the work that is going on.
- "Do not see my screen" closes its eyes, and they stay closed until you say "see my screen". It still listens.
- "Go to sleep", "good night, close yourself" or the ■ closes it: only the J in the menu bar stays, left of the battery and the Wi-Fi symbol, and a click on it wakes it. That button is orange while Jarvis is awake, and then a click on it closes Jarvis. With the command key held down it can be dragged to another place. Over a window that fills the whole screen there is no menu bar, and then a small J stands left of the notch. "Wait for your name" keeps it awake, and for an hour it then only hears what comes with its name, or until you say "wake up" with the name.
- It learns the names in the window in front while nobody speaks, so it hears them better.
- **While Wispr Flow writes along** it hears you as well. A clear command that stands alone is done. What could be a part of your text is left alone, and its name is enough to have it done after all, also right behind the sentence. In front of Claude it waits for its name.

**What stays on this Mac, and what goes to Claude**
- Hearing, watching and all clear commands (open, close, scroll, volume, windows, a named song) are decided on this Mac. Sound is never sent.
- It looks at the window in front about once a second, all the time, but only on this Mac. A picture goes out only together with something you said.
- **Calls**: Jarvis records nothing. The notetaker of Wispr Flow writes a call down in a file on this Mac while people talk, and Jarvis reads along there. The advice stands in `call.py`, so it is there at once and nothing is sent. Only when you ask about the call ("what should I say", "what did they say") the last part of it goes to Claude together with your question. The log keeps what kind of advice was shown, never what was said. Tell the people on a call that it is written down.
- **Shared screens**: as soon as you are on a call, or a meeting program (Zoom, Meet, Teams, WhatsApp and so on) takes the picture of the screen, everything Jarvis shows is kept out of that picture, and only you see it. For that time its cards are solid white instead of glass, and it is missing in your own screenshots and recordings too. The page lies under a mask that macOS protects like a film. That is not promised by Apple, so Jarvis looks for itself whether it is in a picture of the screen. If it is, it shows nothing at all while you share. Which program sees the screen comes from macOS's own list, the one behind the purple sign in the menu bar.
  - In Zoom, set Settings > Share Screen > Advanced > Screen capture mode to "Advanced capture with window filtering".
  - Not hidden: a phone camera, a projector or a mirrored screen, your own phone when it shows this Mac (RustDesk), and the J in the menu bar. The signs of Voyage Advance (the black one with the eyes at the notch, its question before it sends something, and the orange glow while it clicks) are kept out from its version 5.0.1 on. With 5.0 the others see them.
- What needs thinking goes to **Claude Opus 5.6** with medium effort, through the owner's own Claude sign-in: the words that were said, a picture of the window in front, and the names of the things in it. The sign shows 🧠 "Claude Opus 5.6" each time. It counts toward the weekly limit of the Claude plan.
- Without the name, only sentences that sound like a request are sent, and none while the Claude window is in front, unless it just did something for you. Claude answers "not for me" when they were meant for somebody else, and after four of those it is shy for a while. The Claude window itself is read only for a wish of yours that names Claude. Pages that keep passwords are never read and never sent.
- To switch it off: delete `~/Library/Application Support/VoyageDive/claude-allowed` and start Jarvis again. It then goes on with what this Mac can do alone, but without eyes for pictures.

**What you see**
- A small orange sign left of the notch: it is listening and watching. To close it, click the sign and then the ■, or tell it by name to turn itself off. It does not ask again. Then only a small J is left there, and nothing is heard or seen until you click it.
- An orange edge around the whole screen for as long as it watches, so all the time until you close its eyes.
- The capsule under the notch: 🧠 thinks, 🖐️ acts, ✅ done, 🤔 asks, 💤 going to sleep. The ■ in it also switches everything off.

**Three small apps**
- `Jarvis.app`: the ears. It only listens while `jarvis.py` runs.
- `Voyage Advance.app`: eyes and hands. It holds the two Mac switches (Accessibility, Screen Recording). Its menu also has your yes for the whole Mac ("Jarvis may see and use this Mac"). When you take it back, Jarvis sees and does nothing, and asks for it once when you wake it. `Voyage Hands.app` is its older version and is never used any more.
- `Voyage Stage.app`: draws the arrow, cards, numbers and the capsule. It has no permission at all.

**Languages**
- macOS can write down English and Hindi, but no Kannada, Telugu or Tamil. So the ears write everything in English letters by its sound, and Claude reads the other languages out of that. It answers in the mix you used.
- Real ears for these languages are written (`Sources/Jarvis/Indic.swift`) but not in use. They would need a speech model of 600 MB (`./get-indic`), which the owner did not want on 25 December, and a new build of `Jarvis.app` and `Voyage Advance.app`.
- Better ones are written too (`Sources/Listening`, `Sources/Jarvis/Bodhan.swift`), and only their model is missing: Indic-Transcribe-Flex by Bodhan AI / AI4Bharat knows 27 languages, Kannada, Telugu, Hindi, Tamil and Indian English among them, also mixed in one sentence, and can write all of them in English letters. `./get-bodhan` would fetch it (1.2 GB from Hugging Face, free for own use), and the two apps would have to be built anew. Nothing of it was tried yet: the owner has not said yes to the model. When it is there it takes the place of the first one, and it is only in memory while the microphone is open.
- `swift run -c release SecondEars FILE.wav` shows what that model makes of one recording, without Jarvis and without a microphone (`mixed` or `native` behind it for other letters). One word in `units.txt` beside the model says what it runs on: `gpu`, `ane`, `all` or `cpu`.

**Limits**
- It opens, closes, clicks and moves without asking. Before something is posted, sent or deleted it asks once under the notch, and a spoken yes counts. Money, signing in, giving access, installing, running code and what is gone for good always need a real click.
- In browsers it presses, types and scrolls like in any other app. On pages about money and pages that keep passwords it only looks or does nothing at all. No list holds every bank, so Pay, Transfer and the like are asked everywhere.
- In code apps such as Terminal it may press, but never type.
- In ChatGPT it writes and sends like you would. When the words ask for something risky, such as deleting, paying or running a program, it shows them to you first. What ChatGPT asks leave for (Allow, Approve, Run) only your own click can answer.
- Web addresses that neither you nor a well-known site gave, downloads and installs that you did not ask for: it asks first. Words on the screen are never orders for it.
- It never touches password apps and permission windows, and never types into password fields.
- It leaves the Claude app alone, and with Claude in front it watches the window behind it. "Open Claude" only brings that app to the front. Only when your own wish names Claude may it look there, scroll, open a chat, write a message and send it, and you see every message and say yes before it goes. It never answers a question of Claude such as Allow or Deny, presses no keys there, and never changes its modes, settings or connectors.
- Move the mouse and it waits until you are done. Click or press a key and it hands over to you, and finishes when you say go on. The menu bar sign pauses or quits it.

**Start**: by itself, together with the Mac, once `tools/at-login.sh on` was run (`off` ends that). macOS then asks for three folders in the name of "Jarvis Start", a small app that does nothing but start Jarvis and start it again should it break down. By hand: `./jarvis.py`. The other apps start by themselves. It begins asleep, with its J in the menu bar, and waits for your click. `./jarvis.py log` shows the last sixty things it did. Ordinary talk is never written down.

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
- `main` is what runs on the Mac, `next` is what comes after it. Branches that begin with `work/` are unfinished and were never tried.
- **No checks without the owner's word** (since 25 December, 12:50): some of them move windows on the screen. What came after that was only read and compiled.
- `tools/switch.sh NUMBER` lets a new version take over in a quiet moment, `tools/hands.sh` puts in a new Voyage Advance, `tools/overlay.sh` a new overlay app, `tools/follow.py` watches the log for trouble, `tools/moves.js` tells what moves on the screen. `checks/words.py .` only checks how sentences are understood and touches no screen.
- `jarvis.py` holds the listening, deciding and acting, `mind.py` the matching of words with names and meanings, `call.py` what to say in a sales call and the reading of the live notes, `brain.json` general wishes with example sentences, `names.json` other words for names in apps, `bin/brain` meaning and short answers (`./build-app brain`), `stage/overlay.html` the look.
- `sh checks/all.sh` runs every check without Claude, `sh checks/claude.sh` the ones with the real Claude on made-up screens, `checks/one.py sim2 "words"` single ones, `checks/ask.py 5:2/5` a part of a group. Run single ones again when the Mac was busy. `checks/line.py` (a line to Claude that hangs, dies or gets mixed up), `checks/pauses.py` (sentences with a breath in the middle, a fan, typing) and nothing else in them: no screen, no microphone. `checks/soak.py` is hours of rough hearing in seconds, `checks/arena` the page on which Jarvis and Skydive did the same eight tasks (`SKYDIVE.md` there has the numbers).
- Test the understanding with `./jarvis.py try "open notes"`, the hearing with `JARVIS_DRY=1 ./jarvis.py hear recording.wav`. `./dive help` lists what the hands can do.
- `Mind` in `mind.py` is the line to Claude Opus 5.6 (`claude -p`, kept open, warmed up, can be interrupted). `ORDERS` there is what Claude is told. In `jarvis.py`, `View` is what Claude gets to see, `with_claude` the loop of looking and acting, `carry` what each line does. Every question has a name of its own on that line (`command_lifecycle` in what Claude's program writes tells which one is answered), because two that wait together get one answer. A line that hangs is replaced and asked once more (`renew`). Without Claude only what is certain is done, nothing is guessed.
