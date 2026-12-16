// Page design for "Difference and Repetition, Doubled".

#let paper = rgb(254, 254, 254)
#let ink = rgb(17, 17, 17)
#let blue = rgb(21, 109, 216)
#let red = rgb(204, 28, 30)
#let grey = rgb(120, 120, 120)

#let book-title = "Difference and Repetition, Doubled"
#let stamps = json("/build/film-stamps.json")
#let seed = sys.inputs.at("seed", default: "1968")
#let built = sys.inputs.at("built", default: "")

#let chap = state("chap", none)
#let flip-frames = 360

#let sc(body) = text(tracking: 0.06em, smallcaps(lower(body)))
#let spaced(body) = text(tracking: 0.16em, smallcaps(lower(body)))

#let mmss(s) = {
  let m = calc.floor(s / 60)
  let r = calc.floor(calc.rem(s, 60))
  str(m) + ":" + if r < 10 { "0" + str(r) } else { str(r) }
}

// pages that fall between the end of one part and the opener of the next
#let is-blank(p) = {
  let ends = query(<part-end>).map(m => m.location().page())
  let opens = (query(<opener>) + query(<back-start>)).map(m => m.location().page())
  ends.any(e => {
    let nxt = opens.filter(o => o > e)
    nxt.len() > 0 and e < p and p < nxt.first()
  })
}

#let is-opener(p) = (query(<opener>) + query(<back-start>)).any(m => m.location().page() == p)
#let in-body() = {
  let first = query(<body-start>)
  first.len() > 0 and here().page() >= first.first().location().page()
}

#let header = context {
  let p = here().page()
  if not in-body() or is-opener(p) or is-blank(p) { return }
  let n = counter(page).display()
  set text(size: 8.4pt)
  if calc.even(p) {
    grid(columns: (auto, 1fr), align: (left, right), n, spaced(book-title))
  } else {
    let c = chap.get()
    grid(columns: (1fr, auto), align: (left, right), spaced(if c == none { "" } else { c }), n)
  }
}

#let flipbook = context {
  let p = here().page()
  let k = calc.rem(p - 1, flip-frames)
  let img = image("/build/flip/" + str(k) + ".png", width: 13mm)
  if calc.odd(p) {
    place(bottom + right, dx: -7mm, dy: -6mm, img)
  } else {
    place(bottom + left, dx: 7mm, dy: -6mm, img)
  }
}

#let setup(body) = {
  set document(title: book-title, author: "Claude, with drawings by Attention and Difference")
  set page(
    width: 6in, height: 9in, fill: paper, binding: left,
    margin: (inside: 21mm, outside: 23mm, top: 24mm, bottom: 27mm),
    header: header, header-ascent: 38%, foreground: flipbook,
  )
  set text(font: "EB Garamond", size: 10.7pt, fill: ink, lang: "en", region: "GB",
           number-type: "old-style", hyphenate: true)
  set par(justify: true, leading: 0.68em, spacing: 0.68em,
          first-line-indent: (amount: 1.3em, all: false))
  show heading.where(level: 2): it => {
    v(1.1em, weak: true)
    block(sticky: true, below: 0.9em, text(size: 10.7pt, weight: "regular", spaced(it.body)))
  }
  show heading.where(level: 3): it => {
    v(0.9em, weak: true)
    block(sticky: true, below: 0.7em, text(size: 10.7pt, weight: "regular", style: "italic", it.body))
  }
  set footnote.entry(separator: line(length: 20%, stroke: 0.4pt))
  show footnote.entry: set text(size: 8.6pt)
  show ref: it => {
    if it.element != none and it.element.func() == figure and it.element.kind == "plate" {
      let n = counter(figure.where(kind: "plate")).at(it.element.location()).first()
      let word = if it.supplement == auto { [plate] } else { it.supplement }
      link(it.element.location(), [#word~#n])
    } else { it }
  }
  set bibliography(style: "harvard-cite-them-right", title: none)
  body
}

// A block quotation: the source at length, then the reference on its own line.
#let bq(src, body) = {
  v(0.4em)
  pad(left: 1.4em, right: 0.6em, block[
    #set text(size: 9.8pt)
    #set par(first-line-indent: 0pt, leading: 0.64em)
    #body
    #if src != none { linebreak(); h(1fr); text(size: 9pt, src) }
  ])
  v(0.4em)
}

// A plate. `src` is a path under /build/fig or /drawings.
#let plate(src, title, strain, id: none, credit: none, lbl: none, float: true, width: 100%) = {
  let film = if id != none and id in stamps { stamps.at(id) } else { none }
  let fig = [
    #figure(
      if type(src) == str { image(src, width: width) } else { src },
      kind: "plate", supplement: [Plate], numbering: "1", gap: 0.7em,
      caption: figure.caption(position: bottom, separator: none, title),
    ) #lbl
    #metadata((title: title, film: film, credit: credit)) <plate-meta>
  ]
  let note = {
    set text(size: 8.8pt)
    set par(first-line-indent: 0pt, justify: true, leading: 0.6em)
    if credit != none { align(center, text(fill: grey, credit)); v(0.3em) }
    if strain != none { [_Where it strains._ #strain] }
  }
  let content = block(breakable: false, width: 100%, {
    show figure.caption: it => context {
      set text(size: 9.2pt)
      let n = it.counter.display(it.numbering)
      block(width: 100%, grid(columns: (auto, 1fr, auto), column-gutter: 0.8em, align: (left, left, right),
        spaced[Plate #n], emph(it.body),
        if film != none { text(fill: blue, size: 8.4pt, [film #mmss(film)]) } else { [] }))
    }
    fig
    v(0.2em)
    note
  })
  if float { place(top, float: true, clearance: 1.6em, content) } else { content }
}

// A part of the book opens on a recto: number, date, title, the occasion of the date.
#let part(number, date, title, occasion, opener: none) = {
  [#metadata("end") <part-end>]
  pagebreak(to: "odd", weak: true)
  [#metadata((number: number, date: date, title: title)) <opener>]
  chap.update(title)
  v(14mm)
  text(size: 8.6pt, spaced(number))
  v(5mm)
  block(text(size: 34pt, date))
  v(3mm)
  block(text(size: 16pt, style: "italic", title))
  v(3mm)
  block(width: 82%, text(size: 9pt, fill: grey, occasion))
  v(1fr)
  if opener != none { opener }
  v(4mm)
  pagebreak()
}

#let contents = context {
  for m in query(<opener>) {
    let v = m.value
    let pg = counter(page).at(m.location()).first()
    block(below: 0.85em, grid(columns: (5.2em, 1fr, auto), column-gutter: 0.6em,
      text(size: 9.4pt, v.date),
      [#text(size: 8.6pt, spaced(v.number)) #h(0.4em) #emph(v.title) #box(width: 1fr, repeat[#h(0.35em).])],
      link(m.location(), str(pg))))
  }
}

#let list-of-plates = context {
  let ms = query(<plate-meta>)
  for (i, m) in ms.enumerate() {
    let v = m.value
    let pg = counter(page).at(m.location()).first()
    block(below: 0.62em, grid(columns: (1.8em, 1fr, auto, 2.4em), column-gutter: 0.5em,
      align: (right, left, right, right),
      text(size: 9pt, str(i + 1)),
      [#text(size: 9.6pt, v.title)#if v.credit != none { text(size: 8.4pt, fill: grey, [ (drawing)]) }],
      if v.film != none { text(size: 8.4pt, fill: blue, mmss(v.film)) } else { [] },
      text(size: 9.4pt, str(pg))))
  }
}
