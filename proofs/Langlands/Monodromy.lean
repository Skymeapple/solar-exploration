import Mathlib
/-!
# Quasi-unipotent monodromy (Lemma 21.10 of liuxiv:2612.0205v3, algebraic part)

Matrices are over a field `K` of characteristic zero (in the paper a finite extension of `ℚ_ℓ`).
In the paper `τ` generates the pro-`ℓ` part of the inertia group at a point `b`, and `g` is a power
of Frobenius with `g τ g⁻¹ = τ ^ Q`, `Q = q ^ r_b`. The `ℓ`-adic topology is not used here. It is
needed for part (2), which is completed in `Langlands.PadicPower`.
-/
open Matrix
namespace Langlands.Monodromy

/-! ### Logarithms of unipotent elements -/

section Log
variable {A : Type*} [Ring A] [Algebra ℚ A]

/-- `exp a = 1 + a + a² w` with `w` a polynomial in `a`. -/
lemma exp_tail {a : A} (ha : IsNilpotent a) :
    ∃ w, IsNilpotent.exp a = 1 + a + a ^ 2 * w ∧ ∀ x, Commute x a → Commute x w := by
  obtain ⟨k, hk⟩ := ha
  refine ⟨∑ i ∈ Finset.range k, ((i + 2).factorial : ℚ)⁻¹ • a ^ i, ?_, fun x hx => ?_⟩
  · rw [IsNilpotent.exp_eq_sum (k := k + 2) (by rw [pow_add, hk, zero_mul]),
      Finset.sum_range_succ', Finset.sum_range_succ', Finset.mul_sum]
    have h (i : ℕ) : a ^ 2 * (((i + 2).factorial : ℚ)⁻¹ • a ^ i) =
        ((i + 1 + 1).factorial : ℚ)⁻¹ • a ^ (i + 1 + 1) := by
      rw [mul_smul_comm, ← pow_add, add_comm 2 i]
    simp only [h]
    simp
    abel
  · exact Commute.sum_right _ _ _ fun i _ => (hx.pow_right i).smul_right _

/-- The exponential is injective on commuting nilpotent elements. -/
lemma exp_injective {a b : A} (hab : Commute a b) (ha : IsNilpotent a) (hb : IsNilpotent b)
    (h : IsNilpotent.exp a = IsNilpotent.exp b) : a = b := by
  have hc : IsNilpotent (a - b) := hab.isNilpotent_sub ha hb
  have h1 : IsNilpotent.exp (a - b) = 1 := by
    rw [sub_eq_add_neg, IsNilpotent.exp_add_of_commute hab.neg_right ha hb.neg, h,
      IsNilpotent.exp_mul_exp_neg_self hb]
  obtain ⟨w, hw, hcw⟩ := exp_tail hc
  have hcw := hcw (a - b) (Commute.refl _)
  have hu : IsUnit (1 + (a - b) * w) := (hcw.isNilpotent_mul_right hc).isUnit_one_add
  have h2 : (a - b) * (1 + (a - b) * w) = 0 := by
    rw [hw] at h1
    have : (a - b) * (1 + (a - b) * w) = (1 + (a - b) + (a - b) ^ 2 * w) - 1 := by noncomm_ring
    rw [this, h1, sub_self]
  exact sub_eq_zero.1 ((hu.mul_left_eq_zero).1 h2)

