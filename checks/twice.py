"""No name may be defined twice at the top of a file: the second one silently takes the place of the first."""
import ast, collections, os, sys
bad = 0
for f in ('jarvis.py', 'mind.py', 'dive'):
    seen = collections.defaultdict(list)
    for n in ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', f)).read()).body:
        names = [n.name] if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else [t.id for a in (n.targets if isinstance(n, ast.Assign) else []) for t in ast.walk(a) if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store)]
        for x in names: seen[x].append(n.lineno)
    for x, lines in seen.items():
        if len(lines) > 1: bad += 1; print('BAD', f, x, 'is defined in the lines', lines)
print('== names: ' + ('ALL GOOD' if not bad else f'{bad} BAD')); sys.exit(bool(bad))
