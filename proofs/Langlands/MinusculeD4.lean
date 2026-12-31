import Langlands.Minuscule
/-!
# Lemma 19.12 of liuxiv:2612.0205v3 for `D4`

The data below is a certificate found by integer programming; Lean's kernel checks it.
-/
open Matrix
namespace Langlands.Minuscule.D4

/-- Mathlib's Cartan matrix, written out. -/
def cartan : Matrix (Fin 4) (Fin 4) ℤ := !![2, 0, -1, 0; 0, 2, -1, 0; -1, -1, 2, -1; 0, 0, -1, 2]

lemma cartan_eq : cartan = CartanMatrix.D 4 := by decide +kernel

/-- The triality automorphism, a rotation of the three outer nodes. -/
def τ : Equiv.Perm (Fin 4) where
  toFun := ![3, 0, 2, 1]
  invFun := ![1, 3, 2, 0]
  left_inv := by decide
  right_inv := by decide

/-- The certificate. -/
def data : Data 4 where
  C := cartan
  τ := τ
  roots := [
    ![1, 0, 0, 0], ![0, 1, 0, 0], ![0, 0, 1, 0], ![0, 0, 0, 1], ![-1, 0, 0, 0], ![1, 0, 1, 0],
    ![0, -1, 0, 0], ![0, 1, 1, 0], ![0, 0, -1, 0], ![0, 0, 1, 1], ![0, 0, 0, -1],
    ![-1, 0, -1, 0], ![1, 1, 1, 0], ![1, 0, 1, 1], ![0, -1, -1, 0], ![0, 1, 1, 1],
    ![0, 0, -1, -1], ![-1, -1, -1, 0], ![-1, 0, -1, -1], ![1, 1, 1, 1], ![0, -1, -1, -1],
    ![-1, -1, -1, -1], ![1, 1, 2, 1], ![-1, -1, -2, -1]]
  weights := [
    ![1, 0, 0, 0], ![0, 1, 0, 0], ![0, 0, 0, 1], ![-1, 0, 1, 0], ![0, -1, 1, 0], ![0, 0, 1, -1],
    ![0, 1, -1, 1], ![1, 0, -1, 1], ![1, 1, -1, 0], ![0, -1, 0, 1], ![0, 1, 0, -1],
    ![-1, 0, 0, 1], ![1, 0, 0, -1], ![-1, 1, 0, 0], ![1, -1, 0, 0], ![0, -1, 1, -1],
    ![-1, 0, 1, -1], ![-1, -1, 1, 0], ![1, 0, -1, 0], ![0, 1, -1, 0], ![0, 0, -1, 1],
    ![-1, 0, 0, 0], ![0, -1, 0, 0], ![0, 0, 0, -1]]
  reps := [(![1, 0, 0, 0], []), (![0, 1, 0, 0], []), (![0, 0, 0, 1], [])]
  d0 := [
      (1, ![-1, -1, 1, 0]), (-1, ![-1, 0, 0, 0]), (1, ![0, 1, -1, 0])]
  d := ![
    [
      (-1, ![-1, -1, 1, 0]), (1, ![-1, 0, 0, 0]), (-1, ![0, 1, -1, 0]), (1, ![1, 0, 0, 0])],
    [
      (-1, ![-1, -1, 1, 0]), (1, ![-1, 0, 0, 0]), (-1, ![0, 1, -1, 0]), (1, ![0, 1, 0, 0])],
    [
      (-2, ![-1, -1, 1, 0]), (2, ![-1, 0, 0, 0]), (1, ![-1, 0, 1, 0]), (-2, ![0, 1, -1, 0]),
      (1, ![1, 0, 0, 0])],
    [
      (-1, ![-1, -1, 1, 0]), (1, ![-1, 0, 0, 0]), (1, ![0, 0, 0, 1]), (-1, ![0, 1, -1, 0])]]
  μ := ![
    ![1, 0, 0, 0], ![0, 1, 0, 0], ![-1, 0, 1, 0], ![0, 0, 0, 1]]
  cert := ![
    [],
    [(1, .root ![1, 1, 2, 1] ![0, -1, 1, 0] ![-1, 0, 1, 0]),
      (-1, .diag [(1, ![0, 1, 0, 0]), (1, ![0, -1, 0, 0])])],
    [(1, .root ![0, 0, 1, 1] ![0, -1, 0, 1] ![-1, -1, 1, 0]),
      (1, .root ![0, 1, 0, 0] ![0, 1, -1, 1] ![-1, 1, 0, 0]),
      (-1, .root ![0, 1, 0, 0] ![0, 1, 0, 0] ![-1, 1, 0, 0]),
      (1, .diag [(1, ![0, 1, -1, 0]), (1, ![0, -1, 1, 0])]),
      (-1, .diag [(1, ![1, 0, 0, 0]), (1, ![-1, 0, 0, 0])])],
    [(1, .root ![1, 1, 2, 1] ![0, 0, 1, -1] ![-1, 0, 1, 0]),
      (1, .diag [(1, ![1, 0, 0, 0]), (1, ![-1, 0, 0, 0])])]]

