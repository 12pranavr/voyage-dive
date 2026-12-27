"""The add-on for the Claude app (claude-app/): packs it, unpacks it, speaks with its server like the app does, and compares what it wrote with what clients.py, papers.py, prices.py and follow.py read.
Made-up names only, in a temporary folder, and no Claude is asked. It prints what is wrong, and one line at the end."""
import atexit, datetime, json, os, queue, re, shutil, stat, subprocess, sys, tempfile, threading, time, zipfile
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(prefix='claude-app-') + '/'; R = T + 'Jarvis/'; atexit.register(shutil.rmtree, T, True)
os.environ.update(JARVIS_DRY='1', JARVIS_KEPT=T, JARVIS_CLIENTS=R); sys.dont_write_bytecode = True; sys.path.insert(0, W)
import clients, follow, papers as offers, prices
APP, NODE, began, good, bad = T + 'addon/', shutil.which('node') or os.path.expanduser('~/.local/bin/node'), time.time(), 0, 0
def ok(right, what, got=''):
    global good, bad
    if right: good += 1
    else: bad += 1; print('BAD', what, '|', repr(got)[:300], flush=True)


# ---- the pack. Everything below speaks with the server out of it, as it will lie on the Mac of its owner
def pack(where, of=W): os.makedirs(where, exist_ok=True); return subprocess.run([sys.executable, '-B', of + '/claude-app/pack.py', where], capture_output=True, text=True)
def packed():
    global LIBRARY
    r = pack(T + 'pack'); ok(r.returncode == 0 and sorted(os.listdir(T + 'pack')) == ['Jarvis Sales.skill', 'Jarvis for Claude.mcpb'], 'both are packed, and nothing half is left', r.stderr + r.stdout); LIBRARY = {n: open(f'{W}/sales/{n}', encoding='utf-8').read() for n in os.listdir(W + '/sales') if n.endswith('.md')}
    with zipfile.ZipFile(T + 'pack/Jarvis for Claude.mcpb') as z: names = z.namelist(); z.extractall(APP)
    ok(sorted(names) == sorted(['manifest.json', 'icon.png', 'server/index.js'] + ['sales/' + n for n in LIBRARY]) and all(open(APP + 'sales/' + n, encoding='utf-8').read() == t for n, t in LIBRARY.items()), 'the add-on has the library with it, and nothing else', names)
    with zipfile.ZipFile(T + 'pack/Jarvis Sales.skill') as z: ok({n: z.read(n).decode() for n in z.namelist()} == {'jarvis-sales/' + n: t for n, t in LIBRARY.items()}, 'the skill is one folder with all chapters', z.namelist())
    head = re.match(r'---\nname: (.+)\ndescription: (.+)\n---\n', LIBRARY['SKILL.md']); ok(head and re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*', head[1]) and len(head[1]) <= 64 and len(head[2]) < 1024 and not re.search('[<>]|: | #', head[2]), 'the front matter of SKILL.md', head)
    ok(subprocess.run(['/usr/bin/git', '-C', W, 'check-ignore', '-q', 'Jarvis for Claude.mcpb']).returncode == subprocess.run(['/usr/bin/git', '-C', W, 'check-ignore', '-q', 'Jarvis Sales.skill']).returncode == 0, 'git ignores both')
    os.makedirs(T + 'copy'); [shutil.copytree(f'{W}/{n}', f'{T}copy/{n}') for n in ('claude-app', 'sales')]; skill, manifest = T + 'copy/sales/SKILL.md', T + 'copy/claude-app/manifest.json'
    for path, a, b, says in ((skill, 'description: Sells', 'description: ' + 'x' * 1024 + ' Sells', 'characters'), (skill, 'name: jarvis-sales', 'name: other', 'jarvis-sales'), (skill, 'description: Sells', 'description: One: two', 'plain text'), (skill, 'call.md', 'missing-one.md', 'missing-one.md'), (manifest, '"read_studio"', '"read_all"', 'read_all')):
        was = open(path, encoding='utf-8').read(); open(path, 'w', encoding='utf-8').write(was.replace(a, b, 1)); r = pack(T + 'none', T + 'copy'); ok(a in was and r.returncode and says in r.stderr and not os.listdir(T + 'none'), f'a pack that does not fit together is not made: {says}', r.stderr); open(path, 'w', encoding='utf-8').write(was)
    r = pack(T + 'none', T + 'copy'); ok(r.returncode == 0, 'and put right it is', r.stderr); [shutil.rmtree(T + n) for n in ('copy', 'none', 'pack')]


class Server:
    def __init__(self):
        self.p = subprocess.Popen([NODE, APP + 'server/index.js'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd='/'); self.q, self.n, self.err = queue.Queue(), 0, []
        threading.Thread(target=lambda: [self.q.put(l) for l in self.p.stdout], daemon=True).start(); threading.Thread(target=lambda: self.err.extend(self.p.stderr), daemon=True).start()
    def raw(self, data): self.p.stdin.write(data if isinstance(data, bytes) else data.encode('utf-8', 'surrogatepass')); self.p.stdin.flush()
    def next(self, wait=6):
        try: return json.loads(self.q.get(timeout=wait).decode('utf-8'))
        except queue.Empty: return None
    def ask(self, method, params=None):
        self.n += 1; self.raw(json.dumps({'jsonrpc': '2.0', 'id': self.n, 'method': method, **({} if params is None else {'params': params})}) + '\n'); a = self.next()
        if a is None: self.p.kill(); a = {}     # it hangs. Else every question below would wait for its answer too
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
    ok([t['name'] for t in tools] == [t['name'] for t in manifest['tools']] == ['list_clients', 'read_client', 'read_studio', 'sales_library', 'save_client_facts', 'save_client_document', 'save_price', 'save_proposal', 'save_followups', 'save_studio_info', 'prepare_call'], 'the manifest names the tools of the server', [t['name'] for t in tools])
    for t in tools: ok(t['inputSchema']['type'] == 'object' and set(t['inputSchema']['required']) <= set(t['inputSchema']['properties']) and len(t['description']) > 60 and t['annotations']['destructiveHint'] is False, 'a tool is described', t['name'])
    ok(manifest['manifest_version'] == '0.3' and manifest['author'] == {'name': 'Voyage Filmmakers'} and manifest['server']['entry_point'] == 'server/index.js' and manifest['server']['type'] == 'node' and manifest['server']['mcp_config'] == {'command': 'node', 'args': ['${__dirname}/server/index.js']} and manifest['compatibility'] == {'platforms': ['darwin']}, 'the manifest', manifest)
    hint = s.ask('initialize', {})['result']['instructions']; ok(all(x in hint for x in ('SKILL', 'read_client', 'read_studio', 'never gives money back', 'one step at a time', '[square brackets]')) and len(hint) + sum(len(t['name'] + t['description'] + json.dumps(t['inputSchema'], ensure_ascii=False, separators=(',', ':'))) for t in tools) < 10500, 'what every chat reads is short and says where to begin', len(hint))
    ok(manifest['name'] == 'jarvis' and manifest['version'] == s.ask('initialize', {})['result']['serverInfo']['version'] >= '1.2.0' and not re.search(r'send|delete|paid', ' '.join(t['name'] for t in tools)), 'it takes the place of the one that is installed, and nothing in it sends or deletes', manifest['version'])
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


# ---- version 1.1.0: the library, the price, the proposal and the messages after a call
BLUE = clients.CLIENTS + 'Blue Lotus Skin/'
def old(name, of): return sorted(f for f in (os.listdir(clients.folder(name) + 'Old') if os.path.isdir(clients.folder(name) + 'Old') else []) if f.startswith(of))
def text(path):
    with open(path, encoding='utf-8') as f: return f.read()
def write(path, t, enc='utf-8'):
    with open(path, 'w', encoding=enc, newline='') as f: f.write(t); os.chmod(path, 0o600)
def same(name, was, what, a): ok(tree(clients.folder(name)) == was, f'{what}: nothing is changed', a)


def library(s):
    a, no = s.tool('sales_library'); rows = [l for l in a.split('\n') if l.startswith('- ')]; ok(not no and [r[2:].split(':')[0] for r in rows] == ['SKILL'] + sorted(n[:-3] for n in LIBRARY if n != 'SKILL.md') and len(a) < 4000, 'the chapters, one line each, the front page first', a)
    tools = {t['name']: t for t in s.ask('tools/list')['result']['tools']}; ok(tools['sales_library']['inputSchema']['properties']['chapter']['items']['enum'] == [r[2:].split(':')[0] for r in rows], 'and the tool knows their names')
    a, no = s.tool('sales_library', chapter=[n[:-3] for n in LIBRARY]); body = lambda n: re.sub(r'\A---\n.*?\n---\n', '', LIBRARY[n], flags=re.S).strip(); ok(not no and all(f'Chapter {n[:-3]}:\n{body(n)}' in a for n in LIBRARY) and 'name: jarvis-sales' not in a, 'every chapter in full'); ok(a.endswith('The working days that come:\n' + follow.ahead(follow.clock())), 'and the working days, as follow.py has them', a[-300:])
    for n, want in (('call.md', 'call'), ('CALL', 'call'), ('Follow up', 'follow-up'), (['pricing', 'pricing'], 'pricing'), ('sales/silence.md', 'silence')): a, no = s.tool('sales_library', chapter=n); ok(not no and a.startswith(f'Chapter {want}:\n{body(want + ".md")}') and a.count('Chapter ') == 1 + body(want + '.md').count('Chapter '), f'a chapter by the name {n}', a[:200])
    ok('one step at a time' in s.tool('sales_library', chapter=['SKILL'])[0], 'the front page says how it goes with money')
    for n in ('manifest', '../manifest.json', '', None, 'prices'): a, no = s.tool('sales_library', chapter=[n]); ok(no and '- pricing: ' in a, f'no such chapter: {n}', a)


SERUM = {'title': 'the serum film', 'sizes': [{'name': 'First look', 'price': 75000, 'includes': '3 pictures, 1 moving shot.', 'lowest': 60000}, {'name': 'The film', 'price': '3,80,000', 'includes': 'one film of 45 seconds in 3 formats', 'lowest': 220000, 'recommended': True}, {'name': 'Complete launch', 'price': 650000, 'includes': 'main film, 4 short cuts, 6 stills', 'lowest': 320000}],
    'why': ['We recommend the film: it is one strong film', '- Worth to them: 800 more orders a month at 1,200'], 'costs': ['The film: 9 days, 2 people', 'My assumptions: how many days it takes. Tell me yours'], 'say': '“You get the serum film in three formats. That is 3.8 lakh plus GST.”', 'if_too_much': 'Then we begin with your bottle. That is 75 thousand plus GST.'}
OFFER = '# The serum film: in every feed on 1 March\nFor Meera, Blue Lotus Skin | 1 May 2020\nThe film for {film} plus GST, and before it a first look for {look}.\n\n## What you get\n| | *The film | First look |\n|---|---|---|\n| Main film | 1, up to 45 s | no |\n| Price | {film} plus GST | {look} plus GST |\n\n- After the first look {rest} is left to pay\n\n## Next step\nWe go through it on {day} at eleven.'
WAIT = {'film': '[₹3.8 lakh, not confirmed yet]', 'look': '[₹75,000, not confirmed yet]', 'rest': '[₹3,05,000, not confirmed yet]'}; SURE = {k: v[1:].split(', not')[0] for k, v in WAIT.items()}
def soon(n=1):
    """The n-th working day from tomorrow on."""
    d = datetime.date.today()
    while n: d += datetime.timedelta(1); n -= follow.works(datetime.datetime.combine(d, datetime.time(10)))
    return d
def named_day(d): return f'{d:%A} {d.day} {d:%B}'


def price(s):
    s.tool('save_client_facts', client='Blue Lotus Skin', facts=['Meera owns it']); a, no = s.tool('save_price', client='Blue Lotus Skin', **SERUM); t = prices.saved('Blue Lotus Skin'); day_ = offers.written(datetime.date.today())
    ok(not no and 'Saved as a suggestion' in a and 'Ask the owner now' in a and prices.state('Blue Lotus Skin') == 'suggested' and t.split('\n')[:7] == ['# Price for Blue Lotus Skin: the serum film', f'Suggested on {day_}. It counts only after your yes', '', 'Complete launch: 6,50,000 plus GST | main film, 4 short cuts, 6 stills', '*The film: 3,80,000 plus GST | one film of 45 seconds in 3 formats', 'First look: 75,000 plus GST | 3 pictures, 1 moving shot', 'Never below: 3,20,000 for the complete launch, 2,20,000 for the film, 60,000 for the first look'], 'a price is a suggestion first', (a, t))
    card = prices.card(t); ok(card.count('\n- ') == 7 and '- The film, recommended | 3,80,000 plus GST' in card and '- Say | “You get the serum film' in card and '- I assumed | how many days' in card and 'Only a suggestion' in card, 'and Jarvis has it as a card', card); ok('ONLY A SUGGESTION' in clients.text('Blue Lotus Skin') and 'Never below' not in clients.papers(BLUE, 9999, 9999), 'he reads it as a suggestion, and not once more as a paper')
    a, _ = s.tool('read_client', client='Blue Lotus Skin'); ok('ONLY A SUGGESTION, never to be said as a price before the owner says yes. The costs and the lowest price are only for the owner' in a and a.count('Never below') == 1 and prices.taxed(t) == 'The whole sums, with 18 percent GST: 7,67,000 for the complete launch, 4,48,400 for the film, 88,500 for the first look' and prices.taxed(t) in a and prices.taxed(t) in clients.text('Blue Lotus Skin'), 'the chat reads the same', a); ok('a suggested price' in s.tool('list_clients')[0], 'the list says it too')
    # what is not confirmed stands in brackets, in the same cases as in prices.py
    numbers = prices.loose('Blue Lotus Skin')
    for t in ('It is ₹3.8 lakh plus GST.', 'The film for 3,80,000', 'half of it, 1.9 lakh, to begin', 'then ₹3,05,000 is left', '[₹3.8 lakh, not confirmed yet] plus GST', '[price]', '75 thousand for the first look', '75k', 'Rs 75000', 'INR 75,000', '6.5 lakhs', '₹4 lakh', '380 seconds', 'in 2027', '75 percent', '6,50,000 views in a week', '3.8 lakh for 9 people', '3.8 to 6.5 lakh', '₹3.8 to ₹6.5 lakh', '3,20,000', '₹4,48,400 with the tax', '4K and 75K', '$3,80,000', '0.65 million', 'It costs 3 lakh 80 thousand', '3.05 lakh or 5.75 lakh', 'a crore'):
        want = list(dict.fromkeys(r for r, _ in prices.bare(t, numbers))); was = tree(BLUE); a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[{'when': f'{soon()} 10:00', 'way': 'WhatsApp', 'text': t}]); ok(no == bool(want) and all(f'"{w}"' in a for w in want) and (not no or a.count('"') == 2 * len(want)), f'the same sums count as not confirmed: {t}', (a, want))
        if no: same('Blue Lotus Skin', was, 'a price without a yes in a message', a)
    os.remove(BLUE + 'Follow-ups.txt'); [os.remove(BLUE + 'Old/' + f) for f in old('Blue Lotus Skin', 'Follow-ups')]; was = tree(BLUE); a, no = s.tool('save_proposal', client='Blue Lotus Skin', text=OFFER.format(day=named_day(soon()), **SURE)); ok(no and all(f'[{SURE[k]}, not confirmed yet]' in a for k in SURE), 'a proposal as well', a); same('Blue Lotus Skin', was, 'a price without a yes in a proposal', a)
    a, no = s.tool('save_proposal', client='Blue Lotus Skin', text=OFFER.format(day=named_day(soon()), **WAIT)); ok(not no and '₹3.8 lakh, not confirmed yet' in a and offers.broken(text(BLUE + 'Proposal.txt')) == [], 'in brackets it is kept', a)
    # the yes, on both sides
    shutil.copytree(BLUE, clients.CLIENTS + 'Tattva Two'); ours = prices.confirm('Tattva Two', 'yes'); a, no = s.tool('save_price', client='Blue Lotus Skin', confirmed_by_owner=True); ok(not no and prices.saved('Blue Lotus Skin') == ours and prices.state('Blue Lotus Skin') == 'confirmed' and text(BLUE + 'Proposal.txt') == text(clients.CLIENTS + 'Tattva Two/Proposal.txt') == OFFER.format(day=named_day(soon()), **SURE).replace('1 May 2020', day_) + '\n', 'a yes in the chat is the same as one that is said aloud', (a, text(BLUE + 'Proposal.txt')))
    ok(old('Blue Lotus Skin', 'Price') == old('Tattva Two', 'Price') and len(old('Blue Lotus Skin', 'Price')) == len(old('Blue Lotus Skin', 'Proposal')) == 1 and 'without brackets now.' in a and 'PDF' not in a, 'the ones before lie in Old, under the same names', (a, old('Blue Lotus Skin', '')))
    was = tree(BLUE); a, no = s.tool('save_price', client='Blue Lotus Skin', confirmed_by_owner=True); ok(not no and 'already' in a, 'once is enough', a); same('Blue Lotus Skin', was, 'a second yes', a); ok('confirmed by the owner. The costs' in s.tool('read_client', client='Blue Lotus Skin')[0] and 'a confirmed price' in s.tool('list_clients')[0], 'and the chat reads it')
    a, no = s.tool('save_price', client='Blue Lotus Skin', sizes=[{'name': 'The film', 'price': 300000}]); ok(no and '3,80,000' in a, 'a suggestion never takes the place of a confirmed price', a); same('Blue Lotus Skin', was, 'a suggestion after the yes', a)
    a, no = s.tool('save_price', client='Blue Lotus Skin', confirmed_by_owner=True, sizes=[{'name': 'The film', 'price': 300000}, {'name': 'First look', 'price': 75000}]); t = text(BLUE + 'Proposal.txt'); ok(not no and prices.state('Blue Lotus Skin') == 'confirmed' and prices.sizes(prices.saved('Blue Lotus Skin')) == [('The film', '3,00,000 plus GST', False), ('First look', '75,000 plus GST', True)] and len(old('Blue Lotus Skin', 'Price')) == 2 and '| [₹3.8 lakh, not confirmed yet] plus GST | ₹75,000 plus GST |' in t and 'still has other sums in it: ₹3.8 lakh, not confirmed yet' in a and 'Not in it any more: the lowest prices, the reasons, the costs and the sentence to say.' in a, 'another price after another yes, and the proposal shows what does not fit any more', (a, t))
    ok(prices.saved('Blue Lotus Skin').startswith('# Price for Blue Lotus Skin: the serum film\nConfirmed on '), 'what it is about stays'); shutil.rmtree(clients.CLIENTS + 'Tattva Two')
    # what its owner wrote by hand
    for t in ('# Price for MoonCar: the garage film\r\n\r\n  suggested on Monday\r\n- The film: 4 lakh | one film\r\nLook: 80 thousand', '# Price\nThe film: 4 lakh', '# Price for MoonCar\nconfirmed by me on Monday\n* The film: 4,00,000', '\ufeff# Price for MoonCar\nCONFIRMED ON 3 May 2026\nThe film: 4,00,000'):
        clients.make('MoonCar'); write(clients.folder('MoonCar') + 'Price.txt', t); sure = prices.state('MoonCar') == 'confirmed'; a, _ = s.tool('read_client', client='MoonCar'); ok(('confirmed by the owner.' in a) == sure and ('ONLY A SUGGESTION' in a) != sure, f'both see the same yes: {t!r}', a); a, no = s.tool('save_price', client='MoonCar', confirmed_by_owner=True); ok(not no and prices.state('MoonCar') == 'confirmed' and [p[:2] for p in prices.sizes(prices.saved('MoonCar'))] == [p[:2] for p in prices.sizes(t.replace('\r\n', '\n').strip('\ufeff'))], f'and it can be confirmed: {t!r}', (a, prices.saved('MoonCar')))
    write(clients.folder('MoonCar') + 'Price.txt', '# Price for MoonCar\nConfirmed on Monday\nThe film: four lakh'); a, no = s.tool('save_price', client='MoonCar', sizes=[{'name': 'The film', 'price': 380000}]); ok(no and 'read_client shows it' in a and 'four lakh' in text(clients.folder('MoonCar') + 'Price.txt'), 'a price in words is one as well', a)
    os.remove(clients.folder('MoonCar') + 'Price.txt'); one = lambda **x: [{'name': 'The film', 'price': 380000, **x}]; was = tree(clients.folder('MoonCar'))
    for args in ({}, {'confirmed_by_owner': True}, {'sizes': []}, {'sizes': one(lowest=400000)}, {'sizes': one(price='a lot')}, {'sizes': one(name='')}, {'sizes': one(name=':|')}, {'sizes': one() + one(price=90000)}, {'sizes': ['The film']}, {'sizes': one(name='Suggested')}, {'sizes': one(includes='the password is mango')}, {'sizes': one(lowest='x')}): a, no = s.tool('save_price', client='MoonCar', **args); ok(no and 'mango' not in a, f'a bad price: {str(args)[:70]}', a); same('MoonCar', was, 'a bad price', a)
    a, no = s.tool('save_price', client='MoonCar', sizes=one(price=380)); ok(no and 'whole number' in a, 'a price of 380 is a mistake', a); a, no = s.tool('save_price', client='MoonCar', sizes=[{'name': f'Size {x}', 'price': 100000 + i} for i, x in enumerate('ABCDE')]); ok(no and 'four are the most' in a, 'five sizes are too many', a); same('MoonCar', was, 'five sizes', a)
    a, no = s.tool('save_price', client='MoonCar', confirmed_by_owner=True, sizes=one(lowest=400000)); ok(not no and 'Careful' in a and prices.state('MoonCar') == 'confirmed', 'the owner may go lower, and hears it', a); a, no = s.tool('save_price', client='MoonCar', confirmed_by_owner='true', dollars=True, sizes=[{'name': 'The film', 'price': 12500, 'lowest': 9000}]); ok(not no and prices.sizes(prices.saved('MoonCar')) == [('The film', '$12,500', True)] and prices.number('$12,500') == (12500, True) and '$9,000 for the film' in prices.saved('MoonCar') and 'GST' not in prices.saved('MoonCar') + s.tool('read_client', client='MoonCar')[0], 'abroad it is dollars, without the Indian tax', prices.saved('MoonCar'))
    a, no = s.tool('save_price', client='Moon Cart', sizes=one()); ok(no and '"MoonCar"' in a and 'Moon Cart' not in clients.names(), 'a similar name is asked about', a); s.tool('save_studio_info', title='Packages', text='The film 3,80,000 plus GST'); shutil.rmtree(BLUE); s.tool('save_price', client='Blue Lotus Skin', new=True, **SERUM); numbers = prices.loose('Blue Lotus Skin'); a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[{'when': f'{soon()} 10:00', 'way': 'WhatsApp', 'text': 'It is ₹3.8 lakh.'}]); ok(380000 not in numbers and not no, 'what stands in the papers of the studio is a price', a); b, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[{'when': f'{soon()} 10:00', 'way': 'WhatsApp', 'text': 'It is ₹6.5 lakh.'}]); ok(650000 in numbers and no, 'and what does not is none', b); os.remove(clients.STUDIO + 'Packages.txt'); shutil.rmtree(BLUE)


