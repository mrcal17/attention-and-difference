"""Chapter 3: the image of thought."""
from .common import *  # noqa: F403


def _finger(sh, x, base, h, w=62):
    r = w / 2
    pts = [(x - r, base), (x - r * 1.02, base - h * 0.5), (x - r * 0.95, base - h + r),
           (x - r * 0.6, base - h + r * 0.2), (x, base - h), (x + r * 0.6, base - h + r * 0.2),
           (x + r * 0.95, base - h + r), (x + r * 1.02, base - h * 0.5), (x + r, base)]
    sh.curve(pts, width=3)
    sh.loop(x, base - h + r * 1.35, r * 0.5, ry=r * 0.7, width=2.0, color=GREY)
    sh.stroke([(x - r * 0.5, base - h * 0.42), (x + r * 0.45, base - h * 0.43)], width=1.8, color=GREY)


def _box(sh, x0, y0, x1, y1, label=None, color=RED, dashed=False, alpha=1.0):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 + 1)]
    if dashed:
        sh.dashed(pts, width=2.6, color=color, spline=False, dash=14, gap=9, alpha=alpha)
    else:
        sh.stroke(pts, width=2.6, color=color, taper=False, alpha=alpha)
    if label:
        sh.write(label, x0 + 2, y0 - 12, size=26, color=color, alpha=alpha)


def recognition(sh, t, still=True):
    T = 1.0 if still else t
    base = 700
    # three fingers
    for i, (x, h) in enumerate([(150, 230), (290, 300), (430, 330)]):
        _finger(sh, x, base, h)
        if T > 0.06 + 0.08 * i:
            _box(sh, x - 46, base - h - 16, x + 46, base + 10, "finger 0.9" + "978"[i])
    sh.write("recognition:", 290, 790, size=28, anchor="center")
    sh.write("a finger is a finger all the same", 290, 828, size=26, anchor="center")
    # an error
    sh.ground(560, 960, base, width=2.6)
    sh.person(680, base, h=250)
    sh.person(860, base, h=232, dashed=True, color=GREY)
    if T > 0.35:
        _box(sh, 625, base - 245, 735, base + 8, "theodorus 0.71")
    sh.write("theaetetus", 680, base + 44, size=26, anchor="center")
    sh.write("theodorus", 860, base + 44, size=26, anchor="center", color=GREY)
    sh.write("error:", 760, 790, size=28, anchor="center")
    sh.write("still a recognition", 760, 828, size=26, anchor="center")
    # an encounter: hard and soft at once
    cx, cy = 1240, 520
    m = sh.cloud_mask(1536, 1024, [(cx + 60, cy, 130, 120), (cx + 120, cy - 40, 90, 80)], soft=30, res=2.0)
    sh.pencil(m, TAN, density=0.7, res=2.0, key="soft")
    rr = np.random.default_rng(sh.seed + 41)
    shard = [(cx - 150, cy + 40), (cx - 110, cy - 110), (cx - 40, cy - 150), (cx + 10, cy - 60),
             (cx + 40, cy + 20), (cx - 20, cy + 120), (cx - 100, cy + 110)]
    sh.stroke(shard + [shard[0]], width=3, spline=False, taper=False)
    for k in range(9):
        a, b = shard[rr.integers(0, 7)], shard[rr.integers(0, 7)]
        sh.stroke([a, b], width=1.6, color=GREY)
    if T > 0.5:
        r2 = np.random.default_rng(sh.boil if not still else 3)
        for lab in ("hard 0.51", "soft 0.49", "?"):
            x0 = cx - 170 + r2.normal(0, 30)
            y0 = cy - 175 + r2.normal(0, 30)
            x1 = cx + 200 + r2.normal(0, 40)
            y1 = cy + 160 + r2.normal(0, 30)
            _box(sh, x0, y0, x1, y1, lab, dashed=True, alpha=0.85)
        for k in range(9):
            a = k / 9 * 2 * math.pi + 0.3
            r0, r1 = 215, 255 + 20 * math.sin(sh.boil * 0.7 + k)
            sh.stroke([(cx + 20 + r0 * math.cos(a), cy + r0 * math.sin(a) * 0.8),
                       (cx + 20 + r1 * math.cos(a), cy + r1 * math.sin(a) * 0.8)], width=2.4, color=BLUE)
    sh.write("an encounter:", 1250, 790, size=28, anchor="center", color=BLUE)
    sh.write("something forces us to think", 1250, 828, size=26, anchor="center", color=BLUE)
    sh.caption("ch.3 — good morning, theodorus")


