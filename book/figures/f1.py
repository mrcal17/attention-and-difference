"""Preface, Introduction, Chapter 1."""
from .common import *  # noqa: F403


# ---------------------------------------------------------------- preface
_SAME = {}


def _same_cloud(rng):
    key = id(rng)
    P2 = glyph_points("same", size=330, spacing=7.0)
    D = 1500.0
    z = rng.uniform(-520, 520, len(P2))
    X = np.column_stack([P2[:, 0] * (D + z) / D, P2[:, 1] * (D + z) / D, z])
    stray = np.column_stack([rng.uniform(-480, 480, 140), rng.uniform(-300, 300, 140),
                             rng.uniform(-520, 520, 140)])
    return np.vstack([X, stray]), D


def _project(X, D, th):
    c, s = math.cos(th), math.sin(th)
    x = X[:, 0] * c + X[:, 2] * s
    z = -X[:, 0] * s + X[:, 2] * c
    return np.column_stack([D * x / (D + z), D * X[:, 1] / (D + z)]), z


def optical_effect(sh, t, still=True):
    X, D = _same_cloud(sh.rng)
    if still:
        views = [(-0.42, 280, "a step to the left"), (0.0, 768, "from here only"),
                 (0.42, 1256, "a step to the right")]
        for th, cx, label in views:
            Q, z = _project(X, D, th)
            sh.c.save()
            sh.c.clipRect(skia.Rect(cx - 225, 200, cx + 225, 720))
            for (u, v), zz in zip(Q, z):
                sh.dot(cx + u * 0.5, 470 + v * 0.5, 1.9 + 0.9 * (1 - (zz + 520) / 1040))
            sh.c.restore()
            sh.write(label, cx, 770, size=32, anchor="center")
        sh.ground(150, 1390, 820, width=2.4, color=GREY)
        for cx in (270, 768, 1266):
            sh.stroke([(cx, 806), (cx, 834)], width=2.4, color=GREY)
        sh.caption("preface — identity, an optical effect")
    else:
        th = 0.62 * math.sin(2 * math.pi * t)
        Q, z = _project(X, D, th)
        for (u, v), zz in zip(Q, z):
            sh.dot(768 + u * 1.05, 470 + v * 1.05, 2.4 + 1.4 * (1 - (zz + 520) / 1040))
        sh.caption("preface — identity, an optical effect")


# ---------------------------------------------------------------- introduction
def nth_power(sh, t, still=True):
    T = 1.0 if still else t
    y = 500
    xs = [330, 540, 690, 830, 950, 1340]
    labels = ["", "1790", "1791", "1792", "", "nth"]
    sh.ground(330, 1440, y, width=3.0)
    sh.write("14 july 1789", 296, y + 11, size=32, anchor="right")
    for x, lab in zip(xs, labels):
        if lab:
            sh.stroke([(x, y - 12), (x, y + 12)], width=3)
            sh.write(lab, x, y + 56, size=32, anchor="center")
    sh.write("…", 1080, y + 50, size=40, anchor="center")
    sh.marker(circle(330, y, 20, n=14), BLUE, alpha=1.0, outline=INK, outline_width=2.5,
              streak=(10, 60, 140))
    # commemoration: later days point back at the first (red, above)
    pr = phase(T, 0.0, 0.42)
    for i, x in enumerate(xs[1:4] + [xs[5]]):
        k = phase(pr * 4, i, i + 1)
        if k <= 0:
            continue
        h = min(300, 70 + (x - 330) * 0.22)
        P = catmull([(x, y - 22), ((x + 330) / 2, y - 22 - h), (338, y - 30)], n=30)
        sh.arrow(partial(P, 0, k) if k < 1 else P, color=RED, width=2.8, spline=False)
    sh.write("commemoration: each later day represents the first", 120, 130, size=32, color=RED)
    # repetition: the first day repeats all the others in advance (blue, below)
    pb = phase(T, 0.5, 0.95)
    for i, x in enumerate(xs[1:4] + [xs[5]]):
        k = phase(pb * 4, i, i + 1)
        if k <= 0:
            continue
        h = min(210, 50 + (x - 330) * 0.2)
        P = catmull([(338, y + 30), ((x + 330) / 2 + 40, y + 120 + h), (x, y + 92)], n=30)
        sh.arrow(partial(P, 0, k) if k < 1 else P, color=BLUE, width=2.8, spline=False)
    sh.write("repetition: the first day repeats all the others in advance", 120, 900,
             size=32, color=BLUE)
    sh.caption("introduction — the first time to the nth power")


