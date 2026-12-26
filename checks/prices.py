"""The price for a client: every sum, what is lifted, what comes from the papers, the yes of its owner, and that nothing of it reaches the client before. Silent, made-up people, a folder of its own, a pretended Claude: python3 checks/prices.py
It prints only what is wrong, and at the end how much was checked."""
import datetime, os, re, shutil, sys, tempfile, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(prefix='prices-') + '/'
os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=T + 'Jarvis/', TMPDIR=T); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import clients as c, papers as p, prices as q     # the ones of the project, for its folder stands first
assert c.ROOT.startswith(T), 'these would be the real folders'
good, bad = 0, []
def ok(what, is_, want=True):
    global good
    if is_ == want: good += 1
    else: bad.append(what); print(f'WRONG  {what}: {is_!r}, not {want!r}')
p.today = lambda: datetime.date(2026, 12, 27)
A, B, C = 'Blue Lotus Skin', 'MoonCar', 'Tattva Gym'
def size(name, price, days=9, seconds=45, people=2, buy='nothing', papers='no', what='one film of 45 seconds in 3 formats', why='it is a real film'): return f'size: {name}\nin it: {what}\nseconds: {seconds}\ndays: {days}\npeople: {people}\nbuy: {buy}\npapers: {papers}\nprice: {price}\nwhy: {why}\n'
def answer(*some, **more):
    x = {'title': 'the serum film', 'currency': 'rupees', 'their money': 'unknown', 'recommend': 'The film', 'because': 'it is one strong film', 'others': 'nothing', 'worth': 'nothing', 'ask': 'What does one more order bring you?', 'say': '"You get the serum film in three formats. That is {The film} plus GST."', 'less': '"Then we begin with your bottle. That is {First look} plus GST."', **{k.replace('_', ' '): v for k, v in more.items()}}
    return ''.join(f'{k}: {x[k]}\n' for k in ('title', 'currency', 'their money')) + ''.join(some) + ''.join(f'{k}: {x[k]}\n' for k in ('recommend', 'because', 'others', 'worth', 'ask', 'say', 'less'))
BIG, FILM, LOOK = size('Complete launch', 652000, 14, 50, buy='music 6000, voice 5000, sound 8,000', what='main film, 4 short cuts, 6 stills'), size('The film', 382000, buy='music 6000, sound 8000'), size('First look', 75000, 3, 5, what='3 pictures, 1 moving shot')
asked, answers = [], []
def think(orders, words): asked.append((orders, words)); return answers.pop(0) if answers else answer(BIG, FILM, LOOK)
def fresh(*texts, costs='', prices=''):
    shutil.rmtree(c.ROOT, ignore_errors=True); c._read.clear(); c.begin(); [c.make(n) for n in (A, B, C)]; asked.clear(); answers[:] = texts; c.add(A, 'Meera wants 800 more orders a month, one order brings her 1200'); c.add(B, 'Vikram has 40 lakh'); c.write(c.STUDIO + 'What we do.txt', 'Two founders make films')
    if costs: c.write(c.STUDIO + 'Costs.txt', costs)
    if prices: c.write(c.STUDIO + 'Packages.txt', prices)
def there(name=A): return open(c.folder(name) + q.FILE, encoding='utf-8').read()
def old(name=A): return sorted(os.listdir(c.folder(name) + 'Old')) if os.path.isdir(c.folder(name) + 'Old') else []
def row(text, name): return next((l for l in text.split('\n') if l.lstrip('*').startswith(name + ':')), '')
def why(text, name): return next((l for l in text.split('\n') if l.startswith(f'- {name}: ')), '')


