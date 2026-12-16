"""Chapter 4: Ideas and the synthesis of difference."""
import os

from .common import *  # noqa: F403

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "cache")


# ------------------------------------------------------------------ dx
def _f(u):
    return np.sin(0.75 * u) * (1 + 0.05 * u)


def _fp(u):
    return 0.75 * np.cos(0.75 * u) * (1 + 0.05 * u) + 0.05 * np.sin(0.75 * u)


def _xy(u):
    return 150 + u * 125, 520 - 250 * _f(u)


def dx(sh, t, still=True):
    us = np.linspace(0, 10, 400)
    X, Y = _xy(us)
    sh.stroke(np.column_stack([X, Y]), width=3.2)
    u0 = 3.25
    px, py = _xy(u0)
    hs = [3.0, 1.9, 1.15, 0.6, 0.25] if still else [3.0 * math.exp(-7 * phase(t, 0.02, 0.6))]
    for j, h in enumerate(hs):
        qx, qy = _xy(u0 + h)
        v = np.array([qx - px, qy - py])
        v /= np.linalg.norm(v)
        a = 0.35 + 0.65 * (j + 1) / len(hs)
        sh.stroke([(px - v[0] * 260, py - v[1] * 260), (qx + v[0] * 120, qy + v[1] * 120)],
                  width=2.2, color=BLUE, alpha=a if still else 0.9)
        sh.dot(qx, qy, 5, color=BLUE)
        if j == 0 and h > 0.05:
            sh.dashed([(px, py), (qx, py)], width=2.0, color=GREY, dash=8, gap=6, spline=False)
            sh.dashed([(qx, py), (qx, qy)], width=2.0, color=GREY, dash=8, gap=6, spline=False)
            sh.write("Δx" if still else "Δx = %.2f" % h, (px + qx) / 2, py + 40, size=28, anchor="center",
                     font="EBGaramond-Italic.ttf", jitter=0, track=0)
            sh.write("Δy", qx + 14, (py + qy) / 2 + 10, size=28, font="EBGaramond-Italic.ttf", jitter=0,
                     track=0)
    # the tangent: the relation that survives its terms
    tan = 0.0 if still else phase(t, 0.55, 0.65)
    if still or tan > 0:
        m = _fp(u0) * 250 / 125
        L = 330
        v = np.array([1, -m]) / math.hypot(1, m)
        sh.stroke([(px - v[0] * L, py - v[1] * L), (px + v[0] * L, py + v[1] * L)], width=3.4,
                  alpha=1.0 if still else tan)
        sh.write("dy/dx", px + v[0] * L + 10, py + v[1] * L - 6, size=34, font="EBGaramond-Italic.ttf",
                 jitter=0, track=0)
    sh.dot(px, py, 7)
    # singular and ordinary points: the complete determination of the curve
    k = 1.0 if still else phase(t, 0.68, 0.95)
    sing = []
    for i in range(1, len(us) - 1):
        d0, d1 = _fp(us[i - 1]), _fp(us[i])
        if d0 * d1 < 0:
            sing.append((us[i], "max" if d0 > 0 else "min"))
    dd = np.gradient(_fp(us))
    for i in range(1, len(us) - 1):
        if dd[i - 1] * dd[i] < 0:
            sing.append((us[i], "inflection"))
    sing.sort()
    for j, (u, kind) in enumerate(sing):
        if j / max(1, len(sing)) <= k:
            x, y = _xy(u)
            if kind == "inflection":
                sh.loop(x, y, 11, width=2.4, color=GREEN_DK)
            else:
                sh.marker(circle(x, y, 13, n=12), GREEN, outline_width=2.2)
            near = kind == "inflection" and abs(x - px) < 200
            off = {"min": (0, 52), "max": (0, -30), "inflection": (-30 if near else 30, 8)}[kind]
            anc = "center" if kind != "inflection" else ("right" if near else "left")
            sh.write(kind, x + off[0], y + off[1], size=26, anchor=anc, color=GREEN_DK)
    for u in np.arange(0.4, 10, 0.8):
        if all(abs(u - s0) > 0.35 for s0, _ in sing) and abs(u - u0) > 0.4:
            x, y = _xy(u)
            sh.dot(x, y, 2.6, color=GREY)
    sh.write("dx and dy vanish; their relation remains determinate", 100, 930, size=30, color=BLUE)
    sh.caption("ch.4 — dx")


