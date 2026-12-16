# Difference and Repetition, Doubled

A book of plates and notes after Gilles Deleuze's *Difference and Repetition*,
with a silent film of the plates that move.

- `difference-and-repetition-doubled.pdf`: the book, 6 × 9 in, 69 pages, 33 plates
- `film/difference-and-repetition-doubled.mp4`: the film, about three and a half minutes, silent
- `film/*.gif`: four of the plates as short loops

The book follows Deleuze's order (preface, introduction, five chapters,
conclusion) and adds a part called *Afterwards* on *The Logic of Sense*,
*Anti-Oedipus*, some of the book's readers, and the transformer. Each part opens
on a date. Ten of the plates are drawings by Attention and Difference, twenty-two are
drawn by the program in this folder in a hand modelled on them, and one is set
in type.
Every plate carries a note on where it strains.

## How it is made

```
ink/ink.py        the drawing engine: a felt-tip line with tremor and taper,
                  coloured pencil as a raster texture, marker fills, hand
                  lettering, the little person from the drawings
figures/f1..f5.py one function per plate, each drawn as a still or at time t
figures/flip.py   the flip-book in the outer corners of the pages
text/*.typ        the book in Typst, with refs.bib (Harvard)
drawings/         the ten drawings by Attention and Difference
fonts/            EB Garamond and Gaegu, both under the SIL Open Font License
build.py          builds everything
```

Requirements: Python 3 with `skia-python`, `numpy`, `scipy`, `pillow` and
`typst` (the Python package), and `ffmpeg` for the film. On a bare Linux
machine skia also needs `libegl1` and `libgl1`.

```
python3 build.py figs flip book   # the plates, the flip-book frames, the PDF
python3 build.py film             # the film (about twenty minutes)
python3 build.py gifs             # the loops
```

The book and its plates are drawn from a seed, 1968 by default, which the
imprint page prints as the copy's number. `SEED=1995 python3 build.py figs flip book`
draws another copy: every tremor of the line and every scatter (where the words
fall in the nomadic field, which drop is green, where the dice land) comes out
otherwise, and the relations each plate draws stay the same.

The line boils in the film: it is redrawn with a fresh tremor every third
frame, so a plate that has stopped moving keeps shivering.

## A caution about the references

Page numbers for Deleuze refer to Paul Patton's translation (Athlone, 1994).
They were given without a copy of that translation to hand and should be checked
against it before being relied on. Longer passages from Hume, Plato (Jowett),
Nietzsche (Common), Descartes (Veitch), Cervantes and Shakespeare are quoted
from public-domain texts. The short Bergson passage is quoted from memory of the
Paul and Palmer translation and should also be checked.
