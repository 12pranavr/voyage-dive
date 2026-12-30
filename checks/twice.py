"""No name may be defined twice at the top of a file: the second one silently takes the place of the first."""
import ast, builtins, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import parts
bad = 0
for f in ('jarvis.py', 'mind.py', 'dive'):
    seen = collections.defaultdict(list)
    for n in ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', f)).read()).body:
        names = [n.name] if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else [t.id for a in (n.targets if isinstance(n, ast.Assign) else []) for t in ast.walk(a) if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store)]
        for x in names: seen[x].append(n.lineno)
    for x, lines in seen.items():
        if len(lines) > 1: bad += 1; print('BAD', f, x, 'is defined in the lines', lines)
# In the checks a group must not take the name of a function that another group needs, because the parts of all groups run in one namespace.
for f in ('ask.py', 'talk.py', 'sim2.py'):
    tree = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f)).read()); made, seen = {}, collections.defaultdict(list)
    def walk(body, top):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)): made[n.name] = n.lineno; seen[n.name].append(n.lineno)
            elif isinstance(n, ast.Assign): [seen[t.id].append(n.lineno) for a in n.targets for t in ast.walk(a) if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store)]
            for part in ('body', 'orelse', 'handlers', 'finalbody'):
                if not isinstance(n, (ast.FunctionDef, ast.ClassDef)): walk([x for h in getattr(n, part, []) for x in (h.body if isinstance(h, ast.ExceptHandler) else [h])], False)
    walk(tree.body, True)
    for x, line in made.items():
        if len(set(seen[x])) > 1: bad += 1; print('BAD', f, x, 'is a function and is given again in the lines', sorted(set(seen[x])))
# parts.py gives every part only some of the blocks between two rest(). A block that reads a value which only another block sets works in one go and breaks as a part: there it needs rest(on=True) before it, or its own value.
for f in ('ask.py', 'talk.py', 'sim2.py'):
    for g, x, line in parts.missing(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f)).read(), dir(builtins)): bad += 1; print('BAD', f, 'the group', g, 'needs', x, 'in line', line, 'out of an earlier block')
print('== names: ' + ('ALL GOOD' if not bad else f'{bad} BAD')); sys.exit(bool(bad))