def numbers():
    ok('written', [q.grouped(n) for n in (5, 999, 1000, 60000, 380000, 1234567, 12000000)], ['5', '999', '1,000', '60,000', '3,80,000', '12,34,567', '1,20,00,000']); ok('dollars', q.money(11000, True), '$11,000')
    ok('said', [q.spoken(n, False) for n in (380000, 60000, 400000, 62500, 12000000)] + [q.spoken(4500, True)], ['3.8 lakh', '60 thousand', '4 lakh', '62,500', '1.2 crore', '4,500 dollars'])
    ok('round', [q.clean(n, False) for n in (381999, 382500, 497600, 504000, 506000, 12, 58995)], [380000, 385000, 500000, 500000, 510000, 5000, 60000]); ok('round, abroad', [q.clean(n, True) for n in (4474, 4475, 11020)], [4450, 4500, 11000]); ok('never down', [q.up(n, False) for n in (216200, 220000, 500001)], [220000, 220000, 510000])
    for t, want in {'₹5.5 lakh': [550000], '3,80,000 rupees': [380000], '75k and 24 thousand dollars': [75000, 24000], 'from 4 to 12 lakh': [400000, 1200000], '₹3.12 to ₹3.84 lakh': [312000, 384000], '3 lakh 80 thousand': [380000], '1.2 crore': [12000000], '$1,500': [1500], 'Rs. 5,50,000/-': [550000], '45 seconds, 3 ads, 15 percent, in 2027, 60s, 16:9': [], '1200': [1200]}.items(): ok(f'money in "{t}"', [n for _, _, n, _ in q.amounts(t)], want)
    ok('which ones are dollars', [d for *_, d in q.amounts('$1,500 and 24 thousand dollars and 5 lakh')], [True, True, False])
    for t, want in {'four lakh': '4 lakh', 'four and a half lakh': '4.5 lakh', 'three point eight lakh': '3.8 lakh', 'sixty five thousand': '65 thousand', 'half a lakh': '0.5 lakh', 'a lakh': '1 lakh', 'two three lakh': '2 3 lakh', '5.5L': '5.5 lakh', 'none of them': 'none of them', 'someone': 'someone'}.items(): ok(f'"{t}"', q.digits(t), want)
    fresh(); ok('no costs yet', q.costs(), (q.CAREFUL, list(q.CAREFUL))); fresh(costs='Day rate: 12,000 rupees\n Tools for a finished minute: 25k\nsurprise: 20 percent\nThe weather: 7\nDollar\n'); ok('costs as its owner writes them', q.costs(), ({'day': 12000, 'tools': 25000, 'surprises': 20, 'dollar': 85}, ['dollar']))
    fresh(costs='Day rate: 9000\nMy own note\n'); ok('told', (q.tell('my day is twelve thousand, tools 25,000 for a finished minute and surprises 20 percent'), open(c.STUDIO + 'Costs.txt').read()), ({'day': 12000, 'tools': 25000, 'surprises': 20}, 'My own note\nDay rate: 12000\nTools for a finished minute: 25000\nSurprises: 20\n')); ok('one more', (q.tell('a dollar is 88 rupees'), q.costs()), ({'dollar': 88}, ({'day': 12000, 'tools': 25000, 'surprises': 20, 'dollar': 88}, []))); ok('not understood', [q.tell(x) for x in ('it is fine', 'my day is long', 'a day is 3', 'surprises 900 percent')], [{}] * 4)


def sums():
    fresh(); t = q.suggest(think, 'blue lotus skin'); ok('the beginning', t.split('\n')[:3], ['# Price for Blue Lotus Skin: the serum film', 'Suggested on 27 December 2026. It counts only after your yes', '']); ok('it is kept', there(), t + '\n')
    ok('sizes, the biggest first', q.sizes(t), [('Complete launch', '6,50,000 plus GST', False), ('The film', '3,80,000 plus GST', True), ('First look', '75,000 plus GST', False)])
    # (30,000 tools + 14,000 + 9 days x 2 people x 8,000) x 1.15 = 2,16,200
    ok('the sum', why(t, 'The film') and [l for l in t.split('\n') if 'With 15 percent' in l][1], '- The film: 9 days, 2 people, 8,000 a day each: 1,44,000. Tools 30,000, music 6,000, sound 8,000. With 15 percent for surprises 2,16,200'); ok('the lowest prices', row(t, 'Never below'), 'Never below: 3,20,000 for the complete launch, 2,20,000 for the film, 60,000 for the first look'); ok('what was taken on trust', 'My assumptions: a day of each of you 8,000, the tools of a finished minute 40,000, surprises 15 percent, how many days it takes. Tell me yours' in t); ok('no word about dollars at home', 'dollar' in t, False)
    fresh(costs='Day rate: 12000\nTools for a finished minute: 25000\nSurprises: 20'); t = q.suggest(think, A); ok('with their own costs', '9 days, 2 people, 12,000 a day each: 2,16,000. Tools 18,800, music 6,000, sound 8,000. With 20 percent for surprises 2,98,560' in t); ok('then only the days are a guess', q.line(t, 'My assumptions'), 'how many days it takes. Tell me yours'); ok('a day rate goes to Claude, the file does not', ('12,000 rupees for a day' in asked[0][1], 'Costs.txt' in asked[0][1]), (True, False))
    fresh(answer(BIG, FILM, size('First look', 40000, 3, 5))); t = q.suggest(think, A); ok('lifted', (row(t, 'First look')[:18], 'lifted from 40,000, because below 60,000 you pay to work' in why(t, 'First look')), ('First look: 60,000', True))
    fresh(answer(size('Complete launch', 230000, 9, 45), FILM.replace('382000', '225000'), LOOK)); t = q.suggest(think, A); ok('the big one lies above the small one', ([n for _, n, _ in q.sizes(t)], 'clearly above' in why(t, 'Complete launch')), (['2,95,000 plus GST', '2,25,000 plus GST', '75,000 plus GST'], True))
    fresh(answer(LOOK, FILM, BIG)); ok('put in order', [n for n, _, _ in q.sizes(q.suggest(think, A))], ['Complete launch', 'The film', 'First look']); fresh(answer(FILM, recommend='The film', say='x', less='')); t = q.suggest(think, A); ok('one size is enough', (len(q.sizes(t)), '“Then we take something out. What can wait?”' in t), (1, True))


