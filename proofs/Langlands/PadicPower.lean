import Langlands.Monodromy
/-!
# `ℓ`-adic powers and Lemma 21.10 (2) of liuxiv:2612.0205v3

`IsPadicPow ℓ x e y` says that `y` is the `ℓ`-adic power `x ^ e`: the powers `x ^ k`, `k ∈ ℕ`,
converge to `y` as `k` converges to `e` in `ℤ_ℓ`. The main result is `lemma_21_10_2`.

The paper takes the power in an open pro-`ℓ` subgroup and computes the exponent with the `ℓ`-adic
logarithm. Here convergence comes from congruences modulo powers of `ℓ` and compactness, and the
exponent from successive approximation.
-/
open Matrix Filter Topology
namespace Langlands.Monodromy

variable (ℓ : ℕ) [hℓ : Fact ℓ.Prime]

/-- Natural numbers converging to `e` in `ℤ_ℓ`. -/
noncomputable def natNhds (e : ℤ_[ℓ]) : Filter ℕ := comap (Nat.cast : ℕ → ℤ_[ℓ]) (𝓝 e)

instance (e : ℤ_[ℓ]) : (natNhds ℓ e).NeBot :=
  comap_neBot_iff.2 fun _ ht => by
    obtain ⟨_, hx, k, rfl⟩ := mem_closure_iff_nhds.1 (PadicInt.denseRange_natCast e) _ ht
    exact ⟨k, hx⟩

/-- `y` is the `ℓ`-adic power `x ^ e`. -/
def IsPadicPow {G : Type*} [Monoid G] [TopologicalSpace G] (x : G) (e : ℤ_[ℓ]) (y : G) : Prop :=
  Tendsto (fun k : ℕ => x ^ k) (natNhds ℓ e) (𝓝 y)

variable {ℓ}

lemma IsPadicPow.unique {G : Type*} [Monoid G] [TopologicalSpace G] [T2Space G] {x y z : G}
    {e : ℤ_[ℓ]} (hy : IsPadicPow ℓ x e y) (hz : IsPadicPow ℓ x e z) : y = z :=
  tendsto_nhds_unique hy hz

lemma IsPadicPow.mem {G : Type*} [Monoid G] [TopologicalSpace G] {x y : G} {e : ℤ_[ℓ]}
    (hy : IsPadicPow ℓ x e y) {C : Set G} (hC : IsClosed C) (h : ∀ k : ℕ, x ^ k ∈ C) : y ∈ C :=
  hC.mem_of_tendsto hy (Eventually.of_forall h)

