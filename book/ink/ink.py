"""
ink: a small pen-and-paper drawing engine built on Skia.

It imitates the materials of the A&D drawings: a black fine-liner, a blue
fine-liner, a red pen, lime marker with visible streaks, and a tan coloured
pencil with paper grain. Every stroke is displaced by its own low-frequency
wobble, so no line is ever drawn twice in the same way. In animation the
wobble is re-seeded every few frames ("boil"), which keeps the line alive in
the manner of hand-drawn film.

Coordinates are figure units. The default sheet is 1536 x 1024, the size of
the A&D drawings, so line weights match theirs.
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass

import numpy as np
import skia
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")

# --- palette, sampled from the drawings --------------------------------------
PAPER = (254, 254, 254)
INK = (17, 17, 17)
BLUE = (21, 109, 216)
RED = (204, 28, 30)
GREEN = (196, 244, 58)
GREEN_DK = (52, 122, 40)
TAN = (232, 206, 178)
BROWN = (150, 120, 100)
GREY = (150, 150, 150)


def col(rgb, a=1.0):
    return skia.Color4f(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a)


def mix(c1, c2, t):
    return tuple(int(round(c1[i] * (1 - t) + c2[i] * t)) for i in range(3))


# --- geometry helpers --------------------------------------------------------
def as_pts(pts):
    return np.asarray(pts, dtype=float).reshape(-1, 2)


def catmull(pts, n=16, closed=False, alpha=0.5):
    """Centripetal Catmull-Rom spline through pts."""
    P = as_pts(pts)
    if len(P) < 2:
        return P
    if closed:
        P = np.vstack([P[-1], P, P[0], P[1]])
    else:
        P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]

        def tj(ti, a, b):
            return ti + max(np.linalg.norm(b - a), 1e-6) ** alpha

        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        ts = np.linspace(t1, t2, n, endpoint=False)[:, None]
        a1 = (t1 - ts) / (t1 - t0) * p0 + (ts - t0) / (t1 - t0) * p1
        a2 = (t2 - ts) / (t2 - t1) * p1 + (ts - t1) / (t2 - t1) * p2
        a3 = (t3 - ts) / (t3 - t2) * p2 + (ts - t2) / (t3 - t2) * p3
        b1 = (t2 - ts) / (t2 - t0) * a1 + (ts - t0) / (t2 - t0) * a2
        b2 = (t3 - ts) / (t3 - t1) * a2 + (ts - t1) / (t3 - t1) * a3
        c = (t2 - ts) / (t2 - t1) * b1 + (ts - t1) / (t2 - t1) * b2
        out.append(c)
    out.append(P[-2][None, :])
    return np.vstack(out)


def resample(P, step=2.0):
    P = as_pts(P)
    if len(P) < 2:
        return P, np.zeros(len(P))
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    L = s[-1]
    if L < 1e-6:
        return P[:1], np.zeros(1)
    n = max(2, int(math.ceil(L / step)) + 1)
    ss = np.linspace(0, L, n)
    x = np.interp(ss, s, P[:, 0])
    y = np.interp(ss, s, P[:, 1])
    return np.column_stack([x, y]), ss


def normals(P):
    T = np.gradient(P, axis=0)
    # smooth tangents a little so offsets do not kink
    if len(T) > 5:
        T = ndimage.uniform_filter1d(T, 5, axis=0, mode="nearest")
    n = np.linalg.norm(T, axis=1, keepdims=True)
    n[n < 1e-9] = 1
    T = T / n
    return np.column_stack([-T[:, 1], T[:, 0]]), T


def circle(cx, cy, r, n=72, a0=0.0, a1=2 * math.pi, ry=None):
    ry = r if ry is None else ry
    a = np.linspace(a0, a1, n)
    return np.column_stack([cx + r * np.cos(a), cy + ry * np.sin(a)])


def rot(P, ang, cx=0.0, cy=0.0):
    P = as_pts(P)
    c, s = math.cos(ang), math.sin(ang)
    Q = P - [cx, cy]
    return np.column_stack([c * Q[:, 0] - s * Q[:, 1], s * Q[:, 0] + c * Q[:, 1]]) + [cx, cy]


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ease(t):
    t = min(1.0, max(0.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


def partial(P, t0, t1):
    """Sub-polyline between fractions t0..t1 of arc length."""
    P = as_pts(P)
    Q, s = resample(P, 1.0)
    if len(Q) < 2:
        return Q
    L = s[-1]
    i0 = int(np.searchsorted(s, t0 * L))
    i1 = int(np.searchsorted(s, t1 * L))
    return Q[max(0, i0): max(i0 + 2, i1)]


# --- noise -------------------------------------------------------------------
def field_noise(h, w, scale, rng, octaves=3):
    """Smooth 2-D noise in [0,1] (sum of blurred random grids)."""
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        sig = max(0.5, scale / (2 ** o))
        g = rng.random((h, w))
        g = ndimage.gaussian_filter(g, sig, mode="wrap")
        g = (g - g.mean()) / (g.std() + 1e-9)
        out += amp * g
        tot += amp
        amp *= 0.5
    out /= tot
    return 1 / (1 + np.exp(-1.6 * out))


# --- the sheet ---------------------------------------------------------------
@dataclass
class Style:
    width: float = 3.0
    color: tuple = INK
    wobble: float = 1.0      # multiplier on the hand's tremor
    alpha: float = 1.0


class Sheet:
    """A sheet of paper with a canvas on it.

    rng  : structural randomness (stable across frames of one animation)
    wob  : randomness of the hand (changes with each boil step)
    """

    def __init__(self, canvas, w=1536, h=1024, seed=1, boil=0, t=0.0):
        self.c = canvas
        self.w, self.h = w, h
        self.seed = seed
        self.boil = boil
        self.t = t
        self.rng = np.random.default_rng(seed)
        self.wob = np.random.default_rng((seed * 7919 + boil * 104729) % (2 ** 32))
        self._tex_cache = {}

    # ---- paper
    def paper(self, rgb=PAPER):
        self.c.clear(col(rgb))

    # ---- core stroke
    def stroke(self, pts, width=3.0, color=INK, alpha=1.0, wobble=1.0,
               pin=False, taper=True, spline=False, closed=False, blend=None,
               jitter=None):
        P = as_pts(pts)
        if spline and len(P) > 2:
            P = catmull(P, closed=closed)
        Q, s = resample(P, 1.6)
        if len(Q) < 2:
            if len(Q) == 1:
                self.dot(Q[0, 0], Q[0, 1], width * 0.5, color, alpha)
            return
        L = s[-1]
        N, T = normals(Q)
        r = self.wob
        amp = 1.25 * wobble
        d = np.zeros(len(Q))
        for lam, a in ((r.uniform(260, 520), 1.0), (r.uniform(70, 150), 0.45),
                       (r.uniform(18, 34), 0.12)):
            d += amp * a * np.sin(2 * math.pi * s / lam + r.uniform(0, 2 * math.pi))
        if pin:
            env = np.sin(np.pi * np.clip(s / max(L, 1e-6), 0, 1)) ** 0.6
            d *= env
        Q = Q + N * d[:, None]
        if jitter is not None:
            Q = Q + jitter
        # width profile
        wv = width * (1 + 0.10 * np.sin(2 * math.pi * s / r.uniform(90, 200) + r.uniform(0, 6.3)))
        if taper and L > 8:
            head = np.clip(s / 7.0, 0, 1)
            tail = np.clip((L - s) / 14.0, 0, 1)
            wv = wv * (0.82 + 0.18 * head) * (0.55 + 0.45 * np.sqrt(tail))
        N, _ = normals(Q)
        left = Q + N * (wv[:, None] / 2)
        right = Q - N * (wv[:, None] / 2)
        poly = np.vstack([left, right[::-1]])
        path = skia.Path()
        path.setFillType(skia.PathFillType.kWinding)
        path.moveTo(*poly[0])
        for x, y in poly[1:]:
            path.lineTo(x, y)
        path.close()
        # round caps
        path.addCircle(Q[0, 0], Q[0, 1], wv[0] / 2 * 1.08)
        path.addCircle(Q[-1, 0], Q[-1, 1], wv[-1] / 2)
        paint = skia.Paint(AntiAlias=True, Color4f=col(color, alpha))
        if blend == "multiply":
            paint.setBlendMode(skia.BlendMode.kMultiply)
        self.c.drawPath(path, paint)
        return Q

    def line(self, x0, y0, x1, y1, **kw):
        return self.stroke([(x0, y0), (x1, y1)], **kw)

    def curve(self, pts, **kw):
        kw.setdefault("spline", True)
        return self.stroke(pts, **kw)

    def loop(self, cx, cy, r, ry=None, overshoot=0.06, a0=None, **kw):
        """A hand-drawn closed loop that overshoots its start slightly."""
        a0 = self.wob.uniform(0, 2 * math.pi) if a0 is None else a0
        ry = r if ry is None else ry
        a = np.linspace(a0, a0 + 2 * math.pi * (1 + overshoot), 140)
        drift = 1 + 0.012 * np.linspace(-1, 1, len(a)) * self.wob.choice([-1, 1])
        P = np.column_stack([cx + r * drift * np.cos(a), cy + ry * drift * np.sin(a)])
        return self.stroke(P, **kw)

    def arrow(self, pts, head=16, spread=26, width=3.0, color=BLUE, both=False, spline=True, **kw):
        P = as_pts(pts)
        if spline and len(P) > 2:
            P = catmull(P)
        Q = self.stroke(P, width=width, color=color, spline=False, **kw)
        if Q is None:
            return
        self._head(Q, head, spread, width, color, kw.get("alpha", 1.0))
        if both:
            self._head(Q[::-1], head, spread, width, color, kw.get("alpha", 1.0))
        return Q

    def _head(self, Q, head, spread, width, color, alpha):
        end = Q[-1]
        k = min(len(Q) - 1, 8)
        v = Q[-1] - Q[-1 - k]
        n = np.linalg.norm(v)
        if n < 1e-6:
            return
        v = v / n
        for sgn in (-1, 1):
            ang = math.radians(spread) * sgn + self.wob.normal(0, 0.05)
            c, s = math.cos(ang), math.sin(ang)
            back = -np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])
            tip = end + back * head * (1 + self.wob.normal(0, 0.06))
            self.stroke([end, tip], width=width * 0.9, color=color, alpha=alpha, taper=True)

    def dashed(self, pts, dash=16, gap=12, spline=True, **kw):
        P = as_pts(pts)
        if spline and len(P) > 2:
            P = catmull(P)
        Q, s = resample(P, 1.0)
        L = s[-1]
        pos = self.wob.uniform(0, gap)
        while pos < L:
            a, b = pos, min(L, pos + dash * self.wob.uniform(0.85, 1.15))
            i0, i1 = int(np.searchsorted(s, a)), int(np.searchsorted(s, b))
            if i1 - i0 >= 2:
                self.stroke(Q[i0:i1], **kw)
            pos = b + gap * self.wob.uniform(0.8, 1.2)

    def dot(self, x, y, r=3.0, color=INK, alpha=1.0):
        n = 14
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        rr = r * (1 + 0.12 * self.wob.standard_normal(n))
        P = np.column_stack([x + rr * np.cos(a), y + rr * np.sin(a)])
        path = skia.Path()
        path.addPoly([skia.Point(*p) for p in catmull(P, n=4, closed=True)], True)
        self.c.drawPath(path, skia.Paint(AntiAlias=True, Color4f=col(color, alpha)))

    def fill(self, pts, color, alpha=1.0, spline=True, blend=None):
        P = as_pts(pts)
        if spline and len(P) > 2:
            P = catmull(P, closed=True)
        path = skia.Path()
        path.addPoly([skia.Point(*p) for p in P], True)
        paint = skia.Paint(AntiAlias=True, Color4f=col(color, alpha))
        if blend == "multiply":
            paint.setBlendMode(skia.BlendMode.kMultiply)
        self.c.drawPath(path, paint)
        return path

    # ---- marker: flat colour with visible streaks
    def marker(self, pts, color=GREEN, alpha=0.95, angle=-0.35, streak=None,
               outline=INK, outline_width=3.0, spline=True):
        P = as_pts(pts)
        if spline and len(P) > 2:
            P = catmull(P, closed=True)
        path = skia.Path()
        path.addPoly([skia.Point(*p) for p in P], True)
        self.c.save()
        self.c.clipPath(path, doAntiAlias=True)
        self.c.drawPath(path, skia.Paint(AntiAlias=True, Color4f=col(color, alpha)))
        # streaks
        streak = streak or mix(color, (60, 90, 20), 0.35)
        x0, y0 = P.min(0)
        x1, y1 = P.max(0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        R = max(x1 - x0, y1 - y0)
        span = np.arange(-R, R, 13)
        for off in span:
            if self.wob.random() < 0.55:
                continue
            a = np.array([cx - R, cy + off])
            b = np.array([cx + R, cy + off])
            seg = rot([a, b], angle, cx, cy)
            self.stroke(seg, width=self.wob.uniform(6, 14), color=streak,
                        alpha=self.wob.uniform(0.05, 0.13), wobble=2.0, taper=False,
                        blend="multiply")
        self.c.restore()
        if outline is not None:
            self.stroke(np.vstack([P, P[:3]]), width=outline_width, color=outline, taper=False)
        return path

    # ---- coloured pencil: raster texture with grain
    def pencil(self, mask, color=TAN, density=0.75, angle=0.6, res=1.0, key=None,
               x0=0, y0=0, grain=0.55):
        """mask: float array (h, w) in [0,1] covering the region from (x0, y0)
        at `res` figure units per pixel."""
        h, w = mask.shape
        ck = (key, self.boil // 3) if key else None
        img = self._tex_cache.get(ck) if ck else None
        if img is None:
            r = np.random.default_rng(abs(hash((self.seed, key, self.boil // 3))) % (2 ** 32))
            # directional strokes: anisotropic blur of noise in a rotated frame
            big = r.random((h + 40, w + 40))
            streak = ndimage.gaussian_filter(big, (0.8, 3.2))
            streak = ndimage.rotate(streak, math.degrees(angle), reshape=False, mode="wrap")[20:20 + h, 20:20 + w]
            streak = (streak - streak.mean()) / (streak.std() + 1e-9)
            tooth = ndimage.gaussian_filter(r.random((h, w)), 0.6)
            tooth = (tooth - tooth.mean()) / (tooth.std() + 1e-9)
            a = mask * density * np.clip(0.50 + 0.22 * streak + grain * 0.45 * tooth, 0, 1)
            a = np.clip(a, 0, 1)
            arr = np.zeros((h, w, 4), dtype=np.uint8)
            arr[..., 0], arr[..., 1], arr[..., 2] = color
            arr[..., 3] = (a * 255).astype(np.uint8)
            img = skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType,
                                       alphaType=skia.AlphaType.kUnpremul_AlphaType)
            if ck:
                self._tex_cache[ck] = img
        paint = skia.Paint(AntiAlias=True)
        paint.setBlendMode(skia.BlendMode.kMultiply)
        self.c.drawImageRect(img, skia.Rect(x0, y0, x0 + w * res, y0 + h * res),
                             skia.SamplingOptions(skia.FilterMode.kLinear), paint)

    def cloud_mask(self, w, h, blobs, soft=40, rough=0.35, res=2.0, rng=None):
        """A soft cloud mask built from ellipses (cx, cy, rx, ry) in figure units."""
        rng = rng or self.rng
        H, W = int(h / res), int(w / res)
        yy, xx = np.mgrid[0:H, 0:W] * res
        m = np.zeros((H, W))
        for (cx, cy, rx, ry) in blobs:
            d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
            m = np.maximum(m, np.clip(1.25 - d, 0, 1))
        n = field_noise(H, W, 18 / res * 2, rng)
        m = np.clip(m * (1 - rough) + rough * (n - 0.35) * m * 2.2, 0, 1)
        m = ndimage.gaussian_filter(m, soft / res / 6)
        return np.clip(m * 1.4, 0, 1)

    def pencil_line(self, pts, width=2.0, color=BROWN, alpha=0.75, **kw):
        """A graphite/coloured-pencil line: lighter, broken, grainy."""
        P = as_pts(pts)
        if kw.pop("spline", True) and len(P) > 2:
            P = catmull(P)
        Q, s = resample(P, 1.0)
        L = s[-1]
        pos = 0.0
        while pos < L:
            b = min(L, pos + self.wob.uniform(30, 120))
            i0, i1 = int(np.searchsorted(s, pos)), int(np.searchsorted(s, b))
            if i1 - i0 >= 2:
                self.stroke(Q[i0:i1], width=width * self.wob.uniform(0.7, 1.1), color=color,
                            alpha=alpha * self.wob.uniform(0.55, 1.0), wobble=0.6,
                            taper=False, blend="multiply", **kw)
            if b >= L:
                break
            pos = b - self.wob.uniform(0, 6)

    # ---- hand lettering
    _typefaces = {}

    def _tf(self, name):
        if name not in Sheet._typefaces:
            Sheet._typefaces[name] = skia.Typeface.MakeFromFile(os.path.join(FONTS, name))
        return Sheet._typefaces[name]

    def write(self, text, x, y, size=34, color=INK, anchor="left", angle=0.0,
              track=0.07, font="Gaegu-Regular.ttf", alpha=1.0, jitter=1.0, weight=0.0):
        """Hand lettering with per-glyph jitter. (x, y) is the baseline."""
        tf = self._tf(font)
        f = skia.Font(tf, size)
        glyphs = f.textToGlyphs(text)
        widths = f.getWidths(glyphs)
        adv = [wd + track * size for wd in widths]
        total = sum(adv) - track * size
        ox = {"left": 0, "center": -total / 2, "right": -total}[anchor]
        paint = skia.Paint(AntiAlias=True, Color4f=col(color, alpha))
        if weight > 0:
            paint.setStyle(skia.Paint.kStrokeAndFill_Style)
            paint.setStrokeWidth(weight)
        self.c.save()
        self.c.translate(x, y)
        self.c.rotate(math.degrees(angle))
        pen = ox
        for g, a in zip(glyphs, adv):
            p = f.getPath(g)
            if p is not None:
                self.c.save()
                dy = self.wob.normal(0, 0.035 * size) * jitter
                self.c.translate(pen, dy)
                self.c.rotate(self.wob.normal(0, 2.2) * jitter)
                s = 1 + self.wob.normal(0, 0.03) * jitter
                self.c.scale(s, s)
                self.c.drawPath(p, paint)
                self.c.restore()
            pen += a
        self.c.restore()
        return total

    def text_width(self, text, size=34, track=0.07, font="Gaegu-Regular.ttf"):
        f = skia.Font(self._tf(font), size)
        w = f.getWidths(f.textToGlyphs(text))
        return sum(w) + track * size * (len(w) - 1)

    def caption(self, text, size=30):
        """The bottom-right caption in the manner of the A&D drawings.
        A long dash in the text is drawn with the pen (the hand font has none)."""
        x, y = self.w - 50, self.h - 46
        parts = text.split("—")
        if len(parts) == 1:
            self.write(text, x, y, size=size, anchor="right", track=0.12)
            return
        a, b = parts[0].rstrip(), parts[1].lstrip()
        wb = self.text_width(b, size, track=0.12)
        self.write(b, x, y, size=size, anchor="right", track=0.12)
        dx1 = x - wb - size * 0.45
        dx0 = dx1 - size * 0.85
        self.stroke([(dx0, y - size * 0.28), (dx1, y - size * 0.29)], width=size * 0.07, taper=False)
        self.write(a, dx0 - size * 0.45, y, size=size, anchor="right", track=0.12)

    def serif(self, text, x, y, size=30, color=INK, anchor="left", italic=False, alpha=1.0):
        """Set type (EB Garamond) for formulas and quotations inside figures."""
        name = "EBGaramond-Italic.ttf" if italic else "EBGaramond-Regular.ttf"
        return self.write(text, x, y, size=size, color=color, anchor=anchor, track=0.0,
                          font=name, jitter=0.0, alpha=alpha)

    # ---- the little person from the drawings
    def person(self, x, ground, h=150, left=None, right=None, width=3.0, color=INK,
               lean=0.0, arm=None, alpha=1.0, head=1.0, dashed=False):
        """An outline figure that grows out of the ground line, as in the drawings.
        left/right: x where the ground line starts/ends (None for no ground)."""
        u = h
        body = [
            (-0.135, 0.0), (-0.125, -0.06), (-0.12, -0.25), (-0.125, -0.45), (-0.11, -0.55),
            (-0.07, -0.60), (-0.055, -0.635),
            (-0.075 * head, -0.68), (-0.095 * head, -0.76), (-0.08 * head, -0.85),
            (0.0, -0.90 - 0.02 * (head - 1)),
            (0.08 * head, -0.85), (0.095 * head, -0.76), (0.075 * head, -0.68),
            (0.055, -0.635), (0.07, -0.60), (0.11, -0.55), (0.125, -0.45), (0.12, -0.25),
            (0.125, -0.06), (0.135, 0.0),
        ]
        B = np.array([(x + bx * u + lean * (-by) * u * 0.25, ground + by * u) for bx, by in body])
        pts = []
        if left is not None:
            pts += [(left, ground), (lerp(left, B[0, 0], 0.7), ground + 0.5)]
        pts += [tuple(p) for p in B]
        if right is not None:
            pts += [(lerp(B[-1, 0], right, 0.3), ground + 0.5), (right, ground)]
        if dashed:
            self.dashed(pts, dash=14, gap=10, width=width, color=color, alpha=alpha)
        else:
            self.curve(pts, width=width, color=color, alpha=alpha)
        return B

    def ground(self, x0, x1, y, **kw):
        kw.setdefault("width", 3.0)
        n = max(3, int((x1 - x0) / 120))
        xs = np.linspace(x0, x1, n)
        ys = y + self.rng.normal(0, 0.6, n)
        return self.curve(np.column_stack([xs, ys]), **kw)


# --- rendering ---------------------------------------------------------------
def render_png(draw, path, w=1536, h=1024, px=1536, seed=1, t=0.0, boil=0, paper=PAPER, **kw):
    scale = px / w
    surf = skia.Surface(int(round(w * scale)), int(round(h * scale)))
    with surf as canvas:
        canvas.scale(scale, scale)
        sh = Sheet(canvas, w, h, seed=seed, boil=boil, t=t)
        if paper is not None:
            sh.paper(paper)
        draw(sh, t, **kw)
    img = surf.makeImageSnapshot()
    img.save(path, skia.kPNG)
    return path


def render_array(draw, w=1536, h=1024, px=1536, seed=1, t=0.0, boil=0, paper=PAPER, cache=None, **kw):
    scale = px / w
    surf = skia.Surface(int(round(w * scale)), int(round(h * scale)))
    with surf as canvas:
        canvas.scale(scale, scale)
        sh = Sheet(canvas, w, h, seed=seed, boil=boil, t=t)
        if cache is not None:
            sh._tex_cache = cache
        if paper is not None:
            sh.paper(paper)
        draw(sh, t, **kw)
    return surf.makeImageSnapshot().toarray()


def render_pdf(draw, path, w=1536, h=1024, width_mm=140, seed=1, t=0.0, boil=0, paper=None, **kw):
    pts_w = width_mm / 25.4 * 72
    scale = pts_w / w
    stream = skia.FILEWStream(path)
    doc = skia.PDF.MakeDocument(stream)
    canvas = doc.beginPage(w * scale, h * scale)
    canvas.scale(scale, scale)
    sh = Sheet(canvas, w, h, seed=seed, boil=boil, t=t)
    if paper is not None:
        sh.paper(paper)
    draw(sh, t, **kw)
    doc.endPage()
    doc.close()
    stream.flush()
    del stream
    return path