def right():
    """What does not stand in the material is not written."""
    fresh(answer(BIG, FILM, LOOK, worth='800 | orders | 1200 | a month', others='a film for a brand is said to cost 4 to 12 lakh (rough)')); t = q.suggest(think, A); ok('worth, with their numbers', '- Worth to them: 800 more orders a month at 1,200, that is 9,60,000. It pays for the film after 317 more orders, before their own costs' in t); ok('others, from the library', '- Others ask: a film for a brand is said to cost 4 to 12 lakh (rough)' in t)
    fresh(answer(BIG, FILM.replace('it is a real film', 'others pay 9 lakh for it'), LOOK, worth='900 | more orders | 1200 | a month', others='another studio takes 7,77,000')); t = q.suggest(think, A); ok('numbers from nowhere', ('10,80,000' in t, '7,77,000' in t, '9 lakh' in t, '- Worth to them: 1,200 for each. It pays for the film after 317 more orders' in t), (False, False, False, True)); ok('then a question', '- Ask them: “What does one more order bring you?”' in t)
    for what, say in {'another price': '"That is 2 lakh plus GST."', 'no price': '"It is a fine film."', 'a size that does not exist': '"That is {The big one}."', 'money back': '"That is {The film}, with money back."', 'another size': '"That is {First look}."', 'nothing': 'nothing'}.items(): fresh(answer(BIG, FILM, LOOK, say=say)); ok(f'the plain sentence for {what}', '“You get one film of 45 seconds in 3 formats. That is 3.8 lakh plus GST.”' in q.suggest(think, A))
    fresh(); t = q.suggest(think, A); ok('the sentence', t.split('## Say it\n')[1].split('\n'), ['“You get the serum film in three formats. That is 3.8 lakh plus GST.”', 'When it is too much: “Then we begin with your bottle. That is 75 thousand plus GST.”'])
    fresh(answer(BIG, FILM, LOOK, their_money='100000')); c.add(A, 'They have 1 lakh for it'); t = q.suggest(think, A); ok('a small client gets the smaller size, for the same price', ([x[1:] for x in q.sizes(t)][1:], 'biggest one for the 1,00,000 that they have' in t, '“You get 3 pictures, 1 moving shot. That is 75 thousand plus GST.”' in t), ([('3,80,000 plus GST', False), ('75,000 plus GST', True)], True, True))
    fresh(answer(BIG, FILM, LOOK, their_money='15000')); c.add(A, 'They have 15 thousand'); ok('not enough for anything', 'the 15,000 that they have are not enough for it' in q.suggest(think, A)); fresh(answer(BIG, FILM, LOOK, their_money='100000')); ok('money that nobody named', q.sizes(q.suggest(think, A))[1][2])
    fresh(answer(size('Launch', 1200000, 14, 60, papers='yes'), size('The film', 183333, 9, papers='yes'), LOOK.replace('papers: no', 'papers: yes'), recommend='Launch'), prices='Launch 12 lakh. The film: 1,83,333. All plus GST'); t = q.suggest(think, A); ok('their papers win', [n for _, n, _ in q.sizes(t)], ['12,00,000 plus GST', '1,83,333 plus GST', '75,000 plus GST']); ok('and say so', ('the price from your papers' in why(t, 'Launch'), 'Careful, by this sum it lies under what it costs you: 2,05,000' in why(t, 'The film'), 'papers' in why(t, 'First look')), (True, True, False))
    fresh(answer(size('The film', 11000, 9, papers='yes'), size('First look', 1500, 3, 5, papers='yes'), currency='dollars'), prices='The film 5.5 lakh\nAbroad: the launch 24 thousand dollars, the film 11 thousand, first look 1,500'); t = q.suggest(think, A); ok('dollars are said once in a line', [('the price from your papers' in why(t, n)) for n in ('The film', 'First look')], [True, True])
    fresh(answer(size('The film', 200000, 9, papers='owner')), answer(size('The film', 200000, 9, papers='owner'))); ok('a price that its owner named', '2,00,000' in row(q.suggest(think, A, wish='the film is two lakh'), 'The film')); ok('and one that nobody named', '2,05,000' in row(q.suggest(think, B), 'The film'))
    fresh(answer(size('The film', 4474, 9, buy='music 6000'), size('First look', 300, 3, 5), currency='dollars', say='"That is {The film}."')); t = q.suggest(think, B); ok('abroad', (q.sizes(t), 'With 15 percent for surprises 2,07,000, that is $2,435' in t, '“That is 4,450 dollars.”' in t, 'a dollar 85' in t, 'GST' in t), ([('The film', '$4,450', True), ('First look', '$700', False)], True, True, True, False))