/-- Logarithms in a commutative ring. -/
lemma exists_log_comm {B : Type*} [CommRing B] [Algebra ℚ B] {N : B} (hN : IsNilpotent N) :
    ∃ n, IsNilpotent n ∧ IsNilpotent.exp n = 1 + N := by
  have key (k : ℕ) : ∃ n y : B, IsNilpotent n ∧
      (1 + N) * IsNilpotent.exp (-n) = 1 + N ^ (k + 1) * y := by
    induction k with
    | zero => exact ⟨0, 1, IsNilpotent.zero, by simp⟩
    | succ k ih =>
      obtain ⟨n, y, hn, h⟩ := ih
      have hz : IsNilpotent (N ^ (k + 1) * y) :=
        (Commute.all _ _).isNilpotent_mul_right (hN.pow_succ k)
      obtain ⟨w, hw, -⟩ := exp_tail hz.neg
      refine ⟨n + N ^ (k + 1) * y, N ^ k * y ^ 2 * (-1 + w + N ^ (k + 1) * y * w),
        (Commute.all _ _).isNilpotent_add hn hz, ?_⟩
      rw [neg_add, IsNilpotent.exp_add_of_commute (Commute.all _ _) hn.neg hz.neg, ← mul_assoc, h,
        hw]
      ring
  obtain ⟨k, hk⟩ := hN
  obtain ⟨n, y, hn, h⟩ := key k
  refine ⟨n, hn, ?_⟩
  rw [pow_succ, hk, zero_mul, zero_mul, add_zero] at h
  calc IsNilpotent.exp n = (1 + N) * IsNilpotent.exp (-n) * IsNilpotent.exp n := by rw [h, one_mul]
    _ = 1 + N := by rw [mul_assoc, IsNilpotent.exp_neg_mul_exp_self hn, mul_one]

/-- A unipotent element `1 + N` has a nilpotent logarithm which is a polynomial in `N`. -/
lemma exists_log {N : A} (hN : IsNilpotent N) :
    ∃ n, IsNilpotent n ∧ IsNilpotent.exp n = 1 + N ∧ ∀ x, Commute x N → Commute x n := by
  let B := Algebra.adjoin ℚ {N}
  let _ : CommRing B := inferInstanceAs (CommRing (Algebra.adjoin ℚ {N}))
  let N' : B := ⟨N, Algebra.self_mem_adjoin_singleton ℚ N⟩
  have hN' : IsNilpotent N' := by
    obtain ⟨k, hk⟩ := hN
    exact ⟨k, Subtype.ext hk⟩
  obtain ⟨n, hn, h⟩ := exists_log_comm hN'
  refine ⟨n, hn.map B.val, ?_, fun x hx => ?_⟩
  · have := congrArg B.val h
    rw [IsNilpotent.map_exp hn] at this
    exact this
  · have h1 : (n : A) ∈ Subalgebra.centralizer ℚ {x} := by
      refine Algebra.adjoin_le ?_ n.2
      rintro y hy
      rw [Set.mem_singleton_iff] at hy
      subst hy
      rw [SetLike.mem_coe, Subalgebra.mem_centralizer_iff]
      rintro z hz
      rw [Set.mem_singleton_iff] at hz
      subst hz
      exact hx
    exact (Subalgebra.mem_centralizer_iff ℚ).1 h1 x rfl

end Log

variable {K : Type*} [Field K] {d : ℕ}

/-- A matrix whose only eigenvalue is zero is nilpotent. -/
lemma isNilpotent_of_spectrum [IsAlgClosed K] {A : Matrix (Fin d) (Fin d) K}
    (h : ∀ x ∈ spectrum K A, x = 0) : IsNilpotent A := by
  have h1 : A.charpoly.roots = Multiset.replicate (Multiset.card A.charpoly.roots) 0 :=
    Multiset.eq_replicate_card.2 fun x hx =>
      h x (Matrix.mem_spectrum_iff_isRoot_charpoly.2 (Polynomial.isRoot_of_mem_roots hx))
  have h2 := (IsAlgClosed.splits A.charpoly).eq_prod_roots_of_monic A.charpoly_monic
  rw [h1] at h2
  refine ⟨Multiset.card A.charpoly.roots, ?_⟩
  have h3 := A.aeval_self_charpoly
  rw [h2] at h3
  simpa using h3

