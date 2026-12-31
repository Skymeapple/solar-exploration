# Lean proofs of three lemmas from liuxiv:2612.0205v3

The paper is Jihao Liu, *Global Langlands reciprocity and functoriality over function fields*
(<https://jihaoliu.org/abs/2612.0205/>, version 3, 531 pages).

**This is not a formalization of the main theorems.** Theorems 1.2 and 1.3 (functoriality and
reciprocity) are neither proved nor stated here, and nothing here is evidence that they are correct.
Their proof uses automorphic representations of reductive groups, L-groups, excursion operators,
geometric Satake, and sheaves and D-modules on the stack of G-bundles, which Mathlib does not have.

What is proved, without `sorry` and with only Lean's three standard axioms:

| Paper | Lean | Coverage |
| --- | --- | --- |
| Lemma 7.2 (2) | `ConjDual.exists_sign`, `ConjDual.sign_indep` | Complete, for any group with a subgroup of index two and any algebraically closed field |
| Lemma 7.2 (3) | `ConjDual.asai_invariants` | Only the last assertion, as a statement on invariant linear forms. Independence of `s` and semisimplicity are not included |
| Lemma 8.4 | `Unitary.lemma_8_4` | For the groups of rational points: normality, the homomorphism, its surjectivity and its kernel. Connected and split as an algebraic group is not included |
| Lemma 19.12 | `Minuscule.D4.lemma_19_12`, `Minuscule.E6.lemma_19_12` | Complete, for Δ = C₃, S₃ (D₄) and C₂ (E₆) |

Lemma 7.2 (1) and (4) are not included.

## Where the proofs differ from the paper

* **Lemma 8.4.** The paper gets surjectivity by passing to `E ⊗ E`. Here an element `b` of `𝔲_r` is
  lifted explicitly by `(1 + a b)(1 - ā b)⁻¹` with `a + ā = 1`, which works in every characteristic.
* **Lemma 19.12.** The paper computes `Rel / Rel'` from the root system. Here the class of `[λ]`
  modulo `Rel'` is shown to be an affine function of `λ`. This reduces the lemma to a few
  congruences, with explicit certificates that Lean's kernel checks.

## Modelling choices to check when reviewing

* In Lemma 19.12, roots are the vectors obtained from the simple roots by simple reflections for
  Mathlib's `CartanMatrix.D 4` and `CartanMatrix.E 6`. Weights are integer vectors in the basis of
  fundamental weights, and Δ is a group of permutations of the nodes that preserve the matrix.
* In Lemma 7.2, `k^d ⊗ k^d` is the space of `d × d` matrices with `x ⊗ y = x yᵀ`. The lemmas
  `asai_of_mem` and `asai_s` show that the action is the one in the paper.

Build with `lake exe cache get` and `lake build Langlands` in `proofs/`.