def careful():
    fresh(); q.suggest(think, A, 'them: hello'); words = asked[0][1]; ok('goes along', all(x in words for x in ('Meera wants 800', 'Two founders', 'them: hello', '27 December 2026', '8,000 rupees for a day'))); ok('nothing of somebody else', 'Vikram' in ''.join(asked[0]), False); ok('the library', c.library('pricing', 'offers', 'market') in asked[0][0])
    first = there(); answers[:] = ['I am sorry.', 'Still nothing']; ok('nothing useful', (q.suggest(think, A), there() == first, len(asked)), ('', True, 3)); answers[:] = ['Sorry', answer(FILM)]; ok('asked again', len(q.sizes(q.suggest(think, A))), 1); ok('the older one is kept', (len(old()), open(c.folder(A) + 'Old/' + old()[0], encoding='utf-8').read() == first), (1, True)); ok('and shown', 'An earlier suggestion that the owner has not confirmed' in asked[-1][1])
    ok('nobody', (q.suggest(think, 'Nobody'), q.state('Nobody'), q.confirm('Nobody'), q.block('Nobody'), q.loose('Nobody'), q.card(''), q.sizes('')), ('', '', '', '', set(), '', []))
    q.confirm(A); n, t = len(asked), there(); ok('what is confirmed is not touched', (q.suggest(think, A) + '\n' == t, len(asked) == n, q.state(A)), (True, True, 'confirmed')); q.suggest(think, A, wish='two films'); ok('only when they wish for something', (q.state(A), 'The prices so far, confirmed' in asked[-1][1]), ('suggested', True))
    for bad_ in ('size: X\nprice: 5', 'size: X\ndays: 0\nprice: 50000', 'size: \ndays: 3\nprice: 50000', 'price: 50000', 'size: X\ndays: 900\nprice: 50000', 'size: X\ndays: 3\nprice: much'): ok(f'no size: {bad_[:30]!r}', q.pieces(bad_)[1], [])
    ok('twice the same name', len(q.pieces(FILM + FILM)[1]), 1); ok('as a table, and with stars', [s['price'] for s in q.pieces('**size:** The film\n- days: 9\n**price:** ₹3.8 lakh')[1]], [380000])


