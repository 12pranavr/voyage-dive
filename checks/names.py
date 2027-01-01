# A name at the top of a file is given only once: the second one silently takes the place of the first, and something far away breaks. In jarvis.py a marker of a job ('late') must not mean two things either, but that only a reader can see.
import ast, collections, glob, os, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = 0
def names(t):
    if isinstance(t, ast.Name): yield t.id
    elif isinstance(t, (ast.Tuple, ast.List)):
        for x in t.elts: yield from names(x)
    elif isinstance(t, ast.Starred): yield from names(t.value)
def given(body):
    for n in body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)): yield n.name, n.lineno, n
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                for x in names(t): yield x, n.lineno, n
def uses(node, name): return any(isinstance(x, ast.Name) and x.id == name and isinstance(x.ctx, ast.Load) for x in ast.walk(node))
for f in sorted(glob.glob(W + '/*.py') + [W + '/dive']):
    try: tree = ast.parse(open(f, encoding='utf-8').read())
    except (OSError, SyntaxError) as e: bad += 1; print('BAD', os.path.basename(f), e); continue
    for where, body in [('', tree.body)] + [(c.name + '.', c.body) for c in tree.body if isinstance(c, ast.ClassDef)]:
        seen = {}
        for name, line, node in given(body):
            if name in seen and name != '_' and not uses(node, name) and not getattr(node, 'decorator_list', None): bad += 1; print('BAD', f'{os.path.basename(f)}:{line} gives {where}{name} a second meaning, the first is in line {seen[name]}')
            seen.setdefault(name, line)
print('ALL GOOD' if not bad else f'{bad} BAD'); sys.exit(bool(bad))
