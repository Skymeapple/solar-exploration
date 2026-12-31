import Mathlib
/-!
# Frobenius on a centralizer (Lemma 22.1 (1) of liuxiv:2612.0205v3, elementary parts)

* Part (b): `z ↦ φ⁻¹ z φ` on the centralizer of a normalized subgroup `H` does not depend on the
  choice of `φ` in its class modulo `H`, and has finite order if a power of `φ` lies in `H`.
* Part (c): for an endomorphism `α` of a split torus over an algebraically closed field with
  finitely many fixed points, `1 - α` is an isogeny.

That the centralizer is reductive with a torus as identity component, part (a), is not formalized.
-/
open Matrix
namespace Langlands.Torus

section Group
variable {G : Type*} [Group G] {H : Subgroup G}

/-- `φ⁻¹ z φ` centralizes `H` if `φ` normalizes `H` and `z` centralizes `H`. -/
theorem frob_mem {φ z : G} (hφ : φ ∈ Subgroup.normalizer (H : Set G))
    (hz : z ∈ Subgroup.centralizer (H : Set G)) :
    φ⁻¹ * z * φ ∈ Subgroup.centralizer (H : Set G) := by
  rw [Subgroup.mem_centralizer_iff] at hz ⊢
  intro h hh
  have h1 : φ * h * φ⁻¹ ∈ H := (Subgroup.mem_normalizer_iff.1 hφ h).1 hh
  have h2 := hz _ h1
  calc h * (φ⁻¹ * z * φ) = φ⁻¹ * ((φ * h * φ⁻¹) * z) * φ := by group
    _ = φ⁻¹ * (z * (φ * h * φ⁻¹)) * φ := by rw [h2]
    _ = _ := by group

/-- **Lemma 22.1 (1.b)**: independence of the choice of the Frobenius element. -/
theorem frob_indep {φ h z : G} (hh : h ∈ H) (hz : z ∈ Subgroup.centralizer (H : Set G)) :
    (h * φ)⁻¹ * z * (h * φ) = φ⁻¹ * z * φ := by
  have := Subgroup.mem_centralizer_iff.1 hz h hh
  calc (h * φ)⁻¹ * z * (h * φ) = φ⁻¹ * h⁻¹ * (z * h) * φ := by group
    _ = φ⁻¹ * h⁻¹ * (h * z) * φ := by rw [this]
    _ = _ := by group