def cadence_rhythm(sh, t, still=True):
    shift = 0.0 if still else t
    period = 1440.0
    step = 90.0
    x0 = 120
    # cadence
    sh.write("cadence: bare repetition, equal and measured", 120, 210, size=32)
    for k in range(17):
        x = x0 + ((k * step - shift * period) % period)
        if 110 < x < 1430:
            sh.stroke([(x, 300), (x, 360)], width=3.2)
    # rhythm: unequal accents, a continuous line
    acc = np.array([0.0, 1.0, 2.6, 3.1, 4.0, 5.7, 6.2, 8.0, 9.0, 10.4, 11.1, 12.0, 13.6, 14.3, 15.0])
    amp = np.array([1.0, 0.45, 0.8, 0.3, 0.95, 0.55, 0.35, 1.0, 0.5, 0.75, 0.3, 0.9, 0.6, 0.35, 0.8])
    xs = np.linspace(110, 1430, 700)
    u = ((xs - x0 + shift * period) % period) / step
    yv = np.zeros_like(xs)
    for a, h in zip(acc, amp):
        d = np.minimum(np.abs(u - a), 16 - np.abs(u - a))
        yv += h * np.exp(-(d / 0.22) ** 2)
    base = 700 + 8 * np.sin(xs / 37.0)
    sh.stroke(np.column_stack([xs, base - 190 * yv]), width=3.2, color=BLUE, wobble=0.6)
    # guides from cadence to the accents that fall on a beat
    for a in acc:
        if abs(a - round(a)) < 0.05:
            x = x0 + ((a * step - shift * period) % period)
            if 110 < x < 1430:
                sh.dashed([(x, 372), (x, 520)], dash=8, gap=9, width=2.0, color=GREY)
    sh.write("rhythm: clothed repetition, unequal accents beneath the measure", 120, 860,
             size=32, color=BLUE)
    sh.caption("introduction — bare and clothed repetition")


# ---------------------------------------------------------------- chapter 1
_TREE = [
    # (label, x, y, kind)  kind: g = genus on the trunk, d = differentia taken, x = excluded
    ("substance", 380, 110, "g"),
    ("corporeal", 250, 190, "d"), ("incorporeal", 540, 190, "x"),
    ("body", 380, 265, "g"),
    ("animate", 250, 345, "d"), ("inanimate", 540, 345, "x"),
    ("living body", 380, 420, "g"),
    ("sensitive", 250, 500, "d"), ("insensitive", 540, 500, "x"),
    ("animal", 380, 575, "g"),
    ("rational", 250, 655, "d"), ("irrational", 540, 655, "x"),
    ("rational animal", 380, 730, "g"),
    ("mortal", 250, 810, "d"), ("immortal", 540, 810, "x"),
    ("human", 380, 885, "g"),
]


def tree_and_field(sh, t, still=True):
    T = 0.0 if still else ease(phase(t, 0.15, 0.75))
    r = np.random.default_rng(sh.seed + 11)
    # field positions for every label
    field = {}
    for lab, x, y, kind in _TREE:
        field[lab] = (r.uniform(860, 1400), r.uniform(150, 880), r.uniform(-0.25, 0.25))
    # sedentary: the tree
    fade = 1 - T
    trunk = [e for e in _TREE if e[3] == "g"]
    if fade > 0.02:
        for a, b in zip(trunk[:-1], trunk[1:]):
            for d in [e for e in _TREE if e[3] != "g" and a[2] < e[2] < b[2]]:
                sh.stroke([(a[1], a[2] + 12), (d[1], d[2] - 26)], width=2.6, color=RED, alpha=fade)
                if d[3] == "d":
                    sh.stroke([(d[1], d[2] + 10), (b[1], b[2] - 26)], width=2.6, color=RED, alpha=fade)
                else:
                    # the excluded branch ends in an enclosure
                    fx, fy = d[1] + 10, d[2] + 26
                    sh.stroke([(fx - 60, fy), (fx + 60, fy), (fx + 60, fy + 34), (fx - 60, fy + 34),
                               (fx - 60, fy)], width=2.2, color=RED, alpha=fade, taper=False)
        # individuals in their plots
        for i, who in enumerate(["socrates", "callias", "this one"]):
            fx = 230 + i * 150
            sh.stroke([(380, 905), (fx, 945)], width=2.2, color=RED, alpha=fade)
            sh.stroke([(fx - 62, 950), (fx + 62, 950), (fx + 62, 995), (fx - 62, 995), (fx - 62, 950)],
                      width=2.2, color=RED, alpha=fade, taper=False)
            sh.write(who, fx, 983, size=26, anchor="center", alpha=fade)
    for lab, x, y, kind in _TREE:
        fx, fy, ang = field[lab]
        px, py = lerp(x, fx, T), lerp(y, fy, T)
        size = 30 if kind == "g" else 27
        sh.write(lab, px, py, size=size, anchor="center", angle=ang * T,
                 color=INK if kind != "x" else mix(INK, PAPER, 0.35 * fade))
        if still:
            sh.write(lab, fx, fy, size=29, anchor="center", angle=ang)
    if still:
        # migration paths, dashed
        for lab in ("animal", "incorporeal", "mortal", "body"):
            e = [q for q in _TREE if q[0] == lab][0]
            fx, fy, _ = field[lab]
            sh.dashed([(e[1] + 95, e[2] - 8), ((e[1] + fx) / 2 + 40, (e[2] + fy) / 2 - 60),
                       (fx - sh.text_width(lab, 29) / 2 - 14, fy - 10)], width=2.0, color=BLUE,
                      dash=12, gap=10)
    # the nomad field: flows that distribute themselves
    rr = np.random.default_rng(sh.seed + 5)
    for k in range(8):
        y0 = 150 + k * 88 + rr.normal(0, 20)
        xs = np.linspace(800, 1460, 9)
        ys = y0 + np.cumsum(rr.normal(0, 30, 9)) + 18 * np.sin(xs / 90 + k + t * 2 * math.pi)
        a = 0.55 if still else 0.25 + 0.5 * T
        sh.curve(np.column_stack([xs, ys]), width=2.0, color=BLUE, alpha=a)
    sh.write("sedentary: the tree of genera and species", 70, 60, size=30, color=RED)
    sh.write("nomadic: distributed in an open space", 1460, 60, size=30, color=BLUE, anchor="right")
    sh.caption("ch.1 — two distributions")