/-- Two naturals close to `e` are congruent modulo a power of `ℓ`. -/
lemma exists_congr (e : ℤ_[ℓ]) (j : ℕ) :
    ∃ S ∈ natNhds ℓ e, ∀ k ∈ S, ∀ k' ∈ S, (ℓ : ℤ) ^ j ∣ (k : ℤ) - k' := by
  have hpos : (0 : ℝ) < (ℓ : ℝ) ^ (-j : ℤ) := zpow_pos (by exact_mod_cast hℓ.out.pos) _
  refine ⟨_, preimage_mem_comap (Metric.closedBall_mem_nhds e hpos), fun k hk k' hk' => ?_⟩
  have h1 : ‖((k : ℤ_[ℓ]) - e) + (e - k')‖ ≤ (ℓ : ℝ) ^ (-j : ℤ) := by
    refine (PadicInt.nonarchimedean _ _).trans (max_le ?_ ?_)
    · rw [← dist_eq_norm]; exact hk
    · rw [← dist_eq_norm, dist_comm]; exact hk'
  rw [sub_add_sub_cancel] at h1
  have h2 := (PadicInt.norm_int_le_pow_iff_dvd (p := ℓ) (k := (k : ℤ) - k') (n := j)).1
    (by simpa using h1)
  exact_mod_cast h2

/-! ### Congruence subgroups -/

section Congruence
variable {E : Type*} [NormedField E] [IsUltrametricDist E] {d : ℕ}

/-- All entries have norm at most `c`. -/
def Small (c : ℝ) (A : Matrix (Fin d) (Fin d) E) : Prop := ∀ i j, ‖A i j‖ ≤ c

omit [IsUltrametricDist E] in
lemma Small.mono {c c' : ℝ} {A : Matrix (Fin d) (Fin d) E} (h : Small c A) (hc : c ≤ c') :
    Small c' A := fun i j => (h i j).trans hc

lemma Small.add {c : ℝ} {A B : Matrix (Fin d) (Fin d) E} (hA : Small c A) (hB : Small c B) :
    Small c (A + B) := fun i j =>
  (IsUltrametricDist.norm_add_le_max _ _).trans (max_le (hA i j) (hB i j))

lemma Small.mul {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) {A B : Matrix (Fin d) (Fin d) E}
    (hA : Small a A) (hB : Small b B) : Small (a * b) (A * B) := fun i j => by
  rw [Matrix.mul_apply]
  refine IsUltrametricDist.norm_sum_le_of_forall_le_of_nonneg (mul_nonneg ha hb) fun l _ => ?_
  rw [norm_mul]
  exact mul_le_mul (hA i l) (hB l j) (norm_nonneg _) ha

omit [IsUltrametricDist E] in
lemma small_one : Small 1 (1 : Matrix (Fin d) (Fin d) E) := fun i j => by
  by_cases h : i = j
  · subst h; rw [Matrix.one_apply_eq, norm_one]
  · rw [Matrix.one_apply_ne h, norm_zero]; exact zero_le_one

/-- The congruence subgroup of level `c`. -/
def congr (E : Type*) [NormedField E] [IsUltrametricDist E] (d : ℕ) (c : ℝ) (h0 : 0 ≤ c)
    (h1 : c ≤ 1) : Subgroup (GL (Fin d) E) where
  carrier := {x | Small c (x.val - 1) ∧ Small c (x⁻¹.val - 1)}
  one_mem' := by constructor <;> intro i j <;> simpa using h0
  inv_mem' := fun h => ⟨h.2, by simpa using h.1⟩
  mul_mem' := by
    have key {a b : Matrix (Fin d) (Fin d) E} (ha : Small c (a - 1)) (hb : Small c (b - 1)) :
        Small c (a * b - 1) := by
      have : a * b - 1 = (a - 1) * (b - 1) + (a - 1) + (b - 1) := by noncomm_ring
      rw [this]
      exact (((ha.mul h0 h0 hb).mono (mul_le_of_le_one_left h0 h1)).add ha).add hb
    intro x y hx hy
    refine ⟨key hx.1 hy.1, ?_⟩
    rw [_root_.mul_inv_rev]
    exact key hy.2 hx.2

lemma tendsto_one_of_congr {α : Type*} {l : Filter α} {f : α → GL (Fin d) E}
    (h : ∀ c, ∀ h0 : 0 < c, ∀ h1 : c ≤ 1, ∀ᶠ a in l, f a ∈ congr E d c h0.le h1) :
    Tendsto f l (𝓝 1) := by
  have key {g : α → Matrix (Fin d) (Fin d) E}
      (hg : ∀ c, 0 < c → c ≤ 1 → ∀ᶠ a in l, Small c (g a - 1)) : Tendsto g l (𝓝 1) := by
    refine tendsto_pi_nhds.2 fun i => tendsto_pi_nhds.2 fun j => Metric.tendsto_nhds.2 fun ε hε => ?_
    filter_upwards [hg (min (ε / 2) 1) (by positivity) (min_le_right _ _)] with a ha
    rw [dist_eq_norm]
    exact ((ha i j).trans (min_le_left _ _)).trans_lt (half_lt_self hε)
  rw [Units.isInducing_embedProduct.tendsto_nhds_iff, map_one]
  refine (key fun c h0 h1 => (h c h0 h1).mono fun a ha => ha.1).prodMk_nhds ?_
  exact (MulOpposite.continuous_op.tendsto _).comp
    (key fun c h0 h1 => (h c h0 h1).mono fun a ha => ha.2)

lemma isOpen_congr {c : ℝ} (h0 : 0 < c) (h1 : c ≤ 1) :
    IsOpen (congr E d c h0.le h1 : Set (GL (Fin d) E)) := by
  refine Subgroup.isOpen_of_mem_nhds _ (g := 1) ?_
  have key {f : GL (Fin d) E → Matrix (Fin d) (Fin d) E} (hf : Continuous f) (hf1 : f 1 = 1) :
      ∀ᶠ x in 𝓝 1, Small c (f x - 1) := by
    refine eventually_all.2 fun i => eventually_all.2 fun j => ?_
    have h2 : Tendsto (fun x => ‖(f x - 1) i j‖) (𝓝 1) (𝓝 0) := by
      have h3 : Continuous fun x => ‖(f x - 1) i j‖ :=
        ((hf.sub continuous_const).matrix_elem i j).norm
      simpa [hf1] using h3.tendsto 1
    exact h2.eventually_le_const h0
  exact (key Units.continuous_val rfl).and (key (Units.continuous_val.comp continuous_inv) (by simp))

lemma one_add_pow_small {A : Matrix (Fin d) (Fin d) E} (hA : Small 1 A) (n : ℕ) :
    ∃ C, Small 1 C ∧ (1 + A) ^ n = 1 + (n : E) • A + A * A * C := by
  induction n with
  | zero => exact ⟨0, fun i j => by simp, by simp⟩
  | succ n ih =>
    obtain ⟨C, hC, h⟩ := ih
    refine ⟨(n : E) • 1 + C + C * A, ((?_ : Small 1 _).add hC).add
      (by simpa using hC.mul zero_le_one zero_le_one hA), ?_⟩
    · intro i j
      rw [Matrix.smul_apply, smul_eq_mul, norm_mul]
      refine (mul_le_of_le_one_left (norm_nonneg _)
        (IsUltrametricDist.norm_natCast_le_one E n)).trans (small_one i j)
    · rw [pow_succ, h]
      push_cast
      simp only [mul_add, add_mul, mul_one, one_mul, add_smul, one_smul, mul_smul_comm,
        smul_mul_assoc, mul_assoc]
      abel

variable [NormedAlgebra ℚ_[ℓ] E]

omit [IsUltrametricDist E] in
lemma norm_ell : ‖(ℓ : E)‖ = (ℓ : ℝ)⁻¹ := by
  rw [← map_natCast (algebraMap ℚ_[ℓ] E), norm_algebraMap', Padic.norm_p]

lemma level_pos : 0 < (ℓ : ℝ)⁻¹ := inv_pos.2 (by exact_mod_cast hℓ.out.pos)
lemma level_lt : (ℓ : ℝ)⁻¹ < 1 := inv_lt_one_of_one_lt₀ (by exact_mod_cast hℓ.out.one_lt)

/-- The congruence subgroup of level `ℓ ^ (j + 1)`. -/
noncomputable def level (ℓ : ℕ) [hℓ : Fact ℓ.Prime] (E : Type*) [NormedField E] [IsUltrametricDist E] (d j : ℕ) :
    Subgroup (GL (Fin d) E) :=
  congr E d ((ℓ : ℝ)⁻¹ ^ (j + 1)) (pow_nonneg level_pos.le _) (pow_le_one₀ level_pos.le level_lt.le)

lemma pow_mem_level {j : ℕ} {x : GL (Fin d) E} (hx : x ∈ level ℓ E d j) :
    x ^ ℓ ∈ level ℓ E d (j + 1) := by
  set κ := (ℓ : ℝ)⁻¹ with hκ
  have h0 : 0 < κ := level_pos
  have h1 : κ < 1 := level_lt
  have key {a : Matrix (Fin d) (Fin d) E} (ha : Small (κ ^ (j + 1)) (a - 1)) :
      Small (κ ^ (j + 1 + 1)) (a ^ ℓ - 1) := by
    have hp := pow_nonneg h0.le (j + 1)
    obtain ⟨C, hC, h⟩ := one_add_pow_small (ha.mono (pow_le_one₀ h0.le h1.le)) ℓ
    rw [add_sub_cancel] at h
    have : a ^ ℓ - 1 = (ℓ : E) • (a - 1) + (a - 1) * (a - 1) * C := by rw [h]; abel
    rw [this]
    refine Small.add (fun i j' => ?_) (((ha.mul hp hp ha).mul (mul_nonneg hp hp) zero_le_one
      hC).mono ?_)
    · rw [Matrix.smul_apply, smul_eq_mul, norm_mul, norm_ell, pow_succ' κ (j + 1)]
      exact mul_le_mul_of_nonneg_left (ha i j') h0.le
    · rw [mul_one, ← pow_add]
      exact pow_le_pow_of_le_one h0.le h1.le (by omega)
  refine ⟨?_, ?_⟩
  · rw [Units.val_pow_eq_pow_val]; exact key hx.1
  · rw [← inv_pow, Units.val_pow_eq_pow_val]; exact key hx.2

lemma pow_pow_mem_level {x : GL (Fin d) E} (hx : x ∈ level ℓ E d 0) (j : ℕ) :
    x ^ ℓ ^ j ∈ level ℓ E d j := by
  induction j with
  | zero => simpa using hx
  | succ j ih => rw [pow_succ, pow_mul]; exact pow_mem_level ih

/-- `ℓ`-adic powers exist for an element of the first congruence subgroup which lies in a compact
subgroup. -/
theorem exists_padicPow {Q : Subgroup (GL (Fin d) E)} (hQ : IsCompact (Q : Set (GL (Fin d) E)))
    {x : GL (Fin d) E} (hxQ : x ∈ Q) (hx : x ∈ level ℓ E d 0) (e : ℤ_[ℓ]) :
    ∃ y, IsPadicPow ℓ x e y := by
  obtain ⟨y, -, hy⟩ := hQ.exists_mapClusterPt (f := natNhds ℓ e) (u := fun k : ℕ => x ^ k)
    (tendsto_principal.2 (Eventually.of_forall fun k => Q.pow_mem hxQ k))
  refine ⟨y, ?_⟩
  have h1 : Tendsto (fun k : ℕ => x ^ k * y⁻¹) (natNhds ℓ e) (𝓝 1) := by
    refine tendsto_one_of_congr fun c h0 h1 => ?_
    obtain ⟨j, hj⟩ := exists_pow_lt_of_lt_one h0 (level_lt (ℓ := ℓ))
    have hle : level ℓ E d j ≤ congr E d c h0.le h1 := by
      have : (ℓ : ℝ)⁻¹ ^ (j + 1) ≤ c :=
        (pow_le_pow_of_le_one level_pos.le level_lt.le (Nat.le_succ j)).trans hj.le
      exact fun z hz => ⟨hz.1.mono this, hz.2.mono this⟩
    obtain ⟨S, hS, hSc⟩ := exists_congr e j
    filter_upwards [hS] with k hk
    refine hle ?_
    have hopen : IsOpen (level ℓ E d j : Set (GL (Fin d) E)) :=
      isOpen_congr (pow_pos level_pos _) _
    have hcl : IsClosed {z | x ^ k * z⁻¹ ∈ level ℓ E d j} :=
      ((level ℓ E d j).isClosed_of_isOpen hopen).preimage (continuous_const.mul continuous_inv)
    refine hcl.closure_subset (mem_closure_iff_clusterPt.2 (hy.clusterPt.mono ?_))
    refine tendsto_principal.2 (mem_of_superset hS fun k' hk' => ?_)
    obtain ⟨a, ha⟩ := hSc k hk k' hk'
    have : x ^ k * (x ^ k')⁻¹ = (x ^ ℓ ^ j) ^ a := by
      rw [← zpow_natCast x k, ← zpow_natCast x k', ← _root_.zpow_sub, ha,
        _root_.zpow_mul]
      norm_cast
    change x ^ k * (x ^ k')⁻¹ ∈ level ℓ E d j
    rw [this]
    exact Subgroup.zpow_mem _ (pow_pow_mem_level hx j) a
  have h2 := h1.mul_const y
  simpa [IsPadicPow] using h2

/-- Some fixed power maps a compact group into the first congruence subgroup. -/
lemma exists_pow_mem_level (ℓ : ℕ) [hℓ : Fact ℓ.Prime] {Q : Subgroup (GL (Fin d) E)}
    (hQ : IsCompact (Q : Set (GL (Fin d) E))) :
    ∃ N, 0 < N ∧ ∀ n, N ∣ n → ∀ g ∈ Q, g ^ n ∈ level ℓ E d 0 := by
  have : CompactSpace Q := isCompact_iff_compactSpace.1 hQ
  have hopen : IsOpen ((level ℓ E d 0).subgroupOf Q : Set Q) :=
    (isOpen_congr (pow_pos level_pos _) _).preimage continuous_subtypeVal
  have hfin := Subgroup.quotient_finite_of_isOpen _ hopen
  have hne : (level ℓ E d 0).relIndex Q ≠ 0 := Subgroup.index_ne_zero_of_finite
  refine ⟨((level ℓ E d 0).relIndex Q).factorial, Nat.factorial_pos _, fun n hn g hg => ?_⟩
  exact (Subgroup.pow_mem_of_relIndex_ne_zero_of_dvd hne hg fun m hm hm' =>
    (Nat.dvd_factorial hm hm').trans hn).1

end Congruence

/-! ### Exponents in `ℤ_ℓ` -/

lemma isUnit_add {w x : ℤ_[ℓ]} (hw : IsUnit w) (hx : (ℓ : ℤ_[ℓ]) ∣ x) : IsUnit (w + x) := by
  by_contra h
  have h1 : w + x ∈ IsLocalRing.maximalIdeal ℤ_[ℓ] := (IsLocalRing.mem_maximalIdeal _).2 h
  have h2 : x ∈ IsLocalRing.maximalIdeal ℤ_[ℓ] := by
    rw [PadicInt.maximalIdeal_eq_span_p]; exact Ideal.mem_span_singleton.2 hx
  have h3 := Ideal.sub_mem _ h1 h2
  rw [add_sub_cancel_right] at h3
  exact (IsLocalRing.mem_maximalIdeal _).1 h3 hw

lemma one_add_pow {R : Type*} [CommRing R] (x : R) (n : ℕ) :
    ∃ c, (1 + x) ^ n = 1 + n * x + x ^ 2 * c := by
  induction n with
  | zero => exact ⟨0, by simp⟩
  | succ n ih =>
    obtain ⟨c, h⟩ := ih
    exact ⟨n + c + c * x, by rw [pow_succ, h]; push_cast; ring⟩

lemma one_add_pow_pow {i : ℕ} (hi : 2 ≤ i) {w : ℤ_[ℓ]} (hw : IsUnit w) (N : ℕ) :
    ∃ w', IsUnit w' ∧ (1 + (ℓ : ℤ_[ℓ]) ^ i * w) ^ ℓ ^ N = 1 + (ℓ : ℤ_[ℓ]) ^ (i + N) * w' := by
  induction N with
  | zero => exact ⟨w, hw, by simp⟩
  | succ N ih =>
    obtain ⟨w', hw', h⟩ := ih
    obtain ⟨c, hc⟩ := one_add_pow ((ℓ : ℤ_[ℓ]) ^ (i + N) * w') ℓ
    obtain ⟨j, hj⟩ : ∃ j, i + N = j + 2 := ⟨i + N - 2, by omega⟩
    refine ⟨w' + ℓ * (ℓ ^ j * w' ^ 2 * c), isUnit_add hw' (dvd_mul_right _ _), ?_⟩
    rw [pow_succ, pow_mul, h, hc, ← add_assoc i N 1, hj]
    ring

/-- The powers of `u = 1 + ℓ ^ i w` approximate every `y ≡ 1` modulo `ℓ ^ i`. -/
lemma approx {i : ℕ} (hi : 2 ≤ i) {w y : ℤ_[ℓ]} (hw : IsUnit w) (hy : (ℓ : ℤ_[ℓ]) ^ i ∣ y - 1)
    (N : ℕ) : ∃ k : ℕ, (ℓ : ℤ_[ℓ]) ^ (i + N) ∣ y - (1 + (ℓ : ℤ_[ℓ]) ^ i * w) ^ k := by
  induction N with
  | zero => exact ⟨0, by simpa using hy⟩
  | succ N ih =>
    obtain ⟨k, z, hz⟩ := ih
    obtain ⟨w', hw', h⟩ := one_add_pow_pow hi hw N
    set u := 1 + (ℓ : ℤ_[ℓ]) ^ i * w with hu
    have hu1 : IsUnit u := isUnit_add isUnit_one
      ((dvd_pow_self _ (by omega : i ≠ 0)).mul_right w)
    obtain ⟨v, hv⟩ := (hu1.pow k).mul hw'
    have h1 := PadicInt.sub_zmodRepr_mem (z * (v⁻¹ : ℤ_[ℓ]ˣ).val)
    rw [PadicInt.maximalIdeal_eq_span_p] at h1
    obtain ⟨b, hb⟩ := Ideal.mem_span_singleton.1 h1
    set a := (z * (v⁻¹ : ℤ_[ℓ]ˣ).val).zmodRepr
    have h2 : z = (a + ℓ * b) * (u ^ k * w') := by
      rw [← hv, ← hb, add_sub_cancel, mul_assoc, Units.inv_mul, mul_one]
    obtain ⟨c, hc⟩ := one_add_pow ((ℓ : ℤ_[ℓ]) ^ (i + N) * w') a
    obtain ⟨j, hj⟩ : ∃ j, i + N = j + 1 := ⟨i + N - 1, by omega⟩
    refine ⟨k + ℓ ^ N * a, b * (u ^ k * w') - u ^ k * ℓ ^ j * w' ^ 2 * c, ?_⟩
    have h3 : y = u ^ k + (ℓ : ℤ_[ℓ]) ^ (i + N) * z := by rw [← hz]; ring
    rw [pow_add u, pow_mul, h, hc, h3, h2, ← add_assoc i N 1, hj]
    ring

/-- Every `y ≡ 1` modulo `ℓ ^ i` is an `ℓ`-adic power of `u`, if `u - 1` has valuation `i ≥ 2`. -/
theorem exists_exponent {i : ℕ} (hi : 2 ≤ i) {w y : ℤ_[ℓ]} (hw : IsUnit w)
    (hy : (ℓ : ℤ_[ℓ]) ^ i ∣ y - 1) :
    ∃ e, IsPadicPow ℓ (1 + (ℓ : ℤ_[ℓ]) ^ i * w) e y := by
  set r := (ℓ : ℤ_[ℓ]) ^ i * w with hr
  have hr1 : ‖r‖ < 1 := PadicInt.norm_lt_one_iff_dvd _ |>.2
    ((dvd_pow_self _ (by omega : i ≠ 0)).mul_right w)
  have ht : Tendsto (r ^ ·) atTop (𝓝 0) := tendsto_pow_atTop_nhds_zero_of_norm_lt_one hr1
  let κ : AddChar ℤ_[ℓ] ℤ_[ℓ] := PadicInt.addChar_of_value_at_one r ht
  have hκ : Continuous κ := PadicInt.continuous_addChar_of_value_at_one ht
  have hκk (k : ℕ) : κ k = (1 + r) ^ k := by
    rw [← nsmul_one k, AddChar.map_nsmul_eq_pow, PadicInt.addChar_of_value_at_one_def]
  have hcl : IsClosed (Set.range κ) := (isCompact_range hκ).isClosed
  obtain ⟨e, he⟩ : y ∈ Set.range κ := by
    rw [← hcl.closure_eq]
    refine Metric.mem_closure_iff.2 fun ε hε => ?_
    obtain ⟨N, hN⟩ := exists_pow_lt_of_lt_one hε (level_lt (ℓ := ℓ))
    obtain ⟨k, hk⟩ := approx hi hw hy N
    refine ⟨_, ⟨k, rfl⟩, ?_⟩
    rw [dist_eq_norm, hκk]
    refine lt_of_le_of_lt ?_ hN
    have h1 := (PadicInt.norm_le_pow_iff_mem_span_pow _ N).2
      (Ideal.mem_span_singleton.2 ((pow_dvd_pow _ (Nat.le_add_left N i)).trans hk))
    rwa [inv_pow, ← zpow_natCast, ← _root_.zpow_neg]
  refine ⟨e, ?_⟩
  have h1 : Tendsto (fun k : ℕ => κ k) (natNhds ℓ e) (𝓝 (κ e)) :=
    (hκ.tendsto e).comp tendsto_comap
  rw [he] at h1
  exact h1.congr hκk

/-- For `u > 1` with `u ≡ 1` modulo `ℓ ^ 2`, the number `-1 / m` is an `ℓ`-adic power of `u` if
`m ≡ -1` modulo a suitable power of `ℓ`. -/
theorem exists_exponent_neg_inv {u : ℕ} (hu : 1 < u) (hu2 : u ≡ 1 [MOD ℓ ^ 2]) :
    ∃ i : ℕ, ∀ m : ℕ, ℓ ^ i ∣ m + 1 →
      ∃ e y : ℤ_[ℓ], IsPadicPow ℓ (u : ℤ_[ℓ]) e y ∧ m * y = -1 := by
  have h0 : (u : ℤ_[ℓ]) - 1 ≠ 0 := by
    rw [sub_ne_zero]; exact_mod_cast hu.ne'
  set i := ((u : ℤ_[ℓ]) - 1).valuation with hi
  have hspec := PadicInt.unitCoeff_spec h0
  have hi2 : 2 ≤ i := by
    refine (PadicInt.mem_span_pow_iff_le_valuation _ h0 2).1 (Ideal.mem_span_singleton.2 ?_)
    have h1 : ℓ ^ 2 ∣ u - 1 := (Nat.modEq_iff_dvd' hu.le).1 hu2.symm
    have h2 : ((ℓ ^ 2 : ℕ) : ℤ_[ℓ]) ∣ ((u - 1 : ℕ) : ℤ_[ℓ]) := Nat.cast_dvd_cast h1
    rwa [Nat.cast_sub hu.le, Nat.cast_pow, Nat.cast_one] at h2
  refine ⟨i, fun m hm => ?_⟩
  have hm' : (ℓ : ℤ_[ℓ]) ^ i ∣ (m : ℤ_[ℓ]) + 1 := by exact_mod_cast Nat.cast_dvd_cast hm
  have hmu : IsUnit (m : ℤ_[ℓ]) := by
    have := isUnit_add (isUnit_one.neg) ((dvd_pow_self (ℓ : ℤ_[ℓ]) (by omega : i ≠ 0)).trans hm')
    simpa using this
  obtain ⟨v, hv⟩ := hmu
  have hy : (ℓ : ℤ_[ℓ]) ^ i ∣ -(v⁻¹ : ℤ_[ℓ]ˣ).val - 1 := by
    have h1 : -(v⁻¹ : ℤ_[ℓ]ˣ).val - 1 = (m + 1) * -(v⁻¹ : ℤ_[ℓ]ˣ).val := by
      rw [← hv, add_mul, mul_neg, Units.mul_inv]; ring
    rw [h1]; exact hm'.mul_right _
  obtain ⟨e, he⟩ := exists_exponent hi2 (PadicInt.unitCoeff h0).isUnit hy
  refine ⟨e, _, ?_, by rw [← hv, mul_neg, Units.mul_inv]⟩
  have h1 : 1 + (ℓ : ℤ_[ℓ]) ^ i * (PadicInt.unitCoeff h0).val = u := by
    rw [mul_comm, ← hspec]; ring
  rwa [h1] at he

/-! ### The lemma -/

variable {E : Type*} [NormedField E] [NormedAlgebra ℚ_[ℓ] E] {d : ℕ}

/-- **Lemma 21.10 (2)**. Let `Q` be a compact group of matrices over an extension of `ℚ_ℓ`, `Q_g` a
closed subgroup of finite index, and `q > 1` prime to `ℓ`. Given finitely many pairs `(r_b, h_b)`,
there are `n₁` and `m₀` such that for `m ≡ -1` modulo `m₀` and any `b` there is an exponent
`e ∈ ℤ_ℓ` with the following property. If `g` and `t = s exp(n)` are as in part (1), with
`g n g⁻¹ = q ^ r_b n` and `s` of order `h_b`, then the `ℓ`-adic power `d = (g ^ n₁) ^ e` exists,
lies in `Q_g` and in the closed subgroup generated by `g`, commutes with `g` and `s`, and satisfies
`d t ^ m d⁻¹ = t⁻¹`. -/
theorem lemma_21_10_2 [CharZero E] {Q Qg : Subgroup (GL (Fin d) E)}
    (hQ : IsCompact (Q : Set (GL (Fin d) E))) (hQg : IsClosed (Qg : Set (GL (Fin d) E)))
    (hidx : Qg.relIndex Q ≠ 0) {q : ℕ} (hq : 1 < q) (hqℓ : q.Coprime ℓ)
    {ι : Type*} [Fintype ι] (r h : ι → ℕ) (hr : ∀ b, 0 < r b) (hh : ∀ b, 0 < h b) :
    ∃ n₁ : ℕ, 0 < n₁ ∧ ∃ m₀ : ℕ, 0 < m₀ ∧ ∀ m : ℕ, 0 < m → m₀ ∣ m + 1 → ∀ b, ∃ e : ℤ_[ℓ],
      ∀ (g s t : GL (Fin d) E) (n : Matrix (Fin d) (Fin d) E), g ∈ Q → IsNilpotent n →
        Commute s.val n → t.val = s.val * IsNilpotent.exp n → orderOf s = h b →
        g.val * n * g⁻¹.val = q ^ r b • n → (∃ a : ℕ, g * s * g⁻¹ = s ^ a) →
        ∃ d' : GL (Fin d) E, IsPadicPow ℓ (g ^ n₁) e d' ∧ d' ∈ Qg ∧
          d' ∈ (Subgroup.zpowers g).topologicalClosure ∧ Commute d' g ∧ Commute d' s ∧
          d' * t ^ m * d'⁻¹ = t⁻¹ := by
  have : IsUltrametricDist E := IsUltrametricDist.of_normedAlgebra ℚ_[ℓ]
  obtain ⟨N, hN, hNmem⟩ := exists_pow_mem_level ℓ hQ
  set F := (Qg.relIndex Q).factorial with hF
  obtain ⟨n₁, hn₁⟩ : ∃ n, n = N * F * (ℓ ^ 2).totient * ∏ b, (h b).totient := ⟨_, rfl⟩
  have hℓ0 := hℓ.out.pos
  have hn₁0 : 0 < n₁ := by
    have := Finset.prod_pos fun b (_ : b ∈ Finset.univ) => Nat.totient_pos.2 (hh b)
    have := Nat.factorial_pos (Qg.relIndex Q)
    have := Nat.totient_pos.2 (pow_pos hℓ0 2)
    rw [hn₁]; positivity
  have hu (b) : 1 < (q ^ r b) ^ n₁ :=
    Nat.one_lt_pow hn₁0.ne' (Nat.one_lt_pow (hr b).ne' hq)
  have hu2 (b) : (q ^ r b) ^ n₁ ≡ 1 [MOD ℓ ^ 2] := by
    have h1 := Nat.ModEq.pow_totient ((hqℓ.pow_left (r b)).pow_right 2)
    have h2 : n₁ = (ℓ ^ 2).totient * (N * F * ∏ b, (h b).totient) := by rw [hn₁]; ring
    rw [h2, pow_mul]
    simpa using h1.pow _
  choose i hi using fun b => exists_exponent_neg_inv (hu b) (hu2 b)
  refine ⟨n₁, hn₁0, ∏ b, ℓ ^ i b * h b,
    Finset.prod_pos fun b _ => Nat.mul_pos (pow_pos hℓ0 _) (hh b), fun m hm hm0 b => ?_⟩
  have hb := (Finset.dvd_prod_of_mem (fun b => ℓ ^ i b * h b) (Finset.mem_univ b)).trans hm0
  obtain ⟨e, y, he, hy⟩ := hi b m ((dvd_mul_right _ _).trans hb)
  refine ⟨e, fun g s t n hg hn hsn ht hs hgn ⟨a, hgs⟩ => ?_⟩
  obtain ⟨d', hd⟩ := exists_padicPow hQ (Q.pow_mem hg n₁)
    (hNmem n₁ ⟨F * (ℓ ^ 2).totient * ∏ b, (h b).totient, by rw [hn₁]; ring⟩ g hg) e
  have hds : Commute d' s := by
    have hcop : (h b).Coprime a := by
      have h1 : orderOf (s ^ a) = orderOf s := by
        rw [← hgs]; exact orderOf_injective (MulAut.conj g).toMonoidHom (MulAut.conj g).injective s
      have hfin : IsOfFinOrder s := orderOf_pos_iff.1 (hs ▸ hh b)
      rw [hfin.orderOf_pow, hs] at h1
      exact (Nat.div_eq_self.1 h1).resolve_left (hh b).ne'
    have h2 : a ^ n₁ ≡ 1 [MOD orderOf s] := by
      obtain ⟨c, hc⟩ := Finset.dvd_prod_of_mem (fun b => (h b).totient) (Finset.mem_univ b)
      have h3 : n₁ = (h b).totient * (c * (N * F * (ℓ ^ 2).totient)) := by rw [hn₁, hc]; ring
      rw [hs, h3, pow_mul]
      simpa using (Nat.ModEq.pow_totient hcop.symm).pow _
    have h4 : Commute (g ^ n₁) s := (pow_commutes hgs (n := 0) (by simp) n₁).2 h2
    exact hd.mem (C := {z | z * s = s * z})
      (isClosed_eq (continuous_mul_const s) (continuous_const_mul s)) fun k => h4.pow_left k
  refine ⟨d', hd, ?_, ?_, ?_, hds, ?_⟩
  · refine hd.mem hQg fun k => Qg.pow_mem ?_ k
    have hdvd : F ∣ n₁ := ⟨N * (ℓ ^ 2).totient * ∏ b, (h b).totient, by rw [hn₁]; ring⟩
    exact (Subgroup.pow_mem_of_relIndex_ne_zero_of_dvd hidx hg fun m hm hm' =>
      (Nat.dvd_factorial hm hm').trans hdvd).1
  · exact hd.mem (Subgroup.isClosed_topologicalClosure _) fun k =>
      Subgroup.le_topologicalClosure _
        (Subgroup.pow_mem _ (Subgroup.pow_mem _ (Subgroup.mem_zpowers g) _) _)
  · exact hd.mem (C := {z | z * g = g * z})
      (isClosed_eq (continuous_mul_const g) (continuous_const_mul g)) fun k =>
        ((Commute.refl g).pow_left n₁).pow_left k
  · refine conj_pow_eq_inv hn hsn ht hm (hs ▸ (dvd_mul_left _ _).trans hb) hds ?_
    -- the action on `n` is the limit of the multiplications by powers of `q ^ (r_b n₁)`
    let c : ℤ_[ℓ] → E := fun z => algebraMap ℚ_[ℓ] E (z : ℚ_[ℓ])
    have hc : Continuous c := (continuous_algebraMap ℚ_[ℓ] E).comp continuous_subtypeVal
    have hk (k : ℕ) : ((g ^ n₁) ^ k).val * n =
        c ((((q ^ r b) ^ n₁ : ℕ) : ℤ_[ℓ]) ^ k) • (n * ((g ^ n₁) ^ k).val) := by
      have h1 : g * 1 * g⁻¹ = 1 ^ (q ^ r b) := by simp
      have h2 := (pow_commutes h1 hgn (n₁ * k)).1
      have h3 : c ((((q ^ r b) ^ n₁ : ℕ) : ℤ_[ℓ]) ^ k) = (((q ^ r b) ^ (n₁ * k) : ℕ) : E) := by
        simp [c, pow_mul]
      rw [h3, ← pow_mul, Nat.cast_smul_eq_nsmul, ← smul_mul_assoc, ← h2,
        Units.inv_mul_cancel_right]
    have hlim : d'.val * n = c y • (n * d'.val) := by
      have hv : Tendsto (fun k : ℕ => ((g ^ n₁) ^ k).val) (natNhds ℓ e) (𝓝 d'.val) :=
        (Units.continuous_val.tendsto _).comp hd
      have h1 := hv.mul_const n
      have h2 := ((hc.tendsto y).comp he).smul (hv.const_mul n)
      exact tendsto_nhds_unique (h1.congr hk) h2
    have hcy : c y = -((m : E)⁻¹) := by
      have h1 : (m : E) * c y = -1 := by
        have := congrArg c hy
        simpa [c] using this
      have h2 : (m : E) ≠ 0 := by exact_mod_cast hm.ne'
      field_simp
      linear_combination h1
    rw [hlim, smul_mul_assoc, mul_assoc, Units.mul_inv, mul_one, hcy, neg_smul]
    congr 1
    ext i j
    simp [Rat.smul_def]

end Langlands.Monodromy
