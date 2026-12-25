"""Splits a check file into parts that run at the same time. Checks up to the next rest() belong together, everything else is independent."""
import ast


def part(src, k, n=None):
    """The k-th of n parts (k starts at 1), as code. In place of k and n also as text: 2/5, or d:2/5 for only the checks of group d. A made-up screen that an earlier check chose is set again first."""
    only, _, k = str(k).rpartition(':'); k, n = map(int, k.split('/')) if n is None else (int(k), n)
    tree, blocks = ast.parse(src), []
    text = ast.unparse
    for g in tree.body:
        if not (isinstance(g, ast.If) and isinstance(g.test, ast.Compare) and text(g.test.comparators[0]) == 'group') or only and g.test.left.value not in only: continue
        scene = 'youtube' if "show('youtube')" in src else None; run, start = [], scene     # every group begins with this screen
        for s in g.body:
            run.append(text(s))
            for c in ast.walk(s):
                if isinstance(c, ast.Call) and getattr(c.func, 'id', '') in ('rest', 'show') and c.args and isinstance(c.args[0], ast.Constant): scene = c.args[0].value
            if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and getattr(s.value.func, 'id', '') == 'rest': blocks.append((start, run)); run, start = [], scene
        if run: blocks.append((start, run))
    return '\n'.join('\n'.join(([f'rest({a!r})'] if a else []) + r) for a, r in blocks[k - 1::n])