def proposal(s):
    f, day_ = clients.folder('Tattva Gym') + 'Proposal.txt', offers.written(datetime.date.today()); late, good_day = named_day(soon(3)), soon(5); free = next(d for d in (soon(1) + datetime.timedelta(i) for i in range(9)) if d.weekday() == 6)
    body = f'```markdown\n# The gym film: 200 new members by March\nFor Meera, Tattva Gym | today\nOne film for [price], ready on {late}. It shows the room — and the people – as they are.  \n\n## What you told us\n- **200 members** by March\n- 5–10 clubs\n\n## The way there\n| When | What happens |\n|---|---|\n| {named_day(soon(2))} | You see the pictures |\n| {late} | Ready |\n\n## Next step\nWe talk on {named_day(good_day)} at eleven. [name of the second person]\n```'
    a, no = s.tool('save_proposal', client='Tattva Gym', text='Here is the proposal:\n\n' + body); t = text(f) if os.path.exists(f) else ''; ok(not no and t == offers.tidy('Here is the proposal:\n\n' + body) + '\n' and offers.broken(t) == [] and offers.faults(t) == [] and f'For Meera, Tattva Gym | {day_}\n' in t, 'a proposal is kept in the form of papers.py', (a, t))
    ok(all(g in a for g in offers.gaps(t)) and len(offers.gaps(t)) == 2 and 'Tattva Gym' in a and 'Look at this' not in a and 'PDF' in a, 'it says what is missing, and how the PDF comes', a); was = tree(clients.folder('Tattva Gym')); a, no = s.tool('save_proposal', client='Tattva Gym', text=body); ok(not no and 'already' in a, 'the same once more', a); same('Tattva Gym', was, 'the same proposal', a)
    pdf_ = clients.folder('Tattva Gym') + 'Proposal, The gym film.pdf'; write(pdf_, '%PDF-1.4'); a, _ = s.tool('read_client', client='Tattva Gym'); ok('The proposal that was written for them ("Proposal, The gym film.pdf"):\n# The gym film' in a and a.count('# The gym film') == 1 and 'Also there' not in a, 'reading it, with the name of its PDF', a)
    os.utime(f, (time.time() - 86400 * 3,) * 2); shutil.copytree(clients.folder('Tattva Gym'), T + 'twin'); shutil.copystat(f, T + 'twin/Proposal.txt'); offers.keep(T + 'twin/Proposal.txt'); a, no = s.tool('save_proposal', client='Tattva Gym', text=body.replace('200 new', '300 new')); ok(not no and old('Tattva Gym', 'Proposal') == sorted(os.listdir(T + 'twin/Old')) and text(clients.folder('Tattva Gym') + 'Old/' + old('Tattva Gym', 'Proposal')[0]) == t and time.time() - os.path.getmtime(clients.folder('Tattva Gym') + 'Old/' + old('Tattva Gym', 'Proposal')[0]) > 86400 * 2 and '300 new' in text(f), 'the one before lies in Old, as papers.py does it', (a, old('Tattva Gym', ''))); ok('still has the text from before' in a, 'and the PDF is older now', a); shutil.rmtree(T + 'twin'); os.utime(pdf_, (os.path.getmtime(f) - 99,) * 2); ok('older than this text' in s.tool('read_client', client='Tattva Gym')[0], 'reading says it too')
    for change, says in ((lambda t: t.replace('# The gym film', 'The gym film'), 'begin with a line'), (lambda t: t.replace('## Next step', '## Later'), 'Next step'), (lambda t: re.sub(r'\n## .*', '', t), 'sections with ##'), (lambda t: t.replace('## What you told us', '# What you told us'), 'only one title'), (lambda t: t.replace('For Meera, Tattva Gym | today', 'Hello Meera'), 'under it a line'), (lambda t: t.replace(named_day(good_day), f'{good_day + datetime.timedelta(1):%A} {good_day.day} {good_day:%B}'), f'is a {good_day:%A}'), (lambda t: '', 'text')):
        bad_ = change(body.replace('```markdown\n', '').replace('\n```', '')); was = tree(clients.folder('Tattva Gym')); a, no = s.tool('save_proposal', client='Tattva Gym', text=bad_); ok(no and says in a and (not bad_ or bool(offers.broken(offers.tidy(bad_)) or offers.faults(bad_))), f'no proposal: {says}', a); same('Tattva Gym', was, 'a text that is no proposal', a)
    a, no = s.tool('save_proposal', client='Tattva Gym', text=body.replace(f'| {late} | Ready', f'| {free:%A} {free.day} {free:%B} | Ready').replace(f'| {named_day(soon(2))} |', f'| {datetime.date.today() - datetime.timedelta(3):%A %-d %B} |')); ok(not no and 'Nobody works on "Sunday' in a and 'over already' in a, 'an odd day in the plan is said', a); a, no = s.tool('save_proposal', client='Tattva Gym', text=body + '\n- the password is mango\n' + 'word ' * 800); ok(not no and 'mango' not in text(f) and '1 line' in a and 'two pages' in a, 'no password in it, and it says when it is too long', a)
    write(f, '# Mine — by hand\nFor Meera | 1 May 2020\n\n## One\n**bold**\n\n## Next step\nCall me\n'); a, no = s.tool('save_proposal', client='Tattva Gym', text=text(f).replace('Call me', 'Call me — soon')); ok(not no and '# Mine — by hand' in text(f) and '**bold**' in text(f) and 'Call me — soon' in text(f), 'the signs that its owner uses stay', text(f)); os.remove(pdf_)
    os.makedirs(T + 'other'); write(T + 'other/x.txt', 'private\n'); clients.make('Holder'); os.symlink(T + 'other/x.txt', clients.folder('Holder') + 'Proposal.txt'); a, no = s.tool('save_proposal', client='Holder', text=body); ok(no and text(T + 'other/x.txt') == 'private\n' and 'private' not in s.tool('read_client', client='Holder')[0], 'not through a link', a); shutil.rmtree(clients.folder('Holder')); shutil.rmtree(T + 'other')
    for title in ('Proposal', 'Follow-ups', 'price', 'Costs'): a, no = s.tool('save_client_document', client='Tattva Gym', title=title, text='a paper of theirs'); ok(not no and os.path.exists(f'{clients.folder("Tattva Gym")}{title}{"" if title == "Costs" else " 2"}.txt') and 'by hand' in text(f), f'{title} as a document gets another name', a)


