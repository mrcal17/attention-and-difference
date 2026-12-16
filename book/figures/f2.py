"""Chapter 2: the three syntheses of time, and the dark precursor."""
from .common import *  # noqa: F403


def contraction(sh, t, still=True):
    N = 9
    n = N if still else int(1 + (N - 0.001) * phase(t, 0.02, 0.8))
    xs = [170 + k * 132 for k in range(N)]
    sh.write("the object: each instant is independent of the next", 110, 120, size=30)
    for k in range(n):
        sh.write("AB"[k % 2], xs[k], 270, size=64, anchor="center")
        sh.stroke([(xs[k] - 30, 300), (xs[k] + 30, 300)], width=2.2, color=GREY)
    # expectation: a ghost of the next instant
    gx = 170 + N * 132
    if n >= 5:
        nxt = "AB"[n % 2] if not still else "B"
        gxx = xs[n] if n < N else gx
        if still or n == N or (t * 40) % 2 < 1.2:
            sh.write(nxt, gxx, 270, size=64, anchor="center", color=BLUE, alpha=0.55)
            sh.dashed([(gxx - 30, 300), (gxx + 30, 300)], width=2.2, color=BLUE, dash=8, gap=7)
            sh.write("expected", gxx, 340, size=26, anchor="center", color=BLUE)
    # the contemplative soul: a coil that tightens with each contraction
    cx, cy = 720, 700
    turns = max(1, n) * 0.85
    th = np.linspace(0, 2 * math.pi * turns, int(140 * turns))
    r = 14 + 120 * (th / (2 * math.pi * turns + 1e-9)) ** 0.8
    coil = np.column_stack([cx + r * np.cos(th + 1.3), cy + 0.6 * r * np.sin(th + 1.3)])
    sh.stroke(coil[::-1], width=3.0, color=BLUE, wobble=0.5)
    for k in range(n):
        a = 0.25 + 0.6 * (k + 1) / n
        end = (cx + (xs[k] - cx) * 0.18, cy - 95)
        sh.curve([(xs[k], 318), ((xs[k] + cx) / 2, 470), end], width=1.8, color=BLUE, alpha=a)
    sh.write("the mind which contemplates it: a contraction", 720, 900, size=30, anchor="center",
             color=BLUE)
    sh.caption("ch.2 — habit, the first synthesis")


def cone_levels(sh, t, still=True):
    ax = 768 if still else 768 + 170 * math.sin(2 * math.pi * t)
    ay = 860
    top_c, top_rx, top_ry = (768, 170), 430, 62
    # plane P
    plane = [(200, 905), (470, 815), (1340, 815), (1070, 905), (200, 905)]
    sh.pencil_line(plane, width=2.6, color=BROWN, spline=False)
    sh.write("P", 1300, 880, size=34, color=BROWN)
    # cone
    A = (top_c[0] - top_rx, top_c[1])
    B = (top_c[0] + top_rx, top_c[1])
    sh.pencil_line([A, (ax, ay)], width=2.4, spline=False)
    sh.pencil_line([B, (ax, ay)], width=2.4, spline=False)
    rr = np.random.default_rng(sh.seed + 21)
    mem = np.column_stack([np.sqrt(rr.uniform(0.05, 0.95, 15)), rr.uniform(0, 2 * math.pi, 15)])
    levels = [1.0, 0.74, 0.5, 0.29, 0.13]
    names = ["A B", "A' B'", "A'' B''", "", ""]
    tracks = {i: [] for i in (2, 7, 11)}
    for li, f in enumerate(levels):
        cx = lerp(ax, top_c[0], f)
        cy = lerp(ay, top_c[1], f)
        rx, ry = top_rx * f, top_ry * f
        sh.pencil_line(circle(cx, cy, rx, ry=ry, n=90), width=2.2, spline=False)
        for i, (rho, phi) in enumerate(mem):
            x = cx + rx * rho * math.cos(phi)
            y = cy + ry * rho * math.sin(phi)
            big = i in tracks
            sh.dot(x, y, (2.2 + 3.2 * f) * (1.4 if big else 1.0), color=GREEN_DK if big else INK)
            if big:
                tracks[i].append((x, y))
        if names[li]:
            sh.write(names[li].split()[0], cx - rx - 14, cy + 10, size=30, anchor="right", color=BROWN)
            sh.write(names[li].split()[1], cx + rx + 14, cy + 10, size=30, color=BROWN)
    for i, pts in tracks.items():
        sh.dashed(pts + [(ax, ay)], width=1.6, color=BLUE, dash=9, gap=9, spline=False)
    sh.dot(ax, ay, 6, color=INK)
    sh.write("S", ax + 18, ay + 8, size=34, color=BROWN)
    sh.write("the whole past at every level, more or less contracted", 768, 70, size=30,
             anchor="center")
    sh.write("the present: the most", min(ax - 40, 760), 990 - 18, size=29, anchor="right")
    sh.write("contracted degree", min(ax - 40, 760), 990 + 16, size=29, anchor="right")
    sh.caption("ch.2 — memory, the second synthesis")


