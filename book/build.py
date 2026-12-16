"""Build the book of plates, its flip-book and its film.

    python3 build.py figs      # every plate as vector PDF in build/fig/
    python3 build.py flip      # flip-book frames in build/flip/
    python3 build.py book      # build/difference-and-repetition-doubled.pdf
    python3 build.py film      # film/plates.mp4 and a few GIF loops
    python3 build.py all

Set SEED=<n> to draw a different actualisation. Every structural choice that
uses randomness (where the words fall, which drop is green) and every tremor
of the line follows from the seed.
"""
import importlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from ink.ink import render_array, render_pdf, render_png  # noqa: E402

SEED = int(os.environ.get("SEED", "1968"))
BUILD = os.path.join(HERE, "build")
FILM = os.path.join(HERE, "film")

# id, module, function, film seconds (0 = not in the film)
PLATES = [
    ("optical-effect", "f1", "optical_effect", 7),
    ("nth-power", "f1", "nth_power", 6),
    ("cadence-rhythm", "f1", "cadence_rhythm", 6),
    ("tree-and-field", "f1", "tree_and_field", 8),
    ("eternal-return", "f1", "eternal_return", 8),
    ("contraction", "f2", "contraction", 6),
    ("cone", "f2", "cone_levels", 7),
    ("hinge", "f2", "hinge", 9),
    ("dark-precursor", "f2", "dark_precursor", 6),
    ("recognition", "f3", "recognition", 7),
    ("powder-fuse", "f3", "powder_fuse", 7),
    ("swimmer", "f3", "swimmer", 7),
    ("dx", "f4", "dx", 7),
    ("problem", "f4", "problem", 8),
    ("differenciation", "f4", "differenciation", 8),
    ("egg", "f5", "egg", 7),
    ("cancellation", "f5", "cancellation", 7),
    ("copy-of-copy", "f5", "copy_of_copy", 7),
    ("clamour", "f5", "clamour", 8),
    ("attention", "f5", "attention", 8),
    ("positional", "f5", "positional", 6),
    ("shackles", "f5", "shackles", 8),
]

# where each plate sits in the film, written out for the list of plates
TITLES = {
    "optical-effect": "preface", "nth-power": "introduction", "cadence-rhythm": "introduction",
    "tree-and-field": "1", "eternal-return": "1", "contraction": "2", "cone": "2", "hinge": "2",
    "dark-precursor": "2", "recognition": "3", "powder-fuse": "3", "swimmer": "3", "dx": "4",
    "problem": "4", "differenciation": "4", "egg": "4", "cancellation": "5",
    "copy-of-copy": "conclusion", "clamour": "conclusion", "attention": "afterwards",
    "positional": "afterwards", "shackles": "afterwards",
}


def fn(mod, name):
    return getattr(importlib.import_module("figures." + mod), name)


def figs():
    out = os.path.join(BUILD, "fig")
    os.makedirs(out, exist_ok=True)
    for pid, mod, name, _ in PLATES:
        t0 = time.time()
        f = fn(mod, name)
        render_pdf(lambda sh, t: f(sh, t, still=True), os.path.join(out, pid + ".pdf"), width_mm=150, seed=SEED)
        print(f"  plate {pid:18s} {time.time() - t0:5.1f}s", flush=True)


def flip():
    from figures import flip as fl
    out = os.path.join(BUILD, "flip")
    os.makedirs(out, exist_ok=True)
    fl._ORBIT = None
    for k in range(fl.FRAMES):
        render_png(lambda sh, t: fl.frame(sh, t, k=k), os.path.join(out, f"{k}.png"), w=600, h=600, px=200,
                   seed=SEED, boil=k)
    print(f"  {fl.FRAMES} flip-book frames", flush=True)


def book():
    import typst
    stamps()
    meta = {"seed": str(SEED), "built": time.strftime("%d %B %Y")}
    out = os.path.join(BUILD, "difference-and-repetition-doubled.pdf")
    typst.compile(os.path.join(HERE, "text", "main.typ"), output=out, root=HERE,
                  font_paths=[os.path.join(HERE, "fonts")], ignore_system_fonts=True,
                  sys_inputs={"seed": meta["seed"], "built": meta["built"]})
    print("  " + os.path.relpath(out, HERE), flush=True)