def messages(s):
    now, n1, n2, n3 = follow.clock(), soon(1), soon(2), soon(4); msg = lambda d, t='Hi Meera, the bottle turns on Friday.', way='WhatsApp', at='10:00', **x: {'when': f'{d.day} {d:%b %Y}, {at}', 'way': way, 'text': t, **x}; f = BLUE + 'Follow-ups.txt'
    a, no = s.tool('save_followups', client='Blue Lotus Skin', new=True, messages=[msg(n2, 'Hi Meera,\r\nthe six pictures are **attached** — look at the label.\n\n\n\nThe password is mango', 'E-mail', '11:30', subject='The bottle, from six sides'), msg(n1), msg(n3, '> can we talk on Friday?\nYes, at 11. [link to the call]')]); some = follow.steps('Blue Lotus Skin')
    ok(not no and [(x.day, x.way, x.state, x.subject, x.text, x.said) for x in some] == [(datetime.datetime.combine(n1, datetime.time(10)), 'WhatsApp', 'open', '', 'Hi Meera, the bottle turns on Friday.', ''), (datetime.datetime.combine(n2, datetime.time(11, 30)), 'E-mail', 'open', 'The bottle, from six sides', 'Hi Meera,\nthe six pictures are attached, look at the label.', ''), (datetime.datetime.combine(n3, datetime.time(10)), 'WhatsApp', 'open', '', 'Yes, at 11. [link to the call]', 'can we talk on Friday?')], 'messages are kept in the form of follow.py, in the order of time', (a, some))
    ok('link to the call' in a and 'the owner sends it' in a and 'once more' not in a and '\n'.join('\n'.join(follow.written(x)) for x in some) == text(f), 'it says what is missing', a); was = tree(BLUE); a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[msg(n1), msg(n2, 'Hi Meera,\nthe six pictures are attached, look at the label.', 'e-mail', '11:30', subject='The bottle, from six sides'), msg(n3, '> can we talk on Friday?\nYes, at 11. [link to the call]')]); ok(not no and 'already' in a, 'the same once more', a); same('Blue Lotus Skin', was, 'the same messages', a)
    # one goes out, one is left out, and its owner writes something in between
    follow.mark('Blue Lotus Skin', 0, 'sent', now); follow.mark('Blue Lotus Skin', 1, 'left out'); t = 'She likes the morning.\n' + text(f).replace(f'## {follow.stamp(some[2].day)}', f'## My own note\nask Rahul first\n\n## {follow.stamp(some[2].day)}'); write(f, t); sent, out = [('\n'.join(p)).strip('\n') for p in follow.parts(t, now)[1:3]]; before = text(f)
    a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[msg(n1, 'One more thing.', at='15:00')]); t = text(f); some = follow.steps('Blue Lotus Skin'); ok(not no and [x.state for x in some] == ['sent', 'open', 'left out'] and all(p in t for p in (sent, out, 'She likes the morning.\n', '## My own note\nask Rahul first')) and 'It takes the place of what was still open' in a, 'what is sent, left out or a note stays to the letter', (a, t))
    ok(f'> {follow.stamp(datetime.datetime.combine(n3, datetime.time(10)))}: can we talk on Friday?' in follow.parts(t, now)[0] and 'Yes, at 11' not in t and text(BLUE + 'Old/' + old('Blue Lotus Skin', 'Follow-ups')[0]) == before, 'their words stay on top, and the file before lies in Old', t)
    a, _ = s.tool('read_client', client='Blue Lotus Skin'); ok(f'Sent: WhatsApp {follow.stamp(some[0].at)}. Still open: WhatsApp {follow.stamp(some[1].day)}. Left out: E-mail ' in a and 'She likes the morning.' in a, 'the chat reads what went out and what is open', a); ok(f'1 open message (the next one {follow.stamp(some[1].day)}) and 1 sent' in s.tool('list_clients')[0], 'and the list says it in short', s.tool('list_clients')[0]); ok(follow.mark('Blue Lotus Skin', 1, 'sent', now).text == 'One more thing.', 'Jarvis can mark it')
    # the clock of a client far away
    a, no = s.tool('save_followups', client='Blue Lotus Skin', their_clock='America/Chicago', messages=[msg(n1, at='21:00'), msg(n2, at='10:00')]); z = follow.zone(text(f)); ok(not no and z and z.key == 'America/Chicago' and 'for them, outside' in a and a.count('outside') == 1 and text(f).count('Their clock:') == 1, 'the hours are those of this Mac, and it looks at theirs', (a, text(f))); a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[msg(n1, at='21:00')]); ok(not no and 'once more' not in a and text(f).count('Their clock:') == 1, 'it is remembered', a); a, no = s.tool('save_followups', client='Blue Lotus Skin', their_clock='Europe/London', messages=[msg(n1, at='17:30')]); ok(not no and follow.zone(text(f)).key == 'Europe/London' and text(f).count('Their clock:') == 1, 'another one takes its place', text(f)); a, no = s.tool('save_followups', client='Blue Lotus Skin', their_clock=time.strftime('%Z') == 'IST' and 'Asia/Kolkata' or 'UTC', messages=[msg(n1)]); ok(not no and (time.strftime('%Z') != 'IST' or 'Their clock:' not in text(f)), 'their clock is the one of this Mac', text(f))
    sat = next(d for d in (soon(1) + datetime.timedelta(i) for i in range(9)) if d.weekday() == 5); a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[msg(sat), msg(n3), msg(n3, 'Two', at='21:00')]); ok(not no and 'Saturday' in a and 'no working day' in a and 'outside of 9:30' in a and 'Two on' in a, 'an odd day is said', a)
    for m, says in ((msg(datetime.date.today() - datetime.timedelta(1)), 'over already'), ({'way': 'WhatsApp', 'text': 'x'}, '"when"'), (msg(n1) | {'when': 'soon'}, '"when"'), (msg(n1, way='SMS'), 'WhatsApp or E-mail'), (msg(n1, ''), '"text"'), (msg(n1, '> only theirs'), '"text"'), (msg(n1, 'x', 'E-mail'), '"subject"'), (msg(n1, f'We talk on {n2 + datetime.timedelta(1):%A} {n2.day} {n2:%B}.'), f'is a {n2:%A}'), (msg(n1) | {'when': f'{n1 + datetime.timedelta(1):%a} {n1.day} {n1:%b} 10:00'}, f'is a {n1:%A}'), (msg(n1, 'Look:\n##3 points\none'), 'another message'), (msg(n1, 'one\n28 Dec 2026 | WhatsApp | open\ntwo'), 'another message'), ('text', '"when"'), (None, '"when"')):
        was = tree(BLUE); a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[msg(n2), m]); ok(no and says in a and 'Message 2' in a, f'no message: {says}', a); same('Blue Lotus Skin', was, 'a bad message', a)
    for args in ({}, {'messages': []}, {'messages': [msg(n1)], 'their_clock': 'Chicago time'}, {'messages': [msg(n1)], 'their_clock': 'Mars/Base'}): a, no = s.tool('save_followups', client='Blue Lotus Skin', **args); ok(no and ('time zone' if 'their_clock' in args else '"messages"') in a, f'bad messages: {str(args)[:50]}', a); same('Blue Lotus Skin', was, 'bad messages', a)
    a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[msg(n1, 'Subject: The label\nHi Meera, it is sharp.', 'E-mail')]); ok(not no and follow.steps('Blue Lotus Skin')[-1].subject == 'The label' and follow.steps('Blue Lotus Skin')[-1].text == 'Hi Meera, it is sharp.' or [x.subject for x in follow.steps('Blue Lotus Skin') if x.state == 'open'] == ['The label'], 'a subject in the text is one', follow.steps('Blue Lotus Skin'))
    # days as a hand writes them are the same on both sides
    y, m2 = n2.year, f'{n2:%b}'
    for t in (f'{n2.day} {m2} {y}, 10:00', f'{n2.day} {m2}', f'{m2} {n2.day} at 4', f'{n2:%Y-%m-%d} 16.30', f'{n2.day}/{n2.month} at 4 pm', f'{n2.day}.{n2.month}.{y} 09:45', f'{n2:%a} {n2.day} {n2:%B}, 11am', f'{n2.day}{"st" if n2.day == 1 else "th"} of {m2}' if False else f'{n2.day}th {m2} {y} 12:15 pm', f'{n2:%B} {n2.day}, {y}, 8:05', f'{n2:%Y/%m/%d}', f'{n2.day}-{n2.month}-{str(y)[2:]} 25:00', f'10:15 {n2.day} {m2} {y}', '31 Feb', 'Mai 5', '5', 'tomorrow', '12/13/2027', f'{n2.day} {m2} 1999'):
        want = follow.moment(t, now); a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[{'when': t, 'way': 'WhatsApp', 'text': f'day {t}'}]); ok((not want or want.date() < now.date()) == no and (no or follow.stamp(want) in a), f'the same day on both sides: {t}', (a, want))
    # a file from another program, two that write at once, and a call that marks one while the chat writes
    write(f, f'She wrote at 5\r\n\r\n## {n1.day} {n1:%b %Y}, 10:00 | WhatsApp | sent\r\nनमस्ते Meera – ₹\r\n', 'utf-16'); a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[msg(n2)]); ok(not no and text(f).startswith('She wrote at 5\n') and 'नमस्ते Meera – ₹' in text(f) and [x.state for x in follow.steps('Blue Lotus Skin')] == ['sent', 'open'], 'a file from another program', (a, text(f)))
    gate, done = threading.Event(), []
    def hold():
        with follow.alone('Blue Lotus Skin'): gate.set(); time.sleep(.4); some = follow.parts(follow.raw('Blue Lotus Skin'), now); some[2][0] = follow.stated(some[2][0], f'sent {follow.stamp(now)}'); follow.save('Blue Lotus Skin', some); done.append(time.time())
    j = threading.Thread(target=hold); j.start(); gate.wait(2); a, no = s.tool('save_followups', client='Blue Lotus Skin', messages=[msg(n3, 'After the lock')]); ok(done and not no and [(x.state, x.text) for x in follow.steps('Blue Lotus Skin')][1:] == [('sent', 'Hi Meera, the bottle turns on Friday.'), ('open', 'After the lock')], 'nobody writes while the other one does', (a, text(f))); j.join()


