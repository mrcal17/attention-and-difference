"""Chapter 5, the Conclusion, and the afterword."""
from scipy import ndimage

from .common import *  # noqa: F403


# ------------------------------------------------------------------ chapter 5
def _profile(n, rng):
    x = np.linspace(0, 1, n)
    u = np.where(x < 0.45, 1.0, 0.12)
    for c, h in ((0.75, 0.9), (0.88, 0.6), (0.2, -0.5)):
        u += h * np.exp(-((x - c) / 0.03) ** 2)
    return np.clip(u, 0, 1)


def _fold(sh, cx, cy, s=1.0, alpha=1.0, turns=3.6, spin=0.0):
    """A hand spiral: the difference wound into itself."""
    a = np.linspace(0, 2 * math.pi * turns, 400)
    r = s * (6 + 92 * (a / a[-1]) ** 1.15)
    P = np.column_stack([cx + r * np.cos(a + 0.4 + spin), cy + 0.92 * r * np.sin(a + 0.4 + spin)])
    sh.stroke(P, width=2.6, color=BLUE, alpha=alpha, spline=False)


def cancellation(sh, t, still=True):
    rng = np.random.default_rng(sh.seed + 61)
    W, H = 900, 110
    x0 = 90
    n = W // 2
    base = _profile(n, rng)
    taus = [0, 0.06, 0.25, 1.0] if still else [phase(t, 0.08, 0.92) ** 2.4]
    rows = [250, 430, 610, 790] if still else [470]
    labels = ["a difference of intensity", "", "", "explicated: equal, extended, grey"]
    for i, (tau, y0) in enumerate(zip(taus, rows)):
        h = H if still else 300
        sig = 0.5 + tau * 160
        prof = ndimage.gaussian_filter1d(base, sig, mode="nearest")
        prof = prof * (1 - tau) + base.mean() * tau
        m = np.tile(prof, (h // 2, 1))
        sh.pencil(m, TAN, density=1.0, res=2.0, key=f"strip{tau:.3f}{h}", x0=x0, y0=y0 - h / 2)
        sh.pencil(m ** 2, BROWN, density=0.35, res=2.0, key=f"stripb{tau:.3f}{h}", x0=x0, y0=y0 - h / 2)
        sh.pencil_line([(x0, y0 - h / 2), (x0 + W, y0 - h / 2), (x0 + W, y0 + h / 2), (x0, y0 + h / 2),
                        (x0, y0 - h / 2)], width=1.8, spline=False, alpha=0.6)
        if still and labels[i]:
            sh.write(labels[i], x0, y0 - h / 2 - 16, size=26, color=BROWN)
        if still and 0 < i < 3:
            sh.arrow([(x0 + W / 2, y0 - h / 2 - 62), (x0 + W / 2, y0 - h / 2 - 8)], color=GREY, width=2.0,
                     head=10, spline=False)
        _fold(sh, 1240, y0, s=0.62 if still else 1.9, spin=0.0 if still else -2 * math.pi * t)
    sh.write("explicated in extension, it cancels itself", x0, 120 if still else 220, size=30, color=BROWN)
    sh.write("implicated in itself, it stays", 1430, 120 if still else 220, size=30, color=BLUE,
             anchor="right")
    sh.caption("ch.5 — the illusion of good sense")


def _egg_contour(m, cx, cy, R=150, n=260):
    m = min(1.0, max(0.0, m))
    D = R * (0.25 * smooth(m / 0.33) + 1.2 * smooth((m - 0.33) / 0.67))
    wx = R * lerp(1.2, 0.42, smooth((m - 0.2) / 0.8))
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, n, endpoint=False)
    x = R * np.cos(a)
    y = R * np.sin(a)
    lower = y > 0
    push = D * np.exp(-(x / wx) ** 2) * np.clip(y / R, 0, 1) ** 0.6
    y = np.where(lower, y - push, y)
    # flatten the vegetal plate a little before folding
    y = np.where(lower, y - 0.15 * R * smooth(m / 0.3) * np.clip(y / R, 0, 1) ** 3, y)
    return np.column_stack([cx + x, cy + y])


def _cells_path(P, Q, idx, keep):
    path = skia.Path()
    for j in range(len(idx) - 1):
        if not keep[j]:
            continue
        a, b = idx[j], idx[j + 1]
        poly = np.vstack([P[a:b + 1], Q[a:b + 1][::-1]])
        path.addPoly([skia.Point(*p) for p in poly], True)
    return path


def _egg(sh, m, cx, cy, R=150, label=None, arrows=False):
    n = 480
    P = _egg_contour(m, cx, cy, R, n=n)
    ang = np.linspace(-math.pi / 2, 1.5 * math.pi, n, endpoint=False)
    yolk = np.clip(np.sin(ang), 0, 1) ** 1.3
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    N = np.column_stack([-T[:, 1], T[:, 0]]) / (np.linalg.norm(T, axis=1)[:, None] + 1e-9)
    if np.mean(((P.mean(0) - P) * N).sum(1)) < 0:
        N = -N
    Q = P + N * 0.2 * R
    Pc, Qc = np.vstack([P, P[:1]]), np.vstack([Q, Q[:1]])
    ncell = 40
    idx = np.linspace(0, n, ncell + 1).astype(int)
    fy = np.array([yolk[idx[j]:idx[j + 1]].mean() for j in range(ncell)])
    box = (cx - 1.4 * R, cy - 1.4 * R)
    ones = np.ones((int(1.4 * R), int(1.4 * R)))
    for lvl, thr in enumerate((0.12, 0.5, 0.85)):
        sh.c.save()
        sh.c.clipPath(_cells_path(Pc, Qc, idx, fy > thr), doAntiAlias=True)
        sh.pencil(ones, TAN, density=0.6, res=2.0, key=f"yolk{lvl}{int(R)}", x0=box[0], y0=box[1])
        sh.c.restore()
    sh.stroke(Pc, width=2.8, taper=False, spline=False)
    sh.stroke(Qc, width=2.2, taper=False, spline=False)
    for j in range(ncell):
        i = idx[j]
        sh.stroke([P[i], Q[i]], width=1.6, color=INK, spline=False)
    if arrows and m > 0.4:
        lift = R * 1.2 * smooth((m - 0.33) / 0.67)
        sh.arrow([(cx, cy + R * 1.4), (cx, cy + R * 1.05 - 0.55 * lift)], color=BLUE, width=2.6,
                 spline=False)
        for sgn in (-1, 1):
            sh.arrow([(cx + sgn * R * 1.25, cy - R * 0.3), (cx + sgn * R * 1.32, cy + R * 0.35),
                      (cx + sgn * R * 0.85, cy + R * 0.98)], color=BLUE, width=2.4)
    if label:
        sh.write(label, cx, cy + R + 100, size=28, anchor="center")


def egg(sh, t, still=True):
    if still:
        stages = [(0.0, 210, "blastula"), (0.3, 570, "the plate flattens"),
                  (0.66, 930, "invagination"), (1.0, 1300, "gastrula")]
        for m, cx, lab in stages:
            _egg(sh, m, cx, 470, R=135, label=lab, arrows=m >= 0.66)
        sh.write("forced movements, which only an embryo could survive", 768, 160, size=30, anchor="center",
                 color=BLUE)
    else:
        m = ease(phase(t, 0.05, 0.85))
        _egg(sh, m, 768, 470, R=240, arrows=True)
    sh.caption("ch.4 — the entire world is an egg")


# ------------------------------------------------------------------ conclusion
def _person_shape(n=160):
    body = [(-0.135, 0.0), (-0.125, -0.25), (-0.125, -0.45), (-0.11, -0.55), (-0.06, -0.61),
            (-0.075, -0.68), (-0.095, -0.76), (-0.08, -0.85), (0.0, -0.90), (0.08, -0.85),
            (0.095, -0.76), (0.075, -0.68), (0.06, -0.61), (0.11, -0.55), (0.125, -0.45),
            (0.125, -0.25), (0.135, 0.0), (0.0, 0.02)]
    P = catmull(np.array(body), n=12, closed=True)
    Q, _ = resample(np.vstack([P, P[:1]]), 0.005)
    idx = np.linspace(0, len(Q) - 1, n).astype(int)
    return Q[idx]


def _smooth_closed(P, k=0.35, it=3):
    for _ in range(it):
        P = P + k * (0.5 * (np.roll(P, 1, 0) + np.roll(P, -1, 0)) - P)
    return P


def copy_of_copy(sh, t, still=True):
    show = 7 if still else int(1 + 6.999 * phase(t, 0.05, 0.85))
    rng = np.random.default_rng(sh.seed + 71)
    base = _person_shape()
    H = 230
    xs = [140 + k * 205 for k in range(7)]
    # the copy of the copy, each smoothed towards the average
    P = base.copy()
    for k in range(show):
        Q = P * H + [xs[k], 430]
        sh.stroke(np.vstack([Q, Q[:2]]), width=2.8, taper=False, color=INK if k < 6 else RED)
        noise = rng.normal(0, 0.004, P.shape)
        y0, y1 = P[:, 1].min(), P[:, 1].max()
        P = _smooth_closed(P + noise, 0.5, 26 + 22 * k)
        c = P.mean(0)
        sy = (y1 - y0) / (P[:, 1].max() - P[:, 1].min())
        P = c + (P - c) * [min(sy, 1.25) * 0.97, sy]
    # repetition pushed until it changes nature
    P = base.copy()
    fills = [GREEN, RED, BLUE, GREEN, (240, 200, 60), RED, BLUE]
    amp = 0.0
    for k in range(show):
        Q = P * H + [xs[k], 830]
        off = np.array([k * 7.0, -k * 4.0])
        sh.fill(Q + off, fills[k], alpha=0.85, spline=False)
        sh.stroke(np.vstack([Q, Q[:2]]), width=2.8, taper=False)
        if k >= 4:
            sh.stroke(np.vstack([Q, Q[:2]]) + [k * 3, k * 2], width=1.6, taper=False, alpha=0.6)
        amp += 0.012
        a = np.linspace(0, 2 * math.pi, len(P), endpoint=False)
        disp = np.column_stack([np.cos(a * 3 + rng.uniform(0, 6)), np.sin(a * 2 + rng.uniform(0, 6))])
        P = P + amp * disp * rng.uniform(0.5, 1.5) + rng.normal(0, 0.004, P.shape)
    sh.write("the copy of the copy, each traced from the last", 90, 130, size=30, color=RED)
    sh.write("the copy of the copy, pushed until it turns into a simulacrum", 90, 535, size=30, color=BLUE)
    sh.caption("conclusion — the copy of the copy")


def _drop(cx, cy, r, tilt=0.0, n=60):
    a = np.linspace(0, 2 * math.pi, n)
    x = r * np.sin(a) * np.sin(a / 2)
    y = -r * 1.25 * np.cos(a)
    return rot(np.column_stack([x, y]), tilt) + [cx, cy]


def clamour(sh, t, still=True):
    rng = np.random.default_rng(sh.seed + 81)
    xs = np.linspace(60, 1480, 300)
    sea = 690 + 10 * np.sin(xs / 120 + 2 * math.pi * t) + 6 * np.sin(xs / 47 - 4 * math.pi * t)
    sh.stroke(np.column_stack([xs, sea]), width=3.4, color=BLUE, wobble=0.4)
    sh.stroke(np.column_stack([xs, sea + 46]), width=1.6, color=BLUE, alpha=0.4)
    N = 34
    for i in range(N):
        x = rng.uniform(110, 1430)
        r = rng.uniform(8, 26)
        ph = rng.uniform(0, 1)
        kind = rng.integers(0, 6)
        tilt = rng.normal(0, 0.15)
        surface = 690 + 10 * math.sin(x / 120 + 2 * math.pi * t)
        if still:
            y = rng.uniform(150, 620)
        else:
            u = (t * 2 + ph) % 1.0
            y = lerp(60, surface + 30, u ** 1.6)
        if y < surface - r * 1.2:
            D = _drop(x, y, r, tilt)
            if kind in (0, 1):
                sh.fill(D, BLUE, alpha=0.9, spline=False)
            elif kind == 2:
                sh.fill(D, GREEN, alpha=0.95, spline=False)
            elif kind == 3:
                sh.fill(D, RED, alpha=0.85, spline=False)
            sh.stroke(D, width=2.4, taper=False, color=INK if kind != 1 else BLUE)
        else:
            rip = (y - (surface - r * 1.2)) / 60.0
            for q in range(3):
                rr = (rip * 60 + q * 14) * (1 + 0.3 * q)
                if rr > 2:
                    sh.stroke(circle(x, surface + 4, rr, ry=rr * 0.22, n=50, a0=math.pi * 1.05,
                                     a1=math.pi * 1.95), width=2.0, color=BLUE,
                              alpha=max(0.0, 1 - rip * 0.4 - q * 0.2))
    if still:
        for i in range(9):
            x = rng.uniform(150, 1400)
            for q in range(2):
                rr = 18 + q * 22
                sh.stroke(circle(x, 694, rr, ry=rr * 0.22, n=40, a0=math.pi * 1.05, a1=math.pi * 1.95),
                          width=2.0, color=BLUE, alpha=0.8 - 0.3 * q)
    sh.write("a single and same ocean for all the drops", 768, 860, size=34, anchor="center", color=BLUE)
    sh.caption("conclusion — one clamour")


# ------------------------------------------------------------------ afterword
_TOKS = ["the", "time", "is", "out", "of", "joint"]
_SCORES = np.array([
    [1.0, 0, 0, 0, 0, 0],
    [0.4, 1.6, 0, 0, 0, 0],
    [0.3, 1.4, 0.2, 0, 0, 0],
    [0.1, 0.9, 0.6, 0.8, 0, 0],
    [0.2, 0.4, 0.1, 1.7, 0.3, 0],
    [0.2, 2.0, 0.1, 1.6, 0.5, 1.0]])


def attention(sh, t, still=True):
    y = 660
    xs, x = [], 0.0
    for tk in _TOKS:
        wd = sh.text_width(tk, 44) + 46
        xs.append((x, x + wd))
        x += wd + 56
    shift = (1536 - (x - 56)) / 2
    xs = [(a + shift, b + shift) for a, b in xs]
    q = 5 if still else min(5, int(6 * phase(t, 0.0, 0.96)))
    s = _SCORES[q, :q + 1]
    w = np.exp(s) / np.exp(s).sum()
    qa, qb = xs[q]
    qx = (qa + qb) / 2
    for i, ((a, b), tk) in enumerate(zip(xs, _TOKS)):
        colr = BLUE if i == q else (INK if i < q else GREY)
        sh.stroke([(a, y - 50), (b, y - 50), (b, y + 22), (a, y + 22), (a, y - 50)], width=2.6,
                  color=colr, taper=False, spline=False)
        sh.write(tk, (a + b) / 2, y, size=44, anchor="center", color=colr)
        if i > q:
            continue
        sh.write("%.2f" % w[i], (a + b) / 2, y + 74, size=28, anchor="center", color=BLUE)
        c = (a + b) / 2
        wid = 1.4 + 15 * w[i]
        if i == q:
            r = 30
            P = circle(qx + 4, y - 50 - r * 0.9, r, n=40, a0=math.pi * 0.62, a1=math.pi * 2.38)
            sh.arrow(P, color=BLUE, width=wid, head=12 + 8 * w[i], spline=False)
            continue
        d = qx - c
        hgt = 50 + 0.36 * d
        P = catmull([(qx - 8, y - 52), (qx - 0.5 * d, y - 52 - hgt), (c + 8, y - 52)], n=30)
        sh.arrow(P, color=BLUE, width=wid, head=12 + 8 * w[i], spline=False, alpha=0.95)
    sh.write("each weight: how far an earlier word resembles this one (query against key)", 768, 870,
             size=30, color=RED, anchor="center")
    sh.write("the output: the earlier words, summed by those weights", 768, 915, size=30, color=BLUE,
             anchor="center")
    sh.caption("afterword — attention, by resemblance")


def positional(sh, t, still=True):
    periods = [70, 130, 240, 450, 840, 1560]
    x0, x1 = 150, 1400
    ys = [200 + i * 112 for i in range(len(periods))]
    xs = np.linspace(x0, x1, 600)
    for p, yb in zip(periods, ys):
        sh.stroke(np.column_stack([xs, yb - 34 * np.sin(2 * math.pi * (xs - x0) / p)]), width=2.6,
                  color=BLUE, wobble=0.3)
    cuts = [(lerp(x0, x1, 0.31), GREEN_DK), (lerp(x0, x1, 0.72), GREY)] if still else \
        [(lerp(x0, x1, 0.05 + 0.9 * t), GREEN_DK)]
    for cx, colr in cuts:
        sh.dashed([(cx, 140), (cx, ys[-1] + 60)], width=2.0, color=colr, dash=10, gap=8, spline=False)
        pts = [(cx, yb - 34 * math.sin(2 * math.pi * (cx - x0) / p)) for p, yb in zip(periods, ys)]
        sh.stroke(pts, width=2.8, color=colr, spline=False)
        for px, py in pts:
            sh.dot(px, py, 7, color=colr)
    sh.write("the same waves at every position; each position, a different cut through them", 150, 920,
             size=30)
    sh.caption("afterword — position, as repetition")


_DR = ["identity", "opposition", "analogy", "resemblance"]


def _clamp(sh, cx, yl, tight, label, sub, s=1.25):
    """A small C-clamp after the drawing of the four shackles: the jaws close on the line at yl."""
    def S(pts):
        return [(cx + s * px, yl + s * py) for px, py in pts]
    frame = S([(20, -55), (-28, -55), (-40, -43), (-40, 28), (-28, 40), (20, 40), (23, 32), (20, 24),
               (-17, 24), (-25, 16), (-25, -31), (-17, -39), (20, -39), (23, -47)])
    sh.fill(frame, PAPER, spline=False)
    sh.stroke(frame + frame[:1], width=2.6, color=RED, taper=False, spline=False)
    boss = S([(4, -39), (4, -68), (20, -68), (20, -39)])
    sh.fill(boss, PAPER, spline=False)
    sh.stroke(boss, width=2.4, color=RED, taper=False, spline=False)
    lift = 46 * (1 - tight)
    tip = -6 - lift
    top = -120 - lift
    sh.stroke(S([(12, top), (12, -68)]), width=2.4, color=RED, spline=False)
    sh.stroke(S([(12, -39), (12, tip)]), width=2.4, color=RED, spline=False)
    for k in range(9):
        yy = top + 10 + k * (-70 - top - 12) / 8
        sh.stroke(S([(7, yy), (17, yy + 4)]), width=1.6, color=RED, spline=False)
    sh.stroke(S([(-4, top), (28, top)]), width=3.0, color=RED, spline=False)
    sh.dot(cx + s * -4, yl + s * top, 3.2, color=RED)
    sh.dot(cx + s * 28, yl + s * top, 3.2, color=RED)
    pad = S([(4, tip), (20, tip), (20, tip - 6), (4, tip - 6)])
    sh.fill(pad, PAPER, spline=False)
    sh.stroke(pad + pad[:1], width=2.2, color=RED, taper=False, spline=False)
    anvil = S([(3, 24), (5, 8), (19, 8), (21, 24)])
    sh.stroke(anvil, width=2.2, color=RED, taper=False, spline=False)
    sh.write(label, cx, yl - 268, size=30, anchor="center")
    sh.write(sub, cx, yl - 236, size=24, anchor="center", color=GREY)


def _wild(xs, t):
    return (120 * np.sin(xs / 150 + 0.8 + 0.6 * math.sin(2 * math.pi * t))
            * np.sin(xs / 430 + 1.3) + 45 * np.sin(xs / 64 + 0.5 - 2 * math.pi * t))


def shackles(sh, t, still=True):
    yl = 560
    xs = np.linspace(-20, 1556, 800)
    clamps = [(260, "class label"), (610, "yes or no"), (960, "king - man + woman"),
              (1300, "nearest neighbour")]
    tights = [1.0] * 4 if still else [smooth(phase(t, 0.12 + i * 0.16, 0.24 + i * 0.16)) for i in range(4)]
    y = yl + _wild(xs, 0.0 if still else t)
    for (cx, _), tight in zip(clamps, tights):
        wgt = np.exp(-((xs - cx) / 85) ** 4) * tight
        y = y * (1 - wgt) + yl * wgt
    sh.stroke(np.column_stack([xs, y]), width=3.2, color=BLUE, wobble=0.3, spline=False)
    for i, ((cx, lab), tight) in enumerate(zip(clamps, tights)):
        _clamp(sh, cx - 6, yl, tight, lab, _DR[i])
    sh.caption("afterword — the four shackles, in a machine")
