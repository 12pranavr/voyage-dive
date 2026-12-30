"""Splits a check file into parts that run at the same time. Checks up to the next rest() belong together, everything else is independent. rest(on=True) does not split: what comes next goes on with what is there.
A function or class that an earlier check of the group made is taken along to whoever needs it. A value is not, and twice.py finds a check that would miss one."""
import ast, symtable


def group(g): return isinstance(g, ast.If) and isinstance(g.test, ast.Compare) and ast.unparse(g.test.comparators[0]) == 'group'
def ends(s): return isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and getattr(s.value.func, 'id', '') == 'rest' and not s.value.keywords
def uses(nodes): return {c.id for s in nodes for c in ast.walk(s) if isinstance(c, ast.Name) and isinstance(c.ctx, ast.Load)}


def along(run, made):
    """The functions and classes out of `made`, by their names, that these lines need and do not make themselves, and what those need in turn."""
    own = {s.name for s in run if isinstance(s, (ast.FunctionDef, ast.ClassDef))}; need, more = set(), uses(run)
    while more: more = {x for x in more if x in made} - need - own; need |= more; more = uses([made[x] for x in more])
    return [s for x, s in made.items() if x in need]


def blocks(g):
    """What is between two rest() of a group: the functions and classes that it needs from before, and its own lines."""
    run, made = [], {}
    for s in g.body + [None]:
        if s: run.append(s)
        if run and (not s or ends(s)): yield along(run, made), run; made.update({s.name: s for s in run if isinstance(s, (ast.FunctionDef, ast.ClassDef))}); run = []


def names(nodes):
    """The names that these lines set, and those that they read from outside, also inside their functions."""
    sets, reads = set(), set()
    def go(t):
        for s in t.get_symbols():
            if t.get_type() == 'module' and (s.is_assigned() or s.is_imported()): sets.add(s.get_name())
            elif t.get_type() == 'module' or s.is_global(): s.is_referenced() and reads.add(s.get_name())
        for c in t.get_children(): go(c)
    go(symtable.symtable('\n'.join(map(ast.unparse, nodes)), 'checks', 'exec')); return sets, reads


def missing(src, known=()):
    """(group, name, line) of every value that a block reads and that only another block of its group sets."""
    body = ast.parse(src).body; known = set(known) | names([s for s in body if not group(s)])[0]
    for g in filter(group, body):
        before = set()
        for old, run in blocks(g):
            all = names(old + run)[0]; has = names(old)[0]
            for s in old + run:     # line by line, because what is set further down comes too late. Only a function may wait for it
                sets, reads = names([s]); has |= sets
                for x in sorted(reads - (all if isinstance(s, (ast.FunctionDef, ast.ClassDef)) else has) - known & before): yield g.test.left.value, x, s.lineno
            before |= all


def part(src, k, n=None):
    """The k-th of n parts (k starts at 1), as code. In place of k and n also as text: 2/5, or d:2/5 for only the checks of group d. A made-up screen that an earlier check chose is set again first."""
    only, _, k = str(k).rpartition(':'); k, n = map(int, k.split('/')) if n is None else (int(k), n)
    all = []
    for g in ast.parse(src).body:
        if not group(g) or only and g.test.left.value not in only: continue
        scene = 'youtube' if "show('youtube')" in src else None     # every group begins with this screen
        for old, run in blocks(g):
            all.append((scene, [ast.unparse(s) for s in old + run]))
            for c in (c for s in run for c in ast.walk(s)):
                if isinstance(c, ast.Call) and getattr(c.func, 'id', '') in ('rest', 'show') and c.args and isinstance(c.args[0], ast.Constant): scene = c.args[0].value
    return '\n'.join('\n'.join(([f'rest({a!r})'] if a else []) + r) for a, r in all[k - 1::n])