# ------------------------------------------------------------------ throw, problem, solutions
_TYPES = {
    "saddle": np.array([[1.0, 0.0], [0.0, -1.0]]),
    "node": np.array([[-1.0, 0.0], [0.0, -0.55]]),
    "focus": np.array([[-0.25, -1.0], [1.0, -0.25]]),
    "centre": np.array([[0.0, -1.0], [1.0, 0.0]]),
    "source": np.array([[0.7, 0.2], [0.0, 1.0]]),
}


def _singularities(seed):
    r = np.random.default_rng(seed)
    pts = []
    while len(pts) < 5:
        p = np.array([r.uniform(640, 1400), r.uniform(220, 800)])
        if all(np.linalg.norm(p - q) > 270 for q, _ in pts):
            pts.append((p, list(_TYPES)[len(pts)]))
    return pts


def _jac(p, sing, e=0.5):
    J = np.zeros((2, 2))
    for i in range(2):
        d = np.zeros(2)
        d[i] = e
        J[:, i] = (_field((p + d)[None], sing)[0] - _field((p - d)[None], sing)[0]) / (2 * e)
    return J


def _zeros(sing):
    """Locate the true zeros of the blended field and classify them by their Jacobian."""
    out = []
    starts = [q for q, _ in sing] + [np.array([x, y]) for x in np.linspace(640, 1440, 9)
                                      for y in np.linspace(160, 860, 8)]
    for p0 in starts:
        p = p0.astype(float).copy()
        for _ in range(40):
            v = _field(p[None], sing)[0]
            J = _jac(p, sing)
            try:
                p = p - np.linalg.solve(J, v)
            except np.linalg.LinAlgError:
                break
        if np.linalg.norm(_field(p[None], sing)[0]) > 1e-3 or not (600 < p[0] < 1480 and 130 < p[1] < 890):
            continue
        J = _jac(p, sing)
        tr, det = np.trace(J), np.linalg.det(J)
        if det < 0:
            kind = "saddle"
        elif tr * tr - 4 * det < 0:
            kind = "centre" if abs(tr) < 0.02 * math.sqrt(det) else "focus"
        else:
            kind = "node"
        if all(np.linalg.norm(p - q) > 30 for q, _ in out):
            out.append((p, kind))
    return out


def _field(P, sing, sig=190.0):
    v = np.zeros_like(P)
    wsum = np.zeros(len(P))
    for p, kind in sing:
        d = P - p
        w = np.exp(-(d ** 2).sum(1) / (2 * sig ** 2)) + 1e-12
        v += w[:, None] * (d @ _TYPES[kind].T)
        wsum += w
    return v / wsum[:, None]


def _stream(p0, sing, steps=260, h=5.0, sign=1):
    pts = [np.array(p0, float)]
    p = pts[0]
    for _ in range(steps):
        def f(q):
            v = _field(q[None, :], sing)[0]
            n = np.linalg.norm(v)
            return sign * v / (n + 1e-9), n
        k1, n1 = f(p)
        if n1 < 0.4:
            break
        k2, _ = f(p + h / 2 * k1)
        k3, _ = f(p + h / 2 * k2)
        k4, _ = f(p + h * k3)
        p = p + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if not (560 < p[0] < 1490 and 110 < p[1] < 900):
            break
        if len(pts) > 30 and np.linalg.norm(p - pts[-30]) < 2:
            break
        pts.append(p)
    return np.array(pts)


