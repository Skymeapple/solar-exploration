import Mathlib
/-!
# Conjugate self-dual representations (Lemma 7.2 (2), (3) of liuxiv:2612.0205v3)

`Γ` is a group, `E` a subgroup of index two and `s ∉ E` (in the paper `Γ = Γ_F`, `E = Γ_E`), and
`ρ` is a representation of `E` by `d × d` matrices over an algebraically closed field `k`
(in the paper `ℚ̄_ℓ`). The topology plays no role in these statements.
-/
open Matrix
namespace Langlands.ConjDual

variable {Γ k : Type*} [Group Γ] [Field k] {d : ℕ} {E : Subgroup Γ}

/-- The matrix representation on `k^d`. -/
def toRep (ρ : E →* Matrix (Fin d) (Fin d) k) : Representation k E (Fin d → k) :=
  (Matrix.toLinAlgEquiv' : Matrix (Fin d) (Fin d) k ≃ₐ[k] _).toAlgHom.toMonoidHom.comp ρ

lemma conj_mem (hE : E.index = 2) (s : Γ) {h : Γ} (hh : h ∈ E) : s * h * s⁻¹ ∈ E :=
  (Subgroup.normal_of_index_eq_two hE).conj_mem h hh s

/-- The conjugate representation `h ↦ ρ (s h s⁻¹)`. -/
def conjRep (hE : E.index = 2) (s : Γ) (ρ : E →* Matrix (Fin d) (Fin d) k) :
    E →* Matrix (Fin d) (Fin d) k where
  toFun h := ρ ⟨s * h * s⁻¹, conj_mem hE s h.2⟩
  map_one' := by rw [← map_one ρ]; congr 1; ext; simp
  map_mul' a b := by rw [← map_mul]; congr 1; ext; simp

/-- Equation (7.2): `ρ(h)ᵀ b ρ(s h s⁻¹) = b` for all `h`. -/
def Pairing (hE : E.index = 2) (s : Γ) (ρ : E →* Matrix (Fin d) (Fin d) k)
    (b : Matrix (Fin d) (Fin d) k) : Prop :=
  ∀ h, (ρ h)ᵀ * b * conjRep hE s ρ h = b

/-- `ρ` is conjugate self-dual: some invertible `b` intertwines `h ↦ ρ (s h s⁻¹)` with the dual
representation `h ↦ ρ(h⁻¹)ᵀ`. -/
def IsConjSelfDual (hE : E.index = 2) (s : Γ) (ρ : E →* Matrix (Fin d) (Fin d) k) : Prop :=
  ∃ b, IsUnit b ∧ ∀ h, b * conjRep hE s ρ h = (ρ h⁻¹)ᵀ * b

/-- `s²` as an element of `E`. -/
def sq (hE : E.index = 2) (s : Γ) : E := ⟨s ^ 2, Subgroup.sq_mem_of_index_two hE s⟩

variable {ρ : E →* Matrix (Fin d) (Fin d) k} {hE : E.index = 2} {s : Γ}

lemma mul_inv_self (h : E) : ρ h * ρ h⁻¹ = 1 := by rw [← map_mul]; simp
lemma inv_mul_self (h : E) : ρ h⁻¹ * ρ h = 1 := by rw [← map_mul]; simp

lemma pairing_iff (b : Matrix (Fin d) (Fin d) k) :
    Pairing hE s ρ b ↔ ∀ h, b * conjRep hE s ρ h = (ρ h⁻¹)ᵀ * b := by
  refine forall_congr' fun h => ⟨fun H => ?_, fun H => ?_⟩
  · conv_rhs => rw [← H]
    rw [← mul_assoc, ← mul_assoc, ← transpose_mul, mul_inv_self]; simp
  · rw [mul_assoc, H, ← mul_assoc, ← transpose_mul, inv_mul_self]; simp

/-- Schur's lemma for matrices. -/
lemma schur [IsAlgClosed k] [(toRep ρ).IsIrreducible] (x : Matrix (Fin d) (Fin d) k)
    (hx : ∀ h, x * ρ h = ρ h * x) : ∃ c : k, x = c • 1 := by
  let f : Representation.IntertwiningMap (toRep ρ) (toRep ρ) :=
    { toLinearMap := Matrix.toLin' x
      isIntertwining' := fun g => by
        change Matrix.toLin' x ∘ₗ Matrix.toLin' (ρ g) = Matrix.toLin' (ρ g) ∘ₗ Matrix.toLin' x
        refine LinearMap.ext fun v => ?_
        change x *ᵥ (ρ g *ᵥ v) = ρ g *ᵥ (x *ᵥ v)
        rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, hx] }
  obtain ⟨c, hc⟩ :=
    Representation.IsIrreducible.algebraMap_intertwiningMap_bijective_of_isAlgClosed.2 f
  refine ⟨c, Matrix.toLin'.injective (LinearMap.ext fun v => ?_)⟩
  have h1 : c • v = x *ᵥ v :=
    LinearMap.congr_fun (congrArg Representation.IntertwiningMap.toLinearMap hc) v
  simp [← h1]

