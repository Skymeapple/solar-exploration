# Preregistration, iteration 3: product groups

Frozen before the generator and the arbiters were written.

Conventions, stated because iteration 1 failed on one. All fermions are left-handed Weyl. "Net content" means the
representation after removing every pair {r, rbar} with r complex. Self-conjugate irreps are never removed, and are
allowed with any multiplicity. "Anomaly-free" means zero cubic index for each SU(n >= 3) factor and an even Witten
index for each SU(2) factor. Mixed anomalies between two non-abelian simple factors vanish identically, because
generators are traceless; the card in REPORT.md that asked for a mixed-anomaly check was mistaken. No U(1) factors.

## Card P1: smallest content that chirally ties SU(M) to SU(N)
Let p(M,N) be the least dimension of an anomaly-free net content of SU(M) x SU(N) that contains at least one complex
irrep charged under both factors.
- Without that condition the answer is just the smaller single-factor minimum of card G1.
- Vector-like pairs do not count as tying the factors. If they did, 10 + 5bar plus one pair would qualify.
- Criterion: p(M,N) with witness and exhaustive lower bound over all irreps, for 2 <= M <= N <= 10, N >= 3.
- Conjecture to attack: the minimum always uses only fundamentals, bifundamentals, [2] and {2}, that is, the values
  proposed by a generator restricted to those irreps are never beaten.
- Naive conjecture to attack: for M >= 3, p(M,N) = 3MN, the bifundamental plus the antifundamentals that cancel it.
- Hand-derived exception: SU(N) x SU(N+4) with bifundamental + {2}bar + [2]bar has 2N^2 + 8N + 6 < 3N(N+4).

## Card P2: smallest chiral anomaly-free matter for any semisimple group
Any number of simple factors, no condition that they are tied together.
- Conjecture to attack: 14, attained only by SU(3) x SU(2) with (3,2) + 2(3bar,1) + (1,2). That is one Standard Model
  family without its SU(3) x SU(2) singlet.
- Criterion: exhaustive machine check for products of up to three SU(n) factors, plus a written argument for the rest.

Yield: P1 and P2 count at most once each.
