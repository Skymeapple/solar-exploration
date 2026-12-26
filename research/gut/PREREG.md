# Preregistration: chiral matter in grand unified theories

Frozen before the arbiters were written. The committed hash of this file is `prereg_id` in the ledger.
Edits after the freeze are not allowed; a changed criterion is a new file.

Why these problems: a full GUT has no sound cheap arbiter. Proton decay is scarce and takes decades, so it is a
terminal check only. The matter-content constraints of a GUT are exact integer arithmetic, so they can be searched.

Definitions. All fermions are left-handed Weyl. A representation is *chiral* if it is not equivalent to its
conjugate, *anomaly-free* if its cubic index sums to zero. "Dimension" counts Weyl components.

## Card G1: smallest chiral anomaly-free matter for SU(N)
Let m(N) be the least dimension of a chiral anomaly-free representation of SU(N), any irreps allowed.
- Criterion: m(N) with a witness and an exhaustive lower bound for every 3 <= N <= 40, plus an all-N formula.
- Hand-derived conjecture to attack: m(N) = min(3N(N-3)/2, N(N+8)) for N >= 5.
- Naive conjecture to attack: m(N) = 3N(N-3)/2 for all N >= 5 (the generalized SU(5) family is always minimal).

## Card G2: smallest unreplicated three-family SU(N) content
Totally antisymmetric irreps only, multiplicities net of vector-like pairs, SU(5) embedded as N = 5 + singlets,
exactly 3 net (10 + 5bar) families, and gcd of the multiplicities equal to 1 (not k copies of a smaller set).
- Criterion: minimum and all minimizers for each 6 <= N <= 16, and the minimum over all N.
- Hand-derived conjecture to attack: overall minimum 133, at SU(7) with [3] + 2[2] + 8[1bar].

## Card G3: smallest chiral anomaly-free matter over all simple gauge groups
- Conjecture to attack: 15, attained only by SU(5) with 10 + 5bar (up to conjugation).

## Rules
Yield counts distinct tier-1 passes that are not corollaries of one another: G1, G2 and G3 each count at most once,
however many values of N are checked. "New to the literature" is a separate claim and needs a source check.
Two arbiters must agree, using different formulas for both the dimension and the anomaly.
Any canary that passes halts the run. Timeouts are `unknown`.