/-- If `τ` is conjugate to `τ ^ Q` with `Q ≥ 2`, then some power of `τ` is unipotent, since
`x ↦ x ^ Q` permutes the eigenvalues. -/
lemma exists_unipotent_pow [IsAlgClosed K] (g τ : (Matrix (Fin d) (Fin d) K)ˣ) {Q : ℕ} (hQ : 2 ≤ Q)
    (h : g * τ * g⁻¹ = τ ^ Q) : ∃ M : ℕ, 0 < M ∧ IsNilpotent ((τ ^ M).val - 1) := by
  set σ := spectrum K τ.val with hσ
  have hfin : σ.Finite := Matrix.finite_spectrum _
  have hconj : spectrum K (τ ^ Q).val = σ := by
    rw [← h]
    change spectrum K (g.val * τ.val * g⁻¹.val) = _
    exact spectrum.units_conjugate
  have himg : (fun x => x ^ Q) '' σ = σ := by
    conv_rhs => rw [← hconj, Units.val_pow_eq_pow_val]
    exact (spectrum.map_pow_of_pos τ.val (by omega)).symm
  have hmaps : Set.MapsTo (fun x => x ^ Q) σ σ := fun x hx => himg ▸ Set.mem_image_of_mem _ hx
  let f : σ → σ := hmaps.restrict
  have : Finite σ := hfin
  have hsurj : Function.Surjective f := by
    rintro ⟨y, hy⟩
    rw [← himg] at hy
    obtain ⟨x, hx, hxy⟩ := hy
    exact ⟨⟨x, hx⟩, Subtype.ext hxy⟩
  let e : Equiv.Perm σ := Equiv.ofBijective f ⟨Finite.injective_iff_surjective.2 hsurj, hsurj⟩
  have hiter (k : ℕ) (x : σ) : (((e ^ k) x : σ) : K) = (x : K) ^ Q ^ k := by
    induction k with
    | zero => simp
    | succ k ih =>
      rw [pow_succ', Equiv.Perm.mul_apply]
      change ((e ^ k) x : K) ^ Q = _
      rw [ih, ← pow_mul, pow_succ]
  have ho : 0 < orderOf e := orderOf_pos e
  have hQk : 2 ≤ Q ^ orderOf e := hQ.trans (Nat.le_self_pow ho.ne' Q)
  refine ⟨Q ^ orderOf e - 1, by omega, isNilpotent_of_spectrum fun x hx => ?_⟩
  have hx1 : x + 1 ∈ spectrum K (τ ^ (Q ^ orderOf e - 1)).val := by
    rw [spectrum.add_mem_iff, map_one, neg_add_eq_sub]
    exact hx
  rw [Units.val_pow_eq_pow_val, spectrum.map_pow_of_pos _ (by omega)] at hx1
  obtain ⟨y, hy, hxy⟩ := hx1
  have h0 : y ≠ 0 := by
    rintro rfl
    exact (spectrum.zero_notMem_iff K).2 τ.isUnit hy
  have h1 : y ^ Q ^ orderOf e = y := by
    have := hiter (orderOf e) ⟨y, hy⟩
    rw [pow_orderOf_eq_one] at this
    exact this.symm
  have h2 : y ^ (Q ^ orderOf e - 1) = 1 := by
    refine mul_right_cancel₀ h0 ?_
    rw [← pow_succ, one_mul, Nat.sub_add_cancel (by omega), h1]
  have h3 : y ^ (Q ^ orderOf e - 1) = x + 1 := hxy
  rw [h2] at h3
  simpa using h3.symm

/-- `exists_unipotent_pow` over any field, by passing to the algebraic closure. -/
lemma exists_unipotent_pow' (g τ : (Matrix (Fin d) (Fin d) K)ˣ) {Q : ℕ} (hQ : 2 ≤ Q)
    (h : g * τ * g⁻¹ = τ ^ Q) : ∃ M : ℕ, 0 < M ∧ IsNilpotent ((τ ^ M).val - 1) := by
  let φ : Matrix (Fin d) (Fin d) K →+* Matrix (Fin d) (Fin d) (AlgebraicClosure K) :=
    (algebraMap K (AlgebraicClosure K)).mapMatrix
  have hφ : Function.Injective φ :=
    Matrix.map_injective (algebraMap K (AlgebraicClosure K)).injective
  let ψ := Units.map (φ : Matrix (Fin d) (Fin d) K →* Matrix (Fin d) (Fin d) (AlgebraicClosure K))
  obtain ⟨M, hM, k, hk⟩ := exists_unipotent_pow (ψ g) (ψ τ) hQ (by
    rw [← map_mul, ← map_inv, ← map_mul, h, map_pow])
  refine ⟨M, hM, k, hφ ?_⟩
  rw [map_pow, map_sub, map_one, map_zero, ← hk, ← map_pow]
  rfl

variable [CharZero K]

/-- `exp n` as a unit. -/
noncomputable def expU {n : Matrix (Fin d) (Fin d) K} (hn : IsNilpotent n) :
    (Matrix (Fin d) (Fin d) K)ˣ :=
  ⟨IsNilpotent.exp n, IsNilpotent.exp (-n), IsNilpotent.exp_mul_exp_neg_self hn,
    IsNilpotent.exp_neg_mul_exp_self hn⟩

lemma conj_exp (g : (Matrix (Fin d) (Fin d) K)ˣ) {n : Matrix (Fin d) (Fin d) K}
    (hn : IsNilpotent n) :
    IsNilpotent (g.val * n * g⁻¹.val) ∧
      IsNilpotent.exp (g.val * n * g⁻¹.val) = g.val * IsNilpotent.exp n * g⁻¹.val := by
  let φ : Matrix (Fin d) (Fin d) K →+* Matrix (Fin d) (Fin d) K :=
    { toFun := fun x => g.val * x * g⁻¹.val
      map_one' := by rw [mul_one, g.mul_inv]
      map_zero' := by simp
      map_add' := fun x y => by rw [mul_add, add_mul]
      map_mul' := fun x y => by
        calc _ = g.val * x * 1 * y * g⁻¹.val := by simp only [mul_assoc, one_mul]
          _ = g.val * x * (g⁻¹.val * g.val) * y * g⁻¹.val := by rw [g.inv_mul]
          _ = _ := by simp only [mul_assoc] }
  exact ⟨hn.map φ, (IsNilpotent.map_exp hn φ).symm⟩

lemma exp_nsmul {n : Matrix (Fin d) (Fin d) K} (hn : IsNilpotent n) (m : ℕ) :
    IsNilpotent (m • n) ∧ IsNilpotent.exp (m • n) = IsNilpotent.exp n ^ m := by
  have hnil (m : ℕ) : IsNilpotent (m • n) := by
    rw [nsmul_eq_mul]; exact (Nat.cast_commute m n).isNilpotent_mul_left hn
  refine ⟨hnil m, ?_⟩
  induction m with
  | zero => simp
  | succ m ih =>
    rw [succ_nsmul, IsNilpotent.exp_add_of_commute ((Commute.refl n).smul_left m) (hnil m) hn, ih,
      pow_succ]

/-- **Lemma 21.10 (1)** for the pro-`ℓ` part `τ`: if `g τ g⁻¹ = τ ^ Q` with `Q ≥ 2`, then
`τ = s exp(n)`, where `s` has finite order, `n` is nilpotent, `s` and `n` commute with each other and
with everything that commutes with `τ`, `g n g⁻¹ = Q n`, and `g s g⁻¹ = s ^ Q`. -/
theorem quasi_unipotent (g τ : (Matrix (Fin d) (Fin d) K)ˣ) {Q : ℕ} (hQ : 2 ≤ Q)
    (h : g * τ * g⁻¹ = τ ^ Q) :
    ∃ (s : (Matrix (Fin d) (Fin d) K)ˣ) (n : Matrix (Fin d) (Fin d) K), IsOfFinOrder s ∧
      IsNilpotent n ∧ Commute s.val n ∧ τ.val = s.val * IsNilpotent.exp n ∧
      g.val * n * g⁻¹.val = Q • n ∧ g * s * g⁻¹ = s ^ Q ∧
      ∀ x, Commute x τ.val → Commute x s.val ∧ Commute x n := by
  obtain ⟨M, hM, hN⟩ := exists_unipotent_pow' g τ hQ h
  obtain ⟨l, hl, hexp, hcomm⟩ := exists_log hN
  rw [add_sub_cancel] at hexp
  have hlx {x} (hx : Commute x τ.val) : Commute x l := by
    refine hcomm x (Commute.sub_right ?_ (Commute.one_right x))
    rw [Units.val_pow_eq_pow_val]; exact hx.pow_right M
  have hMQ : (M : ℚ) ≠ 0 := by exact_mod_cast hM.ne'
  -- the logarithm of `τ`, up to finite order
  set n : Matrix (Fin d) (Fin d) K := (M : ℚ)⁻¹ • l with hn_def
  have hn : IsNilpotent n := hl.smul _
  have hMn : M • n = l := by
    rw [hn_def, ← Nat.cast_smul_eq_nsmul ℚ, smul_smul, mul_inv_cancel₀ hMQ, one_smul]
  have hnx {x} (hx : Commute x τ.val) : Commute x n := (hlx hx).smul_right _
  have hglg : g.val * l * g⁻¹.val = Q • l := by
    obtain ⟨h1, h2⟩ := conj_exp g hl
    obtain ⟨h3, h4⟩ := exp_nsmul hl Q
    refine exp_injective ?_ h1 h3 ?_
    · -- `g l g⁻¹` commutes with everything that commutes with `g τ g⁻¹ = τ ^ Q`
      have h5 : Commute (g⁻¹.val * l * g.val) τ.val := by
        have h6 : Commute l (τ ^ Q).val := by
          rw [Units.val_pow_eq_pow_val]
          exact ((hlx (Commute.refl _)).pow_left Q).symm
        have h7 : g * τ = τ ^ Q * g := by rw [← h]; group
        have h7 : g.val * τ.val = (τ ^ Q).val * g.val := congrArg Units.val h7
        have h8 : τ.val * g⁻¹.val = g⁻¹.val * (τ ^ Q).val := by
          have : τ * g⁻¹ = g⁻¹ * τ ^ Q := by rw [← h]; group
          exact congrArg Units.val this
        change g⁻¹.val * l * g.val * τ.val = τ.val * (g⁻¹.val * l * g.val)
        calc _ = g⁻¹.val * (l * (τ ^ Q).val) * g.val := by
              rw [mul_assoc, h7]; simp only [mul_assoc]
          _ = g⁻¹.val * (τ ^ Q).val * l * g.val := by rw [h6.eq]; simp only [mul_assoc]
          _ = _ := by rw [← h8]; simp only [mul_assoc]
      have h9 := (hlx h5).smul_right Q
      -- conjugate back
      have h10 : g⁻¹.val * l * g.val * l = l * (g⁻¹.val * l * g.val) := hlx h5
      have h11 : l * (g.val * l * g⁻¹.val) = (g.val * l * g⁻¹.val) * l := by
        calc l * (g.val * l * g⁻¹.val)
            = (g.val * g⁻¹.val) * l * g.val * l * g⁻¹.val := by
              rw [g.mul_inv]; simp only [mul_assoc, one_mul]
          _ = g.val * (g⁻¹.val * l * g.val * l) * g⁻¹.val := by simp only [mul_assoc]
          _ = g.val * (l * (g⁻¹.val * l * g.val)) * g⁻¹.val := by rw [h10]
          _ = g.val * l * g⁻¹.val * l * (g.val * g⁻¹.val) := by simp only [mul_assoc]
          _ = _ := by rw [g.mul_inv, mul_one]
      exact Commute.smul_right (show Commute _ l from h11.symm) Q
    · rw [h2, h4, hexp, ← Units.val_pow_eq_pow_val, ← Units.val_mul, ← Units.val_mul]
      congr 1
      rw [← pow_mul, mul_comm M Q, pow_mul, ← h, conj_pow]
  have hgng : g.val * n * g⁻¹.val = Q • n := by
    rw [hn_def, mul_smul_comm, smul_mul_assoc, hglg, smul_comm]
  have hτe : Commute τ (expU hn) := by
    refine Units.ext ?_
    obtain ⟨w, hw, hw'⟩ := exp_tail hn
    change τ.val * IsNilpotent.exp n = IsNilpotent.exp n * τ.val
    have h1 := hnx (Commute.refl τ.val)
    rw [hw]
    exact ((Commute.one_right _).add_right h1).add_right ((h1.pow_right 2).mul_right (hw' _ h1))
  have heM : expU hn ^ M = τ ^ M := by
    refine Units.ext ?_
    rw [Units.val_pow_eq_pow_val]
    change IsNilpotent.exp n ^ M = _
    rw [← (exp_nsmul hn M).2, hMn, hexp]
  have hge : g * expU hn * g⁻¹ = expU hn ^ Q := by
    refine Units.ext ?_
    rw [Units.val_pow_eq_pow_val]
    change g.val * IsNilpotent.exp n * g⁻¹.val = IsNilpotent.exp n ^ Q
    rw [← (conj_exp g hn).2, hgng, (exp_nsmul hn Q).2]
  have hsx {x} (hx : Commute x τ.val) : Commute x (τ * (expU hn)⁻¹).val := by
    obtain ⟨w, hw, hw'⟩ := exp_tail hn.neg
    have h1 := (hnx hx).neg_right
    refine hx.mul_right ?_
    change Commute x (IsNilpotent.exp (-n))
    rw [hw]
    exact ((Commute.one_right _).add_right h1).add_right ((h1.pow_right 2).mul_right (hw' _ h1))
  refine ⟨τ * (expU hn)⁻¹, n, ?_, hn, ?_, ?_, hgng, ?_, fun x hx => ⟨hsx hx, hnx hx⟩⟩
  · refine isOfFinOrder_iff_pow_eq_one.2 ⟨M, hM, ?_⟩
    rw [hτe.inv_right.mul_pow, inv_pow, heM, mul_inv_cancel]
  · exact (hsx (hnx (Commute.refl _)).symm).symm
  · change _ = (τ * (expU hn)⁻¹).val * (expU hn).val
    rw [← Units.val_mul, inv_mul_cancel_right]
  · calc g * (τ * (expU hn)⁻¹) * g⁻¹ = (g * τ * g⁻¹) * (g * expU hn * g⁻¹)⁻¹ := by group
      _ = _ := by rw [h, hge, hτe.inv_right.mul_pow, inv_pow]

omit [CharZero K] in
/-- **Lemma 21.10 (1)**, last step: if `s` and `τ'` commute and have orders prime to each other, and
`g` conjugates each of them to a power, then it conjugates `s τ'` to a power. -/
theorem conj_mul_pow {G : Type*} [Group G] {g s τ' : G} (hc : Commute s τ')
    (hcop : (orderOf s).Coprime (orderOf τ')) {a b : ℕ} (hs : g * s * g⁻¹ = s ^ a)
    (ht : g * τ' * g⁻¹ = τ' ^ b) : ∃ c : ℕ, g * (s * τ') * g⁻¹ = (s * τ') ^ c := by
  obtain ⟨c, hc1, hc2⟩ := Nat.chineseRemainder hcop a b
  refine ⟨c, ?_⟩
  rw [hc.mul_pow, pow_eq_pow_iff_modEq.2 hc1, pow_eq_pow_iff_modEq.2 hc2, ← hs, ← ht]
  group

omit [CharZero K] in
/-- **Lemma 21.10 (2)**, first step: if `Q ^ k ≡ 1` modulo the order of `s`, then `g ^ k` commutes
with `s`, and it multiplies `n` by `Q ^ k`. -/
theorem pow_commutes {g s : (Matrix (Fin d) (Fin d) K)ˣ} {n : Matrix (Fin d) (Fin d) K} {Q : ℕ}
    (hs : g * s * g⁻¹ = s ^ Q) (hn : g.val * n * g⁻¹.val = Q • n) (k : ℕ) :
    (g ^ k).val * n * (g ^ k)⁻¹.val = Q ^ k • n ∧
      (Q ^ k ≡ 1 [MOD orderOf s] → Commute (g ^ k) s) := by
  have h1 (k : ℕ) : g ^ k * s * (g ^ k)⁻¹ = s ^ Q ^ k := by
    induction k with
    | zero => simp
    | succ k ih =>
      calc g ^ (k + 1) * s * (g ^ (k + 1))⁻¹ = g * (g ^ k * s * (g ^ k)⁻¹) * g⁻¹ := by
            rw [pow_succ']; group
        _ = _ := by rw [ih, ← conj_pow, hs, ← pow_mul, pow_succ']
  constructor
  · induction k with
    | zero => simp
    | succ k ih =>
      have h2 : (g ^ (k + 1))⁻¹ = (g ^ k)⁻¹ * g⁻¹ := by rw [pow_succ']; group
      rw [h2, pow_succ' g, Units.val_mul, Units.val_mul]
      calc _ = g.val * ((g ^ k).val * n * (g ^ k)⁻¹.val) * g⁻¹.val := by simp only [mul_assoc]
        _ = _ := by rw [ih, mul_smul_comm, smul_mul_assoc, hn, smul_smul, pow_succ]
  · intro hk
    have h3 := h1 k
    rw [pow_eq_pow_iff_modEq.2 hk, pow_one] at h3
    exact mul_inv_eq_iff_eq_mul.1 h3

/-- **Lemma 21.10 (2)**, final step: if `t = s exp(n)`, the order of `s` divides `m + 1`, and `d`
commutes with `s` and satisfies `d n d⁻¹ = -(1/m) n`, then `d t ^ m d⁻¹ = t⁻¹`. -/
theorem conj_pow_eq_inv {d' s t : (Matrix (Fin d) (Fin d) K)ˣ} {n : Matrix (Fin d) (Fin d) K}
    (hn : IsNilpotent n) (hsn : Commute s.val n) (ht : t.val = s.val * IsNilpotent.exp n) {m : ℕ}
    (hm : 0 < m) (hs : orderOf s ∣ m + 1) (hds : Commute d' s)
    (hdn : d'.val * n * d'⁻¹.val = -((m : ℚ)⁻¹ • n)) : d' * t ^ m * d'⁻¹ = t⁻¹ := by
  have ht' : t = s * expU hn := Units.ext ht
  have hse : Commute s (expU hn) := by
    refine Units.ext ?_
    obtain ⟨w, hw, hw'⟩ := exp_tail hn
    change s.val * IsNilpotent.exp n = IsNilpotent.exp n * s.val
    rw [hw]
    exact ((Commute.one_right _).add_right hsn).add_right
      ((hsn.pow_right 2).mul_right (hw' _ hsn))
  have hmQ : (m : ℚ) ≠ 0 := by exact_mod_cast hm.ne'
  have h1 : d' * expU hn ^ m * d'⁻¹ = (expU hn)⁻¹ := by
    refine Units.ext ?_
    rw [Units.val_mul, Units.val_mul, Units.val_pow_eq_pow_val]
    change d'.val * IsNilpotent.exp n ^ m * d'⁻¹.val = IsNilpotent.exp (-n)
    obtain ⟨h2, h3⟩ := exp_nsmul hn m
    rw [← h3, ← (conj_exp d' h2).2]
    congr 1
    rw [mul_smul_comm, smul_mul_assoc, hdn, smul_neg, ← Nat.cast_smul_eq_nsmul ℚ, smul_smul,
      mul_inv_cancel₀ hmQ, one_smul]
  have h2 : s ^ m = s⁻¹ := by
    rw [eq_inv_iff_mul_eq_one, ← pow_succ]; exact orderOf_dvd_iff_pow_eq_one.1 hs
  have h3 : d' * s⁻¹ * d'⁻¹ = s⁻¹ := by rw [hds.inv_right.eq]; group
  rw [ht', hse.mul_pow, h2]
  calc d' * (s⁻¹ * expU hn ^ m) * d'⁻¹ = (d' * s⁻¹ * d'⁻¹) * (d' * expU hn ^ m * d'⁻¹) := by group
    _ = s⁻¹ * (expU hn)⁻¹ := by rw [h3, h1]
    _ = _ := by rw [hse.eq, _root_.mul_inv_rev]

end Langlands.Monodromy