lemma ok : data.OK where
  diag := by decide +kernel
  symm' := by decide +kernel
  roots_gen := by decide +kernel
  roots_simple := by decide +kernel
  roots_closed := by decide +kernel
  weights_gen := by decide +kernel
  weights_min := by decide +kernel
  μ_mem := by decide +kernel
  reps := by decide +kernel
  cert := by decide +kernel
  d0_mem := by decide +kernel
  d0_sum := by decide +kernel
  d0_deg := by decide +kernel

/-- `⟨α, λ⟩`, in a form which evaluates quickly. -/
def dot (r : Vec 4) (a b c d : ℤ) : ℤ :=
  r 0 * a + r 1 * b + r 2 * c + r 3 * d

lemma box : ∀ a ∈ ([-1, 0, 1] : List ℤ), ∀ b ∈ ([-1, 0, 1] : List ℤ), ∀ c ∈ ([-1, 0, 1] : List ℤ), ∀ d ∈ ([-1, 0, 1] : List ℤ),
    (data.roots.all fun r => (dot r a b c d).natAbs ≤ 1) = true →
      ![a, b, c, d] = 0 ∨ ![a, b, c, d] ∈ data.weights := by decide +kernel

lemma complete (l : Vec 4) (h : data.isMin l = true) : l ∈ data.weights := by
  have hc (i : Fin 4) : l i ∈ ([-1, 0, 1] : List ℤ) := by
    have := ((Data.isMin_iff ok l).1 h).2 _ (.simple i)
    simpa [dotProduct] using this
  have hl : l = ![l 0, l 1, l 2, l 3] := by ext i; fin_cases i <;> rfl
  rw [hl] at h ⊢
  rw [Data.isMin, Bool.and_eq_true, decide_eq_true_eq] at h
  refine (box _ (hc 0) _ (hc 1) _ (hc 2) _ (hc 3) ?_).resolve_left h.1
  rw [List.all_eq_true] at h ⊢
  intro c hm
  have h1 := h.2 c hm
  have h2 : dot c (l 0) (l 1) (l 2) (l 3) = c ⬝ᵥ ![l 0, l 1, l 2, l 3] := by
    simp [dot, dotProduct, Fin.sum_univ_succ]
    ring
  rw [h2]
  simp only [Bool.or_eq_true, decide_eq_true_eq] at h1 ⊢
  omega

/-- The diagram automorphisms of order three are `τ` and `τ⁻¹`. -/
lemma eq_τ : ∀ g : Equiv.Perm (Fin 4), (∀ i j, cartan (g i) (g j) - cartan i j = 0) → g ^ 3 = 1 →
    g ≠ 1 → g = τ ∨ g = τ⁻¹ := by decide +kernel

/-- **Lemma 19.12** for `G = D₄`, where `Δ` is a group of diagram automorphisms of order `3` or
`6`, that is, `C₃` or `S₃`. -/
theorem lemma_19_12 (Δ : Subgroup (Equiv.Perm (Fin 4)))
    (hΔ : ∀ δ ∈ Δ, ∀ i j, CartanMatrix.D 4 (δ i) (δ j) = CartanMatrix.D 4 i j)
    (hcard : Nat.card Δ = 3 ∨ Nat.card Δ = 6) : Statement (CartanMatrix.D 4) Δ := by
  rw [← cartan_eq] at hΔ ⊢
  have : Fact (Nat.Prime 3) := ⟨by norm_num⟩
  obtain ⟨⟨g, hg⟩, ho⟩ := exists_prime_orderOf_dvd_card' (G := Δ) 3
    (by rcases hcard with h | h <;> simp [h])
  rw [Subgroup.orderOf_mk] at ho
  have hτ : τ ∈ Δ := by
    rcases eq_τ g (fun i j => sub_eq_zero.2 (hΔ g hg i j)) (by rw [← ho, pow_orderOf_eq_one])
      (by rintro rfl; simp at ho) with rfl | rfl
    · exact hg
    · simpa using hg
  exact ⟨Data.rel'_le ok Δ hΔ, Data.sound ok complete Δ hτ⟩

end Langlands.Minuscule.D4