def problem(sh, t, still=True):
    sing = _singularities(sh.seed + 51)
    land = phase(t, 0.0, 0.25) if not still else 1.0
    grow = phase(t, 0.25, 0.45) if not still else 1.0
    flow = phase(t, 0.45, 1.0) if not still else 1.0
    # the throw: dice fly from the cup into the field and become singular points
    cup = np.array([200.0, 240.0])
    sh.stroke([(140, 180), (150, 300), (250, 300), (262, 180)], width=3, spline=False, taper=False)
    sh.write("a throw", 200, 360, size=30, anchor="center", color=RED)
    for j, (p, kind) in enumerate(sing):
        mid = (cup + p) / 2 + np.array([0, -260 + 40 * j])
        arc = catmull([cup + (0, -70), mid, p], n=40)
        k = min(1.0, land * 1.6 - j * 0.12)
        if k <= 0:
            continue
        sh.dashed(partial(arc, 0, k), color=RED, width=2.0, dash=10, gap=9, spline=False, alpha=0.7)
        if still:
            q = partial(arc, 0, 0.42)[-1]
            ang = j * 0.7
            sq = rot([(-17, -17), (17, -17), (17, 17), (-17, 17), (-17, -17)], ang) + q
            sh.stroke(sq, width=2.4, color=RED, spline=False, taper=False)
            for pip in range((j % 5) + 1):
                off = rot([((pip % 3 - 1) * 9, (pip // 3 - 0.5) * 12)], ang)[0]
                sh.dot(q[0] + off[0], q[1] + off[1], 2.4, color=RED)
    # the problem: the field determined by the singular points
    if grow > 0:
        gx, gy = np.meshgrid(np.arange(600, 1480, 44), np.arange(140, 880, 44))
        G = np.column_stack([gx.ravel(), gy.ravel()]).astype(float)
        V = _field(G, sing)
        rr = np.random.default_rng(sh.seed + 52)
        for (x, y), v in zip(G, V):
            if rr.random() > grow:
                continue
            n = np.linalg.norm(v)
            if n < 1e-6:
                continue
            d = v / n * 11
            sh.stroke([(x - d[0], y - d[1]), (x + d[0], y + d[1])], width=1.6, color=GREY, wobble=0.3)
    # solutions: integral curves
    if flow > 0:
        rr = np.random.default_rng(sh.seed + 53)
        seeds = [(rr.uniform(620, 1460), rr.uniform(150, 870)) for _ in range(34)]
        for i, s0 in enumerate(seeds):
            for sign in (1, -1):
                S = _stream(s0, sing, sign=sign)
                if len(S) < 6:
                    continue
                n = len(S) if still else max(2, int(len(S) * min(1.0, flow * 1.5 - i / 80)))
                if n >= 3:
                    sh.stroke(S[:n], width=2.0, color=BLUE, alpha=0.8, wobble=0.3)
    for p, kind in _zeros(sing):
        sh.marker(circle(p[0], p[1], 15, n=12), GREEN, outline_width=2.4)
        sh.write(kind, p[0] + 22, p[1] - 22, size=28, color=GREEN_DK)
    sh.write("the problem persists in all its solutions", 1480, 925, size=30, anchor="right", color=BLUE)
    sh.caption("ch.4 — a throw, a problem, its solutions")


# ------------------------------------------------------------------ different/ciation
PATTERNS = [
    ("spots", 0.0367, 0.0649), ("labyrinth", 0.055, 0.062), ("stripes", 0.058, 0.065),
    ("holes", 0.039, 0.058), ("pulses", 0.014, 0.054), ("solitons", 0.03, 0.062),
]


def gray_scott(F, k, n=144, steps=9000, seed=0, snaps=48):
    os.makedirs(CACHE, exist_ok=True)
    fn = os.path.join(CACHE, f"gs_{F}_{k}_{n}_{steps}_{seed}.npz")
    if os.path.exists(fn):
        return np.load(fn)["s"]
    r = np.random.default_rng(seed)
    A = np.ones((n, n))
    B = np.zeros((n, n))
    for _ in range(14):
        x, y = r.integers(10, n - 20, 2)
        A[y:y + 8, x:x + 8] = 0.5
        B[y:y + 8, x:x + 8] = 0.25
    B += r.random((n, n)) * 0.02

    def lap(Z):
        return (-Z + 0.2 * (np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1))
                + 0.05 * (np.roll(np.roll(Z, 1, 0), 1, 1) + np.roll(np.roll(Z, 1, 0), -1, 1)
                          + np.roll(np.roll(Z, -1, 0), 1, 1) + np.roll(np.roll(Z, -1, 0), -1, 1)))
    out = []
    every = steps // snaps
    for i in range(steps):
        ABB = A * B * B
        A += 1.0 * lap(A) - ABB + F * (1 - A)
        B += 0.5 * lap(B) + ABB - (k + F) * B
        np.clip(A, 0, 1, out=A)
        np.clip(B, 0, 1, out=B)
        if (i + 1) % every == 0:
            out.append(B.astype(np.float32).copy())
    s = np.array(out)
    np.savez_compressed(fn, s=s)
    return s


def _kF_to_xy(k, F):
    return 140 + (k - 0.045) / 0.027 * 1260, 900 - (F - 0.0) / 0.085 * 760


def differenciation(sh, t, still=True):
    # the virtual: the whole plane of differential relations, drawn as a pencil field
    band = []
    for kk in np.linspace(0.046, 0.069, 14):
        Fm = 0.25 * (1 - 4 * (kk - 0.069) / -0.023 * 0) * 0
        band.append(kk)
    blobs = []
    for kk in np.linspace(0.048, 0.068, 12):
        Fc = 0.01 + (kk - 0.048) / 0.02 * 0.05
        x, y = _kF_to_xy(kk, Fc)
        blobs.append((x, y, 120, 150))
    m = sh.cloud_mask(1536, 1024, blobs, soft=60, res=2.0)
    sh.pencil(m, TAN, density=0.45, res=2.0, key="virtual")
    sh.arrow([(120, 920), (1440, 920)], color=INK, width=2.4, spline=False, head=14)
    sh.arrow([(120, 920), (120, 120)], color=INK, width=2.4, spline=False, head=14)
    sh.write("kill rate k", 1440, 895, size=28, anchor="right")
    sh.write("feed rate F", 140, 112, size=28)
    places = [(1310, 600), (870, 205), (1300, 250), (520, 330), (300, 690), (720, 740)]
    frac = 1.0 if still else phase(t, 0.05, 0.9)
    for (name, F, k), (wx, wy) in zip(PATTERNS, places):
        S = gray_scott(F, k)
        B = S[min(len(S) - 1, int(frac * (len(S) - 1)))]
        px, py = _kF_to_xy(k, F)
        sh.dot(px, py, 6, color=GREEN_DK)
        sh.dashed([(px, py), (wx, wy)], width=1.6, color=GREY, dash=6, gap=7, spline=False)
        R = 118
        a = np.clip((B - 0.08) * 4.0, 0, 1)
        n = a.shape[0]
        arr = np.zeros((n, n, 4), np.uint8)
        arr[..., :3] = BLUE
        arr[..., 3] = (a * 255).astype(np.uint8)
        img = skia.Image.fromarray(arr, colorType=skia.ColorType.kRGBA_8888_ColorType,
                                   alphaType=skia.AlphaType.kUnpremul_AlphaType)
        sh.c.save()
        clip = skia.Path()
        clip.addCircle(wx, wy, R)
        sh.c.clipPath(clip, doAntiAlias=True)
        sh.c.drawRect(skia.Rect(wx - R, wy - R, wx + R, wy + R), skia.Paint(Color4f=col(PAPER)))
        sh.c.drawImageRect(img, skia.Rect(wx - R, wy - R, wx + R, wy + R),
                           skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(AntiAlias=True))
        sh.c.restore()
        sh.loop(wx, wy, R, width=3.0)
        sh.write(name, wx, wy + R + 40, size=28, anchor="center")
    sh.write("one Idea, a field of relations; six actualisations, none resembling it", 1440, 60,
             size=28, anchor="right", color=BROWN)
    sh.caption("ch.4 — different/ciation")
