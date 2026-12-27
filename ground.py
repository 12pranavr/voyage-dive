"""Where the screen is empty, and how light it is there: read out of the picture on this Mac. The page needs it so that words and cards find a free place, and Claude so that it draws where there is room."""
import re


def ground(file, area, k):
    """Two numbers for every small square of the screen: how light it is, and how much is in it."""
    try:
        import numpy as np
        from PIL import Image
        with Image.open(file) as i: g = np.asarray(i.convert('L'), dtype=np.int16)
        c = max(4, round(16 * k)); h, w = g.shape[0] // c, g.shape[1] // c
        if h < 4 or w < 4: return None
        b = g[:h * c, :w * c].reshape(h, c, w, c); lo, hi, mean = b.min((1, 3)), b.max((1, 3)), b.mean((1, 3))
    except (OSError, ValueError, TypeError, AttributeError, ImportError): return None
    flat = lambda a: ''.join('%x' % n for n in a.clip(0, 15).astype(int).ravel()); return {'a': 'ground', 'at': [area[0], area[1]], 'c': c / k, 'n': [h, w], 'lum': flat(mean // 16), 'full': flat((hi - lo) // 14)}


def places(g, most=3, taken=()):
    """The largest empty places of the screen, in points: [x, y, w, h], the largest first. taken: places that do not count as empty, such as the sign."""
    if not g: return []
    (h, w), c, (x0, y0) = g['n'], g['c'], g['at']; free = [[int(g['full'][j * w + i], 16) < 3 and y0 + j * c >= y0 + 40 for i in range(w)] for j in range(h)]
    for x, y, a, b in taken:
        for j in range(max(0, int((y - y0) // c)), min(h, int((y + b - y0) // c) + 1)):
            for i in range(max(0, int((x - x0) // c)), min(w, int((x + a - x0) // c) + 1)): free[j][i] = False
    out = []
    while len(out) < most:
        best, up = (0, None), [0] * (w + 1)
        for j in range(h):
            stack = []
            for i in range(w + 1):
                up[i] = up[i] + 1 if i < w and free[j][i] else 0; start = i
                while stack and stack[-1][1] > up[i]:
                    s, tall = stack.pop(); size = min(i - s, 3 * tall) * min(tall, 3 * (i - s))     # a long thin strip is no room for a drawing
                    if size > best[0]: best = size, (s, j - tall + 1, i - s, tall)
                    start = s
                if up[i] and (not stack or stack[-1][1] < up[i]): stack.append((start, up[i]))
        if not best[1] or best[1][2] * c < 220 or best[1][3] * c < 120: break
        s, t, a, b = best[1]; out.append([round(x0 + s * c), round(y0 + t * c), round(a * c), round(b * c)])
        for j in range(t, t + b): free[j][s:s + a] = [False] * a
    return out