def _er_sim(seed):
    r = np.random.default_rng(seed)
    data = np.concatenate([r.normal(-1.2, 0.5, 200), r.normal(1.0, 0.7, 140), r.normal(2.6, 0.4, 60)])
    grid = np.linspace(-4.2, 4.2, 400)
    # collapse: a single gaussian refitted to n samples of its own output
    n = 50
    mu, sd = data.mean(), data.std()
    keep = {0: kde(data, grid, 0.25)}
    marks = [1, 10, 50, 100, 200, 300, 400]
    for g in range(1, 401):
        if g in marks:
            keep[g] = np.exp(-0.5 * ((grid - mu) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))
        s = r.normal(mu, sd, n)
        mu, sd = s.mean(), s.std()
    collapse = [(g, keep[g]) for g in [0] + marks]
    # return: the average does not return; what returns has changed
    pop = data.copy()
    ret = [(0, kde(pop, grid, 0.25))]
    for g in range(1, 8):
        m, s = pop.mean(), pop.std()
        back = pop[np.abs(pop - m) > 0.6 * s]
        flip = r.random(len(back)) < 0.45
        back = np.where(flip, 2 * m - back, back) * r.uniform(0.75, 1.35) + r.normal(0, 0.35, len(back))
        pop = r.choice(back, 400) + r.normal(0, 0.12, 400)
        pop = (pop - pop.mean()) / max(1.0, pop.std() / 1.5) + r.normal(0, 0.4)
        ret.append((g, kde(pop, grid, 0.22)))
    return grid, collapse, ret


def eternal_return(sh, t, still=True):
    grid, collapse, ret = _er_sim(sh.seed + 3)
    show = 8 if still else int(1 + 7.999 * phase(t, 0.05, 0.8))
    for side, rows, x0, colr in ((0, collapse, 90, RED), (1, ret, 820, BLUE)):
        W = 620
        xs = x0 + (grid - grid[0]) / (grid[-1] - grid[0]) * W
        sh.dashed([(x0 + W / 2, 150), (x0 + W / 2, 880)], width=1.8, color=GREY, dash=8, gap=10)
        for i, (g, ys) in enumerate(rows[:show]):
            base = 200 + i * 92
            hgt = 150 * np.tanh(ys * 120 / 150)
            c = colr if i == 7 else INK
            sh.stroke(np.column_stack([xs, base - hgt]), width=2.6 if i < 7 else 3.2, color=c,
                      wobble=0.4)
            sh.write(str(g), x0 - 18, base - 6, size=24, anchor="right", color=GREY)
    sh.write("a model fitted to its own output", 90, 80, size=32, color=RED)
    sh.write("the eternal return, read as a selection", 820, 80, size=32, color=BLUE)
    sh.write("the tails go first, then everything but the mean", 90, 925, size=28, color=RED)
    sh.write("the average does not come back", 820, 925, size=28, color=BLUE)
    sh.caption("ch.1 — what returns")
