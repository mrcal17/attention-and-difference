#import "template.typ": *

#part("Chapter four", "29 May 1832", "Ideas and the Synthesis of Difference",
  [In Paris, on the night before the duel that killed him, Évariste Galois writes to his friend Auguste Chevalier, setting out what he had found about which equations can be solved by radicals.],
  opener: plate("/build/fig/dx.pdf", [dx],
    [The plate approaches the tangent through a run of shrinking secants, which is the limit as a modern textbook teaches it. Deleuze sets aside the infinitely small, and the limit as the end of an approach, and keeps the limit only as a cut, with dx as a pure element of relation, undetermined in itself and determinable only in its relation to dy. A drawing can show that relation only at the end of an approach, so the plate draws the reading Deleuze sets aside and points at the one he wants.],
    id: "dx", lbl: <pl-dx>, float: false))

Galois was twenty when he wrote to Chevalier, and he asked him to have the letter published and to ask Jacobi or Gauss to give an opinion on the importance of the theorems, though not on their truth. The theorems concerned equations. For centuries mathematicians had looked for formulas that would solve equations of higher degree in the way the quadratic formula solves the second degree, and Abel had shown that no such general formula exists for the fifth. Galois went further and attached to each equation a group of permutations of its roots, from which it could be read whether that particular equation was solvable at all.

Deleuze takes from Abel and Galois a lesson about problems. The dogmatic image, as he describes it, treats a problem as a question waiting for its answer, which once found leaves nothing of the question behind. In Galois's method the conditions of the problem determine whether it can be solved and what its solutions will be like, and the problem has a structure that its solutions do not use up. Deleuze makes this the model of what he calls the Idea. An Idea, for him, is a problem, and a problem is a structure of differential relations and the singular points those relations determine.

== Three principles

The first principle, determinability, comes from the symbol dx. Deleuze opposes dx to not-A, the symbol of difference to the symbol of contradiction, and reads the differential calculus as the place where difference was first thought for itself. In relation to x, dx is undetermined. In relation to dy it is determinable, since dy/dx has a value even when dx and dy, taken one at a time, have none. That is the principle of reciprocal determination. The value of the relation then fixes the singular points of the curve, its maxima and minima, its points of inflection, and the singular points distribute the ordinary ones around them. That is complete determination.

@pl-dx[Plate] follows the three steps on one curve. A run of secants through the point P closes on the tangent, the labels Δx and Δy shrink with them, and at the end only the relation dy/dx remains. The singular points of the curve are marked in green.

== The throw and the problem

Deleuze's word for the moment when singular points are given is a throw of the dice. He describes an ideal game in which each throw affirms all of chance at once, and the singular points it emits are the conditions of a problem. Questions, for him, are imperatives that come from such throws. What follows from the conditions is a field, and solutions are the curves that run through it. The problem persists in all its solutions, he says, and a solution makes sense only inside the problem it answers.

@pl-problem[Plate] draws one throw. Dice fly from a cup and land at five points, which become the singular points of a field of directions. The program then computes where the field really has its zeros and classifies each zero by the kind of flow around it: a node, which draws everything in or sends everything out; a saddle, which draws in along one line and sends out along another; a focus, around which the flow spirals; a centre, around which it turns in closed loops. The blue curves are integral curves, solutions that follow the field from point to point.

#plate("/build/fig/problem.pdf", [A throw, a problem, its solutions],
  [In drawing this plate I took a side in an argument among Deleuze's readers. Manuel DeLanda reads the Idea as the state space of a dynamical system, with its singularities and attractors, and the plate is drawn on his reading. I would object that a state space belongs to a given system, closed under its equation, and Deleuze's Idea is not an equation that someone has already written down. The throw is also less chancy than it looks, since the dice land wherever a pseudo-random generator seeded from this copy's number sends them.],
  id: "problem", lbl: <pl-problem>)

Deleuze follows the mathematician and philosopher Albert Lautman closely here, and behind Lautman stands Poincaré, who sorted the singular points of differential equations by the shape of the flow around them without solving the equations. DeLanda's _Intensive Science and Virtual Philosophy_ reconstructs the whole of Deleuze's ontology in these terms: the virtual becomes a space of multiplicities defined by their singularities, and actual things are trajectories in it @delanda2002. I would argue that DeLanda makes what Deleuze took from mathematics easier to follow than Deleuze does, and pays for it by treating the Idea as a matter for science, which leaves out the third chapter's claim that a problem is what forces someone to think.

== Virtual and actual

The Idea, for Deleuze, is virtual, and he means a reality. 'The virtual is opposed not to the real but to the actual. The virtual is fully real in so far as it is virtual' @deleuze1994[p. 208]. He takes a formula from Proust, who said of certain moments of memory that they were 'real without being actual, ideal without being abstract' @deleuze1994[p. 208]. The virtual is to be kept apart from the possible. A possible resembles the real that would realise it, and the real is the possible with existence added. An actual thing does not resemble the virtual Idea it actualises.

Deleuze needs two words for the two sides, and in French he spells them with a _t_ and a _c_. 'We call the determination of the virtual content of an Idea differentiation; we call the actualisation of that virtuality into species and distinguished parts differenciation' @deleuze1994[p. 207]. @pl-differenciation[Plate] draws the difference with a system Alan Turing proposed in 1952 as a model for the way an embryo acquires its patterns @turing1952. Two chemicals react and diffuse at different speeds, and a uniform mixture breaks into a pattern. One version of such a system, the model of Peter Gray and Stephen Scott @grayscott1983, has two parameters, a feed rate and a kill rate, and John Pearson mapped in 1993 how its patterns change across them @pearson1993. In the plate the pale band is the region of the two parameters where patterns form, and six windows show what the same pair of equations does at six points in that region: spots, a labyrinth, stripes, holes, pulses and travelling solitons.

#plate("/build/fig/differenciation.pdf", [Different/ciation],
  [The plane of parameters is a space of possibilities, where each point is a possible system, so the plate risks drawing exactly the possible that Deleuze keeps apart from the virtual. The six patterns also resemble one another, and each resembles its neighbours in the plane, so the plate's own label, 'none resembling it', holds only of the equations, which no pattern resembles. The Idea in this plate is the pair of equations that Peter Gray and Stephen Scott published and I coded, and I would argue that Deleuze's Idea cannot be written down as a formula.],
  id: "differenciation", lbl: <pl-differenciation>)

== The egg

Between the Idea and the actual thing Deleuze places what he calls dramatisation, a set of spatial and temporal dynamisms that carry out the actualisation. His example is the embryo. Before an egg has organs, whole sheets of its cells fold and migrate in movements that an adult body could not survive, and these movements decide the parts and the kinds before there is anything to call a part or a kind @deleuze1994. 'The entire world is an egg', Deleuze writes @deleuze1994[p. 216].

@pl-egg[Plate] draws gastrulation, the first of these movements, in four stages. A hollow ball of cells, the blastula, has a vegetal pole, shaded in brown, whose cells are heavier than the rest. The cells at that pole flatten into a plate, the plate folds inwards, and the fold deepens until the ball has become a cup with two walls, the gastrula, and the space inside the fold will become the gut.

#plate("/build/fig/egg.pdf", [The entire world is an egg],
  [The four stages are separate states with labels underneath, and the dynamism Deleuze cares about is the movement between them, which only the film shows. The blue arrows push from outside the egg as if a hand were folding it, and the movements are the egg's own. The plate draws one generic case, closest to the invagination of a sea urchin or of amphioxus, and the ways animals gastrulate differ a great deal from one another.],
  id: "egg", lbl: <pl-egg>)
