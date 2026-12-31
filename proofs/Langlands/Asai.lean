import Langlands.ConjugateDual
/-!
# Further properties of Asai representations (Lemma 7.2 (3), (4) of liuxiv:2612.0205v3)

* `asai_change_s`: up to isomorphism, `As^±(ρ)` does not depend on `s`.
* `asai_semisimple`: `As^±(ρ)` is semisimple if its restriction to `E` is. (The paper then uses that
  the tensor product of semisimple representations is semisimple in characteristic zero, which is
  not proved here.)
* `det_asai_inert`: the Euler factor at an inert place, formula (7.1). At a split place the
  decomposition group lies in `E`, and the statement is `asai_of_mem`.
-/
open Matrix
namespace Langlands.ConjDual

variable {Γ k : Type*} [Group Γ] [Field k] {d : ℕ} {E : Subgroup Γ}
  {ρ : E →* Matrix (Fin d) (Fin d) k} {hE : E.index = 2} {s : Γ}

/-! ### Independence of `s` -/

/-- **Lemma 7.2 (3)**, first assertion. If `s` is replaced by `a s` with `a ∈ E`, then
`1 ⊗ ρ(a)`, which is `M ↦ M ρ(a)ᵀ`, is an isomorphism from the old Asai representation to the
new one. It is bijective since `ρ(a)` is invertible. -/
theorem asai_change_s (hs : s ∉ E) (a : E) (has : (a : Γ) * s ∉ E) {e : k} (he : e * e = 1) :
    IsUnit (ρ a) ∧ ∀ γ M, asai hE (a * s) has ρ e he γ (M * (ρ a)ᵀ) =
      asai hE s hs ρ e he γ M * (ρ a)ᵀ := by
  refine ⟨(Group.isUnit a).map ρ, fun γ M => ?_⟩
  change asaiFun hE (a * s) has ρ e γ _ = asaiFun hE s hs ρ e γ M * _
  by_cases hγ : γ ∈ E
  · simp only [asaiFun, hγ, dite_true]
    have h1 : ρ ⟨a * s * γ * (a * s)⁻¹, conj_mem hE _ hγ⟩ * ρ a =
        ρ a * ρ ⟨s * γ * s⁻¹, conj_mem hE s hγ⟩ := by
      rw [← map_mul, ← map_mul]; congr 1; ext; simp [mul_assoc]
    have h2 := congrArg transpose h1
    rw [transpose_mul, transpose_mul] at h2
    rw [← mul_assoc (ρ _) M, mul_assoc _ (ρ a)ᵀ, h2, ← mul_assoc]
  · simp only [asaiFun, hγ, dite_false, smul_mul_assoc, transpose_mul, transpose_transpose]
    congr 1
    have hsγ : s * γ ∈ E := by rw [Subgroup.mul_mem_iff_of_index_two hE]; tauto
    have hγs : γ * s⁻¹ ∈ E := by
      rw [Subgroup.mul_mem_iff_of_index_two hE, inv_mem_iff]; tauto
    have hγs' : γ * (a * s)⁻¹ ∈ E := by
      rw [Subgroup.mul_mem_iff_of_index_two hE, inv_mem_iff]; tauto
    have hsγ' : a * s * γ ∈ E := by rw [Subgroup.mul_mem_iff_of_index_two hE]; tauto
    have h1 : ρ ⟨γ * (a * s)⁻¹, hγs'⟩ * ρ a = ρ ⟨γ * s⁻¹, hγs⟩ := by
      rw [← map_mul]; congr 1; ext; simp [mul_assoc]
    have h2 : ρ ⟨a * s * γ, hsγ'⟩ = ρ a * ρ ⟨s * γ, hsγ⟩ := by
      rw [← map_mul]; congr 1; ext; simp [mul_assoc]
    rw [h2, transpose_mul, ← h1]
    simp only [mul_assoc]

/-! ### Semisimplicity -/

