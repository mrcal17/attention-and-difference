"""The flip-book in the outer corners: one frame per page.

A body on a precessing ellipse. Each orbit comes back near where it began and
misses by a little, so the trace never closes. The line is redrawn on every
page with a fresh tremor (the engine's boil), so no two frames share a hand.
"""
from .common import *  # noqa: F403

FRAMES = 360
ORBITS = 5.0
PRECESS = 0.381966  # 1/phi^2 of a turn per orbit: the rosette never closes


def orbit(n=FRAMES * 8):
    """Kepler-like motion: faster near the focus, slower far out."""
    e, p = 0.62, 1.0
    nu = [0.0]
    total = ORBITS * 2 * math.pi
    # step dnu proportional to 1/r^2 so that equal frames sweep equal areas
    while nu[-1] < total:
        r = p / (1 + e * math.cos(nu[-1]))
        nu.append(nu[-1] + 0.0042 / (r * r))
    nu = np.array(nu)
    r = p / (1 + e * np.cos(nu))
    om = PRECESS * nu
    x = r * np.cos(nu + om)
    y = r * np.sin(nu + om)
    idx = np.linspace(0, len(nu) - 1, n).astype(int)
    return np.column_stack([x[idx], y[idx]])


_ORBIT = None


def frame(sh, t, still=True, k=0):
    global _ORBIT
    if _ORBIT is None:
        _ORBIT = orbit()
    P = _ORBIT
    sc = 100.0
    cx, cy = 300.0, 300.0
    j = int(min(1.0, (k + 1) / FRAMES) * (len(P) - 1))
    Q = P[: j + 1] * sc + [cx, cy]
    sh.dot(cx, cy, 6, color=RED)
    if len(Q) > 3:
        tail = max(0, len(Q) - 160)
        if tail > 2:
            sh.stroke(Q[: tail + 1][::3], width=2.2, color=GREY, alpha=0.55, spline=False, taper=False)
        sh.stroke(Q[tail:], width=3.4, color=INK, spline=False)
    sh.dot(Q[-1, 0], Q[-1, 1], 11, color=BLUE)
