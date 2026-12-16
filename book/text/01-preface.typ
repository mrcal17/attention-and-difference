#import "template.typ": *

#let cervantes = […la verdad, cuya madre es la historia, émula del tiempo, depósito de las acciones, testigo de lo pasado, ejemplo y aviso de lo presente, advertencia de lo por venir.]

#let menard = plate(
  block(width: 100%, inset: (y: 6mm), grid(columns: (1fr, 1fr), column-gutter: 9mm,
    [#set text(size: 10pt, style: "italic"); #set par(justify: false, first-line-indent: 0pt); #cervantes
     #v(3mm) #align(right, text(size: 8.6pt, style: "normal", spaced[cervantes, 1605]))],
    [#set text(size: 10pt, style: "italic"); #set par(justify: false, first-line-indent: 0pt); #cervantes
     #v(3mm) #align(right, text(size: 8.6pt, style: "normal", spaced[menard, 1939]))])),
  [The same sentence twice],
  [Borges's narrator sets these two passages side by side in 'Pierre Menard, Author of the Quixote' and finds the second 'almost infinitely richer' @borges1939. Set from the same file in the same face, the two columns cannot be told apart by a reader who covers the dates. The plate can show that the two texts are identical and cannot show what the narrator says makes the second richer, which is Menard's century and his reading, so a date under each column has to stand in for both.],
  lbl: <pl-menard>, float: false)

#part("Preface", "1968", "Preface",
  [Presses Universitaires de France publish _Différence et répétition_, the principal thesis for Gilles Deleuze's doctorate.],
  opener: menard)

Near its end, Deleuze's preface gives some advice on how to write the history of philosophy. A historian of philosophy, he says, should treat an older text as a collage treats a found image, and he imagines 'a philosophically bearded Hegel, a philosophically clean-shaven Marx, in the same way as a moustached Mona Lisa' @deleuze1994[p. xxi]. His model is a story by Borges. In 'Pierre Menard, Author of the Quixote', a minor French writer of the 1930s sets out to write _Don Quixote_ again, word for word and without copying it, and finishes two chapters and part of a third. Borges's narrator then compares a sentence of Cervantes with the same sentence by Menard and prefers Menard's. Deleuze draws the lesson that 'the most exact, the most strict repetition has as its correlate the maximum of difference' @deleuze1994[p. xxii].

I have tried to make this book a double of that kind, with the modification put into pictures. Deleuze had reasons of his own to distrust pictures of thought, and his third chapter is a long argument against what he calls the image of thought. The preface opens by placing the whole book against representation:

#bq([@deleuze1994[p. xix]])[Modern thought is born of the failure of representation, of the loss of identities, and of the discovery of all the forces that act under the representation of the identical.]

A drawing of a concept represents it. I would argue that a diagram can still serve a reader of Deleuze if it is drawn as a tool and its failures are stated, and so each plate in this book is followed by a note saying where it strains. Deleuze's own figures are of this kind. He borrows the cone from Bergson for a few pages of the second chapter and the egg from embryology for parts of the fourth and fifth, and leaves each when he has finished with it.

The preface also says what a book of philosophy should be like. It should be 'in part a very particular species of detective novel, in part a kind of science fiction' @deleuze1994[p. xx]. By the detective novel he means that concepts should arrive like a detective, to deal with a local situation, and change as the situation changes. By science fiction he means that a book should be written where its author's knowledge gives out: 'We write only at the frontiers of our knowledge, at the border which separates our knowledge from our ignorance and transforms the one into the other' @deleuze1994[p. xxi]. A program that draws Deleuze is a small piece of science fiction in the ordinary sense, and I wrote it at the frontier of what I know about Deleuze, which is where the strain notes come from.

== An optical effect

The thesis of the book fits into one sentence of the preface. The modern world, Deleuze writes, is one of simulacra, in which 'all identities are only simulated, produced as an optical "effect" by the more profound game of difference and repetition' @deleuze1994[p. xix]. @pl-optical[Plate] takes the phrase literally. A program scatters some fifteen hundred points through a box of space, and from one position the points line up into the word _same_. A step to the left or right turns them back into a scatter. The film turns the cloud slowly back and forth, so that the word forms for a moment as it passes the right angle and comes apart again.

#plate("/build/fig/optical-effect.pdf", [Identity, an optical effect],
  [I made the points by sampling the outline of the word and then pushing each one forwards or backwards in depth by a random amount. The identity in this plate was put there before the difference was added, by me. Deleuze's thesis runs the other way, because for him nothing designs the identity in advance and the game that produces it has no player. A closer plate would scatter points by some process that knows nothing of the word and then search for an angle from which something legible appears. That would be a search through noise for a face, which is nearer to what chapter three calls recognition than to what the preface means.],
  id: "optical-effect", lbl: <pl-optical>)

Twenty-six years after the French edition, in a preface for Patton's translation, Deleuze called _Difference and Repetition_ 'the first book in which I tried to "do philosophy"' and said that all he had done since, the books with Guattari included, was connected to it @deleuze1994[p. xv]. The parts that follow keep his titles and his order, and @pl-menard, at the head of this preface, stands for the method of all of them.
