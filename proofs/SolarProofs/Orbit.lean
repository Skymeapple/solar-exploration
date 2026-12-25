import SolarProofs.Real
/-! Exact conservation properties of the leapfrog integrator and of Newtonian gravity. -/
namespace Solar

/-- Specific angular momentum. -/
def angMom (s : PV ℝ) : Vec3 ℝ := s.r.cross s.v

theorem angMom_kick (h c : ℝ) (s : PV ℝ) : angMom (kick h (.smul c s.r) s) = angMom s := by
  ext <;> simp [angMom, kick, Vec3.cross] <;> ring

theorem angMom_drift (h : ℝ) (s : PV ℝ) : angMom (drift h s) = angMom s := by
  ext <;> simp [angMom, drift, Vec3.cross] <;> ring

/-- Leapfrog conserves angular momentum exactly, for any step size, in any central force field. -/
theorem angMom_leapfrog (c : Vec3 ℝ → ℝ) (h2 h : ℝ) (s : PV ℝ) :
    angMom (leapfrog (fun r => .smul (c r) r) h2 h s) = angMom s := by
  simp only [leapfrog]
  rw [angMom_kick, angMom_drift, angMom_kick]

/-- Gravity from a mass at the origin is a central force, so the previous theorem applies to it. -/
theorem gravAcc_central (gm : ℝ) :
    ∃ c : Vec3 ℝ → ℝ, ∀ r, gravAcc gm r ⟨0, 0, 0⟩ = .smul (c r) r := by
  refine ⟨fun r => -(gm / ((Vec3.dot (⟨0,0,0⟩ - r) (⟨0,0,0⟩ - r)) *
    Transc.sqrt (Vec3.dot (⟨0,0,0⟩ - r) (⟨0,0,0⟩ - r)))), fun r => ?_⟩
  ext <;> simp [gravAcc]

theorem kick_neg (h : ℝ) (a : Vec3 ℝ) (s : PV ℝ) : kick (-h) a (kick h a s) = s := by
  obtain ⟨r, v⟩ := s
  simp only [kick, PV.mk.injEq, true_and]
  ext <;> simp

theorem drift_neg (h : ℝ) (s : PV ℝ) : drift (-h) (drift h s) = s := by
  obtain ⟨r, v⟩ := s
  simp only [drift, PV.mk.injEq, and_true]
  ext <;> simp

/-- Leapfrog is exactly time-reversible in any position-dependent force field. -/
theorem leapfrog_reversible (acc : Vec3 ℝ → Vec3 ℝ) (h2 h : ℝ) (s : PV ℝ) :
    leapfrog acc (-h2) (-h) (leapfrog acc h2 h s) = s := by
  have hr (h : ℝ) (a : Vec3 ℝ) (s : PV ℝ) : (kick h a s).r = s.r := rfl
  simp only [leapfrog]
  rw [hr h2, kick_neg, drift_neg, hr h2 (acc s.r) s, kick_neg]

/-- Newton's third law: mutual gravitational forces cancel, so total momentum is conserved. -/
theorem gravAcc_action_reaction (m₁ m₂ : ℝ) (r₁ r₂ : Vec3 ℝ) :
    Vec3.smul m₁ (gravAcc m₂ r₁ r₂) + Vec3.smul m₂ (gravAcc m₁ r₂ r₁) = ⟨0, 0, 0⟩ := by
  have hd : Vec3.dot (r₁ - r₂) (r₁ - r₂) = Vec3.dot (r₂ - r₁) (r₂ - r₁) := by
    simp [Vec3.dot]; ring
  ext <;> simp [gravAcc, hd] <;> ring

end Solar