def _unhinge(m, cx, by, R, n=260):
    """A ring of radius R standing on (cx, by), unrolled: length kept, curvature falling."""
    L = 2 * math.pi * R
    kap = (1 - m) / R
    gap = 0.0 if m <= 0 else min(0.05, 0.02 + m * 0.1)
    s = np.linspace(-L / 2 * (1 - gap), L / 2 * (1 - gap), n)
    if kap < 1e-6:
        return np.column_stack([cx + s, np.full(n, by)])
    phi = s * kap
    return np.column_stack([cx + np.sin(phi) / kap, by - (1 - np.cos(phi)) / kap])


def _cracked_I(sh, x, y, size, crack, alpha=1.0):
    if crack <= 0:
        sh.write("I", x, y, size=size, anchor="center", alpha=alpha, font="EBGaramond-Regular.ttf",
                 jitter=0)
        return
    sep = 7 * crack
    for sgn in (-1, 1):
        sh.c.save()
        clip = skia.Path()
        zig = [(x - 80, y - size * 0.35)]
        k = 0
        for yy in np.linspace(y - size, y + 20, 9):
            zig.append((x - 6 + (12 if k % 2 else -12) * 0.9, yy))
            k += 1
        side = x - 200 if sgn < 0 else x + 200
        poly = [(side, y - size - 20)] + [(px, py) for px, py in zig[1:]] + [(side, y + 30)]
        clip.addPoly([skia.Point(*p) for p in poly], True)
        sh.c.clipPath(clip, doAntiAlias=True)
        sh.c.translate(x + sgn * sep, y + sgn * 3 * crack)
        sh.c.rotate(sgn * 2 * crack)
        sh.c.translate(-x, -y)
        sh.write("I", x, y, size=size, anchor="center", alpha=alpha, font="EBGaramond-Regular.ttf",
                 jitter=0)
        sh.c.restore()


def hinge(sh, t, still=True):
    if still:
        R = 95
        stages = [(0.0, 230, "cardinal time: a hinge"), (0.3, 640, "unhinged"),
                  (1.0, 1150, "a pure and empty form")]
        by = 560
        for m, cx, label in stages:
            P = _unhinge(m, cx, by, R)
            colr = mix(RED, BLUE, m)
            sh.stroke(P, width=3.2, color=colr, wobble=0.6)
            if m == 0:
                for a in (0, 0.5, 1, 1.5):
                    ang = a * math.pi
                    px, py = cx + R * math.cos(ang), by - R + R * math.sin(ang)
                    sh.stroke([(px - 14 * math.cos(ang), py - 14 * math.sin(ang)),
                               (px + 14 * math.cos(ang), py + 14 * math.sin(ang))], width=3, color=RED)
            sh.write(label, cx, 720, size=30, anchor="center", color=colr)
        sh.arrow([(360, 470), (470, 470)], color=GREY, width=2.4, spline=False)
        sh.arrow([(795, 470), (845, 470)], color=GREY, width=2.4, spline=False)
        x0, x1 = 1150 - math.pi * R, 1150 + math.pi * R
        cx = lerp(x0, x1, 0.62)
        sh.stroke([(cx - 6, by - 30), (cx - 6, by + 30)], width=3, color=BLUE)
        sh.stroke([(cx + 6, by - 30), (cx + 6, by + 30)], width=3, color=BLUE)
        sh.write("before", lerp(x0, cx, 0.5), by + 50, size=28, anchor="center", color=BLUE)
        sh.write("caesura", cx, by + 88, size=28, anchor="center", color=BLUE)
        sh.write("after", lerp(cx, x1, 0.55), by + 50, size=28, anchor="center", color=BLUE)
        _cracked_I(sh, cx, by - 46, 150, 1.0)
        sh.caption("ch.2 — time out of joint, the third synthesis")
        return
    # animation
    cx, cy, R = 768, 470, 175
    m = ease(phase(t, 0.18, 0.5))
    P = _unhinge(m, cx, cy + R, R)
    cy = cy + R * m
    sh.stroke(P, width=3.4, color=mix(RED, BLUE, m), wobble=0.6)
    if m < 0.02:
        a = -math.pi / 2 + 2 * math.pi * (t / 0.18) * 1.0
        sh.dot(cx + R * math.cos(a), cy + R * math.sin(a), 9, color=RED)
        for q in (0, 0.5, 1, 1.5):
            ang = q * math.pi
            px, py = cx + R * math.cos(ang), cy + R * math.sin(ang)
            sh.stroke([(px - 14 * math.cos(ang), py - 14 * math.sin(ang)),
                       (px + 14 * math.cos(ang), py + 14 * math.sin(ang))], width=3, color=RED)
        sh.write("cardinal time, measuring a movement", cx, cy + R + 90, size=32, anchor="center",
                 color=RED)
    if m >= 1:
        x0, x1 = cx - math.pi * R, cx + math.pi * R
        cxs = lerp(x0, x1, 0.62)
        sh.stroke([(cxs - 6, cy - 30), (cxs - 6, cy + 30)], width=3, color=BLUE)
        sh.stroke([(cxs + 6, cy - 30), (cxs + 6, cy + 30)], width=3, color=BLUE)
        k = phase(t, 0.52, 0.8)
        xI = lerp(x0 + 40, cxs, k)
        crack = phase(t, 0.8, 0.9)
        drift = phase(t, 0.9, 1.0)
        _cracked_I(sh, xI, cy - 50, 130, crack + 2.5 * drift, alpha=1 - 0.6 * drift)
        sh.write("before", lerp(x0, cxs, 0.5), cy + 70, size=30, anchor="center", color=BLUE)
        sh.write("caesura", cxs, cy + 110, size=30, anchor="center", color=BLUE)
        sh.write("after", lerp(cxs, x1, 0.55), cy + 70, size=30, anchor="center", color=BLUE)
    sh.caption("ch.2 — time out of joint, the third synthesis")