/-- If `2 ≠ 0` and the restriction of `V` to a subgroup of index two is semisimple, then `V` is
semisimple. -/
theorem semisimple_of_index_two {W : Type*} [AddCommGroup W] [Module k W] (hE : E.index = 2)
    (h2 : (2 : k) ≠ 0) (V : Representation k Γ W)
    (hV : Representation.IsSemisimpleRepresentation (V.comp E.subtype : Representation k E W)) :
    Representation.IsSemisimpleRepresentation V := by
  obtain ⟨s, hs⟩ : ∃ s, s ∉ E := by
    by_contra h
    push Not at h
    rw [(Subgroup.eq_top_iff' E).2 h, Subgroup.index_top] at hE
    omega
  refine ⟨fun A => ?_⟩
  let A' : Subrepresentation (V.comp E.subtype : Representation k E W) :=
    ⟨A.toSubmodule, fun g v hv => A.apply_mem_toSubmodule g hv⟩
  obtain ⟨B', hB'⟩ := hV.exists_isCompl A'
  have hc : IsCompl A.toSubmodule B'.toSubmodule := by
    constructor
    · rw [Submodule.disjoint_def]
      intro x hx hx'
      have : x ∈ (A' ⊓ B') := ⟨hx, hx'⟩
      rw [hB'.inf_eq_bot] at this
      exact this
    · rw [codisjoint_iff, Submodule.eq_top_iff']
      intro x
      have : x ∈ (A' ⊔ B') := by rw [hB'.sup_eq_top]; trivial
      exact this
  -- the `E`-equivariant projection
  let p : W →ₗ[k] W := A.toSubmodule.projection B'.toSubmodule hc
  have pA (x) (hx : x ∈ A.toSubmodule) : p x = x := Submodule.projection_apply_of_mem_left hc hx
  have pB (x) (hx : x ∈ B'.toSubmodule) : p x = 0 :=
    (Submodule.projection_apply_eq_zero_iff hc).2 hx
  have pmem (x) : p x ∈ A.toSubmodule := Submodule.projection_apply_mem hc x
  have pE (h : Γ) (hh : h ∈ E) (x) : p (V h x) = V h (p x) := by
    obtain ⟨y, hy, z, hz, rfl⟩ := Submodule.mem_sup.1
      (show x ∈ A.toSubmodule ⊔ B'.toSubmodule by rw [hc.sup_eq_top]; trivial)
    have hz' : V h z ∈ B'.toSubmodule := B'.apply_mem_toSubmodule ⟨h, hh⟩ hz
    rw [map_add, map_add, map_add, pA y hy, pB z hz, pA _ (A.apply_mem_toSubmodule h hy), pB _ hz',
      add_zero, add_zero]
  have Vm (a b : Γ) (x) : V a (V b x) = V (a * b) x := by rw [map_mul]; rfl
  let q : W →ₗ[k] W := (2 : k)⁻¹ • (p + V s ∘ₗ p ∘ₗ V s⁻¹)
  have hq (x) : q x = (2 : k)⁻¹ • (p x + V s (p (V s⁻¹ x))) := rfl
  have qA (x) (hx : x ∈ A.toSubmodule) : q x = x := by
    rw [hq, pA x hx, pA _ (A.apply_mem_toSubmodule _ hx), Vm, mul_inv_cancel, map_one]
    change (2 : k)⁻¹ • (x + x) = x
    rw [← two_smul k, smul_smul, inv_mul_cancel₀ h2, one_smul]
  have qmem (x) : q x ∈ A.toSubmodule :=
    Submodule.smul_mem _ _ (Submodule.add_mem _ (pmem _) (A.apply_mem_toSubmodule _ (pmem _)))
  have qΓ (γ : Γ) (x) : q (V γ x) = V γ (q x) := by
    have hm {a b : Γ} := Subgroup.mul_mem_iff_of_index_two hE (a := a) (b := b)
    have hi {a : Γ} : a⁻¹ ∈ E ↔ a ∈ E := inv_mem_iff
    -- `V a p V a⁻¹` depends only on the coset `a E`
    have key {a b : Γ} (hab : b⁻¹ * a ∈ E) (x) : V a (p (V a⁻¹ x)) = V b (p (V b⁻¹ x)) := by
      have h1 : V b⁻¹ x = V (b⁻¹ * a) (V a⁻¹ x) := by rw [Vm]; simp
      rw [h1, pE _ hab, Vm]; simp
    have e1 : p (V γ x) = V γ (V γ⁻¹ (p (V γ x))) := by rw [Vm]; simp
    have e2 (a : Γ) : V a (p (V a⁻¹ (V γ x))) = V γ (V (γ⁻¹ * a) (p (V (γ⁻¹ * a)⁻¹ x))) := by
      rw [Vm, Vm]; simp
    have e3 := e2 1
    have p1 (x) : p x = V 1 (p (V 1⁻¹ x)) := by simp
    rw [hq, hq, map_smul, map_add, p1 (V γ x), e2, e2, p1 x]
    congr 1
    by_cases hγ : γ ∈ E
    · rw [key (a := γ⁻¹ * 1) (b := 1) (by simpa using hγ) x,
        key (a := γ⁻¹ * s) (b := s) (by rw [hm, hm, hi, hi]; tauto) x]
    · rw [key (a := γ⁻¹ * 1) (b := s) (by rw [hm, hm, hi, hi]; simp [hs, hγ]) x,
        key (a := γ⁻¹ * s) (b := 1) (by rw [hm, hm, hi, hi]; simp [hs, hγ, one_mem]) x, add_comm]
  let B : Subrepresentation V :=
    ⟨LinearMap.ker q, fun g v hv => by
      rw [LinearMap.mem_ker] at hv ⊢; rw [qΓ, hv, map_zero]⟩
  refine ⟨B, ⟨?_, ?_⟩⟩
  · rw [disjoint_iff]
    refine SetLike.ext fun x => ⟨fun hx => ?_, fun hx => ?_⟩
    · have h1 : q x = 0 := hx.2
      rw [qA x hx.1] at h1
      rw [h1]; exact (⊥ : Subrepresentation V).toSubmodule.zero_mem
    · have h1 : x = 0 := hx
      rw [h1]; exact (A ⊓ B).toSubmodule.zero_mem
  · rw [codisjoint_iff]
    refine SetLike.ext fun x => ⟨fun _ => trivial, fun _ => ?_⟩
    change x ∈ A.toSubmodule ⊔ LinearMap.ker q
    refine Submodule.mem_sup.2 ⟨q x, qmem x, x - q x, ?_, by abel⟩
    rw [LinearMap.mem_ker, map_sub, qA _ (qmem x), sub_self]

/-- **Lemma 7.2 (3)**, second assertion, given that `ρ ⊗ ρ^s` is semisimple. -/
theorem asai_semisimple (hs : s ∉ E) {e : k} (he : e * e = 1) (h2 : (2 : k) ≠ 0)
    (h : Representation.IsSemisimpleRepresentation
      ((asai hE s hs ρ e he).comp E.subtype : Representation k E (Matrix (Fin d) (Fin d) k))) :
    Representation.IsSemisimpleRepresentation (asai hE s hs ρ e he) :=
  semisimple_of_index_two hE h2 _ h

/-! ### Euler factors -/

/-- Over an algebraically closed field, an endomorphism has a lower triangular matrix. -/
lemma exists_triangular_basis [IsAlgClosed k] (n : ℕ) : ∀ (V : Type _) [AddCommGroup V] [Module k V]
    [FiniteDimensional k V] (f : V →ₗ[k] V), Module.finrank k V = n →
    ∃ b : Module.Basis (Fin n) k V, ∀ i j, i < j → b.repr (f (b j)) i = 0 := by
  induction n with
  | zero => exact fun V _ _ _ f h => ⟨Module.finBasisOfFinrankEq k V h, fun i => i.elim0⟩
  | succ n ih =>
    intro V _ _ _ f h
    have : Nontrivial V := Module.nontrivial_of_finrank_pos (R := k) (by omega)
    have : Nontrivial (Module.Dual k V) := Module.nontrivial_of_finrank_pos (R := k)
      (by rw [Subspace.dual_finrank_eq]; omega)
    obtain ⟨μ, hμ⟩ := Module.End.exists_eigenvalue (K := k) (f.dualMap : Module.End k (Module.Dual k V))
    obtain ⟨φ, hφ⟩ := hμ.exists_hasEigenvector
    have hφ0 : φ ≠ 0 := hφ.2
    have hφf (x) : φ (f x) = μ * φ x := LinearMap.congr_fun hφ.apply_eq_smul x
    let W := LinearMap.ker φ
    have hW : ∀ x ∈ W, f x ∈ W := fun x hx => by
      rw [LinearMap.mem_ker] at hx ⊢; rw [hφf, hx, mul_zero]
    obtain ⟨y, hy⟩ : ∃ y, φ y ≠ 0 := by
      by_contra h0; push Not at h0; exact hφ0 (LinearMap.ext h0)
    have hdim : Module.finrank k W = n := by
      have h1 := LinearMap.finrank_range_add_finrank_ker φ
      have h2 : LinearMap.range φ = ⊤ := LinearMap.range_eq_top.2 fun c =>
        ⟨(c / φ y) • y, by simp [hy]⟩
      rw [h2, finrank_top, Module.finrank_self] at h1
      change 1 + Module.finrank k W = _ at h1
      omega
    obtain ⟨b, hb⟩ := ih W (f.restrict hW) hdim
    let B : Module.Basis (Fin (n + 1)) k V := Module.Basis.mkFinCons y b
      (fun c x hx h0 => by
        have := congrArg φ h0
        rw [map_add, map_smul, LinearMap.mem_ker.1 hx] at this
        simpa [hy] using this)
      (fun z => ⟨-(φ z / φ y), by
        rw [LinearMap.mem_ker]; simp [hy]⟩)
    have hB (i : Fin n) : B i.succ = b i := by simp [B, Module.Basis.coe_mkFinCons]
    refine ⟨B, fun i j hij => ?_⟩
    obtain ⟨j, rfl⟩ := Fin.exists_succ_eq.2 (Fin.ne_zero_of_lt hij)
    have h1 : f (B j.succ) = ∑ l, b.repr (f.restrict hW (b j)) l • B l.succ := by
      have h2 := congrArg Subtype.val (b.sum_repr (f.restrict hW (b j)))
      simp only [hB]
      refine h2.symm.trans ?_
      exact map_sum W.subtype _ _
    rw [h1]
    simp only [map_sum, map_smul, Module.Basis.repr_self, FunLike.coe_sum, Finset.sum_apply,
      _root_.smul_apply, Finsupp.single_apply, smul_eq_mul]
    refine Finset.sum_eq_zero fun l _ => ?_
    split_ifs with hl
    · subst hl
      rw [hb l j (Fin.succ_lt_succ_iff.1 hij), zero_mul]
    · rw [mul_zero]

lemma exists_triangular [IsAlgClosed k] (A : Matrix (Fin d) (Fin d) k) :
    ∃ P T : Matrix (Fin d) (Fin d) k, IsUnit P ∧ A * P = P * T ∧ ∀ i j, i < j → T i j = 0 := by
  obtain ⟨b, hb⟩ := exists_triangular_basis d (Fin d → k) A.mulVecLin (by simp)
  have hP : IsUnit (Matrix.of fun i j => b j i) := by
    have h1 : (Matrix.of fun i j => b j i) = (Pi.basisFun k (Fin d)).toMatrix b := by
      ext i j; simp [Module.Basis.toMatrix_apply]
    rw [h1]
    have := Module.Basis.invertibleToMatrix (Pi.basisFun k (Fin d)) b
    exact isUnit_of_invertible _
  refine ⟨_, Matrix.of fun i j => b.repr (A.mulVecLin (b j)) i, hP, ?_, hb⟩
  ext i j
  have h2 := congrFun (b.sum_repr (A.mulVecLin (b j))) i
  rw [Matrix.mul_apply, Matrix.mul_apply]
  simp only [Finset.sum_apply, Pi.smul_apply, smul_eq_mul] at h2
  simp only [Matrix.of_apply]
  rw [show ∑ l, A i l * b j l = A.mulVecLin (b j) i from rfl, ← h2]
  exact Finset.sum_congr rfl fun _ _ => mul_comm _ _

/-- The map `x ⊗ y ↦ y ⊗ A x` on `k^d ⊗ k^d`. -/
def swapOp (A : Matrix (Fin d) (Fin d) k) :
    Matrix (Fin d) (Fin d) k →ₗ[k] Matrix (Fin d) (Fin d) k where
  toFun M := Mᵀ * Aᵀ
  map_add' M N := by simp [add_mul]
  map_smul' a M := by simp

/-- The matrix of `1 - z • swapOp A`. -/
def swapMat (A : Matrix (Fin d) (Fin d) k) (z : k) : Matrix (Fin d × Fin d) (Fin d × Fin d) k :=
  Matrix.of fun x y => (if x = y then 1 else 0) - z * (if y.2 = x.1 then A x.2 y.1 else 0)

lemma det_swapOp (A : Matrix (Fin d) (Fin d) k) (z : k) :
    LinearMap.det (1 - z • swapOp A) = (swapMat A z).det := by
  rw [← LinearMap.det_toMatrix (Matrix.stdBasis k (Fin d) (Fin d))]
  congr 1
  ext ⟨i, j⟩ ⟨p, q⟩
  rw [LinearMap.toMatrix_apply, Matrix.stdBasis_eq_single]
  change (Matrix.single p q 1 - z • ((Matrix.single p q 1)ᵀ * Aᵀ) : Matrix (Fin d) (Fin d) k) i j = _
  rw [← transpose_mul, Matrix.sub_apply, Matrix.smul_apply, transpose_apply, Matrix.mul_apply]
  simp only [swapMat, Matrix.of_apply, Matrix.single_apply, Prod.mk.injEq, smul_eq_mul]
  congr 1
  · exact if_congr (by constructor <;> rintro ⟨rfl, rfl⟩ <;> exact ⟨rfl, rfl⟩) rfl rfl
  · congr 1
    by_cases h : q = i
    · simp [h]
    · simp [h]

/-- The determinant only depends on the similarity class of `A`. -/
lemma det_swapOp_conj {A T P : Matrix (Fin d) (Fin d) k} (hP : IsUnit P) (h : A * P = P * T)
    (z : k) : LinearMap.det (1 - z • swapOp A) = LinearMap.det (1 - z • swapOp T) := by
  obtain ⟨u, rfl⟩ := hP
  set Q : Matrix (Fin d) (Fin d) k := (u⁻¹ : (Matrix (Fin d) (Fin d) k)ˣ).val
  have uQ : u.val * Q = 1 := u.mul_inv
  have Qu : Q * u.val = 1 := u.inv_mul
  have uQt : Qᵀ * u.valᵀ = 1 := by rw [← transpose_mul, uQ, transpose_one]
  have Qut : u.valᵀ * Qᵀ = 1 := by rw [← transpose_mul, Qu, transpose_one]
  let c : Matrix (Fin d) (Fin d) k ≃ₗ[k] Matrix (Fin d) (Fin d) k :=
    { toFun := fun M => u.val * M * u.valᵀ
      invFun := fun M => Q * M * Qᵀ
      left_inv := fun M => by
        change Q * (u.val * M * u.valᵀ) * Qᵀ = M
        calc _ = (Q * u.val) * M * (u.valᵀ * Qᵀ) := by simp only [mul_assoc]
          _ = M := by rw [Qu, Qut, one_mul, mul_one]
      right_inv := fun M => by
        change u.val * (Q * M * Qᵀ) * u.valᵀ = M
        calc _ = (u.val * Q) * M * (Qᵀ * u.valᵀ) := by simp only [mul_assoc]
          _ = M := by rw [uQ, uQt, one_mul, mul_one]
      map_add' := fun M N => by simp [mul_add, add_mul]
      map_smul' := fun a M => by simp }
  rw [← LinearMap.det_conj (1 - z • swapOp T) c]
  congr 1
  refine LinearMap.ext fun M => ?_
  obtain ⟨N, rfl⟩ := c.surjective M
  have h1 : swapOp A (c N) = c (swapOp T N) := by
    change (u.val * N * u.valᵀ)ᵀ * Aᵀ = u.val * (Nᵀ * Tᵀ) * u.valᵀ
    have h2 := congrArg transpose h
    rw [transpose_mul, transpose_mul] at h2
    simp only [transpose_mul, transpose_transpose, mul_assoc, h2]
  change c N - z • swapOp A (c N) = c ((1 - z • swapOp T) (c.symm (c N)))
  rw [c.symm_apply_apply, h1]
  change _ = c (N - z • swapOp T N)
  rw [map_sub, map_smul]

/-- A lower triangular matrix may be replaced by its diagonal. -/
lemma det_swapMat_triangular {T : Matrix (Fin d) (Fin d) k} (hT : ∀ i j, i < j → T i j = 0)
    (z : k) : (swapMat T z).det = (swapMat (Matrix.diagonal fun i => T i i) z).det := by
  let b : Fin d × Fin d → ℕᵒᵈ := fun x => OrderDual.toDual (x.1.val + x.2.val)
  have h1 : (swapMat T z).BlockTriangular b := by
    rintro ⟨i, j⟩ ⟨p, q⟩ h
    have h : i.val + j.val < p.val + q.val := h
    simp only [swapMat, Matrix.of_apply, Prod.mk.injEq]
    rw [ite_eq_right (by rintro ⟨rfl, rfl⟩; omega)]
    split_ifs with hq
    · rw [hT j p (by rw [Fin.lt_def]; subst hq; omega)]; simp
    · simp
  have h2 : (swapMat (Matrix.diagonal fun i => T i i) z).BlockTriangular b := by
    rintro ⟨i, j⟩ ⟨p, q⟩ h
    have h : i.val + j.val < p.val + q.val := h
    simp only [swapMat, Matrix.of_apply, Prod.mk.injEq]
    rw [ite_eq_right (by rintro ⟨rfl, rfl⟩; omega)]
    split_ifs with hq
    · rw [Matrix.diagonal_apply_ne _ (by rintro rfl; subst hq; omega)]; simp
    · simp
  rw [h1.det, h2.det]
  refine Finset.prod_congr rfl fun a _ => ?_
  congr 1
  ext ⟨⟨i, j⟩, hx⟩ ⟨⟨p, q⟩, hy⟩
  have h : i.val + j.val = p.val + q.val := congrArg OrderDual.ofDual (hx.trans hy.symm)
  change (if (i, j) = (p, q) then 1 else 0) - z * (if q = i then T j p else 0) =
    (if (i, j) = (p, q) then 1 else 0) -
      z * (if q = i then Matrix.diagonal (fun i => T i i) j p else 0)
  by_cases hq : q = i
  · obtain rfl : j = p := by apply Fin.ext; subst hq; omega
    simp [hq]
  · simp [hq]

/-- The determinant for a diagonal matrix. -/
lemma det_swapMat_diagonal (t : Fin d → k) (z : k) :
    (swapMat (Matrix.diagonal t) z).det =
      (∏ a, (1 - t a * z)) * ∏ a, ∏ b ∈ Finset.Ioi a, (1 - t a * t b * z ^ 2) := by
  let b : Fin d × Fin d → Fin d ×ₗ Fin d := fun x => toLex (min x.1 x.2, max x.1 x.2)
  have hb (x y : Fin d × Fin d) (h : y.2 = x.1) (h' : x.2 = y.1) : b x = b y := by
    simp only [b, h, h', min_comm, max_comm]
  have hM : (swapMat (Matrix.diagonal t) z).BlockTriangular b := by
    intro x y h
    simp only [swapMat, Matrix.of_apply]
    rw [ite_eq_right (by rintro rfl; exact lt_irrefl _ h)]
    split_ifs with hq
    · rw [Matrix.diagonal_apply_ne _ (fun h' => h.ne' (hb x y hq h'))]; simp
    · simp
  rw [hM.det]
  -- the determinant of the block of `{m, M}`
  have hdiag (m : Fin d) :
      ((swapMat (Matrix.diagonal t) z).toSquareBlock b (toLex (m, m))).det = 1 - t m * z := by
    have hu (x : {x // b x = toLex (m, m)}) : x = ⟨(m, m), by simp [b]⟩ := by
      obtain ⟨⟨i, j⟩, hx⟩ := x
      have h := Prod.ext_iff.1 (toLex.injective hx)
      simp only at h
      have hi : i = m := le_antisymm (h.2 ▸ le_max_left i j) (h.1 ▸ min_le_left i j)
      have hj : j = m := le_antisymm (h.2 ▸ le_max_right i j) (h.1 ▸ min_le_right i j)
      simp [hi, hj]
    let _ : Unique {x // b x = toLex (m, m)} := ⟨⟨⟨(m, m), by simp [b]⟩⟩, hu⟩
    rw [Matrix.det_unique, hu default]
    simp [swapMat, mul_comm]
  have hoff (m M : Fin d) (hmM : m < M) :
      ((swapMat (Matrix.diagonal t) z).toSquareBlock b (toLex (m, M))).det =
        1 - t m * t M * z ^ 2 := by
    let f : Fin 2 → {x // b x = toLex (m, M)} :=
      ![⟨(m, M), by simp [b, hmM.le]⟩, ⟨(M, m), by simp [b, hmM.le]⟩]
    have hf : Function.Bijective f := by
      constructor
      · intro i j h
        fin_cases i <;> fin_cases j <;> simp [f, hmM.ne, hmM.ne'] at h ⊢
      · rintro ⟨⟨i, j⟩, hx⟩
        have h := Prod.ext_iff.1 (toLex.injective hx)
        simp only at h
        rcases le_total i j with hij | hij
        · rw [min_eq_left hij, max_eq_right hij] at h
          exact ⟨0, by simp [f, h.1, h.2]⟩
        · rw [min_eq_right hij, max_eq_left hij] at h
          exact ⟨1, by simp [f, h.1, h.2]⟩
    rw [← Matrix.det_submatrix_equiv_self (Equiv.ofBijective f hf), Matrix.det_fin_two]
    simp [f, Matrix.toSquareBlock_def, swapMat, hmM.ne, hmM.ne']
    ring
  have himg : Finset.univ.image b =
      (Finset.univ.sigma fun a : Fin d => Finset.Ici a).image fun x => toLex (x.1, x.2) := by
    ext x
    simp only [Finset.mem_image, Finset.mem_univ, true_and, Finset.mem_sigma, Finset.mem_Ici]
    constructor
    · rintro ⟨y, rfl⟩
      exact ⟨⟨min y.1 y.2, max y.1 y.2⟩, min_le_max, rfl⟩
    · rintro ⟨⟨m, M⟩, h, rfl⟩
      exact ⟨(m, M), by simp only [b, min_eq_left h, max_eq_right h]⟩
  rw [himg, Finset.prod_image (by
    rintro ⟨a, b⟩ _ ⟨a', b'⟩ _ h
    have := Prod.ext_iff.1 (toLex.injective h)
    simp only at this
    rw [this.1, this.2]), Finset.prod_sigma, ← Finset.prod_mul_distrib]
  refine Finset.prod_congr rfl fun a _ => ?_
  rw [← Finset.insert_Ioi a, Finset.prod_insert (by simp), hdiag]
  congr 1
  exact Finset.prod_congr rfl fun c hc => hoff a c (Finset.mem_Ioi.1 hc)

/-- The characteristic determinant of `x ⊗ y ↦ y ⊗ A x`, for any enumeration `t` of the
eigenvalues of `A`. -/
theorem det_swap [IsAlgClosed k] (A : Matrix (Fin d) (Fin d) k) (t : Fin d → k)
    (ht : A.charpoly = ∏ a, (Polynomial.X - Polynomial.C (t a))) (z : k) :
    LinearMap.det (1 - z • swapOp A) =
      (∏ a, (1 - t a * z)) * ∏ a, ∏ b ∈ Finset.Ioi a, (1 - t a * t b * z ^ 2) := by
  obtain ⟨P, T, hP, hAP, hT⟩ := exists_triangular A
  -- the diagonal of `T` is a permutation of `t`
  have hchar : A.charpoly = ∏ a, (Polynomial.X - Polynomial.C (T a a)) := by
    have h1 := Matrix.C_det_mul_charpoly_of_mul_eq_mul hAP
    have h2 : Polynomial.C P.det ≠ 0 :=
      Polynomial.C_ne_zero.2 ((Matrix.isUnit_iff_isUnit_det P).1 hP).ne_zero
    rw [mul_left_cancel₀ h2 h1, ← Matrix.charpoly_transpose]
    exact Matrix.charpoly_of_isUpperTriangular _ fun i j h => hT j i h
  have hms : Finset.univ.val.map t = Finset.univ.val.map fun a => T a a := by
    have h1 (u : Fin d → k) : (∏ a, (Polynomial.X - Polynomial.C (u a))).roots =
        Finset.univ.val.map u := by
      rw [← Polynomial.roots_multiset_prod_X_sub_C (Finset.univ.val.map u), Multiset.map_map]
      rfl
    rw [← h1, ← h1, ← ht, hchar]
  obtain ⟨σ, hσ⟩ : ∃ σ : Equiv.Perm (Fin d), ∀ a, t (σ a) = T a a := by
    classical
    have h1 (c : k) : Fintype.card {a // T a a = c} = Fintype.card {a // t a = c} := by
      have h2 := congrArg (Multiset.count c) hms
      rw [Multiset.count_map, Multiset.count_map] at h2
      rw [Fintype.card_subtype, Fintype.card_subtype]
      simp only [eq_comm (b := c)]
      exact h2.symm
    exact ⟨Equiv.ofFiberEquiv fun c => Fintype.equivOfCardEq (h1 c), fun a =>
      Equiv.ofFiberEquiv_map _ a⟩
  rw [det_swapOp_conj hP hAP, det_swapOp, det_swapMat_triangular hT, ← det_swapMat_diagonal t,
    ← det_swapOp, ← det_swapOp]
  -- a permutation matrix conjugates the two diagonal matrices
  refine (det_swapOp_conj (P := (σ⁻¹).permMatrix k) ?_ ?_ z).symm
  · rw [Matrix.isUnit_iff_isUnit_det, Matrix.det_permutation]
    exact ((Equiv.Perm.sign _).isUnit.map (Int.castRingHom k))
  · ext i j
    rw [Matrix.diagonal_mul, Matrix.mul_diagonal]
    simp only [Equiv.Perm.permMatrix, PEquiv.toMatrix_apply, Equiv.toPEquiv_apply, ← hσ]
    by_cases h : σ⁻¹ i = j
    · subst h; simp
    · simp [show ¬ (Equiv.symm σ) i = j from h]

/-- **Lemma 7.2 (4)**, inert case. In the paper `s = Frob_v`, `s² = Frob_w`, and the Euler factor
of `As^±(ρ)` is the inverse of the left hand side at `z = q_v^{-z}`; the right hand side is (7.1),
where `t` enumerates the eigenvalues of `ρ(s²)`. -/
theorem det_asai_inert [IsAlgClosed k] (hs : s ∉ E) {e : k} (he : e * e = 1) (t : Fin d → k)
    (ht : (ρ (sq hE s)).charpoly = ∏ a, (Polynomial.X - Polynomial.C (t a))) (z : k) :
    LinearMap.det (1 - z • asai hE s hs ρ e he s) =
      (∏ a, (1 - e * t a * z)) * ∏ a, ∏ b ∈ Finset.Ioi a, (1 - t a * t b * z ^ 2) := by
  have h1 : asai hE s hs ρ e he s = e • swapOp (ρ (sq hE s)) := by
    refine LinearMap.ext fun M => ?_
    have h1 : ρ ⟨s * s⁻¹, by simp⟩ = 1 := by rw [← map_one ρ]; congr 1; ext; simp
    have h2 : ρ ⟨s * s, Subgroup.mul_self_mem_of_index_two hE s⟩ = ρ (sq hE s) := by
      congr 1; ext; simp [sq, pow_two]
    change asaiFun hE s hs ρ e s _ = e • (Mᵀ * _)
    simp only [asaiFun, hs, dite_false, h1, h2, one_mul]
  rw [h1, smul_smul, det_swap _ t ht]
  congr 1
  · exact Finset.prod_congr rfl fun a _ => by ring
  · refine Finset.prod_congr rfl fun a _ => Finset.prod_congr rfl fun b _ => ?_
    have : (z * e) ^ 2 = z ^ 2 := by rw [mul_pow, pow_two e, he, mul_one]
    rw [this]

end Langlands.ConjDual