def waits(s):
    """A day that is not confirmed yet has nothing to do with the yes to a price."""
    s.tool('save_price', client='MoonCar', sizes=[{'name': 'The film', 'price': 410000}], confirmed_by_owner=True); os.remove(clients.folder('MoonCar') + 'Price.txt'); s.tool('save_price', client='MoonCar', sizes=[{'name': 'The film', 'price': 410000}]); t = '# The garage film: ready in March\nFor Ravi, MoonCar | today\nIt costs [₹4.1 lakh, not confirmed yet] and is ready on [12 March, not confirmed yet].\n## What you get\nOne film\n## Next step\nWe talk.'
    s.tool('save_proposal', client='MoonCar', text=t); write(clients.folder('MoonCar') + 'Proposal, The garage film.pdf', '%PDF-1.4'); a, no = s.tool('save_price', client='MoonCar', confirmed_by_owner=True); u = text(clients.folder('MoonCar') + 'Proposal.txt'); ok(not no and 'It costs ₹4.1 lakh and is ready on [12 March, not confirmed yet].' in u and 'other sums' not in a and 'its PDF is still the one from before' in a, 'only the price loses its brackets', (a, u))


def studio(s):
    was = clients.studio(); a, no = s.tool('read_studio'); ok(not no and all(clients.words(p) in a for p in clients.files(clients.STUDIO)) and 'Old' not in a, 'the papers of the studio as one text', a); a, no = s.tool('read_studio', costs=True); ok(not no and 'Day rate: ...' in a and 'save_studio_info' in a, 'nobody wrote down what a day costs', a)
    a, no = s.tool('save_studio_info', title='Costs', text='Day rate: 9100\nTools for a finished minute: 35000\nSurprises: 20\nDollar: 84'); ok(not no and 'never gets into a call' in a and prices.costs() == ({'day': 9100, 'tools': 35000, 'surprises': 20, 'dollar': 84}, []) and clients.studio() == was, 'the costs are kept for prices.py, and are no paper', (a, prices.costs()))
    a, no = s.tool('read_studio', decks=True); ok(not no and 'What we can send' in a and 'save_studio_info' in a, 'nobody wrote down what there is to send', a); was2 = clients.studio(); a, no = s.tool('save_studio_info', title='What we can send', text='Studio deck, 38 MB: no price in it. Never to Nalanda Motors'); import advise
    ok(not no and 'never gets into a call' in a and 'Nalanda' in advise.shelf() and clients.studio() == was2, 'what there is to send is kept for advise.py, and is no paper', a); ok('Nalanda' in s.tool('read_studio', decks=True)[0] and not any('Nalanda' in s.tool(n, **x)[0] for n, x in (('read_studio', {}), ('read_studio', {'costs': True}), ('list_clients', {}))), 'and shown only when somebody asks for it'); ok(all(c in s.tool('sales_library')[0] for c in ('- path: ', '- sending: ')), 'the two new chapters')
    ok('9100' in s.tool('read_studio', costs=True)[0], 'the costs, when somebody asks for them'); s.tool('save_client_facts', client='Blue Lotus Skin', facts=['Meera owns it']); no_costs = [s.tool(n, **x)[0] for n, x in (('read_studio', {}), ('read_studio', {'costs': False}), ('list_clients', {}), ('read_client', {'client': 'Blue Lotus Skin'}), ('prepare_call', {'client': 'Blue Lotus Skin'}))]; ok(not any('9100' in a or 'Costs' in a for a in no_costs), 'and nowhere else', no_costs)
    a, _ = s.tool('save_studio_info', title='costs', text='Day rate: 9500'); ok(prices.costs()[0]['day'] == 9500 and any('9100' in text(clients.STUDIO + 'Old/' + n) for n in os.listdir(clients.STUDIO + 'Old')), 'new ones, and the old ones are kept', a)