def hand():
    """As somebody types who never read how it has to look."""
    t = '\ufeffPrice for the gym\r\nconfirmed by me on Monday\r\n- *One reel: 40 thousand | upright\r\n- Three reels : ₹1,05,000 + GST\r\nWe talk on Friday: maybe\r\nnever below: 30,000\r\n## Why\r\n- Ten reels: 3 lakh'; fresh(); c.write(c.folder(C) + q.FILE, t)
    ok('sizes', q.sizes(q.saved(C)), [('One reel', '40 thousand', True), ('Three reels', '₹1,05,000 + GST', False)]); ok('state', q.state(C), 'confirmed'); ok('card', q.card(q.saved(C)).split('\n'), ['# Price for the gym', '- One reel, recommended | 40 thousand', '- Three reels | ₹1,05,000 + GST', '- Never below | 30,000', '- Confirmed | it counts in calls and proposals'])
    c.write(c.folder(C) + q.FILE, t.replace('confirmed by me on Monday', 'I think')); ok('without that word it is a suggestion', q.state(C), 'suggested'); c.write(c.folder(C) + q.FILE, 'Call them on Monday'); ok('no price', (q.state(C), q.confirm(C)), ('', '')); c.write(c.folder(C) + q.FILE, t.replace('confirmed by me on Monday\r\n', '')); ok('no line for it', (q.confirm(C).split('\n')[1], q.state(C)), ('Confirmed on 27 December 2026', 'confirmed'))
    fresh(); q.suggest(think, A); k = q.card(there()).split('\n'); ok('a card of 8 lines', (len(k), k[0], k[2], k[4][:15], k[5][:8], k[6][:11], k[7]), (8, '# Price for Blue Lotus Skin: the serum film', '- The film, recommended | 3,80,000 plus GST', '- Never below |', '- Say | ', '- I assumed', '- Only a suggestion | say yes, or what to change')); ok('all of them short', max(map(len, k)) < 170)


def yes():
    fresh(); t = q.suggest(think, A); y = q.confirm(A); ok('yes', (y.split('\n')[1], q.state(A), y.split('\n')[2:] == t.split('\n')[2:], len(old())), ('Confirmed on 27 December 2026', 'confirmed', True, 1)); ok('twice', (q.confirm(A, 'yes, that is fine') if False else q.confirm(A), len(old())), (y, 1)); ok('no assumption any more', 'I assumed' in q.card(y), False)
    for change, want in {'make the film 4 lakh': {'The film': '400000'}, 'the film four and a half lakh and the first look 70 thousand': {'The film': '450000', 'First look': '70000'}, '3.5 lakh': {'The film': '350000'}, 'yes, but 4 lakh plus GST for the film': {'The film': '400000'}, 'the launch at 7 lakh': {'Complete launch': '700000'}, 'the film 4 lakh instead of 3.8 lakh': {'The film': '400000'}}.items(): ok(f'"{change}"', q.meant(change, q.sizes(t), None), want)
    for change in ('make it 20 thousand less', 'cheaper please', 'the launch film 5 lakh', 'everything 10 percent more', 'leave out the first look', 'I do not know'): ok(f'not sure: "{change}"', q.meant(change, q.sizes(t), None), {})
    y = q.confirm(A, 'yes, make the film four lakh'); ok('changed everywhere', (row(y, '*The film') or row(y, 'The film'), y.count('3,80,000'), '3.8 lakh' in y, '“You get the serum film in three formats. That is 4 lakh plus GST.”' in y, '- You set the film to 4,00,000, it was 3,80,000' in y), ('*The film: 4,00,000 plus GST | one film of 45 seconds in 3 formats', 1, False, True, True)); ok('and confirmed', q.state(A), 'confirmed')
    y = q.confirm(A, 'the film 2 lakh'); ok('under the lowest', '- You set the film to 2,00,000, it was 4,00,000. Careful, that lies 20,000 under your lowest price' in y); ok('one line for it', y.count('- You set the film'), 1); now = there()
    for change in ('make it nice', 'the film 4', 'the film 40 crore'): ok(f'nobody is sure, nothing is confirmed: "{change}"', (q.confirm(A, change), there() == now), ('', True))
    fresh(); q.suggest(think, A); say = lambda *l: lambda o, w: '\n'.join(l); y = q.confirm(A, 'everything ten percent more, no first look', say('Complete launch | +10%', 'The film | +10%', 'First look | out')); ok('Claude reads it, the sums are done here', q.sizes(y), [('Complete launch', '7,20,000 plus GST', False), ('The film', '4,20,000 plus GST', True)]); ok('it is noted', '- You left out the first look, it was 75,000' in y)
    y = q.confirm(A, 'the film twenty thousand less', say('the film | -20000')); ok('less', row(y, '*The film') or row(y, 'The film'), '*The film: 4,00,000 plus GST | one film of 45 seconds in 3 formats'); ok('unclear', q.confirm(A, 'hm', say('unclear')), ''); ok('a size that is not there', q.confirm(A, 'hm', say('The movie | 5')), ''); y = q.confirm(A, 'no film', say('The film | out')); ok('another one is recommended then', q.sizes(y), [('Complete launch', '7,20,000 plus GST', True)]); ok('all gone', q.confirm(A, 'none', say('Complete launch | out')), '')
    fresh(); q.suggest(think, A); c.write(c.folder(A) + q.FILE, there().replace('## Why', 'My own note: call Ravi\n## Why')); y = q.confirm(A); ok('what its owner wrote stays', 'My own note: call Ravi' in y)


