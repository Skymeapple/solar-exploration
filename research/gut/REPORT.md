# Autonomous research loop: grand unified theories

**Result in one line.** This is not a grand unified theory. It is seven results about the matter such a theory can
contain, each checked by two independent programs. Five are exact. Two are exact only within the one-loop approximation.
Four guesses made along the way were refuted. None of the results is confirmed as new.

"Find the GUT" is not a problem this loop can run. Its only arbiter is experiment, above all proton decay, where the
best limit is tau/B(p -> e+ pi0) > 2.4e34 years ([Super-Kamiokande 2020](https://arxiv.org/abs/2010.16098)). That is
a terminal check, not a search signal. The matter content of a GUT is integer arithmetic, so that part was searched.

## Yield

**7 distinct tier-1 results** (cards G1, G2, G3, P1, P2, U1, U2) from 187 sealed claims, in 45 s of arbiter time. The 187
are 94 claims, 70 attempts to refute the obvious formulas, and 23 known-false canaries. 113 passed, but most are one
result at different group sizes or error margins, so they count once per card.

| Card | Result | Status against the literature |
|---|---|---|
| G1 | The smallest chiral anomaly-free matter for SU(N) has dimension 27 (N=3), 34 (N=4) and min(3N(N-3)/2, N(N+8)) for N >= 5 | Statement not found in a limited search; both contents are long known. Likely an easy corollary of known tables |
| G2 | The smallest unreplicated three-family content is SU(6), dimension 101. With complex irreps only it is SU(7), dimension 133 | 133 is [Kim 2015](https://arxiv.org/abs/1503.03104), who calls it minimal. The 101 case was not found |
| G3 | 15 is the smallest chiral anomaly-free matter for any simple gauge group, attained only by SU(5) with 10 + 5bar | Probably folklore. No explicit proof found |
| P1 | Table of the smallest content that chirally ties SU(M) to SU(N), 2 <= M <= N <= 10 | Table not found in a limited search |
| P2 | Over all semisimple groups the smallest chiral matter has dimension 14: one Standard Model family without its SU(3) x SU(2) singlet | Not found. Closest: [Frampton and Mohapatra 1993](https://arxiv.org/abs/hep-ph/9312230), 15 when a U(1) is included |
| U1 | One loop: the lightest extra matter that unifies the couplings above 5e15 GeV has 21 degrees of freedom | Not found. The content is unusual |
| U2 | Same, using only SU(5)-type multiplets: 25 degrees of freedom | The content is part of the SU(5) model of [Bajc and Senjanovic 2006](https://arxiv.org/abs/hep-ph/0612029). A minimality statement was not found |

Notation: [k] is the rank-k antisymmetric irrep, {2} the rank-2 symmetric one. Dimension counts left-handed Weyl
components. "Chiral" means not equivalent to its own conjugate.

### G1: one SU(5)-like family stops being the smallest option at SU(25)

The usual generalization of a Standard Model family, [2] + (N-4)[1bar], has dimension 3N(N-3)/2. I expected it to be
the minimum for every N. **The search refuted that at N = 26**, where {2} + [2bar] + 8[1bar] has 884 components
against 897. The two tie at N = 25 (825 each), and above that the second always wins.

| N | 3 | 4 | 5 | 6 | 7 | 8 | 10 | 24 | 25 | 26 | 40 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| minimum | 27 | 34 | **15** | 27 | 42 | 60 | 105 | 756 | 825 (two ways) | 884 | 1920 |

- SU(3) has two minimizers: 6bar + 7(3), and 2(6) + 15bar. SU(4) has one: 20 + 10bar + 4.
- Proof for N >= 9. (a) Irrep dimension increases with every Dynkin label
  ([proved here](https://arxiv.org/abs/2507.12348)). So any irrep other than [1], [2], {2}, the adjoint and conjugates
  is at least as large as one of: [k] with 3 <= k <= N-3, w1+w2, w1+w(N-2), 2w2, w2+w(N-2), 3w1, 2w1+w(N-1).
  (b) Those are all at least dim [3], which exceeds the bound. (c) What is left is a two-integer minimization.
  Steps (b) and (c) are in `lean/Gut.lean`, except C(N,k) >= C(N,3), which is standard. Step (a) and the dimension
  formulas fed to Lean are not formalized. For N = 3..40 both arbiters search exhaustively, relying only on (a).
- Context: both contents are rows of the asymptotically free catalog of Eichten, Kang and Koh (1982), restated by
  [Beck and Draper 2026](https://arxiv.org/abs/2609.21129) (R2 and R7). I read the abstract of the 1982 paper, not its text.

### G2: the "minimal" three-family model depends on one convention

Rules: antisymmetric irreps only, exactly three net SU(5) families, multiplicities with no common divisor (so not three
copies of one set).

- **Complex irreps only:** the minimum over all N is 133, at SU(7) with [3] + 2[2] + 8[1bar], unique. This is Kim's
  model; the exhaustive check over all N is the addition. Minima for N = 7..16:
  133, 156, 165, 245, 341, 454, 611, 903, 1265, 1704.
- **Allowing the self-conjugate [N/2]:** the minimum is **101**, at SU(6) with [3] + 3[2] + 6[1bar], unique. The 20 of
  SU(6) is one pseudoreal irrep, not a vector-like pair, so "remove vector-like pairs" does not remove it.

The 101 case is a weak model: the 20 adds no net family and serves only to break the common divisor of (3, 6). So it is
best read as showing that the no-common-divisor rule alone does not enforce real family unification.

**The preregistered conjecture (133) is therefore refuted as worded.** Both arbiters missed this, because I wrote both
with the same blind spot. The isolated skeptic caught it. Iteration 2 was then preregistered and run separately.

### G3: the SU(5) family is the smallest chiral matter there is

The search covers every SU(N), SO(4k+2) and E6; no other simple group has complex irreps. Next come SO(10) with 16, then
27 for SU(3), SU(6) and E6. Arbiter B takes the SO and E6 spinor dimensions from a textbook formula, so only arbiter A
computes them.

### P2: without hypercharge, the smallest chiral matter is a Standard Model family

Allow any connected semisimple gauge group, with any number of factors and no U(1). The smallest chiral anomaly-free
matter has dimension **14**, one less than the SU(5) family of G3. The only solution is SU(3) x SU(2) with
(3,2) + 2(3bar,1) + (1,2): the quark doublet, two antiquarks and the lepton doublet. The one missing piece is the
right-handed electron, which SU(3) x SU(2) does not see.

The arbiters check all products of up to three SU(n). The argument for the rest:

1. Take a chiral content of dimension <= 14. Some net complex irrep has a factor r that is a complex irrep of SU(n >= 3),
   because the other candidates start at 16 (SO(10)) and 27 (E6).
2. By G3 that SU(n) alone cannot be chiral below 15. Write the content as a sum of r x V_r; then V_r and V_rbar have equal
   dimension but are not conjugate. One-dimensional representations are trivial, so that dimension is at least 2.
3. So 4 dim r <= 14, giving n = 3, dim V_r = 2 and 12 components used. Either an SU(2) doublet faces two singlets, or
   doublets of two different SU(2)s face each other.
4. Each such SU(2) has three doublets, which Witten's anomaly forbids. Two components are left: enough for one doublet in
   the first case (total 14), not for the two needed in the second.

Sp(2n) groups with n >= 2 also have a Witten anomaly that the preregistration leaves out. It could only exclude more.

### P1: smallest matter that ties two groups together

Smallest dimension that includes a net complex irrep charged under both factors:

| M, N | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|
| **2** | 14 | 16 | 22 | 24 | 30 | 32 | 38 | 40 |
| **3** | 27 | 27 | 42 | 45 | 48 | 57 | 66 | 75 |
| **4** |  | 42 | 58 | 66 | 70 | 70 | 86 | 98 |
| **5** |  |  | 70 | 81 | 95 | 96 | 96 | 120 |
| **6** |  |  |  | 105 | 119 | 125 | 126 | 126 |
| **7** |  |  |  |  | 147 | 157 | 159 | 160 |
| **8** |  |  |  |  |  | 176 | 195 | 197 |
| **9** |  |  |  |  |  |  | 225 | 237 |
| **10** |  |  |  |  |  |  |  | 270 |

- **M = 2:** 4N, plus one extra doublet when N is odd.
- **The obvious formula fails.** A bifundamental plus the antifundamentals that cancel it costs 3MN. For M >= 3 that is the
  minimum only for (3,3) and (7,7); two-index irreps are cheaper everywhere else.
- **N = M + 4 is special.** (M,Nbar) + {2}bar + [2] cancels with no fundamentals at all and costs 2M^2 + 8M + 6. For M = 1
  the same formula gives the SU(5) family plus a singlet.
- **The preregistered conjecture was refuted at one entry.** I expected fundamentals, bifundamentals, [2] and {2} always to
  suffice. For SU(3) x SU(4) the generator proposed 33, and both arbiters found **27**: (3,6) + (6bar,1) + (3,1). It uses the
  real 6 of SU(4), an irrep the generator did not have (it skipped [2] for SU(4), which has no anomaly). The other 43 entries held.

### U1 and U2: the lightest matter that unifies the couplings

The Standard Model couplings do not meet. Which extra particles, at least 1 TeV heavy, make them meet above 5e15 GeV (the
proton-decay criterion of [Cebola et al. 2014](https://arxiv.org/abs/1409.0805))? At one loop this is a linear program, so
each candidate is either solved or excluded exactly. Inputs are PDG values with 3 sigma intervals. "Cost" counts real
degrees of freedom.

| Card | Allowed extra matter | Least cost | Only content that achieves it |
|---|---|---|---|
| U1 | any irrep, any size, no fractional charges | **21** | colour-octet Majorana fermion + real scalar weak quintuplet |
| U2 | only irreps from the 5, 10, 15, 24 of SU(5) | **25** | colour-octet and weak-triplet Majorana fermions + real scalar weak triplet |

- **The unification scale is boxed in.** At one loop both contents reach at most 1.03e16 GeV, about twice the required
  minimum. Proton lifetime grows as the fourth power of that scale, so the one-loop window is about a factor of 18 wide.
- **Something should be light.** For M_G >= 5e15 GeV the U2 triplet fermion must be below about 22 TeV at one loop and
  about 120 TeV at two loops. The U1 quintuplet must be below 12 TeV and about 700 TeV. The octet can sit near 1e8 GeV.
  Bajc and Senjanovic find the light triplet in their model too.

**How exact is it?** Exact at one loop only, and the preregistered error test shows real sensitivity. Widening each
1/alpha_i by delta to mimic higher-order effects lowers the minimum:

| delta | 0 | 1/2 | 1 | 3/2 |
|---|---|---|---|---|
| U1, M_G >= 5e15 | 21 | 21 | 17 | 13 |
| U1, M_G >= 1e16 | 21 | 21 | 21 | 21 |
| U2, M_G >= 5e15 | 25 | 22 | 22 | 14 |
| U2, M_G >= 1e16 | 25 | 25 | 22 | 22 |

By the preregistered rule both minima are therefore **model-dependent**. Uniqueness also fails for delta > 0.

A two-loop scan (`twoloop.py`, tier 2, floating point, no Yukawa couplings) is more favourable. Both winners still pass,
reaching 6.3e16 GeV (U1) and 1.7e16 GeV (U2). None of the cheaper contents reaches 5e15 GeV; the best get to 1.5e15 (U1)
and 2.6e15 (U2). The scan covered every maximal cheaper set that unifies with delta = 5/2: 82 and 273 of them, of which 12
and 88 never meet at any scale. The two-loop U1 figure is the least reliable, because a quintuplet has large two-loop terms.

Not included: superheavy threshold corrections, extra gauge bosons, chiral extra families, and any reason for these
particles to be light.

## How far to trust this

- **Canaries:** 23 known-false claims in all, none passed. Two are a false lemma given to Lean, of which one is
  uninformative because that version of the file was already failing.
- **Arbiters:** A uses the Weyl dimension formula and a cubic polynomial index; B uses hook-content and U(1) branching.
  They agree on all 1,419 irreps compared and disagreed on no claim.
  For U1 and U2, A is an exact simplex and B uses exact dual certificates. On one canary A said fail and B said unknown. G2 shows that agreement does not rule out a shared
  misreading of the question.
- **Skeptic (tier 2):** a different model, shown claims and certificates only. It rechecked G1 to N = 60 with its own code.
  A second fresh one rechecked every P1 entry and P2 over 127 groups, and found both sound.
  A third confirmed U1 and U2 by two methods and corrected the largest M_G from 1.04e16 to 1.03e16 GeV, because the
  arbiters treat two correlated inputs as independent.
- **Isolation is by process, not by privilege.** One account wrote the claims, the arbiters and the ledger. The hash chain
  detects edits, not a full rewrite.
- **Order of work, iteration 1:** the preregistration was committed before the arbiters were written, but I ran the arbiters once as a
  test before sealing the claims. The sealed values were therefore already known to me.
  Iteration 3 did not repeat this: its claims were sealed before its arbiters ran, except the one
  correction at SU(3) x SU(4), which came from a logged refutation.
- **One logged Lean failure** was an unused-variable warning treated as an error. The fixed file is a new claim.
- **Novelty** was checked on arXiv and INSPIRE by title and by the citations of the 1982 paper, not exhaustively.

## Next problem cards

Ranked by how cheaply a sound arbiter can settle them. Importance is your call.

| # | Problem | Known | Arbiter | Risk |
|---|---|---|---|---|
| 1 | Smallest *irreducible* chiral anomaly-free representation of SU(N) | 1,357,824 for SU(5); none for SU(3), SU(4) ([Gripaios and Nguyen 2024](https://arxiv.org/abs/2409.15430)). Searched in 1982 to dimension 4e9 and SU(16) | Exhaustive integer search; both arbiters already exist | Little physics payoff |
| 2 | P1 for all M and N: a closed formula with proof | Table to N = 10 above | Lean, as for G1 | Case analysis may be long |
| 3 | U2 with superheavy thresholds from a definite SU(5) model | Two-loop scan above | Interval arithmetic; the thresholds add free parameters | The minimum may dissolve |
| 4 | Certified vacuum of a minimal SO(10) Higgs potential | Not researched here | Sum-of-squares certificates | High ambition, most setup |

I recommend stopping the search here and having a specialist judge novelty, P2 first: it is exact, short and easy to check.

Set aside, because no cheap sound arbiter exists: the proton lifetime itself, the string landscape, unification with
gravity, and the origin of the fermion masses. No publication-growth ranking is given: OpenAlex counts for "grand
unified" jump from 93 (2024) to 839 (2026), while INSPIRE title counts stay between 17 and 34 a year, so the OpenAlex
rise looks like an indexing effect.

## Reproduce

```bash
python3 research/gut/loop.py replay
```

```bash
python3 research/gut/loop.py crosscheck
```

`replay` checks the hash chain, reruns every arbiter and rebuilds `ledger/known.json`. It rechecks the Lean verdict only
if `lean` is installed. Claims and rules: `PREREG.md`, `PREREG-2.md`, `PREREG-3.md`,
`PREREG-4.md`. Every verdict: `ledger/ledger.jsonl`.
