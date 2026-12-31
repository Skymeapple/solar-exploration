import Mathlib
/-!
# The torus with connected center (Lemma 11.1 (2), (3) of liuxiv:2612.0205v3)

`C` is a Cartan matrix, with `C j k = ⟨α_j, α_k^∨⟩`. Weights of `T_G` are integer vectors in the
basis of fundamental weights, so the simple root `α_j` is the row `C j`. For a set `m` of nodes the
group `J = (G × 𝔾_m^m) / Z(G)` of the paper enters only through the character lattice of its maximal
torus, `charLattice C m`: the pairs `(μ, e)` for which `μ - ∑ e_i ϖ_i` is in the root lattice. The
coweight `2ϱ^∨` is given by the vector `r` of its values on the fundamental weights.
-/
open Matrix
namespace Langlands.CenterTorus

variable {I : Type*} [Fintype I] [DecidableEq I] (C : Matrix I I ℤ) (m : Finset I)

/-- The root lattice. -/
def rootLattice : Submodule ℤ (I → ℤ) := Submodule.span ℤ (Set.range C)

/-- The fundamental weight `ϖ_i`. -/
def fw (i : I) : I → ℤ := Pi.single i 1

/-- The weight `∑ e_i ϖ_i`. -/
def fwSum : (m → ℤ) →ₗ[ℤ] (I → ℤ) := ∑ i : m, (LinearMap.proj i).smulRight (fw i.val)

omit [Fintype I] in
lemma fwSum_apply (e : m → ℤ) : fwSum m e = ∑ i : m, e i • fw i.val := by simp [fwSum]

/-- The character lattice of the maximal torus of `J`: the characters of `T_G × 𝔾_m^m` which are
trivial on `Z(G)`. -/
def charLattice : Submodule ℤ ((I → ℤ) × (m → ℤ)) :=
  (rootLattice C).comap (LinearMap.fst ℤ _ _ - (fwSum m).comp (LinearMap.snd ℤ _ _))

variable {C m}

omit [Fintype I] in
lemma mem_charLattice {x : (I → ℤ) × (m → ℤ)} :
    x ∈ charLattice C m ↔ x.1 - ∑ i : m, x.2 i • fw i.val ∈ rootLattice C := by
  rw [← fwSum_apply]; rfl

variable (C m)

/-- The simple roots and the characters `(ϖ_i - n_i α_i, ε_i)`. -/
def fam (n : m → ℤ) : I ⊕ m → (I → ℤ) × (m → ℤ)
  | .inl j => (C j, 0)
  | .inr i => (fw i.val - n i • C i.val, Pi.single i 1)

variable {C m}

omit [Fintype I] in
lemma fam_mem (n : m → ℤ) (x : I ⊕ m) : fam C m n x ∈ charLattice C m := by
  rw [mem_charLattice]
  rcases x with j | i
  · have h : (fam C m n (.inl j)).1 - ∑ i : m, (fam C m n (.inl j)).2 i • fw i.val = C j := by
      simp [fam]
    rw [h]
    exact Submodule.subset_span ⟨j, rfl⟩
  · have h : ∑ i' : m, (Pi.single i 1 : m → ℤ) i' • fw i'.val = fw i.val := by
      rw [Finset.sum_eq_single i] <;> simp +contextual
    change fw i.val - n i • C i.val - ∑ i' : m, (Pi.single i 1 : m → ℤ) i' • fw i'.val ∈ _
    rw [h, sub_sub_cancel_left]
    exact neg_mem (Submodule.smul_mem _ _ (Submodule.subset_span ⟨i.val, rfl⟩))

/-- `fam` with values in the lattice. -/
def fam' (n : m → ℤ) (x : I ⊕ m) : charLattice C m := ⟨fam C m n x, fam_mem n x⟩

