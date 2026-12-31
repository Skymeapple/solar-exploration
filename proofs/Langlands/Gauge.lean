import Mathlib
/-!
# Regularity of horizontal matrices (Lemma 19.8 (1) of liuxiv:2612.0205v3)

`Λ` is a commutative `ℚ`-algebra (in the paper a `ℂ`-algebra), and `g` is a matrix over `Λ((t))` with
`g' = A₁ g - g A₂`, where `A₁`, `A₂` have entries in `Λ[[t]]`. Then `g` has entries in `Λ[[t]]`.
-/
open Matrix
namespace Langlands.Gauge

variable {Λ : Type*} [CommRing Λ] [Algebra ℚ Λ] {r : ℕ}

/-- The inclusion of `r × r` matrices over `Λ[[t]]` into those over `Λ((t))`. -/
noncomputable def incl :
    Matrix (Fin r) (Fin r) (PowerSeries Λ) →+* Matrix (Fin r) (Fin r) (LaurentSeries Λ) :=
  (HahnSeries.ofPowerSeries ℤ Λ).mapMatrix

/-- `g' = A₁ g - g A₂`, with the derivative taken entrywise. -/
def Horizontal (A₁ A₂ : Matrix (Fin r) (Fin r) (PowerSeries Λ))
    (g : Matrix (Fin r) (Fin r) (LaurentSeries Λ)) : Prop :=
  g.map (LaurentSeries.derivative Λ) = incl A₁ * g - g * incl A₂

omit [Algebra ℚ Λ] in
lemma coeff_mul_eq_zero {a b : LaurentSeries Λ} {m l n : ℤ} (ha : ∀ i < m, a.coeff i = 0)
    (hb : ∀ i < l, b.coeff i = 0) (hn : n < m + l) : (a * b).coeff n = 0 := by
  rw [HahnSeries.coeff_mul]
  refine Finset.sum_eq_zero fun x hx => ?_
  have h := (Finset.mem_antidiagonal.1 hx).2.2
  by_cases h1 : x.1 < m
  · rw [ha _ h1, zero_mul]
  · rw [hb _ (by omega), mul_zero]

omit [Algebra ℚ Λ] in
lemma coeff_ofPowerSeries_neg (a : PowerSeries Λ) {n : ℤ} (hn : n < 0) :
    (HahnSeries.ofPowerSeries ℤ Λ a).coeff n = 0 := by
  rw [HahnSeries.ofPowerSeries_apply]
  refine HahnSeries.embDomain_of_notMem_range ?_
  rintro ⟨m, hm⟩
  have : (m : ℤ) = n := hm
  omega

