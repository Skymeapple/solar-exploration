import Mathlib
/-!
# Orders of exact differentials in characteristic two (Lemma 4.1 of liuxiv:2612.0205v3)

In characteristic two the paper takes `ω₀ = dx` for `x` in the function field with `dx ≠ 0`, and
shows that `dx` has even order at every place `v`. The completion at `v` is `k((ϖ))`, where
`dx = x' dϖ`. This file proves that local statement. The divisor of a differential on a curve, and
the case of odd characteristic, are not formalized.
-/
namespace Langlands.Differential

/-- **Lemma 4.1**, local computation for `p = 2`: the derivative of a Laurent series over a ring of
characteristic two has even order, unless it is zero. -/
theorem even_order_derivative {k : Type*} [CommRing k] [CharP k 2] (x : LaurentSeries k)
    (hx : LaurentSeries.derivative k x ≠ 0) : Even (LaurentSeries.derivative k x).order := by
  by_contra h
  rw [Int.not_even_iff_odd] at h
  obtain ⟨m, hm⟩ := h
  refine HahnSeries.coeff_order_eq_zero.not.2 hx ?_
  rw [hm, LaurentSeries.derivative_apply, LaurentSeries.hasseDeriv_coeff, Ring.choose_one_right]
  have h2 : (2 : k) = 0 := by exact_mod_cast CharP.cast_eq_zero k 2
  have : (2 * m + 1 + ((1 : ℕ) : ℤ)) = 2 * (m + 1) := by push_cast; ring
  rw [this, mul_smul, two_smul, ← two_mul, h2, zero_mul]

end Langlands.Differential
