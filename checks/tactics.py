#!/usr/bin/env python3
"""What clients say in a call, made up, and what has to come at once from call.py, without Claude: the kind of advice and the points. And what must bring nothing at all.
Prints only what is wrong, and at the end the counts. No window, no sound, nothing goes to Claude: checks/tactics.py"""
import os, re, sys, tempfile, time
sys.path.insert(0, os.environ.get('CALL_FROM') or os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import call
# kind | what the client says | the points that have to be there, "Label: words in it", more of them with ; between
SAID = """
deliver | What will you deliver?
deliver | So what will you deliver for 50k?
deliver | What will I get?
deliver | What do I get for that?
deliver | What do we get in this package?
deliver | What is included?
deliver | What all is included in this price?
deliver | What's included in that?
deliver | Okay fifty thousand, what will you give?
deliver | For 50k what will you give us?
deliver | What are the deliverables?
deliver | How many videos will I get?
deliver | How many reels will you give?
deliver | What exactly will you provide?
deliver | Does it include the voice over?
deliver | Is the editing included?
deliver | Kya milega?
deliver | Itne mein kya milega?
deliver | 50k mein kya kya milega?
deliver | What does the package include?
deliver | What are you going to deliver?
more | What else can you deliver?
more | What else can you do?
more | What else do you offer?
more | What more will you give?
more | Anything else you can do for us?
more | Apart from this what do you do?
more | What other services do you have?
more | What services do you offer?
more | Aur kya kar sakte ho?
more | What all can you do?
charge | How much does it cost?
charge | How much do you charge for one video?
charge | How much will it be?
charge | What is your price?
charge | What are your charges?
charge | What's the cost for this?
charge | Kitna hoga?
charge | Kitna lagega ek video ka?
charge | How much for one reel?
charge | Tell me the price.
charge | Price?
budget | 15k.
budget | 15 K.
budget | 15 key.
budget | Fifteen thousand.
budget | 15,000.
budget | 1.5 lakh.
budget | Around 20.
budget | Under 30k. | 
budget | My budget is 15k. | Budget: 15k
budget | My budget is around 20. | Budget: 20
budget | Our budget is 15 key. | Budget: 15k
budget | It's 15k. | 
budget | We have 15k for this. | Budget: 15k
budget | We can spend around 20,000. | Budget: 20,000
budget | I can do 15k maximum. | Budget: 15k, at most
budget | Not more than 15k. | Budget: 15k, at most
budget | Under 30k would be good, our budget is under 30k. | Budget: 30k, at most
budget | Our budget is 15k max. | Budget: 15k, at most
budget | I have only 15k. | Budget: 15k, at most
budget | Budget is 1.5 lakhs including GST. | Budget: 1.5 lakhs, everything included
budget | Our budget is fifteen thousand rupees per month. | Budget: fifteen thousand rupees per month
budget | We were thinking of around 25k. | Budget: 25k
budget | Maybe twenty to twenty five thousand. | Budget: thousand
budget | Mera budget 20k hai. | Budget: 20k
budget | We have a budget of 15k, what can you do for that? | Budget: 15k
budget | Okay so 15k is my budget. | Budget: 15k
price | It's too expensive. | 
price | 50k is too much. | 
price | That is too much for us.
price | Bahut mehenga hai.
price | That's a lot of money.
price | It is way over our budget.
price | We cannot afford that much.
price | It's quite costly for us.
discount | Can you do it for less?
discount | Can you give me a discount?
discount | Thoda kam karo.
discount | Thoda kam ho sakta hai?
discount | What is your best price?
discount | Can you do it for 15k?
discount | Is the price negotiable?
discount | Do you have a cheaper option?
others | Someone does it for 5k.
others | Another agency is doing it for 5k.
others | My friend can do it for 5k.
others | We already have an agency.
others | I can get it for 10k somewhere else.
others | One freelancer quoted 8k.
why you | Why should we choose you?
why you | What makes you different?
why you | How are you different from others?
why you | Why should I go with you?
why you | What is special about your studio?
time | How long will it take?
time | When can you deliver?
time | How many days will it take?
time | Kab tak milega?
time | Kitne din lagenge?
time | When will it be ready?
time | How fast can you do it?
time | What is the timeline?
time | Can you deliver by Friday?
time | When will I get the video?
time | How much time do you need?
urgent | We need it by Friday. | When: by Friday
urgent | It's very urgent. | When: urgent
urgent | We need the video before Diwali. | When: before Diwali
urgent | The launch is on 15th January.
examples | Can you show me some examples?
examples | Can I see your work?
examples | Do you have any samples?
examples | Show me your previous work.
examples | Can you share your portfolio?
examples | What kind of videos have you made?
examples | Kaam dikhao.
trust | Have you done this before?
trust | Have you worked with gyms before?
trust | Will it really work?
trust | How many views will I get?
trust | How do I know it will work?
trust | Do you guarantee results?
trust | We had a bad experience with the last agency. | Worry: bad experience
process | How does it work?
process | What is the process?
process | How do you do it?
process | Tell me about your process.
process | Kaise hoga?
process | How will you make it?
from us | What do you need from us?
from us | What do you need from my side?
from us | What should I give you?
changes | How many changes can we make?
changes | How many revisions do we get?
changes | What if we want changes?
changes | Can we change it later?
changes | Are revisions included?
rights | Who owns the video?
rights | Do we get the raw files?
rights | Can we use it for ads?
rights | Will you give the raw footage?
rights | What about the copyright?
payment | What are the payment terms?
payment | How much advance do you need?
payment | Can we pay in instalments?
payment | Do you give a GST invoice?
payment | Can I pay after delivery?
payment | Is there any advance payment?
payment | How do we pay?
ai | Is it AI or real shooting?
ai | Is this AI?
ai | Does AI look real?
ai | Will it look real?
ai | Will people notice that it is AI?
ai | Is it made with AI?
ai | Do you shoot or is it AI?
faces | Who will be in it?
faces | Do you provide actors?
faces | Who will do the voice over?
faces | Do I have to be in the video?
faces | Will there be a voice over?
faces | Can my staff act in it?
script | Who writes the script?
script | Will you write the script?
script | Do we need to give the script?
script | Do you have any ideas for us?
script | What will the story be?
guarantee | What if I don't like it?
guarantee | What if we are not happy with it?
guarantee | Do I get a refund?
guarantee | Agar pasand nahi aaya?
quality | What quality will it be?
quality | Which camera do you use?
quality | Is it in 4K?
team | Who will work on it?
team | How many people are in your team?
team | Who will be my contact?
where | Where are you based?
where | Where is your office?
where | Will you come to our place?
also | Can you also do photos?
also | Do you do social media as well?
also | Can you make a website too?
also | Do you handle Instagram?
also | Can you also run ads for us?
also | Can you do it in Hindi also?
decides | I have to ask my partner. | Decides: their partner
decides | I need to check with my boss. | Decides: their boss
decides | Let me discuss it with my husband. | Decides: their husband
decides | My father takes the final decision. | Decides: their father
decides | Partner se puchna padega.
think | I will think about it.
think | Let me think.
think | I need some time.
think | We will get back to you.
think | Main soch ke batata hoon.
send | Send me the details. | Next: Send them the details
send | Can you send me a proposal?
send | Please send it on WhatsApp.
send | Mail me the quotation.
later | Not now.
later | Maybe next month.
later | Call me after Diwali. | Next: after Diwali
later | Abhi nahi.
ready | Let's do it.
ready | How do we start?
ready | When can we start?
ready | What is the next step?
ready | Okay, let's start.
ready | Send me the invoice.
no need | We are not interested.
no need | We don't need any videos.
no need | We do it ourselves.
problem | We are not getting enough customers. | Problem: not getting enough customers
problem | Our problem is that nobody knows us. | Problem: nobody knows
problem | Our sales are down this year.
wish | We want an AI video for our gym. | Video: AI video for their gym
wish | We need four reels per month. | Wants: four reels per month
wish | I am looking for a brand film for my hotel in Coorg. | Video: brand film for their hotel in Coorg
wish | We need a product video to show our new coffee machine. | Video: product video to show their new coffee machine
wish | Humein ek video chahiye.
wish | We need four reels per month for our new gym in Jayanagar, 30 seconds each, in Hindi and Kannada, for Instagram, before Diwali. | Wants: four reels per month; Length: 30 seconds each; Language: Hindi and Kannada; Where: Instagram; When: before Diwali
wish | We want two cinematic videos of one minute each. | Wants: two cinematic videos; Length: one minute each
- | It should be around 30 seconds. | Length: around 30 seconds
- | Not more than one minute. | Length: not more than one minute
- | It should be in Hindi and English. | Language: Hindi and English
- | Kannada with English subtitles. | Language: Kannada with English subtitles
- | It is mainly for Instagram and YouTube. | Where: Instagram and YouTube
- | We want to put it on our website. | Where: website
- | It should look cinematic and premium. | Style: cinematic and premium
- | We want something simple and clean. | Style: simple and clean
- | It should not look fake. | Worry: not look fake
- | I am worried that it looks like AI. | Worry: it looks like AI
trust | We tried reels last year but it did not work. | Worry: did not work
- | Our customers are mostly young mothers. | Audience: mostly young mothers
- | We want more customers for the new branch. | Goal: more customers for the new branch
- | The goal is to get more admissions. | Goal: more admissions
- | We run two cafes in Indiranagar. | Business: cafes in Indiranagar
- | We have 15 branches. | Business: 15 branches
- | Call me tomorrow at eleven. | Next: tomorrow at eleven
"""
NOTHING = """
Hello, good morning.
Hi, how are you?
I am fine, thank you.
Can you hear me?
Yes, I can hear you.
Your voice is breaking.
One second please.
Give me two minutes.
Just a minute.
Sorry, I was on another call.
How was your weekend?
The weather is so nice today.
It is raining a lot here.
I was in Goa last month.
We went to Mysore for two days.
Did you have lunch?
I had a coffee just now.
My son has exams this week.
Yes.
No.
Okay.
Okay okay.
Hmm.
Right.
Correct.
I see.
That's nice.
That sounds good.
Very good.
Thank you so much.
Yes, exactly.
Exactly, that is what I mean.
I agree with you.
I understand.
Please go on.
Sorry, can you repeat that?
Can you share your screen?
Can you see my screen?
I cannot see your screen.
Can you open the link?
Where are you right now?
I am driving, give me a minute.
Let me close the door.
My name is Meera.
This is Rohan from Tattva Gym.
I saw your page on Instagram.
I saw three videos of yours.
I got your number from Vikram.
Priya told me about you.
My number is 98450 12345.
You have an expensive camera.
Our turnover is two crores.
We have two lakh followers.
We opened in March.
We give our customers a twenty percent discount.
Our products are expensive, so the film must look premium.
It's not expensive at all.
Can you come down to our office in Jayanagar?
What do you think about this?
I am not sure if you can hear me.
We will launch the new menu next month.
We guarantee our customers fresh food.
We will send the details tomorrow.
No need to hurry.
We are happy with the script.
We already have a script.
I want to start a podcast.
How much do you know about our brand?
It is too much work for my team.
We have 15 key points in the menu.
There are 20 people in the shop.
Around 20 people come every day.
I am 35 years old.
It is ten thirty now.
We sell 500 coffees a day.
The shop is open until nine.
We close at eight o'clock.
My phone battery is low.
I will be late by ten minutes.
I need a coffee first.
I need to go to the bank.
We want to ask you something.
My English is not so good.
Can we talk in Hindi?
I speak Kannada at home.
He is on leave this week.
I like your work.
Your reels are really nice.
The last meeting was good.
She is my sister.
Is Rahul also in the call?
Hold on, somebody is at the door.
Let me switch on the light.
The internet is slow today.
I just joined.
How is the traffic there?
Did you watch the match yesterday?
"""
# a point of these must never come: a question holds no point, and the day of a call is not the day of the film
NEVER = (('Can you make four reels for 15k by Friday?', ''), ('Do we need to pay in advance?', ''), ('Is 15k okay?', ''), ('15k is okay?', ''), ('What can you do for 20k?', ''), ('How much is a one minute film in Hindi?', ''), ('I will get back to you by Monday.', 'When'), ('Another agency is asking for one lakh.', 'Budget'), ('Our products are expensive, so the film must look premium.', 'Budget'))
# said while it still grows: the same single card, and none that is gone a second later
GROWS = [l.split(' | ') for l in SAID.strip().split('\n')]

def hears(said, grows=False):
    """The way Jarvis does it, with the class itself."""
    c = call.Call(folder=tempfile.gettempdir() + '/nothing-here/'); c.begins('x 1'); c.began -= 600
    if grows:
        w = said.split()
        for i in range(len(w)): c.catches(' '.join(w[:i + 1]))
    c.adds('them', said, 0, .95); return [k for what, k in c.news if what == 'advice'], call.notes(call.put_right(said))
bad = {'kind': 0, 'points': 0, 'nothing': 0, 'grows': 0, 'form': 0}
def miss(what, *more): bad[what] += 1; print('MISS', what, '|', *more)
short = 0
for kind, said, *points in GROWS:
    got, notes = hears(said.strip()); want = [] if kind.strip() == '-' else [kind.strip()]
    if got != want: miss('kind', said, '| wants', want, 'got', got)
    for p in filter(None, (x.strip() for x in (points[0] if points else '').split(';'))):
        label, text = p.split(': ', 1)
        if not any(a == label and text.lower() in b.lower() for a, b in notes): miss('points', said, '| wants', p, 'got', notes)
    if hears(said.strip(), True)[0] != got: miss('grows', said, '| at the end', got, 'while it grows', hears(said.strip(), True)[0])
for said in NOTHING.strip().split('\n'):
    got, notes = hears(said)
    if got: miss('nothing', said, '| got', got)
    if notes and said not in ('Our products are expensive, so the film must look premium.', 'We will launch the new menu next month.', 'We are happy with the script.', 'We will send the details tomorrow.'): miss('nothing', said, '| points', notes)
for said, label in NEVER:
    notes = call.notes(call.put_right(said))
    if [n for n in notes if not label or n[0] == label]: miss('nothing', said, '| points', notes)
for kind, (_, title, lines) in call.TACTICS.items():     # ready words that can be read at a glance
    said = [l.split('“')[1].split('”')[0] if '“' in l else l for l in lines]
    if not (1 < len(lines) < 4 and lines[0].startswith('Say: “') and lines[1].startswith('Ask: “') and re.fullmatch('[a-z ]{2,12}', kind) and all(len(s.split()) < 15 for s in said)): miss('form', kind, lines)
# how long one look takes: every kind and every point, for a long sentence, and for twelve seconds of talk
long = 'We need four reels per month for our new gym in Jayanagar, 30 seconds each, in Hindi and Kannada, for Instagram, before Diwali, and our budget is around 15k'; t = time.perf_counter()
for _ in range(100): [w.search(long) for w, *_ in call.TACTICS.values()]
look = (time.perf_counter() - t) * 10; t = time.perf_counter()
for _ in range(100): call.notes(long)
note = (time.perf_counter() - t) * 10
if look > 1 or note > 1: miss('form', f'too slow: {look:.2f} ms for the kind, {note:.2f} ms for the points')
print(f'{len(GROWS)} sentences of clients, {len(NOTHING.strip().splitlines()) + len(NEVER)} that bring nothing, {len(call.TACTICS)} kinds; one look {look:.2f} ms, the points {note:.2f} ms; ' + ('all fine' if not any(bad.values()) else 'misses: ' + ', '.join(f'{v} {k}' for k, v in bad.items() if v)))
sys.exit(any(bad.values()))
