/-!
All-N part of card G1. Core Lean only; check with `lean -DwarningAsError=true Gut.lean`.

A net content built from [1], [2] and the symmetric {2} is `s` copies of {2} and `a` copies of [2] (signed, conjugates
negative); anomaly cancellation then forces `-(s(N+4) + a(N-4))` copies of [1]. Dimensions are doubled below:
2 dim {2} = N(N+1), 2 dim [2] = N(N-1), 2 dim [1] = 2N.
-/
namespace Gut

/-- Twice the dimension of the content, divided by N. -/
def cost (N s a : Int) : Int :=
  s.natAbs * (N + 1) + a.natAbs * (N - 1) + 2 * (s * (N + 4) + a * (N - 4)).natAbs

/-- The generalized SU(5) family: [2] and N-4 of [1bar]. -/
theorem cost_family (N : Int) (h : 4 ≤ N) : cost N 0 1 = 3 * N - 9 := by
  have e : ((0 * (N + 4) + 1 * (N - 4)).natAbs : Int) = N - 4 := by omega
  unfold cost; rw [e]; simp; omega

/-- {2}, [2bar] and 8 of [1bar]. -/
theorem cost_mixed (N : Int) : cost N 1 (-1) = 2 * N + 16 := by
  have e : ((1 * (N + 4) + -1 * (N - 4)).natAbs : Int) = 8 := by omega
  unfold cost; rw [e]; simp; omega

/-- Same relative sign (or one of them zero); `t` stands for the number of [1]s. -/
theorem same_sign (N u v t : Int) (hN : 5 ≤ N) (hu : 0 ≤ u) (_hv : 0 ≤ v) (h : 1 ≤ u + v)
    (ht : u * (N + 4) + v * (N - 4) ≤ t) :
    3 * N - 9 ≤ u * (N + 1) + v * (N - 1) + 2 * t := by
  have k := Int.mul_nonneg (show 0 ≤ u + v - 1 by omega) (show 0 ≤ N - 5 by omega)
  simp only [Int.sub_mul, Int.mul_sub, Int.add_mul, Int.mul_add] at *
  omega

/-- Opposite signs, both present. -/
theorem opp_sign (N u v t : Int) (hN : 5 ≤ N) (hu : 1 ≤ u) (hv : 1 ≤ v) (ht0 : 0 ≤ t)
    (ht : u * (N + 4) - v * (N - 4) ≤ t) :
    min (3 * N - 9) (2 * N + 16) ≤ u * (N + 1) + v * (N - 1) + 2 * t := by
  by_cases h : v ≤ u
  · have k1 := Int.mul_nonneg (show 0 ≤ u - v by omega) (show 0 ≤ N - 5 by omega)
    have k2 := Int.mul_nonneg (show 0 ≤ v - 1 by omega) (show 0 ≤ N - 5 by omega)
    simp only [Int.sub_mul, Int.mul_sub, Int.mul_add] at *
    omega
  · have k1 := Int.mul_nonneg (show 0 ≤ v - u - 1 by omega) (show 0 ≤ N - 5 by omega)
    have k2 := Int.mul_nonneg (show 0 ≤ u - 1 by omega) (show 0 ≤ N - 5 by omega)
    simp only [Int.sub_mul, Int.mul_sub, Int.mul_add] at *
    omega