/-- Uniqueness of `b` up to a scalar. -/
theorem pairing_unique [IsAlgClosed k] [(toRep ρ).IsIrreducible] {b b' : Matrix (Fin d) (Fin d) k}
    (hu : IsUnit b) (hb : Pairing hE s ρ b) (hb' : Pairing hE s ρ b') : ∃ c : k, b' = c • b := by
  obtain ⟨u, rfl⟩ := hu
  set v : Matrix (Fin d) (Fin d) k := (u⁻¹ : (Matrix (Fin d) (Fin d) k)ˣ).val
  have uv : u.val * v = 1 := u.mul_inv
  have vu : v * u.val = 1 := u.inv_mul
  have hb := (pairing_iff _).1 hb
  have hb' := (pairing_iff _).1 hb'
  -- `b' b⁻¹` commutes with the dual representation
  have key (h : E) : (b' * v) * (ρ h)ᵀ = (ρ h)ᵀ * (b' * v) := by
    have e1 := hb h⁻¹
    have e2 := hb' h⁻¹
    rw [inv_inv] at e1 e2
    have e3 : conjRep hE s ρ h⁻¹ = v * ((ρ h)ᵀ * u.val) := by
      rw [← e1, ← mul_assoc, vu, one_mul]
    rw [← mul_assoc, ← e2, e3]
    simp only [mul_assoc, uv, mul_one]
  obtain ⟨c, hc⟩ := schur (ρ := ρ) (b' * v)ᵀ fun h => by
    have := congrArg transpose (key h)
    rw [transpose_mul, transpose_mul (ρ h)ᵀ, transpose_transpose] at this
    exact this.symm
  refine ⟨c, ?_⟩
  have := congrArg transpose hc
  rw [transpose_transpose, transpose_smul, transpose_one] at this
  calc b' = b' * v * u.val := by rw [mul_assoc, vu, mul_one]
    _ = c • u.val := by rw [this, smul_mul_assoc, one_mul]

lemma conj_conj (h : E) :
    conjRep hE s ρ ⟨s * h * s⁻¹, conj_mem hE s h.2⟩ = ρ (sq hE s) * ρ h * ρ (sq hE s)⁻¹ := by
  rw [← map_mul, ← map_mul]
  change ρ _ = _
  congr 1; ext; simp [sq, pow_two, mul_assoc]

lemma conj_sq : conjRep hE s ρ (sq hE s) = ρ (sq hE s) := by
  change ρ _ = _
  congr 1; ext; simp [sq, pow_two, mul_assoc]

/-- The transpose of a pairing, corrected by `ρ(s²)`, is again a pairing. -/
lemma pairing_transpose {b : Matrix (Fin d) (Fin d) k} (hb : Pairing hE s ρ b) :
    Pairing hE s ρ (bᵀ * ρ (sq hE s)⁻¹) := fun h => by
  -- transpose (7.2) at `s h s⁻¹`
  have h1 := congrArg transpose (hb ⟨s * h * s⁻¹, conj_mem hE s h.2⟩)
  rw [conj_conj] at h1
  simp only [transpose_mul, transpose_transpose] at h1
  change _ * (bᵀ * conjRep hE s ρ h) = _ at h1
  -- transpose (7.2) at `s²`
  have h2 := congrArg transpose (hb (sq hE s)⁻¹)
  have h3 : conjRep hE s ρ (sq hE s)⁻¹ = ρ (sq hE s)⁻¹ := by
    change ρ _ = _
    congr 1; ext; simp [sq, pow_two]
  rw [h3] at h2
  simp only [transpose_mul, transpose_transpose] at h2
  -- h2 : ρ(s⁻²)ᵀ bᵀ ρ(s⁻²) = bᵀ
  have hP : (ρ (sq hE s)⁻¹)ᵀ * (ρ (sq hE s))ᵀ = 1 := by
    rw [← transpose_mul, mul_inv_self, transpose_one]
  have h4 : bᵀ * ρ (sq hE s)⁻¹ = (ρ (sq hE s))ᵀ * bᵀ := by
    have hP' : (ρ (sq hE s))ᵀ * (ρ (sq hE s)⁻¹)ᵀ = 1 := by
      rw [← transpose_mul, inv_mul_self, transpose_one]
    conv_rhs => rw [← h2]
    rw [← mul_assoc, ← mul_assoc, hP', one_mul]
  rw [h4]
  calc (ρ h)ᵀ * ((ρ (sq hE s))ᵀ * bᵀ) * conjRep hE s ρ h
      = (ρ (sq hE s))ᵀ * ((ρ (sq hE s)⁻¹)ᵀ * ((ρ h)ᵀ * (ρ (sq hE s))ᵀ) *
          (bᵀ * conjRep hE s ρ h)) := by
        have hP' : (ρ (sq hE s))ᵀ * (ρ (sq hE s)⁻¹)ᵀ = 1 := by
          rw [← transpose_mul, inv_mul_self, transpose_one]
        simp only [← mul_assoc]
        rw [hP', one_mul]
    _ = _ := by rw [h1]

/-- **Lemma 7.2 (2)**, existence of the sign. For an irreducible conjugate self-dual `ρ`, there is
an invertible `b` with (7.2), unique up to a scalar, and `bᵀ = ± b ρ(s²)`. -/
theorem exists_sign [IsAlgClosed k] [(toRep ρ).IsIrreducible] (hρ : IsConjSelfDual hE s ρ) :
    ∃ b, IsUnit b ∧ Pairing hE s ρ b ∧ (∀ b', Pairing hE s ρ b' → ∃ c : k, b' = c • b) ∧
      ∃ ε : k, (ε = 1 ∨ ε = -1) ∧ bᵀ = ε • (b * ρ (sq hE s)) := by
  obtain ⟨b, hu, hb⟩ := hρ
  have hb := (pairing_iff b).2 hb
  refine ⟨b, hu, hb, fun b' hb' => pairing_unique hu hb hb', ?_⟩
  obtain ⟨c, hc⟩ := pairing_unique hu hb (pairing_transpose hb)
  have h1 : bᵀ = c • (b * ρ (sq hE s)) := by
    rw [← smul_mul_assoc, ← hc, mul_assoc, inv_mul_self, mul_one]
  refine ⟨c, ?_, h1⟩
  have h2 : b = (c * c) • b := by
    have := congrArg transpose h1
    rw [transpose_transpose, transpose_smul, transpose_mul, h1, mul_smul_comm, smul_smul,
      ← mul_assoc] at this
    have h3 := hb (sq hE s)
    rw [conj_sq] at h3
    rwa [h3] at this
  have : Nonempty (Fin d) := by
    by_contra hd
    rw [not_nonempty_iff] at hd
    have hnt : Nontrivial (Subrepresentation (toRep ρ)) := inferInstance
    obtain ⟨x, y, hxy⟩ := hnt
    refine hxy (SetLike.ext fun v => ?_)
    rw [Subsingleton.elim v 0]
    exact ⟨fun _ => y.toSubmodule.zero_mem, fun _ => x.toSubmodule.zero_mem⟩
  have hb0 : b ≠ 0 := hu.ne_zero
  have h4 : (c * c - 1) • b = 0 := by rw [sub_smul, one_smul, ← h2, sub_self]
  have h5 := (smul_eq_zero.1 h4).resolve_right hb0
  exact mul_self_eq_one_iff.1 (sub_eq_zero.1 h5)

/-- If `s` is replaced by `a s` with `a ∈ E`, then `b` is replaced by `b ρ(a)⁻¹`, with the same
sign. -/
lemma change_s {b : Matrix (Fin d) (Fin d) k} (hb : Pairing hE s ρ b) {ε : k}
    (hε : bᵀ = ε • (b * ρ (sq hE s))) (a : E) :
    Pairing hE (a * s) ρ (b * ρ a⁻¹) ∧
      (b * ρ a⁻¹)ᵀ = ε • (b * ρ a⁻¹ * ρ (sq hE (a * s))) := by
  constructor
  · intro h
    have e : conjRep hE (a * s) ρ h = ρ a * conjRep hE s ρ h * ρ a⁻¹ := by
      change ρ _ = ρ _ * ρ _ * ρ _
      rw [← map_mul, ← map_mul]; congr 1; ext; simp [mul_assoc]
    rw [e]
    calc (ρ h)ᵀ * (b * ρ a⁻¹) * (ρ a * conjRep hE s ρ h * ρ a⁻¹)
        = (ρ h)ᵀ * b * (ρ a⁻¹ * ρ a) * conjRep hE s ρ h * ρ a⁻¹ := by simp only [mul_assoc]
      _ = _ := by rw [inv_mul_self, mul_one, hb h]
  · have e : ρ a⁻¹ * ρ (sq hE (a * s)) = conjRep hE s ρ a * ρ (sq hE s) := by
      change _ = ρ _ * ρ _
      rw [← map_mul, ← map_mul]; congr 1; ext; simp [sq, pow_two, mul_assoc]
    rw [mul_assoc, e, ← mul_assoc, (pairing_iff b).1 hb a, transpose_mul, hε, mul_smul_comm,
      mul_assoc]

/-- **Lemma 7.2 (2)**, independence of the sign from `s`. Signs `ε`, `ε'` computed from any
`s, s' ∉ E` and any invertible solutions of (7.2) agree. -/
theorem sign_indep [IsAlgClosed k] [(toRep ρ).IsIrreducible] {s' : Γ} (hs : s ∉ E) (hs' : s' ∉ E)
    {b b' : Matrix (Fin d) (Fin d) k} (hu : IsUnit b) (hu' : IsUnit b')
    (hb : Pairing hE s ρ b) (hb' : Pairing hE s' ρ b') {ε ε' : k}
    (hε : bᵀ = ε • (b * ρ (sq hE s))) (hε' : b'ᵀ = ε' • (b' * ρ (sq hE s'))) (hd : 0 < d) :
    ε = ε' := by
  have ha : s' * s⁻¹ ∈ E := by
    rw [Subgroup.mul_mem_iff_of_index_two hE, inv_mem_iff]; tauto
  obtain ⟨h1, h2⟩ := change_s hb hε ⟨_, ha⟩
  have hs2 : ((⟨s' * s⁻¹, ha⟩ : E) : Γ) * s = s' := by simp
  rw [hs2] at h1 h2
  have : Nonempty (Fin d) := ⟨⟨0, hd⟩⟩
  obtain ⟨c, hc⟩ := pairing_unique hu' hb' h1
  have hu1 : IsUnit (ρ (⟨s' * s⁻¹, ha⟩ : E)⁻¹) := (Group.isUnit _).map ρ
  have hu2 : IsUnit (ρ (sq hE s')) := (Group.isUnit _).map ρ
  have h3 := (hu.mul hu1).mul hu2
  rw [hc] at h2 h3
  rw [transpose_smul, hε', smul_comm, ← smul_mul_assoc] at h2
  exact (smul_left_injective k h3.ne_zero h2).symm

/-! ### Asai representations -/

/-- The action of `γ` on `k^d ⊗ k^d`, realised as `d × d` matrices with `x ⊗ y = x yᵀ`. The number
`e = ±1` gives `As^±`. See `asai_of_mem` and `asai_s` for the formulas of the paper. -/
noncomputable def asaiFun (hE : E.index = 2) (s : Γ) (hs : s ∉ E) (ρ : E →* Matrix (Fin d) (Fin d) k) (e : k)
    (γ : Γ) (M : Matrix (Fin d) (Fin d) k) : Matrix (Fin d) (Fin d) k :=
  open Classical in
  if h : γ ∈ E then ρ ⟨γ, h⟩ * M * (ρ ⟨s * γ * s⁻¹, conj_mem hE s h⟩)ᵀ
  else e • (ρ ⟨γ * s⁻¹, by rw [Subgroup.mul_mem_iff_of_index_two hE, inv_mem_iff]; tauto⟩ * Mᵀ *
    (ρ ⟨s * γ, by rw [Subgroup.mul_mem_iff_of_index_two hE]; tauto⟩)ᵀ)

/-- The Asai representation `As^±(ρ)` of `Γ`. -/
noncomputable def asai (hE : E.index = 2) (s : Γ) (hs : s ∉ E) (ρ : E →* Matrix (Fin d) (Fin d) k) (e : k)
    (he : e * e = 1) : Representation k Γ (Matrix (Fin d) (Fin d) k) where
  toFun γ :=
    { toFun := asaiFun hE s hs ρ e γ
      map_add' := fun M N => by
        unfold asaiFun; split <;> simp [mul_add, add_mul]
      map_smul' := fun a M => by
        unfold asaiFun; split <;> simp [smul_comm e a] }
  map_one' := by
    ext1 M
    have h1 : ρ ⟨1, E.one_mem⟩ = 1 := map_one ρ
    simp [asaiFun, E.one_mem, h1]
  map_mul' γ δ := by
    refine LinearMap.ext fun M => ?_
    change asaiFun hE s hs ρ e (γ * δ) M = asaiFun hE s hs ρ e γ (asaiFun hE s hs ρ e δ M)
    have hm := Subgroup.mul_mem_iff_of_index_two hE (a := γ) (b := δ)
    have key {a b c a' b' c' : E} (h1 : a = b * c) (h2 : a' = b' * c') (N : Matrix _ _ k) :
        ρ a * N * (ρ a')ᵀ = ρ b * (ρ c * N * (ρ c')ᵀ) * (ρ b')ᵀ := by
      rw [h1, h2, map_mul, map_mul, transpose_mul]; simp only [mul_assoc]
    by_cases hγ : γ ∈ E <;> by_cases hδ : δ ∈ E
    · have h : γ * δ ∈ E := by tauto
      simp only [asaiFun, hγ, hδ, h, dite_true]
      exact key (by ext; simp) (by ext; simp [mul_assoc]) M
    · have h : γ * δ ∉ E := by tauto
      simp only [asaiFun, hγ, hδ, h, dite_true, dite_false, mul_smul_comm, smul_mul_assoc]
      congr 1
      exact key (by ext; simp [mul_assoc]) (by ext; simp [mul_assoc]) _
    · have h : γ * δ ∉ E := by tauto
      simp only [asaiFun, hγ, hδ, h, dite_true, dite_false, transpose_mul, transpose_transpose]
      congr 1
      rw [← mul_assoc (ρ ⟨s * δ * s⁻¹, _⟩)]
      exact key (by ext; simp [mul_assoc]) (by ext; simp [mul_assoc]) _
    · have h : γ * δ ∈ E := by tauto
      simp only [asaiFun, hγ, hδ, h, dite_true, dite_false, transpose_mul, transpose_transpose,
        transpose_smul, mul_smul_comm, smul_mul_assoc, smul_smul, he, one_smul]
      rw [← mul_assoc (ρ ⟨s * δ, _⟩)]
      exact key (by ext; simp [mul_assoc]) (by ext; simp [mul_assoc]) _

variable {hs : s ∉ E}

/-- `h ∈ E` acts on `x ⊗ y` by `ρ(h) ⊗ ρ(s h s⁻¹)`. -/
lemma asai_of_mem {e : k} (he : e * e = 1) (h : E) (x y : Fin d → k) :
    asai hE s hs ρ e he h (vecMulVec x y) =
      vecMulVec (ρ h *ᵥ x) (conjRep hE s ρ h *ᵥ y) := by
  change asaiFun hE s hs ρ e h _ = _
  simp only [asaiFun, h.2, dite_true]
  rw [mul_vecMulVec, vecMulVec_mul, vecMul_transpose]
  rfl

/-- `s` acts by `x ⊗ y ↦ ± y ⊗ ρ(s²) x`. -/
lemma asai_s {e : k} (he : e * e = 1) (x y : Fin d → k) :
    asai hE s hs ρ e he s (vecMulVec x y) = e • vecMulVec y (ρ (sq hE s) *ᵥ x) := by
  change asaiFun hE s hs ρ e s _ = _
  have h1 : ρ ⟨s * s⁻¹, by simp⟩ = 1 := by rw [← map_one ρ]; congr 1; ext; simp
  have h2 : ρ ⟨s * s, Subgroup.mul_self_mem_of_index_two hE s⟩ = ρ (sq hE s) := by
    congr 1; ext; simp [sq, pow_two]
  simp only [asaiFun, hs, dite_false, h1, h2, one_mul]
  rw [transpose_vecMulVec, vecMulVec_mul, vecMul_transpose]

/-- The `Γ`-invariant linear forms, that is, the homomorphisms to the trivial representation. -/
def invForms (V : Representation k Γ (Matrix (Fin d) (Fin d) k)) :
    Submodule k (Module.Dual k (Matrix (Fin d) (Fin d) k)) where
  carrier := {β | ∀ γ M, β (V γ M) = β M}
  add_mem' h1 h2 γ M := by simp [h1 γ M, h2 γ M]
  zero_mem' := by simp
  smul_mem' c β h γ M := by simp [h γ M]

/-- The linear form `x ⊗ y ↦ xᵀ b y`. -/
def form : Matrix (Fin d) (Fin d) k →ₗ[k] Module.Dual k (Matrix (Fin d) (Fin d) k) where
  toFun b :=
    { toFun := fun M => (bᵀ * M).trace
      map_add' := by simp [mul_add]
      map_smul' := by simp }
  map_add' b c := by ext1; simp [add_mul]
  map_smul' a b := by ext1; simp

lemma form_apply (b M : Matrix (Fin d) (Fin d) k) : form b M = (bᵀ * M).trace := rfl

lemma form_single (b : Matrix (Fin d) (Fin d) k) (i j : Fin d) :
    form b (Matrix.single i j 1) = b i j := by
  simp [form_apply, Matrix.trace_mul_single]

lemma form_injective : Function.Injective (form (k := k) (d := d)) := fun b c h => by
  ext i j; rw [← form_single b, h, form_single]

lemma form_surjective : Function.Surjective (form (k := k) (d := d)) := fun β => by
  refine ⟨Matrix.of fun i j => β (Matrix.single i j 1), ?_⟩
  refine LinearMap.ext fun M => ?_
  rw [Matrix.matrix_eq_sum_single M]
  simp only [map_sum]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
  have : Matrix.single i j (M i j) = M i j • Matrix.single i j (1 : k) := by simp
  rw [this, map_smul, map_smul, form_single]; rfl

/-- `x ⊗ y ↦ xᵀ b y` is invariant under `As^±` if and only if `b` solves (7.2) with sign `±`. -/
lemma form_mem {e : k} (he : e * e = 1) (b : Matrix (Fin d) (Fin d) k) :
    form b ∈ invForms (asai hE s hs ρ e he) ↔
      Pairing hE s ρ b ∧ bᵀ = e • (b * ρ (sq hE s)) := by
  have hEact (h : E) (M) : form b (asai hE s hs ρ e he h M) =
      form ((ρ h)ᵀ * b * conjRep hE s ρ h) M := by
    have : asai hE s hs ρ e he h M = ρ h * M * (conjRep hE s ρ h)ᵀ := by
      change asaiFun hE s hs ρ e h _ = _
      simp only [asaiFun, h.2, dite_true]; rfl
    rw [this, form_apply, form_apply, ← mul_assoc, trace_mul_comm]
    simp only [transpose_mul, transpose_transpose, mul_assoc]
  have hsact (M) : form b (asai hE s hs ρ e he s M) = form (e • (b * ρ (sq hE s)))ᵀ M := by
    have h1 : ρ ⟨s * s⁻¹, by simp⟩ = 1 := by rw [← map_one ρ]; congr 1; ext; simp
    have h2 : ρ ⟨s * s, Subgroup.mul_self_mem_of_index_two hE s⟩ = ρ (sq hE s) := by
      congr 1; ext; simp [sq, pow_two]
    have : asai hE s hs ρ e he s M = e • (Mᵀ * (ρ (sq hE s))ᵀ) := by
      change asaiFun hE s hs ρ e s _ = _
      simp only [asaiFun, hs, dite_false, h1, h2, one_mul]
    rw [this, form_apply, form_apply, transpose_transpose, ← trace_transpose]
    simp only [transpose_mul, transpose_smul, transpose_transpose, mul_smul_comm, smul_mul_assoc,
      trace_smul]
    rw [mul_assoc, trace_mul_comm, mul_assoc, trace_mul_comm]
  constructor
  · intro H
    refine ⟨fun h => form_injective (LinearMap.ext fun M => by rw [← hEact, H]), ?_⟩
    have : b = (e • (b * ρ (sq hE s)))ᵀ :=
      form_injective (LinearMap.ext fun M => by rw [← hsact, H])
    conv_lhs => rw [this, transpose_transpose]
  · rintro ⟨h1, h2⟩ γ M
    have hE' (h : E) (M) : form b (asai hE s hs ρ e he h M) = form b M := by rw [hEact, h1]
    have hs' (M) : form b (asai hE s hs ρ e he s M) = form b M := by
      rw [hsact, ← h2, transpose_transpose]
    by_cases hγ : γ ∈ E
    · exact hE' ⟨γ, hγ⟩ M
    · have hγ' : γ * s⁻¹ ∈ E := by
        rw [Subgroup.mul_mem_iff_of_index_two hE, inv_mem_iff]; tauto
      have : γ = (⟨γ * s⁻¹, hγ'⟩ : E) * s := by simp
      rw [this, map_mul, mul_apply_eq_comp, hE', hs']

/-- **Lemma 7.2 (3)**, last assertion. If `ρ` is irreducible and conjugate self-dual of sign `ε`,
the space of `Γ`-invariant linear forms on `As^ε(ρ)` is one-dimensional, and on `As^{-ε}(ρ)` it is
zero. -/
theorem asai_invariants [IsAlgClosed k] [(toRep ρ).IsIrreducible] (h2 : (2 : k) ≠ 0) (hd : 0 < d)
    {b : Matrix (Fin d) (Fin d) k} (hu : IsUnit b) (hb : Pairing hE s ρ b) {ε : k}
    (hε1 : ε * ε = 1) (hε : bᵀ = ε • (b * ρ (sq hE s))) :
    Module.finrank k (invForms (asai hE s hs ρ ε hε1)) = 1 ∧
      invForms (asai hE s hs ρ (-ε) (by simpa using hε1)) = ⊥ := by
  have : Nonempty (Fin d) := ⟨⟨0, hd⟩⟩
  have hb0 : b ≠ 0 := hu.ne_zero
  constructor
  · have hspan : invForms (asai hE s hs ρ ε hε1) = Submodule.span k {form b} := by
      apply le_antisymm
      · intro β hβ
        obtain ⟨b', rfl⟩ := form_surjective β
        obtain ⟨c, rfl⟩ := pairing_unique hu hb ((form_mem hε1 b').1 hβ).1
        exact Submodule.mem_span_singleton.2 ⟨c, by rw [map_smul]⟩
      · rw [Submodule.span_singleton_le_iff_mem]
        exact (form_mem hε1 b).2 ⟨hb, hε⟩
    rw [hspan]
    exact finrank_span_singleton fun h => hb0 (form_injective (by rw [h, map_zero]))
  · rw [eq_bot_iff]
    intro β hβ
    obtain ⟨b', rfl⟩ := form_surjective β
    obtain ⟨h3, h4⟩ := (form_mem _ b').1 hβ
    obtain ⟨c, rfl⟩ := pairing_unique hu hb h3
    have hu2 : IsUnit (b * ρ (sq hE s)) := hu.mul ((Group.isUnit _).map ρ)
    have h5 : (2 * c * ε) • (b * ρ (sq hE s)) = 0 := by
      rw [transpose_smul, hε, smul_mul_assoc] at h4
      have := sub_eq_zero.2 h4
      rw [← this]; module
    have hε0 : ε ≠ 0 := fun h => by simp [h] at hε1
    have hc : c = 0 := by
      have := (smul_eq_zero.1 h5).resolve_right hu2.ne_zero
      simpa [h2, hε0] using this
    simp [hc]

end Langlands.ConjDual
