/-!
# Physics kernels, generic over the number type

Every formula here is written once for an arbitrary scalar `α`. The simulator runs it at
`α := Float`; the `proofs/` package instantiates the *same definition* at `α := ℝ` and proves
conservation laws about it. Nothing here depends on Mathlib.
-/
namespace Solar

/-- Transcendental operations needed by the kernels. -/
class Transc (α : Type) where
  exp : α → α
  log : α → α
  sqrt : α → α
  pow : α → α → α

instance : Transc Float := ⟨Float.exp, Float.log, Float.sqrt, Float.pow⟩

structure Vec3 (α : Type) where
  x : α
  y : α
  z : α
deriving Inhabited, Repr

section
variable {α : Type} [Add α] [Sub α] [Mul α] [Div α]

namespace Vec3
@[inline] def add (a b : Vec3 α) : Vec3 α := ⟨a.x + b.x, a.y + b.y, a.z + b.z⟩
@[inline] def sub (a b : Vec3 α) : Vec3 α := ⟨a.x - b.x, a.y - b.y, a.z - b.z⟩
@[inline] def smul (k : α) (a : Vec3 α) : Vec3 α := ⟨k * a.x, k * a.y, k * a.z⟩
@[inline] def dot (a b : Vec3 α) : α := a.x * b.x + a.y * b.y + a.z * b.z
@[inline] def cross (a b : Vec3 α) : Vec3 α :=
  ⟨a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x⟩
instance : Add (Vec3 α) := ⟨add⟩
instance : Sub (Vec3 α) := ⟨sub⟩
@[inline] def norm [Transc α] (a : Vec3 α) : α := Transc.sqrt (dot a a)
end Vec3

/-! ## Orbital mechanics -/

/-- Position and velocity. -/
structure PV (α : Type) where
  r : Vec3 α
  v : Vec3 α
deriving Inhabited, Repr

/-- Velocity update over time `h` under acceleration `a`. -/
@[inline] def kick (h : α) (a : Vec3 α) (s : PV α) : PV α := ⟨s.r, s.v + .smul h a⟩
/-- Position update over time `h` at constant velocity. -/
@[inline] def drift (h : α) (s : PV α) : PV α := ⟨s.r + .smul h s.v, s.v⟩

/-- One kick-drift-kick (leapfrog) step in the acceleration field `acc`; `h2` is half of `h`. -/
@[inline] def leapfrog (acc : Vec3 α → Vec3 α) (h2 h : α) (s : PV α) : PV α :=
  let s := kick h2 (acc s.r) s
  let s := drift h s
  kick h2 (acc s.r) s

/-- Newtonian acceleration of a body at `r` due to gravitational parameter `gm` at `q`. -/
@[inline] def gravAcc [Transc α] (gm : α) (r q : Vec3 α) : Vec3 α :=
  let d := q - r
  let r2 := d.dot d
  .smul (gm / (r2 * Transc.sqrt r2)) d

/-! ## Finite-volume gas dynamics -/

/-- Conservative update of one cell: `lam = dt/dx`, `fl`/`fr` are the left/right face fluxes. -/
@[inline] def fvUpdate (lam u fl fr : α) : α := u - lam * (fr - fl)

/-! ## Rocketry -/

/-- Tsiolkovsky: velocity gained expelling mass `m0 → m1` at effective exhaust speed `ve`. -/
@[inline] def idealDeltaV [Transc α] (ve m0 m1 : α) : α := ve * Transc.log (m0 / m1)

/-- Largest dry-plus-payload mass that `mp` of propellant can push through `dv`. -/
@[inline] def maxBurnoutMass [Transc α] [OfNat α 1] (ve mp dv : α) : α :=
  mp / (Transc.exp (dv / ve) - 1)

/-- Isentropic area ratio `A/A*` at Mach `M` for a calorically perfect gas. -/
@[inline] def areaMach [Transc α] [OfNat α 1] [OfNat α 2] (γ M : α) : α :=
  1 / M * Transc.pow (2 / (γ + 1) * (1 + (γ - 1) / 2 * (M * M))) ((γ + 1) / (2 * (γ - 1)))
end

end Solar
