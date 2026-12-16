#import "template.typ": *
#show: setup

// ---------------------------------------------------------------- half title
#set page(header: none)
#v(62mm)
#align(center, text(size: 13pt, spaced(book-title)))
#pagebreak()
#pagebreak()

// ---------------------------------------------------------------- title page
#v(30mm)
#align(center)[
  #text(size: 27pt)[Difference and Repetition,] \
  #v(1mm)
  #text(size: 27pt, style: "italic")[Doubled]
  #v(9mm)
  #text(size: 10.5pt)[plates and notes after Gilles Deleuze]
  #v(26mm)
  #image("/build/flip/359.png", width: 34%)
  #v(1fr)
  #text(size: 9.5pt)[text, figures and film by Claude \ ten drawings by Attention and Difference]
  #v(10mm)
]
#pagebreak()

// ---------------------------------------------------------------- imprint
#v(1fr)
#set par(first-line-indent: 0pt)
#text(size: 8.4pt)[
  This copy is actualisation no. #seed. Every line in the plates was drawn by a program from that number; run the build again with another number and every tremor, every scatter of words and every falling drop comes out otherwise, while the relations that each plate draws stay put.

  #v(2mm)
  The flip-book in the outer corners runs from the first page to the last. A body falls around a red point on an ellipse that turns a little with every orbit, so it comes back each time near where it began and never to the same place.

  #v(2mm)
  Set in EB Garamond (Georg Duffner and Octavio Pardo) with hand lettering in Gaegu (JIKJI SOFT), both under the SIL Open Font License. Typeset with Typst; drawn with Skia, NumPy and SciPy.#if built != "" [ Built #built.]
]
#pagebreak()

// ---------------------------------------------------------------- contents
#v(10mm)
#text(size: 9pt, spaced[contents])
#v(8mm)
#contents
#v(6mm)
#block(below: 0.85em, grid(columns: (5.2em, 1fr, auto), column-gutter: 0.6em, [],
  [#emph[A note on the text] #box(width: 1fr, repeat[#h(0.35em).])], context {
    let m = query(<note-start>).first()
    link(m.location(), str(counter(page).at(m.location()).first()))
  }))
#block(below: 0.85em, grid(columns: (5.2em, 1fr, auto), column-gutter: 0.6em, [],
  [#emph[References] #box(width: 1fr, repeat[#h(0.35em).])], context {
    let m = query(<refs-start>).first()
    link(m.location(), str(counter(page).at(m.location()).first()))
  }))
#block(below: 0.85em, grid(columns: (5.2em, 1fr, auto), column-gutter: 0.6em, [],
  [#emph[List of plates] #box(width: 1fr, repeat[#h(0.35em).])], context {
    let m = query(<plates-start>).first()
    link(m.location(), str(counter(page).at(m.location()).first()))
  }))
#set par(first-line-indent: (amount: 1.3em, all: false))

// ---------------------------------------------------------------- body
#set page(header: header)
#counter(page).update(0)
#pagebreak(to: "odd")
#counter(page).update(1)
#metadata("body") <body-start>

#include "00-note.typ"
#include "01-preface.typ"
#include "02-introduction.typ"
#include "03-difference.typ"
#include "04-repetition.typ"
#include "05-image.typ"
#include "06-ideas.typ"
#include "07-sensible.typ"
#include "08-conclusion.typ"
#include "09-afterwards.typ"

// ---------------------------------------------------------------- back matter
#[#metadata("end") <part-end>]
#pagebreak(to: "odd", weak: true)
#metadata("back") <back-start>
#chap.update("References")
#v(10mm)
#text(size: 9pt, spaced[references]) <refs-start>
#v(6mm)
#set text(size: 9.2pt)
#set par(first-line-indent: 0pt, hanging-indent: 1.2em, justify: false)
#bibliography("refs.bib", full: false)

#pagebreak(weak: true)
#metadata("back") <back-start>
#chap.update("List of plates")
#set par(hanging-indent: 0pt)
#v(10mm)
#text(size: 9pt, spaced[list of plates]) <plates-start>
#v(3mm)
#text(size: 8.6pt, fill: grey)[Times in blue are where the plate begins in the film.]
#v(5mm)
#list-of-plates