/-- **Lemma 22.1 (1.b)**: finite order. -/
theorem frob_finite_order {φ z : G} {k : ℕ} (hk : φ ^ k ∈ H)
    (hz : z ∈ Subgroup.centralizer (H : Set G)) : (fun x => φ⁻¹ * x * φ)^[k] z = z := by
  have h1 (k : ℕ) : (fun x => φ⁻¹ * x * φ)^[k] z = (φ ^ k)⁻¹ * z * φ ^ k := by
    induction k with
    | zero => simp
    | succ k ih => rw [Function.iterate_succ_apply', ih, pow_succ]; group
  have := Subgroup.mem_centralizer_iff.1 hz _ hk
  rw [h1, mul_assoc, ← this]; group

end Group

variable {K : Type*} [Field K] {r : ℕ}

/-- The endomorphism of the split torus `(Kˣ)^r` given by an integral matrix. -/
def act (A : Matrix (Fin r) (Fin r) ℤ) : (Fin r → Kˣ) →* (Fin r → Kˣ) where
  toFun x i := ∏ j, x j ^ A i j
  map_one' := by ext i; simp
  map_mul' x y := by funext i; simp [mul_zpow, Finset.prod_mul_distrib]

lemma act_apply (A : Matrix (Fin r) (Fin r) ℤ) (x : Fin r → Kˣ) (i : Fin r) :
    act A x i = ∏ j, x j ^ A i j := rfl

lemma zpow_sum' {ι : Type*} (s : Finset ι) (f : ι → ℤ) (a : Kˣ) :
    a ^ (∑ i ∈ s, f i) = ∏ i ∈ s, a ^ f i := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert i s hi ih => rw [Finset.sum_insert hi, Finset.prod_insert hi, _root_.zpow_add, ih]

lemma act_mul (A B : Matrix (Fin r) (Fin r) ℤ) (x : Fin r → Kˣ) :
    act (A * B) x = act A (act B x) := by
  funext i
  simp only [act_apply, Matrix.mul_apply, zpow_sum', ← Finset.prod_zpow]
  rw [Finset.prod_comm]
  refine Finset.prod_congr rfl fun j _ => Finset.prod_congr rfl fun l _ => ?_
  rw [mul_comm, _root_.zpow_mul]

lemma act_sub (A B : Matrix (Fin r) (Fin r) ℤ) (x : Fin r → Kˣ) :
    act (A - B) x = act A x / act B x := by
  funext i
  simp [act_apply, _root_.zpow_sub, Finset.prod_mul_distrib, div_eq_mul_inv]

lemma act_smul_one (c : ℤ) (x : Fin r → Kˣ) : act (c • 1) x = x ^ c := by
  funext i
  rw [act_apply, Finset.prod_eq_single i]
  · simp
  · intro j _ hj; simp [Matrix.one_apply_ne hj.symm]
  · simp

lemma act_one (x : Fin r → Kˣ) : act 1 x = x := by simpa using act_smul_one 1 x

lemma exists_zpow_eq [IsAlgClosed K] {c : ℤ} (hc : c ≠ 0) (y : Kˣ) : ∃ x : Kˣ, x ^ c = y := by
  have hpos : 0 < c.natAbs := Int.natAbs_pos.2 hc
  have key (y : Kˣ) : ∃ x : Kˣ, x ^ c.natAbs = y := by
    obtain ⟨x, hx⟩ := IsAlgClosed.exists_pow_nat_eq (y : K) hpos
    have hx0 : x ≠ 0 := by
      rintro rfl
      rw [zero_pow hpos.ne'] at hx
      exact y.ne_zero hx.symm
    exact ⟨Units.mk0 x hx0, Units.ext (by simpa using hx)⟩
  rcases Int.natAbs_eq c with h | h
  · obtain ⟨x, hx⟩ := key y
    exact ⟨x, by rw [h, zpow_natCast, hx]⟩
  · obtain ⟨x, hx⟩ := key y⁻¹
    exact ⟨x, by rw [h, _root_.zpow_neg, zpow_natCast, hx, inv_inv]⟩

/-- An endomorphism with nonzero determinant is an isogeny: surjective with finite kernel. -/
theorem isogeny_of_det_ne_zero [IsAlgClosed K] {B : Matrix (Fin r) (Fin r) ℤ} (hB : B.det ≠ 0) :
    Function.Surjective (act (K := K) B) ∧ Finite (act (K := K) B).ker := by
  constructor
  · intro y
    choose z hz using fun i => exists_zpow_eq hB (y i)
    refine ⟨act B.adjugate z, ?_⟩
    rw [← act_mul, Matrix.mul_adjugate, act_smul_one]
    exact funext hz
  · have hfin : {x : Kˣ | x ^ B.det = 1}.Finite := by
      have hpos : 0 < B.det.natAbs := Int.natAbs_pos.2 hB
      have : NeZero B.det.natAbs := ⟨hpos.ne'⟩
      have h1 : (rootsOfUnity B.det.natAbs K : Set Kˣ).Finite :=
        Set.finite_coe_iff.1 (inferInstanceAs (Finite (rootsOfUnity B.det.natAbs K)))
      refine h1.subset fun x hx => ?_
      rw [SetLike.mem_coe, mem_rootsOfUnity]
      have hx : x ^ B.det = 1 := hx
      rcases Int.natAbs_eq B.det with h | h
      · rwa [h, zpow_natCast] at hx
      · rwa [h, _root_.zpow_neg, zpow_natCast, inv_eq_one] at hx
    refine ((Set.Finite.pi fun _ : Fin r => hfin).subset fun x hx => ?_).to_subtype
    rw [Set.mem_univ_pi]
    intro i
    have h1 : act B.adjugate (act B x) = x ^ B.det := by
      rw [← act_mul, Matrix.adjugate_mul, act_smul_one]
    rw [MonoidHom.mem_ker.1 hx, map_one] at h1
    exact (congrFun h1 i).symm

/-- **Lemma 22.1 (1.c)**: if the endomorphism `α` of a split torus over an algebraically closed
field has only finitely many fixed points, then `1 - α` is an isogeny. -/
theorem one_sub_isogeny [IsAlgClosed K] (A : Matrix (Fin r) (Fin r) ℤ)
    (hfix : {x : Fin r → Kˣ | act A x = x}.Finite) :
    (∀ x : Fin r → Kˣ, act (1 - A) x = x / act A x) ∧
      Function.Surjective (act (K := K) (1 - A)) ∧ Finite (act (K := K) (1 - A)).ker := by
  have hsub (x : Fin r → Kˣ) : act (1 - A) x = x / act A x := by rw [act_sub, act_one]
  refine ⟨hsub, isogeny_of_det_ne_zero fun hdet => ?_⟩
  obtain ⟨v, hv, hv0⟩ := Matrix.exists_mulVec_eq_zero_iff.2 hdet
  obtain ⟨j, hj⟩ : ∃ j, v j ≠ 0 := by
    by_contra h; push Not at h; exact hv (funext h)
  -- the one-parameter subgroup of `v` consists of fixed points
  have hmem (c : Kˣ) : (fun i => c ^ v i) ∈ {x : Fin r → Kˣ | act A x = x} := by
    have h1 : act (1 - A) (fun i => c ^ v i) = 1 := by
      funext i
      have h3 : act (1 - A) (fun i => c ^ v i) i = c ^ ∑ l, v l * (1 - A) i l := by
        rw [act_apply, zpow_sum']
        exact Finset.prod_congr rfl fun l _ => (_root_.zpow_mul c _ _).symm
      rw [h3]
      have h2 : ∑ l, v l * (1 - A) i l = 0 := by
        have := congrFun hv0 i
        rw [Matrix.mulVec, dotProduct] at this
        simpa [mul_comm] using this
      rw [h2]; simp
    rw [hsub, div_eq_one] at h1
    exact h1.symm
  have hinf : (Set.univ : Set Kˣ).Finite := by
    refine (hfix.image fun x => x j).subset fun y _ => ?_
    obtain ⟨c, hc⟩ := exists_zpow_eq hj y
    exact ⟨_, hmem c, hc⟩
  have : Finite Kˣ := Set.finite_univ_iff.1 hinf
  have : Finite K := by
    classical
    have h1 : (Set.range (Units.val : Kˣ → K) ∪ {0}).Finite :=
      (Set.finite_range _).union (Set.finite_singleton 0)
    refine Set.finite_univ_iff.1 (h1.subset fun x _ => ?_)
    by_cases hx : x = 0
    · exact Or.inr hx
    · exact Or.inl ⟨Units.mk0 x hx, rfl⟩
  exact not_finite K

end Langlands.Torus