lemma fam_linearIndependent (hC : C.det ≠ 0) (n : m → ℤ) :
    LinearIndependent ℤ (fam' (C := C) n) := by
  refine Fintype.linearIndependent_iff.2 fun a ha => ?_
  have ha : ∑ x, a x • fam C m n x = 0 := by
    have h := congrArg (charLattice C m).subtype ha
    rw [map_sum, map_zero] at h
    rw [← h]
    exact Finset.sum_congr rfl fun x _ => 
      (map_smul (charLattice C m).subtype (a x) (fam' n x)).symm
  rw [Fintype.sum_sum_type] at ha
  have hr (i : m) : a (.inr i) = 0 := by
    have := congrFun (congrArg Prod.snd ha) i
    simpa [fam, Prod.snd_sum, Finset.sum_apply, Pi.single_apply] using this
  have hl := congrArg Prod.fst ha
  simp only [hr, zero_smul, Finset.sum_const_zero, add_zero] at hl
  have hl : ∑ j, a (.inl j) • C j = 0 := by simpa [fam, Prod.fst_sum] using hl
  have h2 : (fun j => a (.inl j)) = 0 := by
    refine Matrix.eq_zero_of_vecMul_eq_zero hC (funext fun k => ?_)
    simpa [Matrix.vecMul, dotProduct, Finset.sum_apply] using congrFun hl k
  rintro (j | i)
  · exact congrFun h2 j
  · exact hr i

omit [Fintype I] in
lemma fam_span [Finite I] (n : m → ℤ) : ⊤ ≤ Submodule.span ℤ (Set.range (fam' (C := C) n)) := by
  rintro ⟨⟨μ, e⟩, hx⟩ -
  -- the roots
  have hroot (q) (hq : q ∈ rootLattice C) : ((q, 0) : (I → ℤ) × (m → ℤ)) ∈
      Submodule.span ℤ (Set.range (fam C m n)) := by
    have : rootLattice C ≤ (Submodule.span ℤ (Set.range (fam C m n))).comap
        (LinearMap.inl ℤ (I → ℤ) (m → ℤ)) := by
      refine Submodule.span_le.2 ?_
      rintro _ ⟨j, rfl⟩
      exact Submodule.subset_span ⟨.inl j, rfl⟩
    exact this hq
  have h1 : ((μ, e) : (I → ℤ) × (m → ℤ)) ∈ Submodule.span ℤ (Set.range (fam C m n)) := by
    have h2 : ((μ, e) : (I → ℤ) × (m → ℤ)) = (μ - ∑ i : m, e i • fw i.val, 0) +
        ∑ i : m, e i • (fam C m n (.inr i) + n i • fam C m n (.inl i.val)) := by
      refine Prod.ext ?_ ?_
      · simp [fam, Prod.fst_sum]
      · funext i
        simp [fam, Prod.snd_sum, Finset.sum_apply, Pi.single_apply]
    rw [h2]
    refine add_mem (hroot _ (mem_charLattice.1 hx)) (Submodule.sum_mem _ fun i _ =>
      Submodule.smul_mem _ _ (add_mem (Submodule.subset_span ⟨_, rfl⟩)
        (Submodule.smul_mem _ _ (Submodule.subset_span ⟨_, rfl⟩))))
  have h3 : Submodule.span ℤ (Set.range (fam C m n)) =
      (Submodule.span ℤ (Set.range (fam' (C := C) n))).map (charLattice C m).subtype := by
    rw [Submodule.map_span, ← Set.range_comp]; rfl
  rw [h3] at h1
  obtain ⟨y, hy, hyx⟩ := h1
  have : y = ⟨(μ, e), hx⟩ := Subtype.ext hyx
  exact this ▸ hy

/-- **Lemma 11.1 (2)**: the simple roots and the characters `(ϖ_i - n_i α_i, ε_i)` are a basis of
the character lattice, for any integers `n_i`. -/
noncomputable def basis (hC : C.det ≠ 0) (n : m → ℤ) : Module.Basis (I ⊕ m) ℤ (charLattice C m) :=
  Module.Basis.mk (fam_linearIndependent hC n) (fam_span n)

lemma basis_apply (hC : C.det ≠ 0) (n : m → ℤ) (x : I ⊕ m) :
    (basis hC n x).val = fam C m n x := by
  rw [basis, Module.Basis.mk_apply]; rfl

lemma basis_eq (hC : C.det ≠ 0) (n : m → ℤ) (x : I ⊕ m) : basis hC n x = fam' n x :=
  Subtype.ext (basis_apply hC n x)

/-- The integers `n_i = ⌈⟨ϖ_i, ϱ^∨⟩⌉`, where `r` gives the values of `2ϱ^∨`. -/
def ceilHalf (r : I → ℤ) (i : m) : ℤ := ⌈(r i.val : ℚ) / 2⌉

omit [Fintype I] [DecidableEq I] in
lemma ceilHalf_eq (r : I → ℤ) (i : m) : ceilHalf r i = (r i.val + 1) / 2 := by
  rw [ceilHalf, Int.ceil_eq_iff]
  have h1 : 2 * ((r i.val + 1) / 2) ≤ r i.val + 1 := by omega
  have h2 : r i.val ≤ 2 * ((r i.val + 1) / 2) := by omega
  have h1 : 2 * (((r i.val + 1) / 2 : ℤ) : ℚ) ≤ r i.val + 1 := by exact_mod_cast h1
  have h2 : (r i.val : ℚ) ≤ 2 * (((r i.val + 1) / 2 : ℤ) : ℚ) := by exact_mod_cast h2
  constructor <;> linarith

/-- **Lemma 11.1 (3)**. Let `r` be the values of `2ϱ^∨` on the fundamental weights. There is a unique cocharacter `κ` with value `1` on the simple roots
and `0` on the characters `(ϖ_i - n_i α_i, ε_i)`. -/
theorem lemma_11_1_3 (hC : C.det ≠ 0) (r : I → ℤ) :
    ∃! κ : charLattice C m →ₗ[ℤ] ℤ,
      (∀ j, κ (fam' (ceilHalf r) (.inl j)) = 1) ∧ (∀ i, κ (fam' (ceilHalf r) (.inr i)) = 0) := by
  refine ⟨(basis hC (ceilHalf r)).constr ℤ (Sum.elim (fun _ => 1) fun _ => 0), ⟨?_, ?_⟩, ?_⟩
  · intro j
    rw [← basis_eq hC, Module.Basis.constr_basis]; rfl
  · intro i
    rw [← basis_eq hC, Module.Basis.constr_basis]; rfl
  · rintro κ ⟨h1, h2⟩
    refine (basis hC (ceilHalf r)).ext fun x => ?_
    rw [Module.Basis.constr_basis, basis_eq]
    rcases x with j | i
    · exact h1 j
    · exact h2 i

/-- **Lemma 11.1 (3)**: `2κ = 2ϱ^∨ + ζ`, where `ζ_i` is `0` if `⟨ϖ_i, ϱ^∨⟩` is an integer, that is,
if `r_i` is even, and `1` otherwise. -/
theorem two_kappa (hC : C.det ≠ 0) {r : I → ℤ} (hr : ∀ j, ∑ k, C j k * r k = 2)
    {κ : charLattice C m →ₗ[ℤ] ℤ} (h1 : ∀ j, κ (fam' (ceilHalf r) (.inl j)) = 1)
    (h2 : ∀ i, κ (fam' (ceilHalf r) (.inr i)) = 0) (x : charLattice C m) :
    2 * κ x = ∑ k, x.val.1 k * r k + ∑ i : m, x.val.2 i * (if Even (r i.val) then 0 else 1) := by
  let ρ : charLattice C m →ₗ[ℤ] ℤ :=
    { toFun := fun x => ∑ k, x.val.1 k * r k +
        ∑ i : m, x.val.2 i * (if Even (r i.val) then 0 else 1)
      map_add' := fun x y => by
        simp only [Submodule.coe_add, Prod.fst_add, Prod.snd_add, Pi.add_apply, add_mul,
          Finset.sum_add_distrib]
        ring
      map_smul' := fun c x => by
        simp only [Submodule.coe_smul, Prod.smul_fst, Prod.smul_snd, Pi.smul_apply, smul_eq_mul,
          RingHom.id_apply, mul_add, Finset.mul_sum, mul_assoc] }
  suffices h : (2 : ℤ) • κ = ρ by exact congrArg (fun g => g x) h
  refine (basis hC (ceilHalf r)).ext fun y => ?_
  rw [basis_eq, LinearMap.smul_apply]
  rcases y with j | i
  · rw [h1]
    change (2 : ℤ) • 1 = ∑ k, C j k * r k + ∑ i : m, (0 : m → ℤ) i * _
    simp [hr]
  · rw [h2]
    change (2 : ℤ) • 0 = ∑ k, (fw i.val - ceilHalf r i • C i.val) k * r k +
      ∑ i' : m, (Pi.single i 1 : m → ℤ) i' * _
    have h3 : ∑ k, (fw i.val - ceilHalf r i • C i.val) k * r k = r i.val - 2 * ceilHalf r i := by
      simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul, sub_mul, Finset.sum_sub_distrib,
        mul_assoc, ← Finset.mul_sum, hr]
      simp [fw, Pi.single_apply, mul_comm]
    have h4 : ∑ i' : m, (Pi.single i 1 : m → ℤ) i' * (if Even (r i'.val) then 0 else 1) =
        if Even (r i.val) then 0 else 1 := by
      rw [Finset.sum_eq_single i] <;> simp +contextual
    rw [h3, h4, ceilHalf_eq]
    split_ifs with h <;> [skip; rw [Int.not_even_iff_odd] at h] <;> obtain ⟨a, ha⟩ := h <;> simp <;>
      omega

omit [Fintype I] in
/-- If the `ϖ_i`, `i ∈ m`, generate the weights modulo the roots, then `ϱ^∨` is integral on all
weights as soon as it is integral on these `ϖ_i`. -/
theorem even_iff [Fintype I] {r : I → ℤ} (hr : ∀ j, ∑ k, C j k * r k = 2)
    (hgen : rootLattice C ⊔ Submodule.span ℤ (fw '' (m : Set I)) = ⊤) :
    (∀ i ∈ m, Even (r i)) ↔ ∀ k, Even (r k) := by
  refine ⟨fun h k => ?_, fun h i _ => h i⟩
  let φ : (I → ℤ) →ₗ[ℤ] ℤ := ∑ k, r k • LinearMap.proj k
  have hφ (μ : I → ℤ) : φ μ = ∑ k, μ k * r k := by simp [φ, mul_comm]
  have hfw (i : I) : φ (fw i) = r i := by rw [hφ]; simp [fw, Pi.single_apply]
  have hle : (⊤ : Submodule ℤ (I → ℤ)) ≤ (Submodule.span ℤ {(2 : ℤ)}).comap φ := by
    rw [← hgen]
    refine sup_le (Submodule.span_le.2 ?_) (Submodule.span_le.2 ?_)
    · rintro _ ⟨j, rfl⟩
      change φ (C j) ∈ Submodule.span ℤ {(2 : ℤ)}
      rw [hφ, hr]; exact Submodule.mem_span_singleton_self _
    · rintro _ ⟨i, hi, rfl⟩
      change φ (fw i) ∈ Submodule.span ℤ {(2 : ℤ)}
      rw [hfw]
      exact Submodule.mem_span_singleton.2 ((h i hi).imp fun a ha => by rw [ha, smul_eq_mul]; ring)
  have h1 : φ (fw k) ∈ Submodule.span ℤ {(2 : ℤ)} := hle Submodule.mem_top
  rw [hfw] at h1
  obtain ⟨a, ha⟩ := Submodule.mem_span_singleton.1 h1
  exact ⟨a, by rw [← ha, smul_eq_mul]; ring⟩

/-- `κ` is fixed by the symmetries of the Cartan matrix which preserve `m`. -/
theorem kappa_fixed (hC : C.det ≠ 0) {r : I → ℤ} (hr : ∀ j, ∑ k, C j k * r k = 2)
    {κ : charLattice C m →ₗ[ℤ] ℤ} (h1 : ∀ j, κ (fam' (ceilHalf r) (.inl j)) = 1)
    (h2 : ∀ i, κ (fam' (ceilHalf r) (.inr i)) = 0) (σ : Equiv.Perm I)
    (hσ : ∀ i j, C (σ i) (σ j) = C i j) (hm : ∀ i, σ i ∈ m ↔ i ∈ m) (x y : charLattice C m)
    (hxy : ∀ k, y.val.1 (σ k) = x.val.1 k)
    (hxy' : ∀ i : m, y.val.2 ⟨σ i, (hm i).2 i.2⟩ = x.val.2 i) : κ y = κ x := by
  have hrσ (k) : r (σ k) = r k := by
    have h3 : C *ᵥ (fun k => r (σ k) - r k) = 0 := by
      funext j
      have h4 : ∑ k, C j k * r (σ k) = 2 := by
        rw [← hr (σ j), ← Equiv.sum_comp σ (fun k => C (σ j) k * r k)]
        exact Finset.sum_congr rfl fun k _ => by rw [hσ]
      simp only [Matrix.mulVec, dotProduct, mul_sub, Finset.sum_sub_distrib, h4, hr, sub_self,
        Pi.zero_apply]
    exact sub_eq_zero.1 (congrFun (Matrix.eq_zero_of_mulVec_eq_zero hC h3) k)
  have h5 := two_kappa hC hr h1 h2 x
  have h6 := two_kappa hC hr h1 h2 y
  rw [← Equiv.sum_comp σ, ← Equiv.sum_comp (σ.subtypeEquiv fun i => (hm i).symm)] at h6
  have h7 : 2 * κ y = 2 * κ x := by
    rw [h5, h6]
    congr 1
    · exact Finset.sum_congr rfl fun k _ => by rw [hxy, hrσ]
    · refine Finset.sum_congr rfl fun i _ => ?_
      change y.val.2 ⟨σ i, _⟩ * (if Even (r (σ i)) then 0 else 1) = _
      rw [hxy', hrσ]
  omega

/-! ### The types D₄, E₆ and E₇ -/

omit [Fintype I] in
lemma det_ne_zero_of_cert [Fintype I] {D : Matrix I I ℤ} {c : ℤ} (hc : c ≠ 0) (h : D * C = c • 1) :
    C.det ≠ 0 := fun h0 => by
  have := congrArg Matrix.det h
  rw [Matrix.det_mul, h0, mul_zero, Matrix.det_smul, Matrix.det_one, mul_one] at this
  exact pow_ne_zero _ hc this.symm

omit [Fintype I] in
lemma gen_of_cert [Fintype I] {A B : Matrix I I ℤ} (h : A * C + B = 1)
    (hB : ∀ k, ∀ i, i ∈ m ∨ B k i = 0) :
    rootLattice C ⊔ Submodule.span ℤ (fw '' (m : Set I)) = ⊤ := by
  have h1 (k) : fw k ∈ rootLattice C ⊔ Submodule.span ℤ (fw '' (m : Set I)) := by
    have h2 : fw k = ∑ j, A k j • C j + ∑ i, B k i • fw i := by
      funext l
      have := congrFun (congrFun h k) l
      rw [Matrix.add_apply, Matrix.mul_apply] at this
      simp only [Pi.add_apply, Finset.sum_apply, Pi.smul_apply, smul_eq_mul, fw, Pi.single_apply,
        mul_ite, mul_one, mul_zero, Finset.sum_ite_eq, Finset.mem_univ, ite_true]
      rw [this, Matrix.one_apply]
      exact if_congr eq_comm rfl rfl
    rw [h2]
    refine add_mem (Submodule.mem_sup_left (Submodule.sum_mem _ fun j _ =>
      Submodule.smul_mem _ _ (Submodule.subset_span ⟨j, rfl⟩)))
      (Submodule.sum_mem _ fun i _ => ?_)
    by_cases hi : i ∈ m
    · exact Submodule.mem_sup_right (Submodule.smul_mem _ _ (Submodule.subset_span ⟨i, hi, rfl⟩))
    · rw [(hB k i).resolve_left hi, zero_smul]; exact zero_mem _
  refine eq_top_iff.2 fun μ _ => ?_
  have h3 : μ = ∑ k, μ k • fw k := by
    funext l; simp [Finset.sum_apply, fw, Pi.single_apply]
  rw [h3]
  exact Submodule.sum_mem _ fun k _ => Submodule.smul_mem _ _ (h1 k)

/-- What Lemma 11.1 needs and says about a type: `C` is nondegenerate, the weights in `m` generate
the weights modulo the roots, `r` is `2ϱ^∨`, and `n_i = N` for all `i ∈ m`. -/
def TypeData (C : Matrix I I ℤ) (m : Finset I) (r : I → ℤ) (N : ℤ) : Prop :=
  C.det ≠ 0 ∧ rootLattice C ⊔ Submodule.span ℤ (fw '' (m : Set I)) = ⊤ ∧
    (∀ j, ∑ k, C j k * r k = 2) ∧ ∀ i : m, ceilHalf r i = N

/-- Type D4, `m` = the three outer nodes: `n_i = 3`, and `ϱ^∨` is a cocharacter of `T_G`. -/
theorem typeD4 : TypeData (CartanMatrix.D 4) {0, 1, 3} ![6, 6, 10, 6] 3 ∧
    ∀ k, Even ((![6, 6, 10, 6] : Fin 4 → ℤ) k) := by
  refine ⟨⟨det_ne_zero_of_cert (c := 2) (by decide)
    (D := !![2, 1, 2, 1; 1, 2, 2, 1; 2, 2, 4, 2; 1, 1, 2, 2]) (by decide +kernel), gen_of_cert
    (A := !![0, -1, -1, -1; 0, 0, 0, 0; 1, 1, 2, 1; 0, 0, 0, 0])
    (B := !![0, 1, 0, 1; 0, 1, 0, 0; 0, 0, 0, 0; 0, 0, 0, 1]) (by decide +kernel) (by
      intro k i
      fin_cases i <;> first | (left; decide) | (right; fin_cases k <;> rfl)), by decide +kernel, fun i => ?_⟩,
    by decide +kernel⟩
  rw [ceilHalf_eq]
  revert i
  decide +kernel

/-- Type E6, `m` = the two end nodes: `n_i = 8`, and `ϱ^∨` is a cocharacter of `T_G`. -/
theorem typeE6 : TypeData (CartanMatrix.E 6) {0, 5} ![16, 22, 30, 42, 30, 16] 8 ∧
    ∀ k, Even ((![16, 22, 30, 42, 30, 16] : Fin 6 → ℤ) k) := by
  refine ⟨⟨det_ne_zero_of_cert (c := 3) (by decide)
    (D := !![4, 3, 5, 6, 4, 2; 3, 6, 6, 9, 6, 3; 5, 6, 10, 12, 8, 4; 6, 9, 12, 18, 12, 6; 4, 6, 8, 12, 10, 5; 2, 3, 4, 6, 5, 4]) (by decide +kernel), gen_of_cert
    (A := !![0, -1, -1, -2, -2, -2; 1, 2, 2, 3, 2, 1; 1, 1, 2, 2, 1, 0; 2, 3, 4, 6, 4, 2; 0, 0, 0, 0, 0, -1; 0, 0, 0, 0, 0, 0])
    (B := !![0, 0, 0, 0, 0, 2; 0, 0, 0, 0, 0, 0; 0, 0, 0, 0, 0, 1; 0, 0, 0, 0, 0, 0; 0, 0, 0, 0, 0, 2; 0, 0, 0, 0, 0, 1]) (by decide +kernel) (by
      intro k i
      fin_cases i <;> first | (left; decide) | (right; fin_cases k <;> rfl)), by decide +kernel, fun i => ?_⟩,
    by decide +kernel⟩
  rw [ceilHalf_eq]
  revert i
  decide +kernel

/-- Type E7, `m` = the minuscule node: `n_i = 14`, and `ϱ^∨` is not a cocharacter of `T_G`. -/
theorem typeE7 : TypeData (CartanMatrix.E 7) {6} ![34, 49, 66, 96, 75, 52, 27] 14 ∧
    ¬ Even ((![34, 49, 66, 96, 75, 52, 27] : Fin 7 → ℤ) 6) := by
  refine ⟨⟨det_ne_zero_of_cert (c := 2) (by decide)
    (D := !![4, 4, 6, 8, 6, 4, 2; 4, 7, 8, 12, 9, 6, 3; 6, 8, 12, 16, 12, 8, 4; 8, 12, 16, 24, 18, 12, 6; 6, 9, 12, 18, 15, 10, 5; 4, 6, 8, 12, 10, 8, 4; 2, 3, 4, 6, 5, 4, 3]) (by decide +kernel), gen_of_cert
    (A := !![2, 2, 3, 4, 3, 2, 1; 1, 2, 2, 3, 2, 1, 0; 3, 4, 6, 8, 6, 4, 2; 4, 6, 8, 12, 9, 6, 3; 2, 3, 4, 6, 5, 3, 1; 2, 3, 4, 6, 5, 4, 2; 0, 0, 0, 0, 0, 0, 0])
    (B := !![0, 0, 0, 0, 0, 0, 0; 0, 0, 0, 0, 0, 0, 1; 0, 0, 0, 0, 0, 0, 0; 0, 0, 0, 0, 0, 0, 0; 0, 0, 0, 0, 0, 0, 1; 0, 0, 0, 0, 0, 0, 0; 0, 0, 0, 0, 0, 0, 1]) (by decide +kernel) (by
      intro k i
      fin_cases i <;> first | (left; decide) | (right; fin_cases k <;> rfl)), by decide +kernel, fun i => ?_⟩,
    by decide +kernel⟩
  rw [ceilHalf_eq]
  revert i
  decide +kernel

end Langlands.CenterTorus
