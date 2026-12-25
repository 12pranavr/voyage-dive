"""Which steps Voyage Advance can read: the rules of Command.parse (Policy.swift, Model.swift) once more in Python, so that a check notices every step that the real one would refuse.
./grammar.py compares them with the lines of PolicyTests.swift, as group 7 of ask.py does."""
import json, os, re
CODES = set("a s d f g h z x c v b q w e r t y 1 2 3 4 5 6 7 8 9 0 = - [ ] o u i p l j k ' ; , / n m . return tab space delete escape forwarddelete home end pageup pagedown left right up down".split())
ALIAS = {'command': 'cmd', 'control': 'ctrl', 'alt': 'option', 'enter': 'return', 'esc': 'escape', 'backspace': 'delete', 'spacebar': 'space', 'plus': '=', 'minus': '-', 'equal': '=', 'equals': '='}
number, text = re.compile(r'[+-]?\d+', re.A).fullmatch, r'"(?:[^"\\]|\\.)*"'
def amount(s): return bool(re.fullmatch(r'[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?', s, re.A | re.I)) and abs(float(s)) != float('inf')
def named(s): return any(c.isalnum() for c in s)     # Router.key leaves something of it


def unquote(s):
    if len(s) < 2 or s[0] != '"' or s[-1] != '"': return None
    try: return str(json.loads(s))
    except ValueError: return s[1:-1]


def tokens(line):
    """Words and quoted strings, each with whether it was quoted. None: a quote is open, or stands inside a word."""
    out, part, inside, escaped = [], '', False, False
    for c in line:
        if inside:
            part += c
            if escaped: escaped = False
            elif c == '\\': escaped = True
            elif c == '"': inside = False; out.append((unquote(part), True)); part = ''
        elif c == '"':
            if part: return None
            inside, part = True, '"'
        elif c == ' ': part and out.append((part, False)); part = ''
        else: part += c
    return None if inside else out + ([(part, False)] if part else [])


def pressed(rest): n, _, name = rest.partition(' '); return bool(number(n)) and (not name and int(n) != 0 or unquote(name) is not None)
def keys(rest):
    if rest.lower() in ('+', 'plus', '*', 'asterisk'): return True
    k = [ALIAS.get(x, x) for x in rest.lower().replace('page up', 'pageup').replace('page down', 'pagedown').replace('+', ' ').split()]
    return 0 < len(k) < 6 and k[-1] in CODES and set(k[:-1]) <= {'cmd', 'ctrl', 'option', 'shift'} and len(set(k)) == len(k)


def reads(step, version=5):
    """Whether this version of Voyage Advance can read the step."""
    line = step.strip(); t = tokens(line)
    if not t or t[0][1]: return False
    words, quoted, n = [w for w, _ in t], [q for _, q in t], len(t); verb, rest = words[0].lower(), line[len(words[0]):].strip()
    if verb in ('click', 'double', 'right', 'hover'): return pressed(rest)
    if verb == 'menu': return 2 < n < 7 and all(quoted[1:]) and all(map(named, words[1:]))
    if verb == 'drag': return n == 6 and all(number(words[i]) and int(words[i]) > 0 for i in (1, 4)) and quoted[2] and quoted[5] and words[3] == 'to'
    if verb == 'minimize': return rest in ('', 'all')
    if verb == 'media': return rest in ('louder', 'quieter', 'brighter', 'darker', 'mute', 'play', 'next', 'previous')
    if verb in ('tap', 'doubletap', 'righttap'): return n == 4 and all(map(amount, words[1:3])) and quoted[3] and named(words[3])
    if verb == 'swipe': return n == 6 and all(map(amount, words[1:5])) and quoted[5] and named(words[5])
    if verb == 'with' and version > 4:     # a click or a tap with cmd or shift, a drag with shift or option
        if n < 4 or quoted[1] or quoted[2] or words[1].lower() not in ('cmd', 'shift', 'option'): return False
        return words[2].lower() in {'cmd': ('click', 'tap'), 'shift': ('click', 'tap', 'drag', 'swipe'), 'option': ('drag', 'swipe')}[words[1].lower()] and reads(rest[len(words[1]):], version)
    if verb == 'scroll' and version > 4 and (n == 6 or n > 1 and words[1].lower() in ('left', 'right')):
        return n in (3, 6) and not any(quoted) and words[1].lower() in ('up', 'down', 'left', 'right') and bool(number(words[2])) and 0 < int(words[2]) < 61 and (n == 3 or words[3] == 'at' and all(map(amount, words[4:])))
    if verb == 'scroll': b = rest.lower().split(); return bool(b) and b[0] in ('up', 'down') and b[1:] != ['slowly']
    if verb == 'place': return n == 2 and words[1] in ('left', 'right', 'top', 'bottom', 'full', 'center')
    if verb == 'type': f, _, what = rest.partition(' '); return rest[:1] == '"' and unquote(rest) is not None or bool(number(f)) and (bool(re.fullmatch(f' *{text} *{text} *', what)) or f != '0' and unquote(what) is not None)
    if verb == 'key': return keys(rest)
    if verb == 'open': return bool(rest) and rest != '""'
    return verb == 'window' and bool(number(rest))


def wrong():
    """The lines that PolicyTests.swift calls good or bad, and where these rules say something else. The lines for version 5 stand here as well, because the tests of version 4 do not have them."""
    s = open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/Tests/HandsCoreTests/PolicyTests.swift').read()
    good = [json.loads(x) for x in re.findall(r'Command\.parse\((' + text + r')\)\?\.\w+ ==', s)] + ['scroll down 9 at 300 400', 'scroll left 12', 'scroll right 3 at 1 2', 'with cmd click 5 "Play"', 'with shift tap 6 4 "clip"', 'with option swipe 1 2 30 40 "clip"', 'with shift drag 3 "a" to 9 "b"']
    bad = [json.loads(x) for l in re.findall(r'for bad in \[(.*?)\] \{ #expect\(Command\.parse\(bad\) == nil', s, re.S) for x in re.findall(text, l)]
    bad += ['with option click 5 "Get it"', 'with option tap 6 4 "Get it"', 'with cmd swipe 1 2 3 4 "x"', 'with cmd', 'with cmd key return', 'with cmd type "x"', 'with cmd doubletap 6 4 "x"', 'with cmd with cmd click 5 "x"', 'with ctrl click 5 "x"', 'scroll left', 'scroll left 99', 'scroll down 9 near 3 4', 'scroll down 9 at x y', 'scroll sideways 9 at 3 4']
    return ['good: ' + x for x in good if not reads(x)] + ['bad: ' + x for x in bad if reads(x)] + ([] if len(good) > 18 and len(bad) > 28 else ['the lines of PolicyTests.swift were not found'])


if __name__ == '__main__': print('\n'.join(wrong()) or 'the same as PolicyTests.swift')
