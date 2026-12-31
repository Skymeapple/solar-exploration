import Mathlib
/-!
# The weight filtration on a unitary group (Lemma 8.4 of liuxiv:2612.0205v3)

`E` is a field with an involution (`star`), `ι` a finite basis, `J e f = ⟨e, f⟩` the matrix of a
sesquilinear form, conjugate-linear in the first variable, and `wt : ι → ℚ` a weight function such
that `J e f ≠ 0` only if `wt e + wt f = C`. We prove the statements of the lemma for the groups of
rational points. That `N(wt ≥ r)` is connected and split as an algebraic group is not formalized.
-/
open Matrix
namespace Langlands.Unitary
set_option linter.unusedSectionVars false

variable {E ι : Type*} [Field E] [StarRing E] [Fintype ι] [DecidableEq ι]

/-- `𝔫_r`: the matrices `b` with `b e f = 0` unless `wt e - wt f ≥ r`. -/
def Raises (wt : ι → ℚ) (r : ℚ) (b : Matrix ι ι E) : Prop := ∀ e f, wt e - wt f < r → b e f = 0

/-- `𝔲_r`: `b e f = 0` unless `wt e - wt f = r`, and `⟨b e, f⟩ + ⟨e, b f⟩ = 0`, equation (8.8). -/
def u (J : Matrix ι ι E) (wt : ι → ℚ) (r : ℚ) : AddSubgroup (Matrix ι ι E) where
  carrier := {b | (∀ e f, wt e - wt f ≠ r → b e f = 0) ∧ bᴴ * J + J * b = 0}
  zero_mem' := by simp
  add_mem' := by
    rintro a b ⟨ha, ha'⟩ ⟨hb, hb'⟩
    refine ⟨fun e f h => by simp [ha e f h, hb e f h], ?_⟩
    rw [conjTranspose_add, add_mul, mul_add, add_add_add_comm, ha', hb', add_zero]
  neg_mem' := by
    rintro a ⟨ha, ha'⟩
    refine ⟨fun e f h => by simp [ha e f h], ?_⟩
    rw [conjTranspose_neg, neg_mul, mul_neg, ← neg_add, ha', neg_zero]

/-- The unitary group of the form `J`. -/
def U (J : Matrix ι ι E) : Subgroup (Matrix ι ι E)ˣ where
  carrier := {g | (g : Matrix ι ι E)ᴴ * J * g = J}
  one_mem' := by simp
  mul_mem' := by
    intro a b ha hb
    simp only [Set.mem_ofPred_eq, Units.val_mul, conjTranspose_mul] at *
    calc _ = (b : Matrix ι ι E)ᴴ * ((a : Matrix ι ι E)ᴴ * J * a) * b := by simp only [mul_assoc]
      _ = J := by rw [ha, hb]
  inv_mem' := by
    intro a ha
    simp only [Set.mem_ofPred_eq] at *
    have h : (a : Matrix ι ι E) * (a⁻¹ : (Matrix ι ι E)ˣ) = 1 := a.mul_inv
    have h' : ((a⁻¹ : (Matrix ι ι E)ˣ) : Matrix ι ι E)ᴴ * (a : Matrix ι ι E)ᴴ = 1 := by
      rw [← conjTranspose_mul, h, conjTranspose_one]
    conv_lhs => rw [← ha]
    calc _ = (((a⁻¹ : (Matrix ι ι E)ˣ) : Matrix ι ι E)ᴴ * (a : Matrix ι ι E)ᴴ) * J *
          ((a : Matrix ι ι E) * (a⁻¹ : (Matrix ι ι E)ˣ)) := by simp only [mul_assoc]
      _ = J := by rw [h, h', one_mul, mul_one]

variable {wt : ι → ℚ} {J : Matrix ι ι E}

lemma Raises.mul {r r' : ℚ} {a b : Matrix ι ι E} (ha : Raises wt r a) (hb : Raises wt r' b) :
    Raises wt (r + r') (a * b) := fun e f h => by
  rw [Matrix.mul_apply]
  refine Finset.sum_eq_zero fun g _ => ?_
  by_cases h1 : wt e - wt g < r
  · rw [ha e g h1, zero_mul]
  · rw [hb g f (by linarith), mul_zero]

lemma Raises.mono {r r' : ℚ} (h : r ≤ r') {a : Matrix ι ι E} (ha : Raises wt r' a) :
    Raises wt r a := fun e f hf => ha e f (by linarith)

lemma Raises.add {r : ℚ} {a b : Matrix ι ι E} (ha : Raises wt r a) (hb : Raises wt r b) :
    Raises wt r (a + b) := fun e f h => by rw [Matrix.add_apply, ha e f h, hb e f h, add_zero]

lemma Raises.neg {r : ℚ} {a : Matrix ι ι E} (ha : Raises wt r a) : Raises wt r (-a) :=
  fun e f h => by rw [Matrix.neg_apply, ha e f h, neg_zero]

lemma Raises.smul {r : ℚ} (c : E) {a : Matrix ι ι E} (ha : Raises wt r a) : Raises wt r (c • a) :=
  fun e f h => by rw [Matrix.smul_apply, ha e f h, smul_zero]

lemma raises_one : Raises wt 0 (1 : Matrix ι ι E) := fun e f h =>
  Matrix.one_apply_ne (by rintro rfl; simp at h)

/-- Raising matrices are nilpotent. -/
lemma Raises.isNilpotent {r : ℚ} (hr : 0 < r) {a : Matrix ι ι E} (ha : Raises wt r a) :
    IsNilpotent a := by
  have hp (n : ℕ) : Raises wt (n * r) (a ^ n) := by
    induction n with
    | zero => simpa using raises_one
    | succ n ih => rw [pow_succ]; convert ih.mul ha using 1; push_cast; ring
  obtain ⟨B, hB⟩ : ∃ B : ℚ, ∀ e f, wt e - wt f < B := by
    obtain ⟨B, hB⟩ := (Set.finite_range fun p : ι × ι => wt p.1 - wt p.2).bddAbove
    exact ⟨B + 1, fun e f => by have := hB ⟨(e, f), rfl⟩; simp only at this; linarith⟩
  obtain ⟨n, hn⟩ := exists_nat_gt (B / r)
  refine ⟨n, ?_⟩
  ext e f
  exact hp n e f (by have := hB e f; have := (div_lt_iff₀ hr).1 hn; linarith)

/-- The inverse of a unit in `1 + 𝔫_r` is in `1 + 𝔫_r`. -/
lemma raises_inv {r : ℚ} (hr : 0 < r) (g : (Matrix ι ι E)ˣ) (hg : Raises wt r (g.val - 1)) :
    Raises wt r (g⁻¹.val - 1) := by
  obtain ⟨n, hn⟩ := (hg.neg).isNilpotent hr
  have h1 : g⁻¹.val = ∑ i ∈ Finset.range n, (-(g.val - 1)) ^ i := by
    have := mul_neg_geom_sum (-(g.val - 1)) n
    rw [hn, sub_zero, sub_neg_eq_add, add_sub_cancel] at this
    exact Units.inv_eq_of_mul_eq_one_right this
  have h0 : Raises wt 0 g⁻¹.val := by
    rw [h1]
    refine Finset.sum_induction _ (Raises wt 0) (fun _ _ => Raises.add) (fun _ _ _ => rfl) ?_
    intro i _hi
    clear _hi
    induction i with
    | zero => simpa using raises_one
    | succ i ih => rw [pow_succ]; simpa using ih.mul (hg.neg.mono hr.le)
  have h2 : g⁻¹.val - 1 = g⁻¹.val * (-(g.val - 1)) := by
    rw [neg_sub, mul_sub, mul_one, g.inv_mul]
  rw [h2]; simpa using h0.mul hg.neg

/-- `N(wt ≥ r)`, the elements of the unitary group with `u e f = δ e f` if `wt e - wt f < r`. -/
def N (J : Matrix ι ι E) (wt : ι → ℚ) (r : ℚ) (hr : 0 < r) : Subgroup (Matrix ι ι E)ˣ where
  carrier := {g | g ∈ U J ∧ Raises wt r (g.val - 1)}
  one_mem' := ⟨one_mem _, by simp [Raises]⟩
  mul_mem' := by
    rintro a b ⟨ha, ha'⟩ ⟨hb, hb'⟩
    refine ⟨mul_mem ha hb, ?_⟩
    have : (a * b).val - 1 = (a.val - 1) * (b.val - 1) + (a.val - 1) + (b.val - 1) := by
      rw [Units.val_mul]; noncomm_ring
    rw [this]
    exact (((ha'.mul hb').mono (by linarith)).add ha').add hb'
  inv_mem' := by
    rintro a ⟨ha, ha'⟩
    exact ⟨inv_mem ha, raises_inv hr a ha'⟩

lemma mem_N {r : ℚ} {hr : 0 < r} {g : (Matrix ι ι E)ˣ} : g ∈ N J wt r hr ↔
    g.val ᴴ * J * g.val = J ∧ ∀ e f, wt e - wt f < r → g.val e f = if e = f then 1 else 0 := by
  refine and_congr Iff.rfl (forall_congr' fun e => forall_congr' fun f => imp_congr_right fun _ => ?_)
  rw [Matrix.sub_apply, sub_eq_zero, Matrix.one_apply]

/-- **Lemma 8.4 (1)**: `N(wt ≥ r')` is normalized by `N(wt ≥ r)` and contained in it if `r ≤ r'`. -/
theorem N_normal {r r' : ℚ} (hr : 0 < r) (h : r ≤ r') :
    N J wt r' (hr.trans_le h) ≤ N J wt r hr ∧
      ((N J wt r' (hr.trans_le h)).subgroupOf (N J wt r hr)).Normal := by
  refine ⟨fun g hg => ⟨hg.1, hg.2.mono h⟩, ⟨?_⟩⟩
  rintro ⟨a, haN⟩ ha' ⟨g, hg⟩
  rw [Subgroup.mem_subgroupOf] at ha' ⊢
  obtain ⟨ha, ha'⟩ := ha'
  refine ⟨mul_mem (mul_mem hg.1 ha) (inv_mem hg.1), ?_⟩
  have h0 {x : (Matrix ι ι E)ˣ} (hx : x ∈ N J wt r hr) : Raises wt 0 x.val := by
    have := (hx.2.mono hr.le).add raises_one
    simpa using this
  have : (g * a * g⁻¹).val - 1 = g.val * (a.val - 1) * g⁻¹.val := by
    rw [mul_sub, sub_mul, mul_one, g.mul_inv]; rfl
  change Raises wt r' ((g * a * g⁻¹).val - 1)
  rw [this]
  simpa using ((h0 hg).mul ha').mul (h0 (inv_mem hg))

/-- The part of `b` in the positions with `wt e - wt f = r`. -/
def lead (wt : ι → ℚ) (r : ℚ) (b : Matrix ι ι E) : Matrix ι ι E :=
  Matrix.of fun e f => if wt e - wt f = r then b e f else 0

lemma lead_apply (r : ℚ) (b : Matrix ι ι E) (e f : ι) :
    lead wt r b e f = if wt e - wt f = r then b e f else 0 := rfl

/-- The leading part of an element of `N(wt ≥ r)` lies in `𝔲_r`. -/
lemma lead_mem {C r : ℚ} (hJ : ∀ e f, J e f ≠ 0 → wt e + wt f = C) (hr : 0 < r)
    {g : (Matrix ι ι E)ˣ} (hg : g ∈ N J wt r hr) : lead wt r (g.val - 1) ∈ u J wt r := by
  refine ⟨fun e f h => by rw [lead_apply, ite_eq_right h], ?_⟩
  obtain ⟨h1, h2⟩ := hg
  set b := g.val - 1 with hb
  have hgb : g.val = 1 + b := by rw [hb]; abel
  have h3 : bᴴ * J + J * b + bᴴ * J * b = 0 := by
    change g.valᴴ * J * g.val = J at h1
    rw [hgb, conjTranspose_add, conjTranspose_one] at h1
    have : (1 + bᴴ) * J * (1 + b) = J + (bᴴ * J + J * b + bᴴ * J * b) := by noncomm_ring
    rw [this] at h1
    simpa using h1
  ext e f
  rw [Matrix.add_apply, Matrix.mul_apply, Matrix.mul_apply, Matrix.zero_apply]
  by_cases hef : wt e + wt f = C - r
  · have h4 := congrFun (congrFun h3 e) f
    have h5 : (bᴴ * J * b) e f = 0 := by
      rw [Matrix.mul_apply]
      refine Finset.sum_eq_zero fun x _ => ?_
      rw [Matrix.mul_apply, Finset.sum_mul]
      refine Finset.sum_eq_zero fun y _ => ?_
      by_cases hy : wt y - wt e < r
      · rw [conjTranspose_apply, h2 y e hy]; simp
      by_cases hx : wt x - wt f < r
      · rw [h2 x f hx, mul_zero]
      by_cases hyx : J y x = 0
      · rw [hyx]; simp
      have := hJ y x hyx
      linarith
    rw [Matrix.add_apply, Matrix.add_apply, h5, add_zero, Matrix.mul_apply, Matrix.mul_apply,
      Matrix.zero_apply] at h4
    rw [← h4]
    congr 1
    · refine Finset.sum_congr rfl fun x _ => ?_
      by_cases hx : J x f = 0
      · simp [hx]
      have := hJ x f hx
      rw [conjTranspose_apply, conjTranspose_apply, lead_apply, ite_eq_left (by linarith)]
    · refine Finset.sum_congr rfl fun x _ => ?_
      by_cases hx : J e x = 0
      · simp [hx]
      have := hJ e x hx
      rw [lead_apply, ite_eq_left (by linarith)]
  · rw [Finset.sum_eq_zero, Finset.sum_eq_zero, add_zero]
    · intro x _
      by_cases hx : J e x = 0
      · simp [hx]
      have := hJ e x hx
      rw [lead_apply, ite_eq_right (fun h => hef (by linarith)), mul_zero]
    · intro x _
      by_cases hx : J x f = 0
      · simp [hx]
      have := hJ x f hx
      rw [conjTranspose_apply, lead_apply, ite_eq_right (fun h => hef (by linarith)), star_zero, zero_mul]

/-- **Lemma 8.4 (2)**: the entries with `wt e - wt f = r` define a homomorphism
`N(wt ≥ r) → 𝔲_r`. -/
def leadHom {C r : ℚ} (hJ : ∀ e f, J e f ≠ 0 → wt e + wt f = C) (hr : 0 < r) :
    N J wt r hr →* Multiplicative (u J wt r) where
  toFun g := .ofAdd ⟨lead wt r (g.1.val - 1), lead_mem hJ hr g.2⟩
  map_one' := by
    apply Multiplicative.toAdd.injective
    ext e f; simp [lead_apply]
  map_mul' a b := by
    apply Multiplicative.toAdd.injective
    ext e f
    have h := ((a.2.2).mul (b.2.2)) e f
    have h' : (a * b).1.val - 1 =
        (a.1.val - 1) * (b.1.val - 1) + (a.1.val - 1) + (b.1.val - 1) := by
      rw [Subgroup.coe_mul, Units.val_mul]; noncomm_ring
    simp only [toAdd_ofAdd, toAdd_mul, AddSubgroup.coe_add, Matrix.add_apply, lead_apply, h']
    split_ifs with hef
    · rw [h (by linarith), zero_add]
    · simp

/-- **Lemma 8.4 (2)**, the kernel is `N(wt ≥ r + 1/2)` if all weight differences are half
integers and `r` is one. -/
theorem ker_leadHom {C r : ℚ} (hJ : ∀ e f, J e f ≠ 0 → wt e + wt f = C) (hr : 0 < r)
    (hwt : ∀ e f, ∃ m : ℤ, wt e - wt f = m / 2) (hr2 : ∃ m : ℤ, r = m / 2) :
    (leadHom hJ hr).ker = (N J wt (r + 1 / 2) (by linarith)).subgroupOf (N J wt r hr) := by
  ext ⟨g, hg⟩
  rw [MonoidHom.mem_ker, Subgroup.mem_subgroupOf]
  constructor
  · intro h
    refine ⟨hg.1, fun e f hef => ?_⟩
    rcases lt_or_ge (wt e - wt f) r with h1 | h1
    · exact hg.2 e f h1
    · obtain ⟨m, hm⟩ := hwt e f
      obtain ⟨l, hl⟩ := hr2
      have h2 : (l : ℚ) ≤ m := by linarith
      have h3 : (m : ℚ) < l + 1 := by linarith
      have h4 : l = m := by
        have h2 : l ≤ m := by exact_mod_cast h2
        have h3 : m < l + 1 := by exact_mod_cast h3
        omega
      have h5 := congrFun (congrFun (congrArg
        (fun x : Multiplicative (u J wt r) => (x.toAdd : Matrix ι ι E)) h) e) f
      change lead wt r (g.val - 1) e f = 0 at h5
      rwa [lead_apply, ite_eq_left (by rw [hm, hl, h4])] at h5
  · intro h
    apply Multiplicative.toAdd.injective
    ext e f
    change lead wt r (g.val - 1) e f = 0
    rw [lead_apply]
    split_ifs with hef
    · exact h.2 e f (by linarith)
    · rfl

/-- **Lemma 8.4 (2)**, surjectivity on rational points, in every characteristic. The element
`(1 + a b) (1 - ā b)⁻¹` with `a + ā = 1` lifts `b ∈ 𝔲_r`. -/
theorem leadHom_surjective {C r : ℚ} (hJ : ∀ e f, J e f ≠ 0 → wt e + wt f = C) (hr : 0 < r)
    (hstar : ∃ a : E, a + star a = 1) : Function.Surjective (leadHom hJ hr) := by
  intro x
  obtain ⟨⟨b, hb, hb'⟩, rfl⟩ := Multiplicative.ofAdd.surjective x
  obtain ⟨a, ha⟩ := hstar
  have hbR : Raises wt r b := fun e f h => hb e f h.ne
  have hunit (c : E) : IsUnit (1 + c • b) := ((hbR.smul c).isNilpotent hr).isUnit_one_add
  obtain ⟨p, hp⟩ := hunit a
  obtain ⟨q, hq⟩ := hunit (-star a)
  have hJb : bᴴ * J = -(J * b) := eq_neg_of_add_eq_zero_left hb'
  have hpJ : p.valᴴ * J = J * q.val := by
    rw [hp, hq, conjTranspose_add, conjTranspose_smul, conjTranspose_one, add_mul, smul_mul_assoc,
      hJb, mul_add, one_mul, mul_one, mul_smul_comm, smul_neg, neg_smul]
  have hqJ : q.valᴴ * J = J * p.val := by
    rw [hp, hq, conjTranspose_add, conjTranspose_smul, conjTranspose_one, add_mul, smul_mul_assoc,
      hJb, mul_add, one_mul, mul_one, mul_smul_comm, star_neg, star_star, smul_neg, neg_smul, neg_neg]
  have hpq : q.val * p.val = p.val * q.val := by
    rw [hp, hq]
    simp only [mul_add, add_mul, one_mul, mul_one, smul_mul_smul_comm, mul_comm a]
    abel
  have hqR : Raises wt r (q.val - 1) := by rw [hq, add_sub_cancel_left]; exact hbR.smul _
  have hqi : Raises wt r (q⁻¹.val - 1) := raises_inv hr q hqR
  have hsub : (p * q⁻¹).val - 1 = b + b * (q⁻¹.val - 1) := by
    have h1 : p.val = q.val + b := by
      rw [hp, hq, add_assoc]
      congr 1
      nth_rewrite 3 [← one_smul E b]
      rw [← add_smul, ← ha]; congr 1; ring
    rw [Units.val_mul, h1, add_mul, q.mul_inv, mul_sub, mul_one]; abel
  have h2 : Raises wt (r + r) (b * (q⁻¹.val - 1)) := hbR.mul hqi
  have hmem : p * q⁻¹ ∈ N J wt r hr := by
    refine ⟨?_, by rw [hsub]; exact hbR.add (h2.mono (by linarith))⟩
    change (p * q⁻¹).valᴴ * J * (p * q⁻¹).val = J
    have hqq : q⁻¹.valᴴ * q.valᴴ = 1 := by
      rw [← conjTranspose_mul, q.mul_inv, conjTranspose_one]
    calc (p * q⁻¹).valᴴ * J * (p * q⁻¹).val
        = q⁻¹.valᴴ * (p.valᴴ * J) * p.val * q⁻¹.val := by
          rw [Units.val_mul, conjTranspose_mul]; simp only [mul_assoc]
      _ = q⁻¹.valᴴ * (J * (q.val * p.val)) * q⁻¹.val := by rw [hpJ]; simp only [mul_assoc]
      _ = q⁻¹.valᴴ * (J * p.val) * (q.val * q⁻¹.val) := by rw [hpq]; simp only [mul_assoc]
      _ = (q⁻¹.valᴴ * q.valᴴ) * J := by rw [← hqJ, q.mul_inv, mul_one, mul_assoc]
      _ = J := by rw [hqq, one_mul]
  refine ⟨⟨_, hmem⟩, ?_⟩
  apply Multiplicative.toAdd.injective
  ext e f
  change lead wt r ((p * q⁻¹).val - 1) e f = b e f
  rw [lead_apply, hsub, Matrix.add_apply]
  split_ifs with hef
  · rw [h2 e f (by linarith), add_zero]
  · exact (hb e f hef).symm

omit [Fintype ι] [DecidableEq ι] in
/-- A nontrivial involution has an element of trace one. -/
lemma exists_trace_one (h : ∃ x : E, star x ≠ x) : ∃ a : E, a + star a = 1 := by
  obtain ⟨x, hx⟩ : ∃ x : E, x + star x ≠ 0 := by
    by_cases h2 : (2 : E) = 0
    · obtain ⟨x, hx⟩ := h
      refine ⟨x, fun h0 => hx ?_⟩
      have : star x = -x := (neg_eq_of_add_eq_zero_right h0).symm
      rw [this, neg_eq_iff_add_eq_zero, ← two_mul, h2, zero_mul]
    · exact ⟨1, by rwa [star_one, one_add_one_eq_two]⟩
  refine ⟨x / (x + star x), ?_⟩
  have : star (x + star x) = x + star x := by rw [star_add, star_star, add_comm]
  rw [star_div₀, this, ← add_div, div_self hx]

/-! ### The form of the paper -/

/-- The form on `x_1, …, x_n, y_1, …, y_n` with `⟨x_i, y_j⟩ = δ_{i+j,n+1}` and
`⟨v, u⟩ = ϵ \overline{⟨u, v⟩}`. -/
def paperForm (n : ℕ) (ϵ : E) : Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) E
  | .inl i, .inr j => if j = i.rev then 1 else 0
  | .inr i, .inl j => if j = i.rev then ϵ else 0
  | _, _ => 0

omit [StarRing E] in
lemma paperForm_wt {n : ℕ} (ϵ : E) {wt : Fin n ⊕ Fin n → ℚ} {C : ℚ}
    (h : ∀ i, wt (.inl i) + wt (.inr i.rev) = C) (e f) (hef : paperForm n ϵ e f ≠ 0) :
    wt e + wt f = C := by
  rcases e with i | i <;> rcases f with j | j <;> simp only [paperForm, ne_eq] at hef
  · simp at hef
  · obtain rfl : j = i.rev := by by_contra hj; simp [hj] at hef
    exact h i
  · obtain rfl : j = i.rev := by by_contra hj; simp [hj] at hef
    have := h i.rev
    rw [Fin.rev_rev] at this; linarith
  · simp at hef

/-- **Lemma 8.4** on rational points, for the form of the paper. -/
theorem lemma_8_4 {n : ℕ} (ϵ : E) (hE : ∃ x : E, star x ≠ x) {wt : Fin n ⊕ Fin n → ℚ} {C : ℚ}
    (h : ∀ i, wt (.inl i) + wt (.inr i.rev) = C) (hwt : ∀ e f, ∃ m : ℤ, wt e - wt f = m / 2)
    {r : ℚ} (hr : 0 < r) (hr2 : ∃ m : ℤ, r = m / 2) :
    (∀ r' (h : r ≤ r'), N (paperForm n ϵ) wt r' (hr.trans_le h) ≤ N (paperForm n ϵ) wt r hr ∧
      ((N (paperForm n ϵ) wt r' (hr.trans_le h)).subgroupOf (N (paperForm n ϵ) wt r hr)).Normal) ∧
    Function.Surjective (leadHom (paperForm_wt ϵ h) hr) ∧
    (leadHom (paperForm_wt ϵ h) hr).ker =
      (N (paperForm n ϵ) wt (r + 1 / 2) (by linarith)).subgroupOf (N (paperForm n ϵ) wt r hr) :=
  ⟨fun _ h => N_normal hr h, leadHom_surjective _ hr (exists_trace_one hE),
    ker_leadHom _ hr hwt hr2⟩

end Langlands.Unitary