def _title_card(sh, t, top, bottom):
    from ink.ink import BLUE
    sh.serif(top, 768, 470, size=64, anchor="center")
    sh.write(bottom, 768, 560, size=34, anchor="center", color=BLUE)


CARDS = {
    "optical-effect": ("1968", "preface"),
    "nth-power": ("14 July 1790", "introduction: repetition and difference"),
    "tree-and-field": ("c. 1300", "one: difference in itself"),
    "contraction": ("1739", "two: repetition for itself"),
    "recognition": ("1637", "three: the image of thought"),
    "dx": ("29 May 1832", "four: ideas and the synthesis of difference"),
    "cancellation": ("1824", "five: asymmetrical synthesis of the sensible"),
    "copy-of-copy": ("1962", "conclusion: difference and repetition"),
    "attention": ("2017", "afterwards"),
}


CARD_SECS = 2.5
HOLD_SECS = 1.2


def stamps(fps=24):
    """Seconds at which each plate starts in the film (title cards included)."""
    n, out = 0, {}
    for pid, _, _, secs in PLATES:
        if not secs:
            continue
        if pid in CARDS:
            n += int(CARD_SECS * fps)
        out[pid] = round(n / fps, 1)
        n += int(secs * fps) + int(HOLD_SECS * fps)
    out["_total"] = round(n / fps, 1)
    os.makedirs(BUILD, exist_ok=True)
    with open(os.path.join(BUILD, "film-stamps.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    return out


def film(fps=24, px=1440):
    """Render the film straight into ffmpeg, one raw frame at a time."""
    os.makedirs(FILM, exist_ok=True)
    mp4 = os.path.join(FILM, "difference-and-repetition-doubled.mp4")
    h = int(round(px * 1024 / 1536))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{px}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                           "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4],
                          stdin=subprocess.PIPE)
    n = 0
    seen = {}

    def emit(arr):
        nonlocal n
        ff.stdin.write(arr[..., [2, 1, 0]].tobytes())
        n += 1

    for pid, mod, name, secs in PLATES:
        if not secs:
            continue
        if pid in CARDS:
            top, bottom = CARDS[pid]
            card = None
            for k in range(int(CARD_SECS * fps)):
                if k % 3 == 0:
                    card = render_array(lambda sh, t: _title_card(sh, t, top, bottom), px=px, seed=SEED, boil=k)
                emit(card)
        seen[pid] = round(n / fps, 1)
        f = fn(mod, name)
        total = int(secs * fps)
        hold = int(HOLD_SECS * fps)
        cache = {}
        t0 = time.time()
        last = None
        for k in range(total + hold):
            if k % 3 == 0 or last is None:
                t = min(1.0, k / total)
                last = render_array(lambda sh, tt: f(sh, tt, still=False), px=px, seed=SEED, t=t, boil=k,
                                    cache=cache)
            emit(last)
        print(f"  film {pid:18s} {time.time() - t0:5.1f}s", flush=True)
    ff.stdin.close()
    ff.wait()
    seen["_total"] = round(n / fps, 1)
    assert seen == stamps(fps), "film timings drifted from the book's"
    print("  " + os.path.relpath(mp4, HERE), flush=True)


def gifs(fps=12, px=720):
    from PIL import Image
    os.makedirs(FILM, exist_ok=True)
    for pid in ("hinge", "eternal-return", "differenciation", "shackles"):
        mod, name = [(m, nm) for p, m, nm, _ in PLATES if p == pid][0]
        f = fn(mod, name)
        frames = []
        cache = {}
        total = 6 * fps
        for k in range(total + fps):
            t = min(1.0, k / total)
            a = render_array(lambda sh, tt: f(sh, tt, still=False), px=px, seed=SEED, t=t, boil=k, cache=cache)
            frames.append(Image.fromarray(a[..., [2, 1, 0]]).convert("P", palette=Image.ADAPTIVE, colors=64))
        path = os.path.join(FILM, pid + ".gif")
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0,
                       optimize=True)
        print("  " + os.path.relpath(path, HERE), flush=True)


if __name__ == "__main__":
    what = sys.argv[1:] or ["all"]
    if "all" in what:
        what = ["figs", "flip", "book"]
    for w in what:
        print(w, flush=True)
        {"figs": figs, "flip": flip, "book": book, "film": film, "gifs": gifs}[w]()
