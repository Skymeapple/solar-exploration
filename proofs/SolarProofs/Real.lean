import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Solar.Kernels
/-! The simulator's kernels, instantiated at the real numbers. -/
namespace Solar

noncomputable instance : Transc ℝ := ⟨Real.exp, Real.log, Real.sqrt, fun x y => x ^ y⟩

@[ext] theorem Vec3.ext' {a b : Vec3 ℝ} (hx : a.x = b.x) (hy : a.y = b.y) (hz : a.z = b.z) : a = b := by
  cases a; cases b; simp_all

namespace Vec3
variable (a b : Vec3 ℝ) (k : ℝ)
@[simp] theorem add_x : (a + b).x = a.x + b.x := rfl
@[simp] theorem add_y : (a + b).y = a.y + b.y := rfl
@[simp] theorem add_z : (a + b).z = a.z + b.z := rfl
@[simp] theorem sub_x : (a - b).x = a.x - b.x := rfl
@[simp] theorem sub_y : (a - b).y = a.y - b.y := rfl
@[simp] theorem sub_z : (a - b).z = a.z - b.z := rfl
@[simp] theorem smul_x : (smul k a).x = k * a.x := rfl
@[simp] theorem smul_y : (smul k a).y = k * a.y := rfl
@[simp] theorem smul_z : (smul k a).z = k * a.z := rfl
end Vec3
end Solar
