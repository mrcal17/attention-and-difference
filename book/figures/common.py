"""Helpers shared by the figure modules."""
import math
import os
import sys

import numpy as np
import skia

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ink.ink import *  # noqa: E402,F401,F403
from ink.ink import FONTS, Sheet  # noqa: E402


class panel:
    """Draw into a sub-rectangle: with panel(sh, x, y, s): ... (s = scale)."""

    def __init__(self, sh, x, y, s=1.0):
        self.sh, self.x, self.y, self.s = sh, x, y, s

    def __enter__(self):
        self.sh.c.save()
        self.sh.c.translate(self.x, self.y)
        self.sh.c.scale(self.s, self.s)
        return self.sh

    def __exit__(self, *a):
        self.sh.c.restore()


def glyph_points(text, size=400, spacing=6.0, font="Gaegu-Bold.ttf", track=0.05):
    """Points sampled along the outlines of text, centred on (0, 0)."""
    tf = skia.Typeface.MakeFromFile(os.path.join(FONTS, font))
    f = skia.Font(tf, size)
    glyphs = f.textToGlyphs(text)
    widths = f.getWidths(glyphs)
    pts = []
    pen = 0.0
    for g, w in zip(glyphs, widths):
        p = f.getPath(g)
        if p is not None:
            p.offset(pen, 0)
            pm = skia.PathMeasure(p, False, 1.0)
            while True:
                L = pm.getLength()
                n = max(2, int(L / spacing))
                for k in range(n):
                    r = pm.getPosTan(k * L / n)
                    pos = r[0] if isinstance(r, tuple) else r
                    pts.append((pos.x(), pos.y()))
                if not pm.nextContour():
                    break
        pen += w + track * size
    P = np.array(pts)
    P -= (P.min(0) + P.max(0)) / 2
    return P


def kde(xs, grid, bw):
    xs = np.asarray(xs)[:, None]
    return np.exp(-0.5 * ((grid[None, :] - xs) / bw) ** 2).sum(0) / (len(xs) * bw * math.sqrt(2 * math.pi))


def phase(t, a, b):
    """0..1 progress of t through the window [a, b]."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return min(1.0, max(0.0, (t - a) / (b - a)))


def bolt_points(rng, x0, y0, x1, y1, rough=0.16, levels=6):
    pts = [np.array([x0, y0], float), np.array([x1, y1], float)]
    for _ in range(levels):
        new = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            m = (a + b) / 2
            v = b - a
            n = np.array([-v[1], v[0]]) / (np.linalg.norm(v) + 1e-9)
            m = m + n * rng.normal(0, np.linalg.norm(v) * rough)
            new += [m, b]
        pts = new
    return np.array(pts)