/-- No nonzero content beats both. -/
theorem cost_lower (N s a : Int) (hN : 5 ≤ N) (h : s ≠ 0 ∨ a ≠ 0) :
    min (3 * N - 9) (2 * N + 16) ≤ cost N s a := by
  unfold cost
  have t1 : s * (N + 4) + a * (N - 4) ≤ (s * (N + 4) + a * (N - 4)).natAbs := by omega
  have t2 : -(s * (N + 4) + a * (N - 4)) ≤ (s * (N + 4) + a * (N - 4)).natAbs := by omega
  have t0 : (0 : Int) ≤ (s * (N + 4) + a * (N - 4)).natAbs := by omega
  generalize ((s * (N + 4) + a * (N - 4)).natAbs : Int) = t at *
  have ns : (-s) * (N + 4) = -(s * (N + 4)) := Int.neg_mul ..
  have na : (-a) * (N - 4) = -(a * (N - 4)) := Int.neg_mul ..
  rcases Int.le_total 0 s with hs | hs <;> rcases Int.le_total 0 a with ha | ha
  · have es : (s.natAbs : Int) = s := by omega
    have ea : (a.natAbs : Int) = a := by omega
    rw [es, ea]
    have := same_sign N s a t hN hs ha (by omega) t1
    omega
  · have es : (s.natAbs : Int) = s := by omega
    have ea : (a.natAbs : Int) = -a := by omega
    rw [es, ea]
    by_cases z : s = 0 ∨ a = 0
    · have := same_sign N s (-a) t hN hs (by omega) (by omega) (by rcases z with rfl | rfl <;> simp at * <;> omega)
      omega
    · exact opp_sign N s (-a) t hN (by omega) (by omega) t0 (by omega)
  · have es : (s.natAbs : Int) = -s := by omega
    have ea : (a.natAbs : Int) = a := by omega
    rw [es, ea]
    by_cases z : s = 0 ∨ a = 0
    · have := same_sign N (-s) a t hN (by omega) ha (by omega) (by rcases z with rfl | rfl <;> simp at * <;> omega)
      omega
    · exact opp_sign N (-s) a t hN (by omega) (by omega) t0 (by omega)
  · have es : (s.natAbs : Int) = -s := by omega
    have ea : (a.natAbs : Int) = -a := by omega
    rw [es, ea]
    have := same_sign N (-s) (-a) t hN (by omega) (by omega) (by omega) (by omega)
    omega

/-- Below N = 25 the family is strictly smaller, at 25 they tie, above 25 the mixed content is strictly smaller. -/
theorem crossover (N : Int) :
    (3 * N - 9 < 2 * N + 16 ↔ N < 25) ∧ (3 * N - 9 = 2 * N + 16 ↔ N = 25) := by omega

/-! Every irrep outside {trivial, [1], [2], {2}, adjoint, conjugates} dominates, label by label, one of the weights
below (or its conjugate), so its dimension is at least that weight's. All are at least dim [3] = N(N-1)(N-2)/6, and
for N ≥ 9 that already exceeds the minimum. Common factor N removed, denominators cleared. -/

/-- dim [3] exceeds the bound: `(N-1)(N-2)/6 > min (3N-9, 2N+16) / 2`. -/
theorem three_index_too_big (N : Int) (h : 9 ≤ N) :
    3 * min (3 * N - 9) (2 * N + 16) < (N - 1) * (N - 2) := by
  have := Int.mul_nonneg (show 0 ≤ N - 9 by omega) (show 0 ≤ N - 9 by omega)
  simp only [Int.sub_mul, Int.mul_sub] at *
  omega

/-- The remaining minimal weights: w1+w2, w1+w(N-2), 3w1, 2w1+w(N-1) (times 6/N), then 2w2, w2+w(N-2) (times 12/N). -/
theorem others_bigger (N : Int) (h : 9 ≤ N) :
    (N - 1) * (N - 2) ≤ 2 * ((N - 1) * (N + 1)) ∧
    (N - 1) * (N - 2) ≤ 3 * ((N + 1) * (N - 2)) ∧
    (N - 1) * (N - 2) ≤ (N + 1) * (N + 2) ∧
    (N - 1) * (N - 2) ≤ 3 * ((N - 1) * (N + 2)) ∧
    2 * ((N - 1) * (N - 2)) ≤ N * ((N - 1) * (N + 1)) ∧
    2 * ((N - 1) * (N - 2)) ≤ 3 * (N * ((N + 1) * (N - 3))) := by
  have sq := Int.mul_nonneg (show 0 ≤ N - 9 by omega) (show 0 ≤ N - 9 by omega)
  have e1 : 9 * ((N - 1) * (N + 1)) ≤ N * ((N - 1) * (N + 1)) :=
    Int.mul_le_mul_of_nonneg_right h (Int.mul_nonneg (by omega) (by omega))
  have e2 : 9 * ((N + 1) * (N - 3)) ≤ N * ((N + 1) * (N - 3)) :=
    Int.mul_le_mul_of_nonneg_right h (Int.mul_nonneg (by omega) (by omega))
  generalize N * ((N - 1) * (N + 1)) = p at *
  generalize N * ((N + 1) * (N - 3)) = q at *
  simp only [Int.sub_mul, Int.mul_sub, Int.add_mul, Int.mul_add] at *
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> omega

end Gut

#print axioms Gut.cost_lower
#print axioms Gut.three_index_too_big
#print axioms Gut.others_bigger
