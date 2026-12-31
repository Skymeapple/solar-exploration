# Lean proofs of lemmas from liuxiv:2612.0205v3

The paper is Jihao Liu, *Global Langlands reciprocity and functoriality over function fields*
(<https://jihaoliu.org/abs/2612.0205/>, version 3, 531 pages).

**This is not a formalization of the main theorems.** Theorems 1.2 and 1.3 (functoriality and
reciprocity) are neither proved nor stated here, and nothing here is evidence that they are correct.
Their proof uses automorphic representations of reductive groups, L-groups, excursion operators,
geometric Satake, and sheaves and D-modules on the stack of G-bundles, which Mathlib does not have.

What is proved, without `sorry` and with only Lean's three standard axioms:

| Paper | Lean | Coverage |
| --- | --- | --- |
| Lemma 4.1 | `Differential.even_order_derivative` | Only the local computation for `p = 2`: `dx` has even order in a Laurent series field. Divisors on curves and odd `p` are not included |
| Lemma 7.2 (2) | `ConjDual.exists_sign`, `ConjDual.sign_indep` | Complete, for any group with a subgroup of index two and any algebraically closed field |
| Lemma 7.2 (3) | `ConjDual.asai_change_s`, `ConjDual.asai_semisimple`, `ConjDual.asai_invariants` | Independence of `s`; the invariants, as linear forms. Semisimplicity only under the hypothesis that the restriction to `E` is semisimple, which the paper gets from the theorem on tensor products in characteristic zero |
| Lemma 7.2 (4) | `ConjDual.det_asai_inert`, `ConjDual.asai_of_mem` | The determinant formula (7.1) for an inert place, and the tensor product description for a split place. Places, Frobenius elements and L-functions are not modelled |
| Lemma 8.4 | `Unitary.lemma_8_4` | For the groups of rational points: normality, the homomorphism, its surjectivity and its kernel. Connected and split as an algebraic group is not included |
| Lemma 11.1 (2), (3) | `CenterTorus.basis`, `CenterTorus.lemma_11_1_3`, `CenterTorus.two_kappa`, `CenterTorus.even_iff`, `CenterTorus.kappa_fixed`, `CenterTorus.typeD4`, `CenterTorus.typeE6`, `CenterTorus.typeE7` | The statements on characters and cocharacters: the basis, `κ`, `2κ = 2ϱ^∨ + ζ`, and `n_i = 3, 8, 14`. The algebraic groups are not modelled, so parts (1) and (4) are not included |
| Lemma 17.7 | `FiniteCodim.lemma_17_7`, `FiniteCodim.lemma_17_7'` | Complete, for any left noetherian algebra of countable dimension in place of `D(Y) ⊗ B`. That `D(Y) ⊗ B` is such an algebra is not proved |
| Lemma 19.12 | `Minuscule.D4.lemma_19_12`, `Minuscule.E6.lemma_19_12` | Complete, for Δ = C₃, S₃ (D₄) and C₂ (E₆) |
| Lemma 19.8 (1) | `Gauge.regular`, `Gauge.iso_extends` | Complete for matrices, over any commutative ℚ-algebra. Connections on torsors, and parts (2) onwards, are not included |
| Lemma 21.10 (1) | `Monodromy.lemma_21_10_1` | Complete for matrices `t = τ τ'` with `τ ^ (ℓ ^ k) → 1` and `τ'` of finite order prime to `ℓ`. This splitting of inertia, and the action of Frobenius on `τ` and `τ'`, are inputs |
| Lemma 21.10 (2) | `Monodromy.lemma_21_10_2` | Complete for matrices `g`, `s`, `n` with the properties in part (1), including the `ℓ`-adic power `d_b`. Tangential base points, and independence of the order of `s_b` from the parameter `z_b`, are not modelled |
| Lemma 22.1 (1.b), (1.c) | `Torus.frob_mem`, `Torus.frob_indep`, `Torus.frob_finite_order`, `Torus.one_sub_isogeny` | (b) for abstract groups, assuming a power of Frobenius lies in the subgroup. (c) for a split torus, assuming finitely many fixed points. Not (1.a) or (2) |
| Lemma 22.11 (3) | `Exterior.alternating_trace_ne_zero` | Only the last step, the trace formula and its non-vanishing, assuming the absolute values of the eigenvalues |

Lemma 7.2 (1), on Zariski closures and reductive groups, is not included.

## Where the proofs differ from the paper

* **Lemma 7.2 (4).** The paper reduces to diagonalizable matrices by density. Here the matrix is made
  triangular, and the determinant is computed block by block.
* **Lemma 8.4.** The paper gets surjectivity by passing to `E ⊗ E`. Here an element `b` of `𝔲_r` is
  lifted explicitly by `(1 + a b)(1 - ā b)⁻¹` with `a + ā = 1`, which works in every characteristic.
* **Lemma 21.10 (2).** The paper uses an open pro-`ℓ` subgroup and the `ℓ`-adic logarithm. Here the
  power is a limit in a compact group, and its exponent is found by successive approximation.
* **Lemma 17.7.** The paper shows that a simple submodule has only scalar endomorphisms. Here the
  resolvents are applied to one vector, which avoids division algebras.
* **Lemma 19.12.** The paper computes `Rel / Rel'` from the root system. Here the class of `[λ]`
  modulo `Rel'` is shown to be an affine function of `λ`. This reduces the lemma to a few
  congruences, with explicit certificates that Lean's kernel checks.

## Modelling choices to check when reviewing

* In Lemma 19.12, roots are the vectors obtained from the simple roots by simple reflections for
  Mathlib's `CartanMatrix.D 4` and `CartanMatrix.E 6`. Weights are integer vectors in the basis of
  fundamental weights, and Δ is a group of permutations of the nodes that preserve the matrix.
* In Lemma 7.2, `k^d ⊗ k^d` is the space of `d × d` matrices with `x ⊗ y = x yᵀ`. The lemmas
  `asai_of_mem` and `asai_s` show that the action is the one in the paper.
* In Lemma 19.8, an isomorphism of connections is a horizontal matrix with a horizontal inverse.
* In Lemma 21.10, `exp` is Mathlib's `IsNilpotent.exp`. `IsPadicPow ℓ x e y` says that `x ^ k` tends
  to `y` as the natural number `k` tends to `e` in `ℤ_ℓ`.

Build with `lake exe cache get` and `lake build Langlands` in `proofs/`.