DOC = '# The serum film: ready in March\nFor Meera | today\nThe film for ₹3.8 lakh plus GST.\n## What you get\n| | *The film | First look |\n|---|---|---|\n| Film | 1 | no |\n| Price | ₹3.8 lakh plus GST | ₹75,000 plus GST |\n\n- After the first look, ₹3,05,000 is left. Half of the film is ₹1.9 lakh. You spend ₹90,000 on ads\n## Next step\nWe talk on Tue 29 December.'
def proposals():
    fresh(); q.suggest(think, A); said = []; write = lambda o, w: said.append(w) or DOC; t = p.proposal(write, A)
    ok('not confirmed: in brackets', (t.count('[₹3.8 lakh, not confirmed yet]'), t.count('[₹75,000, not confirmed yet]'), '[₹3,05,000, not confirmed yet]' in t, '[₹1.9 lakh, not confirmed yet]' in t, '₹90,000 on ads' in t), (2, 1, True, True, True)); ok('asked once more before', (len(said), 'is not confirmed by the owner' in said[1]), (2, True)); ok('Claude knows', 'only suggested, the owner has not said yes' in said[0]); ok('yellow, and missing', (len(p.gaps(t)), '<mark>' in p.page(t)), (4, True))
    ok('no costs and no lowest price for the client', [x for x in ('Never below', '2,20,000', 'a day each', '8,000 for a day', 'Your lowest') if x in said[0]], []); t2 = t.replace('[₹3.8 lakh, not confirmed yet]', '₹3.8 lakh'); ok('nothing twice', q.marked(q.marked(t2, {380000}), {380000}).count('[₹3.8 lakh, not confirmed yet]'), 2)
    ok('the card says what is missing', p.card(t).split('\n')[-1], '- Still missing: 1 | your yes to the prices'); q.confirm(A); u = open(c.folder(A) + p.FILE, encoding='utf-8').read(); ok('the yes takes the brackets away', ('[' in u, u == DOC.replace('today', '27 December 2026') + '\n', q.state(A)), (False, True, 'confirmed'))
    fresh(); q.suggest(think, A); p.proposal(write, A); q.confirm(A, 'the film is 4 lakh'); u = open(c.folder(A) + p.FILE, encoding='utf-8').read(); ok('a changed price waits for a new round', (sorted(p.gaps(u)), '| ₹75,000 plus GST |' in u), (['₹1.9 lakh, not confirmed yet', '₹3,05,000, not confirmed yet', '₹3.8 lakh, not confirmed yet'], True)); fresh(); q.suggest(think, A)
    said.clear(); ok('its owner said it in the call', '[' in p.proposal(write, A, 'me: the film is 3.8 lakh, the first look 75 thousand\nthem: ok'), False); q.confirm(A); said.clear(); t = p.proposal(write, A); ok('confirmed', ('[' in t, len(said), 'confirmed by the owner. They count more' in said[0], '- The film: 3,80,000 plus GST | one film of 45 seconds in 3 formats (recommended)' in said[0]), (False, 1, True, True))
    fresh(prices='The film 3.8 lakh, first look 75 thousand'); q.suggest(think, A); ok('what stands in the papers is a price', '[' in p.proposal(write, A), False); fresh(costs='Day rate: 12345'); said.clear(); p.proposal(write, A); ok('no price, no costs', ('12345' in said[0], 'prices for this client' in said[0]), (False, False))


began = time.time()
try:
    for test in (numbers, sums, right, careful, hand, yes, proposals): test()
finally: shutil.rmtree(T, ignore_errors=True)
print(f'{good} right, {len(bad)} wrong, {time.time() - began:.1f} s'); sys.exit(bool(bad))
