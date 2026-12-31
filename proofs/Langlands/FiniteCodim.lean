import Mathlib
/-!
# Separating an element by an ideal of finite codimension (Lemma 17.7 of liuxiv:2612.0205v3)

In the paper `R = D(Y) ⊗ B` for a smooth affine variety `Y` over `ℂ` and a finitely generated
commutative algebra `B`. The proof only uses that `R` is left noetherian of countable dimension and
that `B` maps to its center, so the lemma is proved for such an `R`, over any uncountable
algebraically closed field `𝕜`. That `D(Y) ⊗ B` is left noetherian is not proved here.

The paper identifies the endomorphisms of a simple submodule with `ℂ`. Here the resolvents are
applied directly to one vector, which avoids division algebras.
-/
open Polynomial Cardinal
namespace Langlands.FiniteCodim

section Eigen
variable {𝕜 V : Type*} [Field 𝕜] [IsAlgClosed 𝕜] [AddCommGroup V] [Module 𝕜 V]

lemma aeval_injective (β : Module.End 𝕜 V)
    (h : ∀ c, Function.Injective (β - algebraMap 𝕜 (Module.End 𝕜 V) c)) {p : 𝕜[X]} (hp : p ≠ 0) :
    Function.Injective (aeval β p) := by
  have key (s : Multiset 𝕜) :
      Function.Injective (aeval β (s.map fun a => X - C a).prod) := by
    induction s using Multiset.induction_on with
    | empty => simpa using Function.injective_id
    | cons a s ih =>
      rw [Multiset.map_cons, Multiset.prod_cons, map_mul]
      have h1 : aeval β (X - C a) = β - algebraMap 𝕜 (Module.End 𝕜 V) a := by simp
      rw [h1]
      exact (h a).comp ih
  rw [(IsAlgClosed.splits p).eq_prod_roots, map_mul, aeval_C]
  refine Function.Injective.comp (g := algebraMap 𝕜 (Module.End 𝕜 V) p.leadingCoeff) ?_
    (key p.roots)
  intro x y hxy
  exact smul_right_injective V (leadingCoeff_ne_zero.2 hp) hxy

