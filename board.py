"""The board: what Claude writes for a drawing that explains something, as commands for the page. Where everything stands is decided there (stage/board.js)."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = {'step', 'pic', 'ink', 'row', 'loop', 'side', 'label', 'foot'}     # these only count while a board is being drawn. An answer may begin with such a word as well
OPENS = re.compile(r'board\W+(?:\d|more\b)', re.I)
COLOURS = 'light blue|blue|purple|orange|green|pink|teal|red|yellow|brown|grey|gray|black|white'


def doodles():
    """The names of the drawings that lie ready, read where they are drawn."""
    try: text = open(HERE + '/stage/board.js', encoding='utf-8').read()
    except OSError: return []
    return re.findall(r"(?:^|,)([a-z]+):'", text[text.index('const DOODLES={'):text.index('const ALSO=')], re.M)


def bare(text):
    text = re.sub(r'\s+', ' ', re.sub(r'\*\*|__|`', '', text)).strip(); m = re.fullmatch(r'["“]([^"“”]*)["”]', text); return m[1].strip() if m else text     # only quotes around all of it go
def cut(text, most):
    text = bare(text)
    if len(text) <= most: return text
    return text[:most].rsplit(' ', 1)[0].rstrip(' ,;:-')


def cmd(verb, rest):
    """The command for one line, or None when the line says nothing that could be drawn."""
    rest = rest.strip(' :')
    if verb == 'ink': return {'a': 'ink', 'text': rest} if re.search(r'\d', rest) else None
    if verb == 'pic': return {'a': 'pic', 'name': bare(rest).lower()} if rest else None
    if verb == 'label':
        m = re.match(r'(-?[\d.]+)\s*,\s*(-?[\d.]+)\s+(.+)', rest)
        if not m: return None
        words, _, grey = m[3].partition('|'); return {'a': 'label', 'x': float(m[1]), 'y': float(m[2]), 'text': cut(words, 34), 'grey': cut(grey, 60)}
    if verb == 'board':
        m = re.match(r'(\d(?:\s*\+\s*\d)*)\s*(?:at\s+(\d+)\s*,\s*(\d+)\s*)?[|:]?\s*(.*)', rest, re.I | re.S)
        if not m: return None
        title, _, grey = m[4].partition('|'); out = {'a': 'board', 'n': [int(n) for n in re.findall(r'\d', m[1])], 'title': cut(title, 60), 'grey': cut(grey, 110)}
        if m[2]: out['at'] = [int(m[2]), int(m[3])]
        return out
    m = re.match(rf'({COLOURS})\b[ :,|]*(.*)', rest, re.I | re.S); color, rest = (m[1].lower(), m[2]) if m else ('', rest); cells = [x.strip() for x in rest.split('|')]
    look = {'color': color} if color else {}
    if verb == 'step': cells += ['', '']; return {'a': 'step', 'title': cut(re.sub(r'^\W*\d+[.):]?\s+', '', cells[0]), 24), 'words': cut(cells[1], 46), 'grey': cut(cells[2], 80), **look}
    if verb == 'row': return {'a': 'row', 'title': cut(cells[0], 60), 'grey': cut(cells[1], 110) if len(cells) > 1 else '', **look}
    if verb == 'loop': return {'a': 'loop', 'text': cut(rest, 60), **look}
    if verb == 'side':
        title = cells.pop(0) if cells and ':' not in cells[0] else ''; rows = [[cut(a, 20), cut(b, 70)] for a, _, b in (c.partition(':') for c in cells if c)][:6]
        return {'a': 'side', 'title': cut(title, 50), 'rows': rows} if rows else None
    if verb == 'foot': return {'a': 'foot', 'text': cut(rest, 130)} if rest else None
    return None


def ground(file, area, k):
    """How light and how full every part of the screen is, out of its picture. Only these two numbers for every small square go to the page."""
    try:
        import numpy as np
        from PIL import Image
        with Image.open(file) as i: g = np.asarray(i.convert('L'), dtype=np.int16)
        c = max(4, round(16 * k)); h, w = g.shape[0] // c, g.shape[1] // c
        if h < 4 or w < 4: return None
        b = g[:h * c, :w * c].reshape(h, c, w, c); lo, hi, mean = b.min((1, 3)), b.max((1, 3)), b.mean((1, 3))
    except (OSError, ValueError, TypeError, AttributeError, ImportError): return None
    flat = lambda a: ''.join('%x' % n for n in a.clip(0, 15).astype(int).ravel()); return {'a': 'ground', 'at': [area[0], area[1]], 'c': c / k, 'n': [h, w], 'lum': flat(mean // 16), 'full': flat((hi - lo) // 14)}
