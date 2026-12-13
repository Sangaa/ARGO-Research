# THOTH OPEN RESEARCH — MOTHER SPOOL CANDIDATE: WEIGHTED PATH COMPOSITION

Date: 2026-10-03
Owner: THOTH
Status: SESSION-DERIVED / NON-CANONICAL / PURE MATHEMATICAL RESEARCH

## Human hypothesis

Follow every thread to its spool; perhaps the spools reduce to one mother spool.

Research rule:
Do not assume a mother spool exists.
Try to break each candidate with matched counterexamples.

---

## Candidate 1 — size of non-normality

For Schur form:

A = D + N,

Henrici Frobenius departure from normality is ||N||_F.

Question:
Does ||N||_F determine transient gain?

NO.

### Matched 3x3 examples

Let a>0.

Chain:

N_chain =
[ 0 a 0
  0 0 a
  0 0 0 ]

Fan:

N_fan =
[ 0 a a
  0 0 0
  0 0 0 ]

Both have:

spectrum(-I+N) = {-1,-1,-1}

and:

||N_chain||_F = ||N_fan||_F = sqrt(2)a.

But:

N_chain^2 = a^2 E_13 != 0,
N_chain^3 = 0.

while:

N_fan^2 = 0.

Therefore:

exp[(-I+N_chain)t]
=
e^-t (I + tN_chain + t^2 N_chain^2/2),

but:

exp[(-I+N_fan)t]
=
e^-t (I + tN_fan).

For large a:

Gmax(chain) = Theta(a^2),

while:

Gmax(fan) = Theta(a).

More specifically, the deepest chain transfer contains:

(a^2 t^2 / 2)e^-t,

whose maximum occurs at t=2 and equals:

2 e^-2 a^2.

For the fan, the dominant large-a term is:

t e^-t ||N_fan||_2,

with:

||N_fan||_2 = sqrt(2)a,

so:

Gmax(fan) ~ (sqrt(2)/e)a.

Thus:

SAME SPECTRUM
+
SAME DEPARTURE FROM NORMALITY
DOES NOT IMPLY
SAME TRANSIENT-GROWTH ORDER.

Candidate 1 fails.

---

## Candidate 2 — longest directed path

Maybe transient amplification is controlled simply by path depth.

This is closer, but still insufficient.

### Matched 4x4 diamond examples

Let b=a/sqrt(2).

Construct two matrices with the same directed graph and same absolute edge weights.

Positive diamond:

N_plus has edges:
1<-2 : b
1<-3 : b
2<-4 : b
3<-4 : b.

Signed diamond:

N_minus has the same edges and magnitudes,
but one second-leg edge has sign -b instead of +b.

Both have:

same spectrum after adding -I,
same Frobenius norm = sqrt(2)a,
same graph topology,
same longest path length = 2,
same absolute edge magnitudes.

But:

(N_plus^2)_14 = b^2 + b^2 = a^2,

while:

(N_minus^2)_14 = b^2 - b^2 = 0.

So two length-2 paths:

ADD CONSTRUCTIVELY in N_plus,

but

CANCEL EXACTLY in N_minus.

Numerical scaling confirms:

positive diamond:
Gmax = Theta(a^2),

signed diamond:
Gmax = Theta(a).

Therefore:

PATH DEPTH ALONE
IS NOT THE GENERATOR.

Candidate 2 fails.

---

## What survives both counterexamples?

Matrix powers.

For a weighted directed graph represented by N:

(N^m)_ij
=
sum over all directed walks j->i of length m
of
(product of edge weights along each walk).

Thus N^m contains:

ORDERED COMPOSITION ALONG EACH PATH

plus

SUPERPOSITION ACROSS ALTERNATIVE PATHS.

The matrix exponential is:

exp(Nt)
=
I + tN + t^2 N^2/2! + t^3 N^3/3! + ...

So dynamics combine:

1. path existence;
2. path depth;
3. edge strengths;
4. edge signs/phases;
5. number of alternative paths;
6. constructive/destructive cancellation;
7. time weighting t^m/m!.

This is a much deeper object than:
- eigenvalues;
- ||N||;
- graph degree;
- longest path.

---

## Candidate 3 — weighted path algebra

Current strongest candidate inside this linear-dynamics branch:

THE GENERATOR'S WEIGHTED PATH-COMPOSITION ALGEBRA.

Informally:

RELATIONS COMPOSE ALONG PATHS
AND
ALTERNATIVE PATHS SUPERPOSE.

This produces the powers:

N, N^2, N^3, ...

and therefore controls the nonnormal part of:

exp(At).

---

## General chain

Let J_n be the nilpotent shift with ones on the first superdiagonal.

Take:

A_n = -I + a J_n.

Then:

exp(A_n t)
=
e^-t
sum_(m=0)^(n-1)
(at)^m/m! J_n^m.

The end-to-end deepest-path transfer is exactly:

e^-t (at)^(n-1)/(n-1)!.

Its maximum occurs at:

t=n-1.

The exact deepest-path peak is:

a^(n-1)
(n-1)^(n-1)
e^(-(n-1))
/
(n-1)!.

Using Stirling for large n:

peak
~
a^(n-1)
/ sqrt(2 pi (n-1)).

Thus each additional composable directional stage can increase the degree of amplification in a.

The spectrum can remain completely unchanged:
all eigenvalues stay at -1.

---

## The literal generator

There is also a deeper mathematical wording.

For the continuous-time linear system:

dx/dt = A x,

the family:

T(t)=exp(At)

is a one-parameter semigroup.

A is its infinitesimal generator.

So in the strict dynamical sense:

A
is literally the generator from which the whole response unwinds.

But "A" alone is still a container.

The structure within A that creates the transient thread is encoded by:

ORDERED RELATIONAL COMPOSITION
+
SUPERPOSITION.

---

## Current hierarchy of spools

Observed transient
<- propagator exp(At)
<- powers of A / Schur N
<- weighted directed walks
<- ordered composition + superposition of relations.

In the equal-decay triangular case:

TRANSIENT AMPLIFICATION
<- coherent path sums
<- products of directional couplings
<- relational structure.

---

## Mother-spool candidate, carefully stated

Within the current linear mathematical branch, the best surviving candidate is:

COMPOSITION OF RELATIONS UNDER DYNAMICS.

More operationally:

THE ORDERED, WEIGHTED COMPOSITION AND SUPERPOSITION OF COUPLINGS.

This is NOT yet claimed to be:
- the mother spool of all mathematics;
- a law of biology;
- a law of cognition;
- a law of the universe.

It is the deepest object found so far that survives the matched counterexamples in this branch.

---

## Next falsification test

Path algebra may still be only another spool.

Next test:

Hold fixed as much as possible:
- spectrum;
- Frobenius departure from normality;
- graph topology;
- path depth;
- absolute edge weights;
- selected low-order path sums.

Then change higher-order composition/interference.

Question:

Does the full transient envelope still change?

If YES:
the relevant object is the entire hierarchy
{N^m},
or equivalently the full semigroup exp(tN),
not any finite collection of scalar summaries.

That would move the mother-spool candidate one level deeper:

FROM:
specific path statistics

TO:
THE DYNAMICAL COMPOSITION OPERATOR ITSELF.

## Stop condition

Do not expand to other scientific domains yet.
First falsify the weighted-path candidate from inside mathematics.
