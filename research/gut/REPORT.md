# Autonomous research loop: grand unified theories

**Result in one line.** This is not a grand unified theory. It is three exact results about which matter such a theory
can contain, each checked by two independent programs. One corrects a natural "minimal model" claim. None is confirmed
as new physics.

"Find the GUT" is not a problem this loop can run. Its only arbiter is experiment, above all proton decay, where the
best limit is tau/B(p -> e+ pi0) > 2.4e34 years ([Super-Kamiokande 2020](https://arxiv.org/abs/2010.16098)). That is
a terminal check, not a search signal. The matter content of a GUT is integer arithmetic, so that part was searched.

## Yield

**3 distinct tier-1 results** (cards G1, G2, G3) from 80 sealed claims, in 8 s of arbiter time. The 80 are 32 claims,
36 attempts to refute the obvious G1 formula, and 12 known-false canaries. 52 passed, but most are the same result at
different N, so they count once per card.

| Card | Result | Status against the literature |
|---|---|---|
| G1 | The smallest chiral anomaly-free matter for SU(N) has dimension 27 (N=3), 34 (N=4) and min(3N(N-3)/2, N(N+8)) for N >= 5 | Statement not found in a limited search; both contents are long known. Likely an easy corollary of known tables |
| G2 | The smallest unreplicated three-family content is SU(6), dimension 101. With complex irreps only it is SU(7), dimension 133 | 133 is [Kim 2015](https://arxiv.org/abs/1503.03104), who calls it minimal. The 101 case was not found |
| G3 | 15 is the smallest chiral anomaly-free matter for any simple gauge group, attained only by SU(5) with 10 + 5bar | Probably folklore. No explicit proof found |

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

## How far to trust this

- **Canaries:** 12 known-false claims in all, none passed. Two are a false lemma given to Lean, of which one is
  uninformative because that version of the file was already failing.
- **Arbiters:** A uses the Weyl dimension formula and a cubic polynomial index; B uses hook-content and U(1) branching.
  They agree on all 1,419 irreps compared and disagreed on no claim. G2 shows that agreement does not rule out a shared
  misreading of the question.
- **Skeptic (tier 2):** a different model, shown claims and certificates only. It rechecked G1 to N = 60 with its own code.
- **Isolation is by process, not by privilege.** One account wrote the claims, the arbiters and the ledger. The hash chain
  detects edits, not a full rewrite.
- **Order of work:** the preregistration was committed before the arbiters were written, but I ran the arbiters once as a
  test before sealing the claims. The sealed values were therefore already known to me.
- **One logged Lean failure** was an unused-variable warning treated as an error. The fixed file is a new claim.
- **Novelty** was checked on arXiv and INSPIRE by title and by the citations of the 1982 paper, not exhaustively.

## Next problem cards

Ranked by how cheaply a sound arbiter can settle them. Importance is your call.

| # | Problem | Known | Arbiter | Risk |
|---|---|---|---|---|
| 1 | Smallest *irreducible* chiral anomaly-free representation of SU(N) | 1,357,824 for SU(5); none for SU(3), SU(4) ([Gripaios and Nguyen 2024](https://arxiv.org/abs/2409.15430)). Searched in 1982 to dimension 4e9 and SU(16) | Exhaustive integer search; both arbiters already exist | Little physics payoff |
| 2 | G1 for product groups SU(M) x SU(N), with bifundamentals | [Product irreps studied in 2025](https://arxiv.org/abs/2501.09860); minimal dimension not found | Same, plus a mixed-anomaly check | Low |
| 3 | Lightest extra matter that unifies the couplings above the proton-decay scale | [One-loop, SU(5) irreps up to dimension 50, 2014](https://arxiv.org/abs/1409.0805) | Interval arithmetic with measured inputs, so noise is low but not zero | Two-loop and threshold effects can change the answer |
| 4 | Certified vacuum of a minimal SO(10) Higgs potential | Not researched here | Sum-of-squares certificates | High ambition, most setup |

I recommend 2 and 3 together: 2 extends a working arbiter, and 3 connects to experiment.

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
if `lean` is installed. Claims and rules: `PREREG.md`, `PREREG-2.md`. Every verdict: `ledger/ledger.jsonl`.