def odd(s):
    """Whatever comes in, it says something, and nothing breaks."""
    for name in ('read_studio', 'sales_library', 'save_price', 'save_proposal', 'save_followups'):
        for args in ({'client': 5}, {'client': 'MoonCar', 'sizes': 7, 'messages': 7, 'text': 7, 'chapter': 7}, {'client': 'MoonCar', 'sizes': {'name': {}, 'price': []}, 'messages': [[]], 'text': ['x'], 'chapter': {}}, {'client': 'MoonCar', 'sizes': None, 'messages': None, 'text': None, 'chapter': None}): was = tree(clients.CLIENTS); a, no = s.tool(name, **args); ok((no or name in ('read_studio', 'sales_library')) and 'TypeError' not in a and 'undefined' not in a and tree(clients.CLIENTS) == was, f'odd input for {name}: {args}', a)


def rights(s):
    """At the end: everything is only for its owner, and the server leaves without another word."""
    for p, _ in tree(T).items():
        if not p.startswith(R): continue
        m, his = stat.S_IMODE(os.lstat(p).st_mode), os.path.basename(p) in ('menu.pdf', 'old.html'); ok(his or m == (0o700 if os.path.isdir(p) else 0o600), f'only for its owner: {p[len(T):]}', oct(m)); ok(not p.endswith('.new'), 'nothing half is left', p)
    s.p.stdin.close(); ok(s.p.wait(5) == 0 and s.q.empty() and not s.err, 'nothing else was said', s.err)