def _series(sh, y, rng, kind):
    xs = np.linspace(120, 1420, 40)
    base = y + 14 * np.sin(xs / 140 + rng.uniform(0, 6)) + rng.normal(0, 3, len(xs))
    sh.curve(np.column_stack([xs, base]), width=2.6, color=INK)
    out = []
    for i in range(1, len(xs) - 1, 2):
        h = rng.uniform(10, 60)
        if kind == 0:
            sh.stroke([(xs[i], base[i]), (xs[i], base[i] - h)], width=2.6)
            out.append((xs[i], base[i] - h))
        else:
            sh.marker(circle(xs[i], base[i] + h * 0.6, 5 + h * 0.18, n=12), GREEN, outline=INK,
                      outline_width=2.0)
            out.append((xs[i], base[i] + h * 0.6))
    return out


def dark_precursor(sh, t, still=True):
    rng = np.random.default_rng(sh.seed + 31)
    up = _series(sh, 250, rng, 0)
    lo = _series(sh, 770, rng, 1)
    sh.write("a series of differences", 120, 150, size=30)
    sh.write("another, heterogeneous series", 120, 900, size=30)
    a = up[rng.integers(6, 14)]
    b = lo[rng.integers(4, 12)]
    P = bolt_points(np.random.default_rng(sh.seed + 32), a[0], a[1] + 12, b[0], b[1] - 16, rough=0.13, levels=6)
    pre = phase(t, 0.05, 0.5) if not still else 1.0
    flash = (phase(t, 0.55, 0.62) - phase(t, 0.8, 0.95)) if not still else 1.0
    # the dark precursor: an imperceptible path, traced in reverse (from the end)
    Q, _ = resample(P, 9.0)
    Q = Q[::-1]
    for k, (x, y) in enumerate(Q[: int(len(Q) * pre)]):
        sh.dot(x + 22, y, 2.2, color=GREY)
    if flash > 0:
        sh.stroke(P, width=4.5, color=BLUE, wobble=0.3, alpha=min(1, flash * 1.2))
        mid = P[len(P) // 2]
        sh.stroke(bolt_points(np.random.default_rng(sh.seed + 33), *mid, mid[0] + 130, mid[1] + 90,
                              rough=0.2, levels=5), width=2.2, color=BLUE, alpha=min(1, flash))
    if still or pre > 0.3:
        sh.write("the dark precursor: imperceptible,", 1000, 470, size=28, color=GREY)
        sh.write("tracing the path in reverse", 1000, 506, size=28, color=GREY)
    if still or flash > 0.2:
        sh.write("the flash between them", a[0] - 240, 600, size=30, color=BLUE, anchor="right")
    sh.caption("ch.2 — the dark precursor")