/-- A horizontal matrix has no pole. -/
lemma coeff_neg {A₁ A₂ : Matrix (Fin r) (Fin r) (PowerSeries Λ)}
    {g : Matrix (Fin r) (Fin r) (LaurentSeries Λ)} (hg : Horizontal A₁ A₂ g) (i j : Fin r) {n : ℤ}
    (hn : n < 0) : (g i j).coeff n = 0 := by
  -- if the coefficients below `-(m+1)` vanish, then so do those below `-m`
  have step (m : ℕ) (h : ∀ i j, ∀ n < -((m : ℤ) + 1), (g i j).coeff n = 0) :
      ∀ i j, ∀ n < -(m : ℤ), (g i j).coeff n = 0 := by
    intro i j n hn
    rcases lt_or_eq_of_le (show n ≤ -((m : ℤ) + 1) by omega) with h1 | rfl
    · rw [h i j _ (by omega)]
    · clear hn
      have h2 := congrArg (fun x : LaurentSeries Λ => x.coeff (-((m : ℤ) + 1) - 1))
        (congrFun (congrFun hg i) j)
      simp only [Matrix.map_apply, LaurentSeries.derivative_apply, LaurentSeries.hasseDeriv_coeff,
        Matrix.sub_apply, Matrix.mul_apply, HahnSeries.coeff_sub, HahnSeries.coeff_sum] at h2
      rw [Finset.sum_eq_zero, Finset.sum_eq_zero, sub_zero] at h2
      · have h3 : (-((m : ℤ) + 1) - 1 + (1 : ℕ)) = -((m : ℤ) + 1) := by push_cast; ring
        rw [h3, Ring.choose_one_right] at h2
        have h4 : ((-((m : ℤ) + 1) : ℤ) : ℚ) • (g i j).coeff (-((m : ℤ) + 1)) = 0 := by
          rw [Int.cast_smul_eq_zsmul]; exact h2
        have h5 : ((-((m : ℤ) + 1) : ℤ) : ℚ) ≠ 0 := by
          exact_mod_cast (show -((m : ℤ) + 1) ≠ 0 by omega)
        have h6 := congrArg (fun x => ((-((m : ℤ) + 1) : ℤ) : ℚ)⁻¹ • x) h4
        simpa only [smul_smul, inv_mul_cancel₀ h5, one_smul, smul_zero] using h6
      · intro l _
        exact coeff_mul_eq_zero (m := -((m : ℤ) + 1)) (l := 0) (h i l)
          (fun _ h => coeff_ofPowerSeries_neg _ h) (by omega)
      · intro l _
        exact coeff_mul_eq_zero (m := 0) (l := -((m : ℤ) + 1))
          (fun _ h => coeff_ofPowerSeries_neg _ h) (h l j) (by omega)
  -- the orders of the poles are bounded
  have bound : ∃ m : ℕ, ∀ i j, ∀ n < -(m : ℤ), (g i j).coeff n = 0 := by
    refine ⟨∑ x : Fin r × Fin r, (g x.1 x.2).order.natAbs, fun i j n hn => ?_⟩
    refine HahnSeries.coeff_eq_zero_of_lt_order (lt_of_lt_of_le hn ?_)
    have := Finset.single_le_sum (f := fun x : Fin r × Fin r => (g x.1 x.2).order.natAbs)
      (fun _ _ => Nat.zero_le _) (Finset.mem_univ (i, j))
    simp only at this
    omega
  obtain ⟨m, hm⟩ := bound
  have all : ∀ i j, ∀ n < -((0 : ℕ) : ℤ), (g i j).coeff n = 0 := by
    induction m with
    | zero => exact hm
    | succ m ih => exact ih (step m (by simpa using hm))
  exact all i j n (by simpa using hn)

omit [Algebra ℚ Λ] in
lemma incl_injective : Function.Injective (incl (Λ := Λ) (r := r)) := fun a b h => by
  ext1 i j
  exact HahnSeries.ofPowerSeries_injective (congrFun (congrFun h i) j)

/-- **Lemma 19.8 (1)**, first assertion. -/
theorem regular {A₁ A₂ : Matrix (Fin r) (Fin r) (PowerSeries Λ)}
    {g : Matrix (Fin r) (Fin r) (LaurentSeries Λ)} (hg : Horizontal A₁ A₂ g) :
    ∃ h, incl h = g := by
  refine ⟨Matrix.of fun i j => PowerSeries.mk fun n => (g i j).coeff n, ?_⟩
  ext i j n
  change (HahnSeries.ofPowerSeries ℤ Λ (PowerSeries.mk fun n => (g i j).coeff n)).coeff n = _
  rcases lt_or_ge n 0 with hn | hn
  · rw [coeff_ofPowerSeries_neg _ hn, coeff_neg hg i j hn]
  · obtain ⟨m, rfl⟩ := Int.eq_ofNat_of_zero_le hn
    rw [HahnSeries.ofPowerSeries_apply_coeff, PowerSeries.coeff_mk]

/-- **Lemma 19.8 (1)**, second assertion, for connections on trivial bundles. An isomorphism over
`Λ((t))` (a horizontal matrix with a horizontal inverse) extends uniquely to an isomorphism over
`Λ[[t]]`. -/
theorem iso_extends {A₁ A₂ : Matrix (Fin r) (Fin r) (PowerSeries Λ)}
    (g : (Matrix (Fin r) (Fin r) (LaurentSeries Λ))ˣ) (hg : Horizontal A₁ A₂ g.val)
    (hg' : Horizontal A₂ A₁ g⁻¹.val) :
    ∃! h : (Matrix (Fin r) (Fin r) (PowerSeries Λ))ˣ, incl h.val = g.val := by
  obtain ⟨h, hh⟩ := regular hg
  obtain ⟨h', hh'⟩ := regular hg'
  refine ⟨⟨h, h', incl_injective ?_, incl_injective ?_⟩, hh, fun u hu =>
    Units.ext (incl_injective (hu.trans hh.symm))⟩
  · rw [map_mul, hh, hh', map_one, g.mul_inv]
  · rw [map_mul, hh, hh', map_one, g.inv_mul]

end Langlands.Gauge