def both(s):
    """Two at once, and two servers together with Jarvis on one file."""
    s.raw(''.join(json.dumps({'jsonrpc': '2.0', 'id': f'p{i}', 'method': 'tools/call', 'params': {'name': 'save_client_facts', 'arguments': {'client': 'MoonCar', 'facts': [f'parallel {i}']}}}) + '\n' for i in range(2))); a = [s.next(), s.next()]; ok(sorted(x['id'] for x in a) == ['p0', 'p1'] and {'parallel 0', 'parallel 1'} <= set(fact('MoonCar')), 'two at once', a)
    t = json.dumps({'jsonrpc': '2.0', 'id': 'cut', 'method': 'tools/call', 'params': {'name': 'save_client_facts', 'arguments': {'client': 'MoonCar', 'facts': ['Priya likes ₹ and मून']}}}, ensure_ascii=False).encode() + b'\n'; k = t.index('₹'.encode()) + 1; s.raw(t[:k]); time.sleep(.1); s.raw(t[k:]); ok((s.next() or {}).get('id') == 'cut' and 'Priya likes ₹ and मून' in fact('MoonCar'), 'a line in two pieces')
    o = Server(); jobs = [threading.Thread(target=lambda x=x, n=n: [x.tool('save_client_facts', client='MoonCar', facts=[f'{n} says {i}']) for i in range(40)]) for x, n in ((s, 'one'), (o, 'two'))] + [threading.Thread(target=lambda: [clients.add('MoonCar', f'jarvis says {i}') for i in range(40)])]
    [j.start() for j in jobs]; [j.join() for j in jobs]; got = fact('MoonCar'); ok(all(f'{n} says {i}' in got for n in ('one', 'two', 'jarvis') for i in range(40)) and len(got) == len(set(got)), 'three write at once and nothing is lost', len(got))
    o.p.stdin.close(); ok(o.p.wait(5) == 0 and not o.err, 'it leaves when the app closes', o.err)


packed(); s = Server()
try:
    for part in (talk, kept, named, papers, calls, library, price, waits, proposal, messages, studio, odd, both, rights):
        try: part(s)
        except Exception as e: ok(False, f'{part.__name__} broke off', f'{type(e).__name__}: {e} in line {e.__traceback__.tb_next and e.__traceback__.tb_next.tb_lineno or e.__traceback__.tb_lineno}')
finally: s.p.kill()
print(f'claude_app: {good} right, {bad} wrong, {time.time() - began:.1f} s'); sys.exit(bool(bad))