def powder_fuse(sh, t, still=True):
    xs = np.linspace(100, 1440, 12)
    ys = 660 + 28 * np.sin(xs / 210) + np.array([0, 12, -6, 16, -10, 0, 14, -8, 6, -3, 10, 0])
    path = catmull(np.column_stack([xs, ys]), n=20)
    Q, s = resample(path, 2.0)
    L = s[-1]
    k = 0.68 if still else phase(t, 0.03, 0.95)
    stations = [(0.16, "sensibility", "the sentiendum:", "what can only be sensed"),
                (0.39, "imagination", "the phantasteon", ""),
                (0.62, "memory", "the memorandum:", "the immemorial"),
                (0.85, "thought", "the cogitandum:", "what can only be thought")]
    i = int(np.searchsorted(s, k * L))
    burnt, live = Q[: i + 1], Q[i:]
    if len(burnt) > 3:
        sh.dashed(burnt, dash=5, gap=7, width=2.4, color=GREY, spline=False)
    if len(live) > 2:
        sh.stroke(live, width=4.0)
        for j in range(0, len(live) - 4, 9):
            a = live[j]
            sh.stroke([a, a + (3, -7)], width=1.4)
    for f, name, obj, obj2 in stations:
        j = int(np.searchsorted(s, f * L))
        x, y = Q[min(j, len(Q) - 1)]
        if k > f:
            m = sh.cloud_mask(1536, 1024, [(x, y, 95, 75)], soft=30, res=2.0)
            sh.pencil(m, TAN, density=0.65, res=2.0, key="burst" + name)
        sh.marker(circle(x, y, 18, n=14), GREEN if k <= f else mix(GREEN, TAN, 0.5), outline_width=2.4)
        sh.write(name, x, y - 70, size=32, anchor="center")
        sh.write(obj, x, y + 92, size=25, anchor="center", color=GREY)
        sh.write(obj2, x, y + 126, size=25, anchor="center", color=GREY)
    x, y = Q[min(i, len(Q) - 1)]
    sh.dot(x, y, 9, color=RED)
    rr = np.random.default_rng(sh.boil)
    for q in range(7):
        a = rr.uniform(0, 2 * math.pi)
        sh.stroke([(x + 12 * math.cos(a), y + 12 * math.sin(a)), (x + 34 * math.cos(a), y + 34 * math.sin(a))],
                  width=2.0, color=RED if q % 2 else BLUE)
    sh.write("each faculty is carried to its own limit, and passes the violence on", 100, 330, size=30)
    sh.caption("ch.3 — the discordant use of the faculties")


def _wave(x, t):
    return 560 + 38 * np.sin(x / 95 - 2 * math.pi * t) + 16 * np.sin(x / 41 + 1.7 - 4 * math.pi * t)


def swimmer(sh, t, still=True):
    T = 0.0 if still else t
    # left: do as I do
    sh.ground(60, 680, 700, width=2.8, color=BROWN)
    sh.person(220, 700, h=250)
    sh.person(500, 700, h=240)
    for x0, dashed in ((220, False), (500, True)):
        P = catmull([(x0 + 40, 560), (x0 + 110, 490), (x0 + 70, 420)], n=20)
        if dashed:
            sh.dashed(P, color=RED, width=2.6, dash=12, gap=8, spline=False)
            sh._head(resample(P, 1.0)[0], 15, 26, 2.6, RED, 1.0)
        else:
            sh.arrow(P, color=RED, width=2.6, spline=False)
    sh.arrow([(290, 380), (360, 345), (430, 380)], color=RED, width=2.2)
    sh.write("copy", 360, 330, size=26, color=RED, anchor="center")
    sh.write("do as I do:", 370, 800, size=28, anchor="center", color=RED)
    sh.write("a gesture to reproduce", 370, 838, size=26, anchor="center", color=RED)
    # right: do with me
    xs = np.linspace(760, 1480, 300)
    y = _wave(xs, T)
    sh.stroke(np.column_stack([xs, y]), width=3.2, color=BLUE, wobble=0.4)
    sh.stroke(np.column_stack([xs, y + 70]), width=1.6, color=BLUE, alpha=0.35)
    dy = np.gradient(y)
    sing = [i for i in range(2, len(xs) - 2) if dy[i - 1] * dy[i] < 0]
    for i in sing:
        sh.dot(xs[i], y[i], 6, color=GREEN_DK)
    # the swimmer, riding the wave
    def w(x):
        return float(_wave(np.array([x]), T)[0])
    hx = 1070
    hy = w(hx) + 2
    sh.loop(hx, hy - 6, 19, width=2.8)
    hip = (hx + 120, w(hx + 120) + 26)
    sh.curve([(hx + 22, hy + 4), (hx + 70, w(hx + 70) + 18), hip], width=3.0)
    foot1 = (hip[0] + 95, w(hip[0] + 95) + 22)
    foot2 = (hip[0] + 90, w(hip[0] + 90) + 46)
    sh.curve([hip, ((hip[0] + foot1[0]) / 2, foot1[1] - 4), foot1], width=2.6)
    sh.curve([hip, ((hip[0] + foot2[0]) / 2, foot2[1] - 6), foot2], width=2.6)
    elbow = (hx + 2, hy - 52)
    hand_up = (hx - 52, hy - 18)
    sh.curve([(hx + 28, hy + 6), (hx + 26, hy - 34), elbow, (hx - 30, hy - 42), hand_up], width=2.6)
    hand = (hx - 125, w(hx - 125) + 26)
    sh.curve([(hx + 20, hy + 10), (hx - 50, w(hx - 50) + 22), hand], width=2.6)
    pts_body = [(hx, hy - 6), hand, elbow, foot1]
    for bx, by in pts_body:
        sh.dot(bx, by, 6, color=GREEN_DK)
        j = int(np.argmin([abs(xs[i] - bx) + 0.3 * abs(y[i] - by) for i in sing]))
        sh.dashed([(bx, by), (xs[sing[j]], y[sing[j]])], width=2.0, color=GREEN_DK, dash=7, gap=6,
                  spline=False)
    sh.write("do with me:", 1120, 800, size=28, anchor="center", color=BLUE)
    sh.write("the body's distinctive points meet the wave's singular points", 1120, 838, size=26,
             anchor="center", color=BLUE)
    sh.caption("ch.3 — learning to swim")
