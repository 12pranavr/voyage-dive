"""Packs the two files for the Claude app: python3 claude-app/pack.py [FOLDER]

Jarvis for Claude.mcpb    this add-on with the sales library in it. A double click installs it, in the place of the older one
Jarvis Sales.skill        the library alone, for chats without the add-on, such as those on a phone

They go beside claude-app/, or into FOLDER. When something does not fit together, nothing is packed."""
import json, os, re, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; SALES = os.path.dirname(HERE[:-1]) + '/sales/'     # the library is there only once. Into the packs goes a copy
def text(path):
    with open(path, encoding='utf-8') as f: return f.read()


def wrong(chapters):
    """What the Claude app would not take, or what would lead nowhere in a chat."""
    skill, out = text(SALES + 'SKILL.md'), []; head = re.match(r'---\n(.*?)\n---\n', skill, re.S); own = dict(re.findall(r'^([\w-]+): *(.*)$', head[1], re.M)) if head else {}; what = own.get('description', '')
    if set(own) != {'name', 'description'} or len(head[1].split('\n')) != 2: out.append('SKILL.md has to begin with its name and its description, one line each, between two lines ---')
    if own.get('name') != 'jarvis-sales': out.append('the skill has to be called jarvis-sales, like its folder')
    if not 0 < len(what) < 1024: out.append(f'the description in SKILL.md has {len(what)} characters, and 1023 are the most')
    if re.search(r'[<>]|: | #|^[\'"\[{&*!|>%@`-]', what): out.append('the description in SKILL.md holds signs that are no plain text there: < > ": " " #", or a sign at its beginning')
    out += [f'SKILL.md names {n}, and there is no such chapter' for n in sorted(set(re.findall(r'\b[a-z][a-z-]*\.md\b', skill)) - set(chapters))]
    tools, named = re.findall(r"^  tool\('(\w+)'", text(HERE + 'server/index.js'), re.M), [t['name'] for t in json.loads(text(HERE + 'manifest.json'))['tools']]
    if tools != named: out.append(f'manifest.json names other tools than the server: {sorted(set(tools) ^ set(named)) or "in another order"}')
    return out


def pack(where=None):
    where = os.path.abspath(where or HERE + '..') + '/'; chapters = sorted(n for n in os.listdir(SALES) if re.fullmatch(r'[\w-]+\.md', n)); bad = wrong(chapters)
    if bad: raise SystemExit('Nothing was packed:\n- ' + '\n- '.join(bad))
    for name, some in (('Jarvis for Claude.mcpb', [(HERE + n, n) for n in ('manifest.json', 'icon.png', 'server/index.js')] + [(SALES + n, 'sales/' + n) for n in chapters]), ('Jarvis Sales.skill', [(SALES + n, 'jarvis-sales/' + n) for n in chapters])):
        new = f'{where}{name}.{os.getpid()}.new'
        try:
            with zipfile.ZipFile(new, 'w', zipfile.ZIP_DEFLATED) as z: [z.write(path, to) for path, to in some]
            os.replace(new, where + name)
        finally: os.path.exists(new) and os.remove(new)
        yield where + name, len(some)


if __name__ == '__main__':
    for path, n in pack(*sys.argv[1:2]): print(f'Packed "{path}", {n} files')
