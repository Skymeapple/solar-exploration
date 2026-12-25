import SolarProofs.Real
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
/-! The rocket equation, derived from momentum balance, and the inverse used for payload sizing. -/
namespace Solar

/-- Tsiolkovsky's equation. If momentum balance `m v' = -ve m'` holds with positive mass, the speed
gained between any two times is `idealDeltaV`, whatever the throttle history. -/
theorem rocket_equation {m v m' v' : ℝ → ℝ} {ve : ℝ} (hm : ∀ t, 0 < m t)
    (dm : ∀ t, HasDerivAt m (m' t) t) (dv : ∀ t, HasDerivAt v (v' t) t)
    (balance : ∀ t, m t * v' t = -ve * m' t) (t₀ t₁ : ℝ) :
    v t₁ - v t₀ = idealDeltaV ve (m t₀) (m t₁) := by
  have d (t : ℝ) : HasDerivAt (fun t => v t + ve * Real.log (m t)) 0 t := by
    have h := (dv t).add (((dm t).log (hm t).ne').const_mul ve)
    have hz : v' t + ve * (m' t / m t) = 0 := by
      have := (hm t).ne'
      field_simp
      linarith [balance t]
    rw [hz] at h
    exact h
  have c := is_const_of_deriv_eq_zero (fun t => (d t).differentiableAt) (fun t => (d t).deriv) t₀ t₁
  simp only [idealDeltaV, Transc.log]
  rw [Real.log_div (hm t₀).ne' (hm t₁).ne']
  linarith

/-- Splitting a burn in two changes nothing. -/
theorem idealDeltaV_add {ve a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) :
    idealDeltaV ve a b + idealDeltaV ve b c = idealDeltaV ve a c := by
  simp only [idealDeltaV, Transc.log]
  rw [Real.log_div ha.ne' hb.ne', Real.log_div hb.ne' hc.ne', Real.log_div ha.ne' hc.ne']
  ring

/-- The payload formula inverts the rocket equation: the mass it returns gets exactly `dv`. -/
theorem maxBurnoutMass_spec {ve mp dv : ℝ} (hve : 0 < ve) (hmp : 0 < mp) (hdv : 0 < dv) :
    idealDeltaV ve (maxBurnoutMass ve mp dv + mp) (maxBurnoutMass ve mp dv) = dv := by
  have he : 0 < Real.exp (dv / ve) - 1 := by
    have := Real.add_one_lt_exp (x := dv / ve) (by positivity)
    have : 0 < dv / ve := by positivity
    linarith
  simp only [idealDeltaV, maxBurnoutMass, Transc.log, Transc.exp]
  have : (mp / (Real.exp (dv / ve) - 1) + mp) / (mp / (Real.exp (dv / ve) - 1)) = Real.exp (dv / ve) := by
    field_simp; ring
  rw [this, Real.log_exp]
  field_simp

end Solar
