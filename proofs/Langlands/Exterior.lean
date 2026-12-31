import Mathlib
/-!
# Traces on exterior powers (last step of Lemma 22.11 (3) of liuxiv:2612.0205v3)

For an endomorphism `φ` of a finite free module, the alternating sum of the traces on the exterior
powers is `det (1 - φ)`. It is nonzero if no eigenvalue of a power of `φ` is one, in particular if
all eigenvalues of `φ ^ m` have an absolute value different from one. That the operator of the lemma
has this property is a statement about Galois representations and is a hypothesis here.
-/
open Module Polynomial
namespace Langlands.Exterior

variable {R M I : Type*} [CommRing R] [AddCommGroup M] [Module R M] [Fintype I] [LinearOrder I]

/-- The trace on `⋀ᵏ M` is the sum of the principal `k × k` minors. -/
theorem trace_map (b : Basis I R M) (f : M →ₗ[R] M) (k : ℕ) :
    LinearMap.trace R _ (exteriorPower.map k f) = ∑ s ∈ Finset.univ.powersetCard k,
      ((LinearMap.toMatrix b b f).submatrix (Subtype.val : s → I) (Subtype.val : s → I)).det := by
  classical
  rw [LinearMap.trace_eq_matrix_trace R (b.exteriorPower k), Matrix.trace,
    ← Finset.sum_coe_sort (Finset.univ.powersetCard k)]
  refine Fintype.sum_equiv (Equiv.subtypeEquivRight fun s => by
    simp [Finset.mem_powersetCard, Set.powersetCard.mem_iff]) _ _ fun s => ?_
  rw [Matrix.diag_apply, LinearMap.toMatrix_apply, exteriorPower.basis_repr_apply,
    exteriorPower.basis_apply, exteriorPower.ιMulti_family, exteriorPower.map_apply_ιMulti,
    exteriorPower.ιMultiDual_apply_ιMulti, ← Matrix.det_transpose]
  have hs : s.val.card = k := s.2
  refine Eq.trans ?_ (Matrix.det_submatrix_equiv_self (s.val.orderIsoOfFin hs).toEquiv _)
  congr 1
  ext i j
  change b.repr (f (b (Set.powersetCard.ofFinEmbEquiv.symm s j)))
    (Set.powersetCard.ofFinEmbEquiv.symm s i) =
      LinearMap.toMatrix b b f (s.val.orderIsoOfFin hs i) (s.val.orderIsoOfFin hs j)
  rw [LinearMap.toMatrix_apply]
  simp [Set.powersetCard.ofFinEmbEquiv_symm_apply]

/-- The alternating sum of the traces on the exterior powers is `det (1 - f)`. -/
theorem alternating_trace [Module.Free R M] [Module.Finite R M] (b : Basis I R M)
    (f : M →ₗ[R] M) :
    ∑ k ∈ Finset.range (Fintype.card I + 1),
      (-1) ^ k * LinearMap.trace R _ (exteriorPower.map k f) = LinearMap.det (1 - f) := by
  classical
  set A := LinearMap.toMatrix b b f with hA
  set P : R[X] := (1 + (X : R[X]) • A.map C).det with hP
  have hc (k : ℕ) : P.coeff k = LinearMap.trace R _ (exteriorPower.map k f) := by
    rw [trace_map b, hP, Matrix.coeff_det_one_add_X_smul_eq_sum_minors]
  have hdeg : P.natDegree < Fintype.card I + 1 := by
    refine Nat.lt_succ_of_le (Polynomial.natDegree_le_iff_coeff_eq_zero.2 fun k hk => ?_)
    rw [hP, Matrix.coeff_det_one_add_X_smul_eq_sum_minors, Finset.powersetCard_eq_empty.2
      (by simpa using hk), Finset.sum_empty]
  have h1 : P.eval (-1) = (1 - A).det := by
    rw [hP, ← Polynomial.coe_evalRingHom, RingHom.map_det]
    congr 1
    ext i j
    by_cases hij : i = j
    · subst hij; simp [sub_eq_add_neg]
    · simp [hij, sub_eq_add_neg]
  have h2 : LinearMap.det (1 - f) = (1 - A).det := by
    rw [← LinearMap.det_toMatrix b, map_sub, LinearMap.toMatrix_one]
  rw [h2, ← h1, Polynomial.eval_eq_sum_range' hdeg]
  exact Finset.sum_congr rfl fun k _ => by rw [hc, mul_comm]

/-- **Lemma 22.11 (3)**, last step: if every eigenvalue of `φ ^ m` has absolute value different from
one, then the alternating sum of traces is `det (1 - φ)`, and it is nonzero. -/
theorem alternating_trace_ne_zero {K V : Type*} [Field K] [AddCommGroup V] [Module K V]
    (b : Basis I K V) (abv : AbsoluteValue K ℝ) (φ : V →ₗ[K] V) (m : ℕ)
    (h : ∀ x, Module.End.HasEigenvalue (φ ^ m) x → abv x ≠ 1) :
    ∑ k ∈ Finset.range (Fintype.card I + 1),
        (-1) ^ k * LinearMap.trace K _ (exteriorPower.map k φ) = LinearMap.det (1 - φ) ∧
      LinearMap.det (1 - φ) ≠ 0 := by
  have : Module.Finite K V := Module.Finite.of_basis b
  refine ⟨alternating_trace b φ, fun hdet => ?_⟩
  obtain ⟨v, hv, hv0⟩ := (Submodule.ne_bot_iff _).1
    (LinearMap.bot_lt_ker_of_det_eq_zero hdet).ne'
  have hφ : φ v = v := by
    have : v - φ v = 0 := hv
    exact (sub_eq_zero.1 this).symm
  have hpow : (φ ^ m) v = v := by
    clear h
    induction m with
    | zero => rfl
    | succ m ih => rw [pow_succ]; change (φ ^ m) (φ v) = v; rwa [hφ]
  refine h 1 (Module.End.hasEigenvalue_of_hasEigenvector (x := v) ⟨?_, hv0⟩) (map_one abv)
  rw [Module.End.mem_eigenspace_iff, hpow, one_smul]

end Langlands.Exterior
