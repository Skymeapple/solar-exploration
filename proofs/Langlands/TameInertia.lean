import Langlands.PadicPower
/-!
# Lemma 21.10 (1) of liuxiv:2612.0205v3

The generator `t = τ τ'` of tame inertia at a point, where `τ` generates a pro-`ℓ` group and `τ'`
has finite order prime to `ℓ`. That `τ` generates a pro-`ℓ` group enters as `τ ^ (ℓ ^ k) → 1`.
-/
open Matrix Filter Topology
namespace Langlands.Monodromy

variable {ℓ : ℕ} [hℓ : Fact ℓ.Prime] {E : Type*} [NormedField E] [NormedAlgebra ℚ_[ℓ] E] {d : ℕ}

lemma tendsto_ell_pow : Tendsto (fun k : ℕ => ((ℓ ^ k : ℕ) : E)) atTop (𝓝 0) := by
  have h : ‖(ℓ : E)‖ < 1 := by rw [norm_ell]; exact level_lt
  simpa using tendsto_pow_atTop_nhds_zero_of_norm_lt_one h

/-- `exp (-ℓ ^ k n) → 1`. -/
lemma tendsto_exp [CharZero E] {n : Matrix (Fin d) (Fin d) E} (hn : IsNilpotent n) :
    Tendsto (fun k : ℕ => IsNilpotent.exp (-(ℓ ^ k • n))) atTop (𝓝 1) := by
  obtain ⟨N, hN⟩ := hn
  let F : E → Matrix (Fin d) (Fin d) E := fun c =>
    ∑ i ∈ Finset.range (N + 1), c ^ i • ((i.factorial : ℚ)⁻¹ • (-n) ^ i)
  have hF : Continuous F := continuous_finsetSum _ fun i _ =>
    (continuous_pow i).smul continuous_const
  have hF0 : F 0 = 1 := by
    change ∑ i ∈ Finset.range (N + 1), (0 : E) ^ i • ((i.factorial : ℚ)⁻¹ • (-n) ^ i) = 1
    rw [Finset.sum_range_succ', Finset.sum_eq_zero fun i _ => by rw [zero_pow (by omega), zero_smul]]
    simp
  have h1 := (hF.tendsto 0).comp (tendsto_ell_pow (ℓ := ℓ) (E := E))
  rw [hF0] at h1
  refine h1.congr fun k => ?_
  have h2 : -(ℓ ^ k • n) = ((ℓ ^ k : ℕ) : E) • (-n) := by
    rw [Nat.cast_smul_eq_nsmul, smul_neg]
  have h3 : (-(ℓ ^ k • n)) ^ (N + 1) = 0 := by
    rw [h2, smul_pow, neg_pow, pow_succ n, hN, zero_mul, mul_zero, smul_zero]
  rw [IsNilpotent.exp_eq_sum h3]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [h2, smul_pow, smul_comm]

omit hℓ in
/-- An element of finite order with `s ^ (ℓ ^ k) → 1` has order prime to every `h` prime to `ℓ`. -/
lemma coprime_of_tendsto {G : Type*} [Group G] [TopologicalSpace G] [IsTopologicalGroup G]
    [T2Space G] {s : G} (hs : IsOfFinOrder s) (h : Tendsto (fun k : ℕ => s ^ ℓ ^ k) atTop (𝓝 1))
    {b : ℕ} (hb : b.Coprime ℓ) : (orderOf s).Coprime b := by
  refine Nat.coprime_of_dvd fun p hp hps hpb => ?_
  have hpℓ : ℓ.Coprime p := (hb.coprime_dvd_left hpb).symm
  obtain ⟨c, hc⟩ := hps
  -- an element of order `p`
  set x := s ^ c with hx
  have hxp : x ^ p = 1 := by rw [hx, ← pow_mul, mul_comm, ← hc, pow_orderOf_eq_one]
  have hx1 : x ≠ 1 := fun h1 => by
    have h2 := orderOf_dvd_of_pow_eq_one h1
    have h3 : 0 < orderOf s := orderOf_pos_iff.2 hs
    have h4 : 0 < c := Nat.pos_of_ne_zero fun h0 => by rw [h0, mul_zero] at hc; omega
    have h5 := Nat.le_of_dvd h4 h2
    rw [hc] at h5
    have := hp.two_le
    nlinarith
  have h1 : Tendsto (fun k : ℕ => x ^ ℓ ^ k) atTop (𝓝 1) := by
    have := h.pow c
    rw [one_pow] at this
    exact this.congr fun k => by rw [hx, ← pow_mul, ← pow_mul, mul_comm]
  have hφ : 0 < p.totient := Nat.totient_pos.2 hp.pos
  have h2 : Tendsto (fun k : ℕ => x ^ ℓ ^ (p.totient * k)) atTop (𝓝 1) :=
    h1.comp (tendsto_id.const_mul_atTop' hφ)
  refine hx1 (tendsto_nhds_unique (tendsto_const_nhds.congr fun k => ?_) h2)
  have h3 : ℓ ^ (p.totient * k) ≡ 1 [MOD p] := by
    rw [pow_mul]; simpa using (Nat.ModEq.pow_totient hpℓ).pow k
  have h4 := pow_eq_pow_iff_modEq.2 (h3.of_dvd (orderOf_dvd_of_pow_eq_one hxp))
  rw [h4, pow_one]

/-- **Lemma 21.10 (1)**. Let `t = τ τ'` with commuting `τ`, `τ'`, where `τ ^ (ℓ ^ k) → 1` and `τ'`
has finite order prime to `ℓ`. If `g τ g⁻¹ = τ ^ Q` with `Q ≥ 2`, and `g τ' g⁻¹` is a power of `τ'`,
then `t = s exp(n)` for commuting `s` of finite order and `n` nilpotent, with `g n g⁻¹ = Q n` and
`g s g⁻¹` a power of `s`. These are the hypotheses of `lemma_21_10_2`. -/
theorem lemma_21_10_1 [CharZero E] (g τ τ' : GL (Fin d) E) {Q b : ℕ} (hQ : 2 ≤ Q)
    (h : g * τ * g⁻¹ = τ ^ Q) (hτ : Tendsto (fun k : ℕ => τ ^ ℓ ^ k) atTop (𝓝 1))
    (hc : Commute τ τ') (hfin : IsOfFinOrder τ') (hcop : (orderOf τ').Coprime ℓ)
    (h' : g * τ' * g⁻¹ = τ' ^ b) :
    ∃ (s : GL (Fin d) E) (n : Matrix (Fin d) (Fin d) E), IsOfFinOrder s ∧ IsNilpotent n ∧
      Commute s.val n ∧ (τ * τ').val = s.val * IsNilpotent.exp n ∧
      g.val * n * g⁻¹.val = Q • n ∧ ∃ a : ℕ, g * s * g⁻¹ = s ^ a := by
  obtain ⟨s, n, hs, hn, hsn, hτs, hgn, hgs, hcomm⟩ := quasi_unipotent g τ hQ h
  obtain ⟨h1, h2⟩ := hcomm τ'.val (Units.ext_iff.1 hc.symm)
  have hsc : Commute s τ' := (Units.ext h1 : τ' * s = s * τ').symm
  have hlim : Tendsto (fun k : ℕ => s ^ ℓ ^ k) atTop (𝓝 1) := by
    -- `s ^ m = τ ^ m exp(-m n)`
    have he (m : ℕ) : s ^ m = τ ^ m * (expU (exp_nsmul hn m).1)⁻¹ := by
      have h3 : τ = s * expU hn := Units.ext hτs
      have h4 : Commute s (expU hn) := by
        have h5 := (hcomm τ.val (Commute.refl _)).1
        have h6 : Commute τ s := Units.ext h5
        have h7 : expU hn = s⁻¹ * τ := by rw [h3, inv_mul_cancel_left]
        rw [h7]
        exact ((Commute.refl s).inv_right).mul_right h6.symm
      have h5 : expU (exp_nsmul hn m).1 = expU hn ^ m := by
        refine Units.ext ?_
        rw [Units.val_pow_eq_pow_val]
        exact (exp_nsmul hn m).2
      rw [h5, h3, h4.mul_pow, mul_inv_cancel_right]
    have h3 : Tendsto (fun k : ℕ => expU (exp_nsmul hn (ℓ ^ k)).1) atTop (𝓝 1) := by
      rw [Units.isInducing_embedProduct.tendsto_nhds_iff, map_one]
      have h5 : Tendsto (fun k : ℕ => IsNilpotent.exp (ℓ ^ k • n)) atTop (𝓝 1) := by
        have := tendsto_exp (ℓ := ℓ) hn.neg
        simpa only [smul_neg, neg_neg] using this
      exact h5.prodMk_nhds ((MulOpposite.continuous_op.tendsto _).comp (tendsto_exp hn))
    have h4 := hτ.mul h3.inv
    rw [inv_one, mul_one] at h4
    exact h4.congr fun k => (he _).symm
  refine ⟨s * τ', n, hsc.isOfFinOrder_mul hs hfin, hn, ?_, ?_, hgn,
    conj_mul_pow hsc (coprime_of_tendsto hs hlim hcop) hgs h'⟩
  · exact hsn.mul_left h2
  · rw [Units.val_mul, Units.val_mul, hτs, mul_assoc, mul_assoc]
    congr 1
    have h3 : τ'.val * τ.val = τ.val * τ'.val := (Units.ext_iff.1 hc).symm
    have h4 : s.val * (IsNilpotent.exp n * τ'.val) = s.val * (τ'.val * IsNilpotent.exp n) := by
      rw [← mul_assoc, ← hτs, ← h3, hτs, ← mul_assoc, h1.eq, mul_assoc]
    exact s.isUnit.mul_left_cancel h4

end Langlands.Monodromy
