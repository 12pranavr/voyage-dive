"""The add-on for the Claude app (claude-app/): speaks with its server like the app does, and compares what it wrote with what clients.py reads.
Made-up names only, in a temporary folder, and no Claude is asked. It prints what is wrong, and one line at the end."""
import json, os, queue, re, shutil, stat, subprocess, sys, tempfile, threading, time
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(prefix='claude-app-') + '/'; R = T + 'Jarvis/'
os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=R); sys.dont_write_bytecode = True; sys.path.insert(0, W)
import clients
APP, NODE, began, good, bad = W + '/claude-app/', shutil.which('node') or os.path.expanduser('~/.local/bin/node'), time.time(), 0, 0
def ok(right, what, got=''):
    global good, bad
    if right: good += 1
    else: bad += 1; print('BAD', what, '|', repr(got)[:300], flush=True)


class Server:
    def __init__(self):
        self.p = subprocess.Popen([NODE, APP + 'server/index.js'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd='/'); self.q, self.n, self.err = queue.Queue(), 0, []
        threading.Thread(target=lambda: [self.q.put(l) for l in self.p.stdout], daemon=True).start(); threading.Thread(target=lambda: self.err.extend(self.p.stderr), daemon=True).start()
    def raw(self, data): self.p.stdin.write(data if isinstance(data, bytes) else data.encode('utf-8', 'surrogatepass')); self.p.stdin.flush()
    def next(self, wait=6):
        try: return json.loads(self.q.get(timeout=wait).decode('utf-8'))
        except queue.Empty: return None
    def ask(self, method, params=None):
        self.n += 1; self.raw(json.dumps({'jsonrpc': '2.0', 'id': self.n, 'method': method, **({} if params is None else {'params': params})}) + '\n'); a = self.next() or {}
        ok(a.get('id') == self.n and a.get('jsonrpc') == '2.0', f'the answer to {method} has its number', a); return a
    def tool(self, name, **args):
        """The text of the answer, and whether it is a refusal."""
        r = self.ask('tools/call', {'name': name, 'arguments': args}).get('result') or {}; c = r.get('content') or [{}]; ok(c[0].get('type') == 'text' and c[0].get('text'), f'{name} says something', r); return c[0].get('text') or '', bool(r.get('isError'))


def tree(where):
    """Every file and folder below, with what stands in it."""
    out = {}
    for root, dirs, some in os.walk(where):
        for n in dirs + some: p = os.path.join(root, n); out[p] = os.readlink(p) if os.path.islink(p) else open(p, 'rb').read() if os.path.isfile(p) else None
    return out
def nexts(): return clients.lines(clients.NEXT)
def fact(name): return clients.facts(name)


def talk(s):
    for v, want in (('2024-11-05', '2024-11-05'), ('2025-03-26', '2025-03-26'), ('2025-06-18', '2025-06-18'), ('2025-11-25', '2025-11-25'), ('1999-01-01', '2025-11-25'), (None, '2025-11-25')):
        r = s.ask('initialize', {'protocolVersion': v, 'capabilities': {}, 'clientInfo': {'name': 'check', 'version': '1'}}).get('result') or {}; ok(r.get('protocolVersion') == want and 'tools' in r.get('capabilities', {}) and r.get('serverInfo', {}).get('name'), f'initialize with {v}', r)
    s.raw('{"jsonrpc":"2.0","method":"notifications/initialized"}\n{"jsonrpc":"2.0","method":"notifications/cancelled","params":{"requestId":1}}\n\n{"jsonrpc":"2.0","id":7,"result":{}}\n'); ok(s.ask('ping').get('result') == {}, 'ping, and no answer to a notification')
    for m in ('resources/list', 'prompts/list', 'tools/delete', ''): ok((s.ask(m).get('error') or {}).get('code') == -32601, f'{m} is unknown')
    for raw, code in (('this is no json\n', -32700), ('{"jsonrpc":"2.0","id":5}\n', -32600), ('42\n', -32600), ('null\n', -32600), ('[]\n', -32600), ('"text"\n', -32600)): s.raw(raw); a = s.next() or {}; ok((a.get('error') or {}).get('code') == code, f'bad line {raw.strip()}', a)
    s.raw('[{"jsonrpc":"2.0","id":"a","method":"ping"},{"jsonrpc":"2.0","method":"notifications/x"},{"jsonrpc":"2.0","id":"b","method":"ping"}]\n'); a = s.next(); ok(isinstance(a, list) and [x['id'] for x in a] == ['a', 'b'], 'several in one line', a)
    tools = s.ask('tools/list')['result']['tools']; manifest = json.load(open(APP + 'manifest.json'))
    ok([t['name'] for t in tools] == [t['name'] for t in manifest['tools']] == ['list_clients', 'read_client', 'save_client_facts', 'save_client_document', 'save_studio_info', 'prepare_call'], 'the manifest names the tools of the server', [t['name'] for t in tools])
    for t in tools: ok(t['inputSchema']['type'] == 'object' and set(t['inputSchema']['required']) <= set(t['inputSchema']['properties']) and len(t['description']) > 60 and t['annotations']['destructiveHint'] is False, 'a tool is described', t['name'])
    ok(manifest['manifest_version'] == '0.3' and manifest['author'] == {'name': 'Voyage Filmmakers'} and manifest['server']['entry_point'] == 'server/index.js' and manifest['server']['type'] == 'node' and manifest['server']['mcp_config'] == {'command': 'node', 'args': ['${__dirname}/server/index.js']} and manifest['compatibility'] == {'platforms': ['darwin']}, 'the manifest', manifest)
    icon = open(APP + manifest['icon'], 'rb').read(); ok(icon[:8] == b'\x89PNG\r\n\x1a\n' and icon[16:24] == (512).to_bytes(4, 'big') * 2, 'the icon is a PNG of 512')
    for p in ({'name': 'delete_client', 'arguments': {}}, {'name': 'constructor'}, {'name': '__proto__'}, {}, {'name': 5}): ok((s.ask('tools/call', p).get('error') or {}).get('code') == -32602, 'an unknown tool', p)
    ok((s.ask('tools/call').get('error') or {}).get('code') == -32602, 'a call without anything')


def kept(s):
    a, no = s.tool('list_clients'); ok('no clients yet' in a and not no and not os.path.exists(R), 'an empty list makes no folder', a)
    a, no = s.tool('save_client_facts', client='tattva gym', facts=['Budget is 15k for the first video', '- Wants an  AI video\nMeera decides', 'Phone +91 98450 12345', 'budget is 15K for the first video', '', None, 12])
    ok(not no and 'new folder' in a and '5 facts' in a, 'facts are kept', a); ok(fact('Tattva Gym') == ['Budget is 15k for the first video', 'Wants an AI video', 'Meera decides', 'Phone +91 98450 12345', '12'], 'and Jarvis reads them', fact('Tattva Gym'))
    ok(clients.lines(clients.folder('Tattva Gym') + 'About.txt')[0] == f'{clients.today()}: Budget is 15k for the first video', 'a line looks like his own'); ok(clients.names() == ['Tattva Gym'], 'one folder', clients.names())
    before = open(clients.folder('Tattva Gym') + 'About.txt').read(); a, no = s.tool('save_client_facts', client='Tattva Gym', facts=['MEERA decides', f'{clients.today()}: Wants an AI video']); ok(not no and 'Nothing new' in a and open(clients.folder('Tattva Gym') + 'About.txt').read() == before, 'nothing twice', a)
    ok(clients.add('Tattva Gym', 'Deadline is 20 January') and s.tool('save_client_facts', client='TATTVA-GYM', facts=['deadline is 20 january', 'They asked for a sample'])[1] is False and fact('Tattva Gym')[-2:] == ['Deadline is 20 January', 'They asked for a sample'], 'both write into one file', fact('Tattva Gym'))
    with open(clients.folder('Tattva Gym') + 'About.txt', 'a') as f: f.write('a line of the owner without an end')
    s.tool('save_client_facts', client='Tattva Gym', facts=['The gym opens in March']); ok(fact('Tattva Gym')[-2:] == ['a line of the owner without an end', 'The gym opens in March'], 'a line without an end stays whole', fact('Tattva Gym'))
    ok(s.tool('save_client_facts', client='Tattva Gym', facts='One text instead of a list')[1] is False and fact('Tattva Gym')[-1] == 'One text instead of a list', 'one text is fine as well')
    # the same things are refused on both sides, whatever clients.py says about them today
    for t in ('the password is mango', 'OTP 4411', 'card 4111 1111 1111 1111', '4111.1111.1111.1111', '4111-1111-1111-1111', 'their cvv is 123', 'pass code 12', 'passwords', 'account number 5', 'a/c no 77', 'Aadhaar is there', 'aadhar', 'UPI PIN 1234', 'pan number', 'PAN India campaign', 'pin code 560001', 'budget 1,50,000', 'Rs 50000 to 75000', '+91 98450 12345', '98450 12345, 98450 12346', 'passion project', 'boarding pass', '20 lakh views on 3 reels', '2026-12-26 at 17:30', 'GST is 18%', 'security codes', 'the hotpot place', 'laptops', '१२३४ ५६७८ ९०१२ ३४५६', 'credit pins', 'card pin 2', 'écvv', 'passphrase x'):
        n = len(fact('Tattva Gym')); a, no = s.tool('save_client_facts', client='Tattva Gym', facts=[t]); ok(no == bool(clients.SECRET.search(t)) and len(fact('Tattva Gym')) == n + (not no), f'the same is refused on both sides: {t}', a)
    a, no = s.tool('save_client_facts', client='Tattva Gym', facts=['Rahul is her partner', 'password: lemon', 'x' * 401, 'y' * 400]); ok(not no and 'Fact 2' in a and 'Fact 3' in a and 'lemon' not in a and fact('Tattva Gym')[-2:] == ['Rahul is her partner', 'y' * 400], 'the good ones are kept, and it says which are not', a)
    a, no = s.tool('save_client_facts', client='Vikram Motors', facts=['otp 1234']); ok(no and not os.path.exists(clients.folder('Vikram Motors')), 'no folder for a password', a)
    for args in ({'client': 'Tattva Gym'}, {'client': 'Tattva Gym', 'facts': []}, {'client': 'Tattva Gym', 'facts': [{'a': 1}]}, {'client': 'Tattva Gym', 'facts': ['  - ']}, {'facts': ['a']}, {'client': '', 'facts': ['a']}, {'client': None, 'facts': ['a']}, {'client': ['x'], 'facts': ['a']}, {'client': '...', 'facts': ['a']}, {'client': '/', 'facts': ['a']}):
        was = tree(R); a, no = s.tool('save_client_facts', **args); ok(no and tree(R) == was, f'bad input changes nothing: {args}', a)


def named(s):
    # a similar name is asked about, in the same cases in which clients.py would think of that client
    for n in ('Blue Lotus Cafe', 'Rohan', 'MoonCar'): clients.make(n)
    have = clients.names()
    for n in ('Thatva Gym', 'Tattva', 'tatva jim', 'Tattva Gym Bangalore', 'Blue Lotus', 'Lotus Cafe', 'Rohan Motors', 'Rohaan', 'Moon Car', 'mooncar film', 'Priya', 'Vikas Motors', 'Row Han', 'Gym', 'Red Lotus Hotel', 'Blue Cafe Lotus', 'Meera 2', 'Nova'):
        snd = clients.sounds; near = clients.alike(n) or [h for h in have if max(clients.fits(snd(n), snd(h)), clients.fits(snd(h), snd(n))) >= .8 or set(snd(n)) <= set(snd(h)) or set(snd(h)) <= set(snd(n))]; same = [h for h in have if re.sub(r'[\W_]+', '', h.lower()) == re.sub(r'[\W_]+', '', n.lower())]
        was = tree(R); a, no = s.tool('save_client_facts', client=n, facts=['likes blue'])
        if same: ok(not no and 'likes blue' in fact(same[0]) and clients.names() == have, f'{n} is {same}', a); continue
        if near: ok(no and tree(R) == was and all(f'"{h}"' in a for h in near) and 'new: true' in a, f'{n} is asked about: {near}', a)
        else: ok(not no and clients.clean(n) in clients.names(), f'{n} is new', a); shutil.rmtree(clients.folder(clients.clean(n)), True)
    a, no = s.tool('save_client_facts', client='Tattva', facts=['another one'], new=True); ok(not no and fact('Tattva') == ['another one'] and 'another one' not in fact('Tattva Gym'), 'new: true makes a second one', a)
    a, no = s.tool('save_client_facts', client='tattva gym', facts=['still one'], new=True); ok(not no and fact('Tattva Gym')[-1] == 'still one' and clients.names().count('Tattva Gym') == 1, 'new: true never doubles the same name', a); shutil.rmtree(clients.folder('Tattva'))
    for tool, more in (('read_client', {}), ('prepare_call', {}), ('save_client_document', {'title': 'a', 'text': 'b'})): was = tree(R); a, no = s.tool(tool, client='Thatva Gym', **more); ok(no and '"Tattva Gym"' in a and tree(R) == was, f'{tool} asks about a similar name', a)
    a, no = s.tool('read_client', client='Priya'); ok(no and 'Tattva Gym' in a and 'Priya' not in clients.names(), 'reading makes no folder', a)
    # names that want to go somewhere else
    out = lambda: {k: v for k, v in tree(T).items() if not k.startswith(R)}; was = out()
    for n in ('../../evil', '..', '../', '/etc/passwd', '~/x1', 'a/../../b1', '.hidden one', 'C:\\temp\\x2', 'x3\x00y', 'new\nline four', 'e\u0301clair', 'é' * 90, '\U0001f3ac Films', 'तत्व स्टूडियो', '%2e%2e%2fx5', 'CON six', '-rf seven', 'trailing dots...', "o'brien", '\u202egnp', '\ud800 half'):
        a, no = s.tool('save_client_facts', client=n, facts=['odd'], new=True); c = clients.clean(n.encode('utf-8', 'replace').decode()) if '\ud800' in n else clients.clean(n)
        ok(no if not c else not no and (c in clients.names() or '\ud800' in n), f'an odd name {n!r} is the folder {c!r}', (a, clients.names())); a, no = s.tool('save_client_document', client='MoonCar', title=n, text='odd'); ok(no == (not c), f'an odd title {n!r}', a)
    ok(out() == was, 'nothing was written outside', set(out()) ^ set(was)); ok(all(os.path.dirname(p) == clients.CLIENTS + 'MoonCar' for p in clients.files(clients.folder('MoonCar'))), 'odd titles stay in the folder')
    for n in clients.names():
        if n not in have: shutil.rmtree(clients.folder(n))
    # links that lead somewhere else
    os.makedirs(T + 'other'); open(T + 'other/About.txt', 'w').write('private\n'); os.symlink(T + 'other', clients.CLIENTS + 'Linked'); clients.make('Holder'); os.symlink(T + 'other/About.txt', clients.folder('Holder') + 'About.txt'); os.symlink(T + 'other/About.txt', clients.folder('Holder') + 'More.txt')
    for n in ('Linked', 'Holder'): a, no = s.tool('save_client_facts', client=n, facts=['through a link']); ok(no and open(T + 'other/About.txt').read() == 'private\n', f'not through a link: {n}', a)
    a, no = s.tool('read_client', client='Holder'); ok('private' not in a, 'and none is read', a); a, no = s.tool('save_client_document', client='Holder', title='More', text='mine'); ok(not no and open(T + 'other/About.txt').read() == 'private\n', 'a paper beside a link', a)
    os.remove(clients.CLIENTS + 'Linked'); shutil.rmtree(clients.folder('Holder')); shutil.rmtree(T + 'other')


def papers(s):
    long = 'Proposal\r\n\r\nThree reels for 45k.\nDelivery: 14 days.\n“Quotes”, ₹ and \u2028 signs.\n' + 'More about it. ' * 900
    a, no = s.tool('save_client_document', client='Blue Lotus Cafe', title='proposal/three reels.txt', text=long); f = clients.folder('Blue Lotus Cafe') + 'Proposal Three Reels.txt'; ok(not no and os.path.isfile(f) and 'Three reels for 45k.\nDelivery' in open(f, encoding='utf-8').read(), 'a document', (a, os.listdir(clients.folder('Blue Lotus Cafe'))))
    ok('Three reels for 45k' in clients.text('Blue Lotus Cafe') and '₹' in clients.text('Blue Lotus Cafe'), 'and Jarvis reads it'); ok('Three reels for 45k' not in clients.text('Tattva Gym'), 'only for this client')
    a, no = s.tool('save_client_document', client='Blue Lotus Cafe', title='Proposal Three Reels', text=long); ok(not no and 'already' in a and len(clients.files(clients.folder('Blue Lotus Cafe'))) == 1, 'the same one again', a)
    was = open(f, 'rb').read(); a, no = s.tool('save_client_document', client='Blue Lotus Cafe', title='Proposal Three Reels', text='Another one'); ok(not no and open(f, 'rb').read() == was and open(clients.folder('Blue Lotus Cafe') + 'Proposal Three Reels 2.txt').read() == 'Another one\n', 'nothing is written over', a)
    s.tool('save_client_facts', client='Blue Lotus Cafe', facts=['Priya owns it'])
    for t in ('About', 'about.txt', 'CALLS', 'For the call'): a, no = s.tool('save_client_document', client='Blue Lotus Cafe', title=t, text=f'text of {t}'); ok(not no and f'text of {t}' in clients.text('Blue Lotus Cafe', 60000) and fact('Blue Lotus Cafe') == ['Priya owns it'], f'{t} is no file of Jarvis', a)
    ok(not os.path.exists(clients.folder('Blue Lotus Cafe') + 'For the call.txt') and not os.path.exists(clients.folder('Blue Lotus Cafe') + 'Calls.txt'), 'his own files are left to him')
    a, no = s.tool('save_client_document', client='Blue Lotus Cafe', title='Chat', text='Hello\nthe password is mango\nBudget 20k\ncard 4111  1111\t1111 1111'); t = open(clients.folder('Blue Lotus Cafe') + 'Chat.txt').read(); ok(not no and '2 lines' in a and 'mango' not in t and '4111' not in t and 'Hello\n' in t and 'Budget 20k' in t, 'secrets are left out of a document', (a, t))
    for args in ({'title': '', 'text': 'x'}, {'title': 'x', 'text': ''}, {'title': 'x'}, {'text': 'x'}, {'title': 5, 'text': 'x'}, {'title': 'x', 'text': {'a': 1}}, {'title': 'Long', 'text': 'z' * 80001}): was = tree(R); a, no = s.tool('save_client_document', client='Blue Lotus Cafe', **args); ok(no and tree(R) == was, f'a bad document: {str(args)[:60]}', a)
    was = tree(R); s.tool('save_client_document', client='Nova Films', title='', text='x'); ok(tree(R) == was, 'no folder for a bad document')
    a, no = s.tool('save_studio_info', title='Prices', text='One reel 15k\nThree reels 40k'); ok(not no and 'Three reels 40k' in clients.studio() and 'Three reels 40k' not in clients.text('Blue Lotus Cafe'), 'prices of the studio', a)
    a, no = s.tool('save_studio_info', title='Prices', text='One reel 20k'); old = [open(clients.STUDIO + 'Old/' + f).read() for f in os.listdir(clients.STUDIO + 'Old')]; ok(not no and 'takes the place' in a and 'One reel 20k' in clients.studio() and 'One reel 15k' not in clients.studio() and any('One reel 15k' in x for x in old), 'new prices take the place of the old ones, and those are kept', a); s.tool('save_studio_info', title='About', text='We make films'); ok('We make films' in clients.studio(), 'an About of the studio is a paper')
    a, no = s.tool('read_client', client='Blue Lotus Cafe'); ok(not no and all(x in a for x in ('Priya owns it', 'Three reels for 45k', 'Budget 20k', 'no')) and 'Meera' not in a and 'One reel' not in a, 'reading one client', a)
    clients.called('Blue Lotus Cafe', [('Budget', '20k')]); open(clients.folder('Blue Lotus Cafe') + 'menu.pdf', 'wb').write(b'%PDF-1.4'); open(clients.folder('Blue Lotus Cafe') + 'old.html', 'w').write('<p>Old <b>page</b></p>'); a, _ = s.tool('read_client', client='blue lotus cafe'); ok('- Budget: 20k' in a and 'menu.pdf' in a and 'Old page' in a, 'calls, web pages, and the name of a PDF', a)
    a, _ = s.tool('list_clients'); ok('Tattva Gym: ' in a and f'{len(fact("Tattva Gym"))} facts' in a and 'Blue Lotus Cafe: 1 fact and' in a and clients.today() in a and 'Prices.txt' in a and 'No call is prepared' in a, 'the list', a)


def calls(s):
    told = []; desk = clients.Desk(tells=told.append); desk.look(); ok(desk.name == '', 'nobody is next', desk.name)
    a, no = s.tool('prepare_call', client='Tattva Gym', goal='Sell the pack of three reels'); desk.look(); ok(not no and nexts() == ['Tattva Gym'] and desk.name == 'Tattva Gym' and desk.call == '' and told == ['Tattva Gym'], 'the next call', (a, nexts(), told)); ok(fact('Tattva Gym')[-1] == 'Goal of the next call: Sell the pack of three reels', 'and its goal', fact('Tattva Gym')[-1])
    ok('next call is with Tattva Gym' in s.tool('list_clients')[0], 'the list says who is next')
    a, no = s.tool('prepare_call', client='Rohan'); desk.look(); ok(desk.name == 'Rohan' and desk.then == '' and 'Before, that was Tattva Gym' in a, 'another one is next', (a, desk.name))
    a, no = s.tool('prepare_call', client='Vikram Motors'); desk.look(); ok(desk.name == 'Vikram Motors' and 'empty' in a and clients.names().count('Vikram Motors') == 1, 'somebody new is next', a)
    # a call is on
    desk.take('Tattva Gym'); ok(desk.joins('meet/1') == 'Tattva Gym' and any(l.startswith('Call: ') for l in nexts()), 'a call begins', nexts()); line = nexts()[1]; os.utime(clients.NEXT, (time.time() - 100,) * 2); at = os.path.getmtime(clients.NEXT)
    a, no = s.tool('prepare_call', client='Blue Lotus Cafe'); ok(not no and nexts() == ['Tattva Gym', line, 'Then: Blue Lotus Cafe'] and 'on right now' in a, 'the call that is on keeps its client', (a, nexts())); ok(abs(os.path.getmtime(clients.NEXT) - at) < 1, 'and the time when it was last on')
    desk.look(); ok(desk.name == 'Tattva Gym' and desk.call == 'meet/1' and desk.then == 'Blue Lotus Cafe' and told[-1] == 'Blue Lotus Cafe', 'Jarvis sees who comes after it', (desk.name, desk.call, desk.then)); a, _ = s.tool('list_clients'); ok('A call with Tattva Gym is on right now' in a and 'after it is with Blue Lotus Cafe' in a, 'and the list says so', a)
    a, no = s.tool('prepare_call', client='Rohan'); desk.look(); ok(desk.then == 'Rohan' and desk.here('meet/1') == 'Tattva Gym' and 'Before, that was Blue Lotus Cafe' in a, 'somebody else after it', a)
    a, no = s.tool('prepare_call', client='Tattva Gym'); desk.look(); ok(desk.then == 'Tattva Gym' and desk.here('meet/1') == 'Tattva Gym', 'the same client again after it', nexts()); s.tool('prepare_call', client='Rohan'); desk.look(); desk.away(); ok(desk.name == 'Rohan' and nexts() == ['Rohan'], 'when it is over, the next folder opens', nexts())
    # it is over for four minutes
    desk.take('Tattva Gym'); desk.joins('meet/2'); desk.take('Rohan', later=True); os.utime(clients.NEXT, (time.time() - 240,) * 2); a, no = s.tool('prepare_call', client='Blue Lotus Cafe'); desk.look(); ok(nexts() == ['Blue Lotus Cafe', 'Then: Rohan'] and desk.name == 'Blue Lotus Cafe' and desk.call == '' and desk.then == 'Rohan', 'after a call the next one is the next one', (a, nexts()))
    desk.take('Tattva Gym'); desk.skip('meet/3'); not_ = [l for l in nexts() if l.startswith('Not: ')]; s.tool('prepare_call', client='Rohan'); ok(not_ and nexts()[0] == 'Rohan' and not_[0] in nexts(), 'a call that is with somebody else is not forgotten', nexts())
    ok(clients.Desk().name == 'Rohan', 'also after a new start'); a, no = s.tool('prepare_call', client='Rohan', goal='the otp is 1234'); ok(not no and 'The goal was not kept' in a and not any('otp' in f for f in fact('Rohan')), 'no password as a goal', a)
    was = tree(R); ok(s.tool('prepare_call')[1] and s.tool('prepare_call', client='Rohan', goal=5)[1] and tree(R) == was, 'bad input for the next call')


def rights():
    for p, _ in tree(T).items():
        if not p.startswith(R): continue
        m, his = stat.S_IMODE(os.lstat(p).st_mode), os.path.basename(p) in ('menu.pdf', 'old.html'); ok(his or m == (0o700 if os.path.isdir(p) else 0o600), f'only for its owner: {p[len(T):]}', oct(m)); ok(not p.endswith('.new'), 'nothing half is left', p)


def both(s):
    """Two at once, and two servers together with Jarvis on one file."""
    s.raw(''.join(json.dumps({'jsonrpc': '2.0', 'id': f'p{i}', 'method': 'tools/call', 'params': {'name': 'save_client_facts', 'arguments': {'client': 'MoonCar', 'facts': [f'parallel {i}']}}}) + '\n' for i in range(2))); a = [s.next(), s.next()]; ok(sorted(x['id'] for x in a) == ['p0', 'p1'] and {'parallel 0', 'parallel 1'} <= set(fact('MoonCar')), 'two at once', a)
    t = json.dumps({'jsonrpc': '2.0', 'id': 'cut', 'method': 'tools/call', 'params': {'name': 'save_client_facts', 'arguments': {'client': 'MoonCar', 'facts': ['Priya likes ₹ and मून']}}}, ensure_ascii=False).encode() + b'\n'; k = t.index('₹'.encode()) + 1; s.raw(t[:k]); time.sleep(.1); s.raw(t[k:]); ok((s.next() or {}).get('id') == 'cut' and 'Priya likes ₹ and मून' in fact('MoonCar'), 'a line in two pieces')
    o = Server(); jobs = [threading.Thread(target=lambda x=x, n=n: [x.tool('save_client_facts', client='MoonCar', facts=[f'{n} says {i}']) for i in range(40)]) for x, n in ((s, 'one'), (o, 'two'))] + [threading.Thread(target=lambda: [clients.add('MoonCar', f'jarvis says {i}') for i in range(40)])]
    [j.start() for j in jobs]; [j.join() for j in jobs]; got = fact('MoonCar'); ok(all(f'{n} says {i}' in got for n in ('one', 'two', 'jarvis') for i in range(40)) and len(got) == len(set(got)), 'three write at once and nothing is lost', len(got))
    o.p.stdin.close(); ok(o.p.wait(5) == 0 and not o.err, 'it leaves when the app closes', o.err)


s = Server()
try:
    for part in (talk, kept, named, papers, calls, both):
        try: part(s)
        except Exception as e: ok(False, f'{part.__name__} broke off', f'{type(e).__name__}: {e} in line {e.__traceback__.tb_next and e.__traceback__.tb_next.tb_lineno or e.__traceback__.tb_lineno}')
    rights(); s.p.stdin.close(); ok(s.p.wait(5) == 0 and s.q.empty() and not s.err, 'nothing else was said', s.err)
finally: s.p.kill(); shutil.rmtree(T, True)
print(f'claude_app: {good} right, {bad} wrong, {time.time() - began:.1f} s'); sys.exit(bool(bad))
