import SolarProofs.Real
import Mathlib.Analysis.MeanInequalities
import Mathlib.Algebra.BigOperators.Fin
/-! Conservation of the finite-volume update, and the choking theorem for nozzles. -/
namespace Solar

/-- Whatever the numerical flux, a finite-volume step changes the total only through the two ends. -/
theorem fvUpdate_total (lam : ℝ) (u f : ℕ → ℝ) (n : ℕ) :
    ∑ i ∈ Finset.range n, fvUpdate lam (u i) (f i) (f (i + 1)) =
      ∑ i ∈ Finset.range n, u i - lam * (f n - f 0) := by
  induction n with
  | zero => simp
  | succ n ih => rw [Finset.sum_range_succ, Finset.sum_range_succ, ih, fvUpdate]; ring

/-- With periodic ends the total is conserved exactly. -/
theorem fvUpdate_periodic (lam : ℝ) (u f : ℕ → ℝ) (n : ℕ) (hp : f n = f 0) :
    ∑ i ∈ Finset.range n, fvUpdate lam (u i) (f i) (f (i + 1)) = ∑ i ∈ Finset.range n, u i := by
  rw [fvUpdate_total, hp]; ring

theorem areaMach_one {γ : ℝ} (hγ : 1 < γ) : areaMach γ 1 = 1 := by
  have h : 2 / (γ + 1) * (1 + (γ - 1) / 2 * (1 * 1)) = 1 := by
    have : γ + 1 ≠ 0 := by linarith
    field_simp; ring
  simp only [areaMach, Transc.pow, h, Real.one_rpow]; norm_num

/-- Choking: at every Mach number the duct is at least as wide as the sonic throat. -/
theorem one_le_areaMach {γ M : ℝ} (hγ : 1 < γ) (hM : 0 < M) : 1 ≤ areaMach γ M := by
  have hg : 0 < γ - 1 := by linarith
  have hg' : 0 < γ + 1 := by linarith
  -- weighted AM-GM with weights 2/(γ+1) on 1 and (γ-1)/(γ+1) on M²
  have amgm := Real.geom_mean_le_arith_mean2_weighted (w₁ := 2 / (γ + 1)) (w₂ := (γ - 1) / (γ + 1))
    (p₁ := 1) (p₂ := M * M) (by positivity) (by positivity) zero_le_one (by positivity)
    (by field_simp; ring)
  rw [Real.one_rpow, one_mul] at amgm
  have he : 2 / (γ + 1) * 1 + (γ - 1) / (γ + 1) * (M * M) =
      2 / (γ + 1) * (1 + (γ - 1) / 2 * (M * M)) := by field_simp
  rw [he] at amgm
  have key : M ≤ (2 / (γ + 1) * (1 + (γ - 1) / 2 * (M * M))) ^ ((γ + 1) / (2 * (γ - 1))) := by
    calc M = ((M * M) ^ ((γ - 1) / (γ + 1))) ^ ((γ + 1) / (2 * (γ - 1))) := by
            rw [← Real.rpow_mul (by positivity)]
            have : (γ - 1) / (γ + 1) * ((γ + 1) / (2 * (γ - 1))) = 1 / 2 := by field_simp
            rw [this, ← Real.sqrt_eq_rpow, Real.sqrt_mul_self hM.le]
      _ ≤ _ := Real.rpow_le_rpow (by positivity) amgm (by positivity)
  simp only [areaMach, Transc.pow]
  rw [one_div, inv_mul_eq_div, le_div_iff₀ hM, one_mul]
  exact key

end Solar