/-- If `β` has countable dimension underneath it and every `β - c` is injective, then some vector
`v ≠ 0` fails to be in the image of some `β - c`. -/
lemma exists_not_mem_range [Uncountable 𝕜] (hV : Module.rank 𝕜 V ≤ ℵ₀) (β : Module.End 𝕜 V)
    (h : ∀ c, Function.Injective (β - algebraMap 𝕜 (Module.End 𝕜 V) c)) {v : V} (hv : v ≠ 0) :
    ∃ c, ∀ w, (β - algebraMap 𝕜 (Module.End 𝕜 V) c) w ≠ v := by
  classical
  by_contra! hcon
  choose w hw using hcon
  have hli : LinearIndependent 𝕜 w := by
    refine linearIndependent_iff'.2 fun s a hs c₀ hc₀ => ?_
    set p : 𝕜[X] := ∑ c ∈ s, C (a c) * ∏ c' ∈ s.erase c, (X - C c') with hp
    have h1 (c) (hc : c ∈ s) :
        aeval β (∏ c' ∈ s.erase c, (X - C c')) v = aeval β (∏ c' ∈ s, (X - C c')) (w c) := by
      rw [← Finset.prod_erase_mul s _ hc, map_mul]
      have h2 : aeval β (X - C c) = β - algebraMap 𝕜 (Module.End 𝕜 V) c := by simp
      rw [h2]
      exact congrArg _ (hw c).symm
    have h2 : aeval β p v = 0 := by
      calc aeval β p v = ∑ c ∈ s, a c • aeval β (∏ c' ∈ s.erase c, (X - C c')) v := by
            rw [hp, map_sum, LinearMap.sum_apply]
            refine Finset.sum_congr rfl fun c _ => ?_
            rw [map_mul, aeval_C]; rfl
        _ = aeval β (∏ c' ∈ s, (X - C c')) (∑ c ∈ s, a c • w c) := by
            rw [map_sum]
            exact Finset.sum_congr rfl fun c hc => by rw [h1 c hc, map_smul]
        _ = 0 := by rw [hs, map_zero]
    have hp0 : p = 0 := by
      by_contra hne
      exact hv (aeval_injective β h hne (h2.trans (map_zero _).symm))
    have h3 : p.eval c₀ = a c₀ * ∏ c' ∈ s.erase c₀, (c₀ - c') := by
      rw [hp, eval_finsetSum, Finset.sum_eq_single c₀]
      · simp [eval_prod]
      · intro c _ hc
        rw [eval_mul, eval_prod, Finset.prod_eq_zero (Finset.mem_erase.2 ⟨hc.symm, hc₀⟩) (by simp),
          mul_zero]
      · exact fun h => (h hc₀).elim
    rw [hp0, eval_zero] at h3
    refine (mul_eq_zero.1 h3.symm).resolve_right (Finset.prod_ne_zero_iff.2 fun c' hc' => ?_)
    exact sub_ne_zero.2 (Finset.ne_of_mem_erase hc').symm
  have h4 := hli.cardinal_lift_le_rank.trans (Cardinal.lift_le.2 hV)
  rw [Cardinal.lift_aleph0] at h4
  have h5 : #𝕜 ≤ ℵ₀ := by simpa using h4
  have h6 : Countable 𝕜 := Cardinal.mk_le_aleph0_iff.1 h5
  exact not_countable h6

end Eigen

variable {𝕜 R B M : Type*} [Field 𝕜] [Ring R] [Algebra 𝕜 R] [CommRing B] [Algebra 𝕜 B]
  [AddCommGroup M] [Module R M]

/-- The submodule `𝔞 M`, where `B` acts through `f : B → R`. -/
def idealSMul (M : Type*) [AddCommGroup M] [Module R M] (f : B →ₐ[𝕜] R) (𝔞 : Ideal B) :
    Submodule R M := Submodule.span R {x | ∃ b ∈ 𝔞, ∃ m : M, x = f b • m}

lemma idealSMul_mono (f : B →ₐ[𝕜] R) {𝔞 𝔟 : Ideal B} (h : 𝔞 ≤ 𝔟) :
    idealSMul M f 𝔞 ≤ idealSMul M f 𝔟 :=
  Submodule.span_mono fun _ ⟨b, hb, m, hm⟩ => ⟨b, h hb, m, hm⟩

lemma idealSMul_pow (f : B →ₐ[𝕜] R) (hf : ∀ b r, Commute (f b) r) {𝔪 : Ideal B}
    (h : idealSMul M f 𝔪 = ⊤) (k : ℕ) : idealSMul M f (𝔪 ^ k) = ⊤ := by
  induction k with
  | zero =>
    refine eq_top_iff.2 fun x _ => Submodule.subset_span ⟨1, by simp, x, by simp⟩
  | succ k ih =>
    rw [eq_top_iff, ← h]
    refine Submodule.span_le.2 ?_
    rintro _ ⟨b, hb, m, rfl⟩
    have hm : m ∈ idealSMul M f (𝔪 ^ k) := ih ▸ Submodule.mem_top
    refine Submodule.span_induction (p := fun x _ => f b • x ∈ idealSMul M f (𝔪 ^ (k + 1)))
      ?_ (by simp) (fun x y _ _ hx hy => by rw [smul_add]; exact Submodule.add_mem _ hx hy)
      (fun r x _ hx => ?_) hm
    · rintro _ ⟨b', hb', m', rfl⟩
      refine Submodule.subset_span ⟨b' * b, by rw [pow_succ]; exact Ideal.mul_mem_mul hb' hb, m', ?_⟩
      rw [mul_comm, map_mul, mul_smul]
    · rw [smul_smul, (hf b r).eq, ← smul_smul]
      exact Submodule.smul_mem _ r hx

/-- **Lemma 17.7**. Let `R` be a left noetherian algebra of countable dimension over an uncountable
algebraically closed field `𝕜`, `B` a finitely generated commutative algebra which maps to the
center of `R`, and `M` a finitely generated `R`-module. For any `v ≠ 0` in `M` there is an ideal
`𝔞 ⊂ B` of finite codimension with `v ∉ 𝔞 M`. Moreover, `𝔞` contains a power of a maximal ideal. -/
theorem lemma_17_7 [IsAlgClosed 𝕜] [Uncountable 𝕜] [IsNoetherianRing R]
    (hR : Module.rank 𝕜 R ≤ ℵ₀) [Algebra.FiniteType 𝕜 B] (f : B →ₐ[𝕜] R)
    (hf : ∀ b r, Commute (f b) r) [Module.Finite R M] {v : M} (hv : v ≠ 0) :
    ∃ 𝔞 : Ideal B, Module.Finite 𝕜 (B ⧸ 𝔞) ∧ v ∉ idealSMul M f 𝔞 ∧
      ∃ 𝔪 : Ideal B, 𝔪.IsMaximal ∧ ∃ k : ℕ, 𝔪 ^ k ≤ 𝔞 := by
  let _ : Module 𝕜 M := Module.compHom M (algebraMap 𝕜 R)
  have : IsScalarTower 𝕜 R M := ⟨fun c r m => by
    rw [Algebra.smul_def, mul_smul]; rfl⟩
  -- a maximal submodule which does not contain `v`
  obtain ⟨M', hvM', hmax⟩ : ∃ M' : Submodule R M, v ∉ M' ∧ ∀ N, M' < N → v ∈ N := by
    obtain ⟨M', h1, h2⟩ := (wellFounded_gt (α := Submodule R M)).has_min
      {N | v ∉ N} ⟨⊥, by simpa using hv⟩
    exact ⟨M', h1, fun N hN => by_contra fun h => h2 N h hN⟩
  let I := M ⧸ M'
  let v' : I := M'.mkQ v
  have hv' : v' ≠ 0 := fun h => hvM' ((Submodule.Quotient.mk_eq_zero M').1 h)
  -- any non-zero submodule of the quotient contains the image of `v`
  have hmin (N : Submodule R I) (hN : N ≠ ⊥) : v' ∈ N := by
    refine hmax (N.comap M'.mkQ) (lt_of_le_of_ne (fun x hx => ?_) fun h => hN ?_)
    · have : M'.mkQ x = 0 := (Submodule.Quotient.mk_eq_zero M').2 hx
      rw [Submodule.mem_comap, this]; exact N.zero_mem
    · refine (Submodule.eq_bot_iff _).2 fun y hy => ?_
      obtain ⟨x, rfl⟩ := M'.mkQ_surjective y
      exact (Submodule.Quotient.mk_eq_zero M').2 (h ▸ hy)
  have hI : Module.rank 𝕜 I ≤ ℵ₀ := by
    obtain ⟨n, g, hg⟩ := Module.Finite.exists_fin' R I
    have h1 := LinearMap.lift_rank_le_of_surjective (g.restrictScalars 𝕜) hg
    have h2 : Module.rank 𝕜 (Fin n → R) ≤ ℵ₀ := by
      rw [rank_pi, Cardinal.sum_const, Cardinal.mk_fin]
      simp only [Cardinal.lift_natCast, Cardinal.lift_uzero]
      exact (mul_le_mul' Cardinal.natCast_le_aleph0 hR).trans (by simp)
    exact Cardinal.lift_le_aleph0.1 (h1.trans (Cardinal.lift_le_aleph0.2 h2))
  -- multiplication by an element of `B`
  let β (b : B) : Module.End R I :=
    { toFun := fun x => f b • x
      map_add' := smul_add _
      map_smul' := fun r x => by
        rw [RingHom.id_apply, smul_smul, smul_smul, (hf b r).eq] }
  -- every `b` acts by a constant plus a nilpotent
  have hnil (b : B) : ∃ (c : 𝕜) (k : ℕ), ∀ x : I, f (b - algebraMap 𝕜 B c) ^ k • x = 0 := by
    have hev : ∃ c : 𝕜, β (b - algebraMap 𝕜 B c) v' = 0 := by
      by_contra! hne
      let β' : Module.End 𝕜 I := (β b).restrictScalars 𝕜
      have hβ' (c : 𝕜) (x : I) : (β' - algebraMap 𝕜 (Module.End 𝕜 I) c) x =
          β (b - algebraMap 𝕜 B c) x := by
        change f b • x - c • x = f (b - algebraMap 𝕜 B c) • x
        rw [map_sub, sub_smul, AlgHom.commutes, algebraMap_smul]
      obtain ⟨c, hc⟩ := exists_not_mem_range hI β' (fun c => by
        refine (injective_iff_map_eq_zero _).2 fun x hx => ?_
        by_contra hx0
        rw [hβ'] at hx
        exact hne c (hmin (LinearMap.ker (β (b - algebraMap 𝕜 B c)))
          fun h => hx0 ((Submodule.eq_bot_iff _).1 h x hx))) hv'
      obtain ⟨w, hw⟩ := hmin (LinearMap.range (β (b - algebraMap 𝕜 B c))) fun h =>
        hne c ((Submodule.eq_bot_iff _).1 h _ ⟨v', rfl⟩)
      exact hc w ((hβ' c w).trans hw)
    obtain ⟨c, hc⟩ := hev
    set δ := β (b - algebraMap 𝕜 B c) with hδ
    obtain ⟨k, hk⟩ := ((δ.eventually_disjoint_ker_pow_range_pow).and
      (Filter.eventually_ge_atTop 1)).exists
    have hδk (k : ℕ) (x : I) : (δ ^ k) x = f (b - algebraMap 𝕜 B c) ^ k • x := by
      induction k generalizing x with
      | zero => simp
      | succ k ih => rw [pow_succ, pow_succ, mul_smul]; exact ih _
    have hrange : LinearMap.range (δ ^ k) = ⊥ := by
      by_contra hne
      have h1 : v' ∈ LinearMap.ker (δ ^ k) := by
        obtain ⟨j, rfl⟩ : ∃ j, k = j + 1 := ⟨k - 1, by have := hk.2; omega⟩
        rw [LinearMap.mem_ker, pow_succ]
        change (δ ^ j) (δ v') = 0
        rw [hc, map_zero]
      exact hv' ((Submodule.disjoint_def.1 hk.1) v' h1 (hmin _ hne))
    exact ⟨c, k, fun x => by rw [← hδk]; exact (Submodule.eq_bot_iff _).1 hrange _ ⟨x, rfl⟩⟩
  -- the annihilator of the quotient
  let 𝔞 : Ideal B :=
    { carrier := {b | ∀ x : I, f b • x = 0}
      add_mem' := fun ha hb x => by rw [map_add, add_smul, ha x, hb x, add_zero]
      zero_mem' := fun x => by rw [map_zero, zero_smul]
      smul_mem' := fun a b hb x => by rw [smul_eq_mul, map_mul, mul_smul, hb x, smul_zero] }
  have hpow (b : B) : ∃ (c : 𝕜) (k : ℕ), (b - algebraMap 𝕜 B c) ^ k ∈ 𝔞 := by
    obtain ⟨c, k, h⟩ := hnil b
    exact ⟨c, k, fun x => by rw [map_pow]; exact h x⟩
  have h1a : (1 : B) ∉ 𝔞 := fun h => hv' (by simpa using h v')
  have : IsNoetherianRing B := Algebra.FiniteType.isNoetherianRing 𝕜 B
  refine ⟨𝔞, ?_, fun h => ?_, 𝔞.radical, ?_, 𝔞.exists_radical_pow_le_of_fg
    (IsNoetherian.noetherian _)⟩
  · have : Algebra.IsIntegral 𝕜 (B ⧸ 𝔞) := ⟨fun y => by
      obtain ⟨b, rfl⟩ := Ideal.Quotient.mk_surjective y
      obtain ⟨c, k, h⟩ := hpow b
      refine ⟨(X - C c) ^ k, (monic_X_sub_C c).pow k, ?_⟩
      rw [eval₂_pow, eval₂_sub, eval₂_X, eval₂_C]
      have h2 := Ideal.Quotient.eq_zero_iff_mem.2 h
      rw [map_pow, map_sub] at h2
      exact h2⟩
    have : Algebra.FiniteType 𝕜 (B ⧸ 𝔞) := inferInstance
    exact Algebra.IsIntegral.finite
  · have hle : idealSMul M f 𝔞 ≤ M' := by
      refine Submodule.span_le.2 ?_
      rintro _ ⟨b, hb, m, rfl⟩
      exact (Submodule.Quotient.mk_eq_zero M').1 (hb (M'.mkQ m))
    exact hvM' (hle h)
  · refine Ideal.isMaximal_iff.2 ⟨fun h => h1a ?_, fun J x hJ hx hxJ => ?_⟩
    · obtain ⟨k, hk⟩ := h
      rwa [one_pow] at hk
    · obtain ⟨c, k, h⟩ := hpow x
      have h2 : x - algebraMap 𝕜 B c ∈ J := hJ ⟨k, h⟩
      have h3 : algebraMap 𝕜 B c ∈ J := by simpa using J.sub_mem hxJ h2
      have hc : c ≠ 0 := by
        rintro rfl
        exact hx ⟨k, by simpa using h⟩
      have h4 := J.mul_mem_left (algebraMap 𝕜 B c⁻¹) h3
      rwa [← map_mul, inv_mul_cancel₀ hc, map_one] at h4

/-- **Lemma 17.7**, last statement: if `M = 𝔪 M` for every maximal ideal `𝔪` of `B`, then `M = 0`. -/
theorem lemma_17_7' [IsAlgClosed 𝕜] [Uncountable 𝕜] [IsNoetherianRing R]
    (hR : Module.rank 𝕜 R ≤ ℵ₀) [Algebra.FiniteType 𝕜 B] (f : B →ₐ[𝕜] R)
    (hf : ∀ b r, Commute (f b) r) [Module.Finite R M]
    (h : ∀ 𝔪 : Ideal B, 𝔪.IsMaximal → idealSMul M f 𝔪 = ⊤) : Subsingleton M := by
  refine subsingleton_of_forall_eq 0 fun v => ?_
  by_contra hv
  obtain ⟨𝔞, -, hva, 𝔪, hm, k, hk⟩ := lemma_17_7 hR f hf hv
  exact hva (idealSMul_mono f hk (idealSMul_pow f hf (h 𝔪 hm) k ▸ Submodule.mem_top))

end Langlands.FiniteCodim
