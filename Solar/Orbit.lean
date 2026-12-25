import Solar.Kernels
import Solar.Util
/-!
# Orbital mechanics

N-body integration (Newtonian, optionally with the Sun's first post-Newtonian term), two-body
propagation, and Lambert's problem. Units: km, km/s, seconds, `GM` in km³/s².
-/
namespace Solar.Orbit

abbrev V := Vec3 Float
abbrev State := PV Float

def AU : Float := 149597870.7
def day : Float := 86400.0
def cLight : Float := 299792.458
def muSun : Float := 1.3271244004127942e11
def muEarth : Float := 3.9860043550702266e5
def muMars : Float := 4.282837442560939e4

/-- `GM` values of DE440/441, from JPL's `gm_Horizons.pck` (system totals for Mars and beyond). -/
def gmTable : List (String × Float) :=
  [("Sun", muSun), ("Mercury", 2.20318685514e4), ("Venus", 3.24858592e5),
   ("Earth", muEarth), ("Moon", 4.9028001184575496e3), ("Mars", muMars),
   ("Jupiter", 1.267127618414429e8), ("Saturn", 3.794058492052428e7),
   ("Uranus", 5.794556399999999e6), ("Neptune", 6.836531640925204e6), ("Craft", 0)]

instance : Inhabited State := ⟨⟨⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩⟩

/-! ## N-body -/

structure System where
  gm : Array Float
  /-- include the Sun's 1PN Schwarzschild term; body 0 must be the Sun -/
  gr : Bool := false
  /-- index of a body pushed by sunlight and its acceleration at 1 AU, km/s² -/
  srp : Option (Nat × Float) := none

/-- 1PN acceleration in the field of a point mass, harmonic coordinates (IERS 2010 eq. 10.12). -/
def schwarzschild (gm : Float) (r v : V) : V :=
  let d := r.norm
  let c2 := cLight * cLight
  .smul (gm / (c2 * d * d * d)) (.smul (4 * gm / d - v.dot v) r + .smul (4 * r.dot v) v)

def accel (sys : System) (s : Array State) : Array V := Id.run do
  let n := s.size
  let mut out := Array.mkEmpty n
  for i in [0:n] do
    let si := s[i]!
    let mut a : V := ⟨0, 0, 0⟩
    for j in [0:n] do
      let g := sys.gm[j]!
      if i != j && g != 0 then a := a + gravAcc g si.r s[j]!.r
    if i != 0 then
      let sun := s[0]!
      if sys.gr then a := a + schwarzschild sys.gm[0]! (si.r - sun.r) (si.v - sun.v)
      if let some (k, a1) := sys.srp then
        if k == i then
          let d := si.r - sun.r
          let r2 := d.dot d
          a := a + .smul (a1 * AU * AU / (r2 * r2.sqrt)) d
    out := out.push a
  return out

/-- Classical fourth-order Runge-Kutta step (needed for velocity-dependent forces). -/
def rk4 (sys : System) (h : Float) (s : Array State) : Array State :=
  let k (st : Array State) : Array State := (accel sys st).zipWith (fun a x => ⟨x.v, a⟩) st
  let ax (c : Float) (d : Array State) : Array State :=
    s.zipWith (fun x y => ⟨x.r + .smul c y.r, x.v + .smul c y.v⟩) d
  let k1 := k s
  let k2 := k (ax (h / 2) k1)
  let k3 := k (ax (h / 2) k2)
  let k4 := k (ax h k3)
  (Array.range s.size).map fun i =>
    let c (f : State → V) : V := .smul (h / 6) (f k1[i]! + .smul 2 (f k2[i]!) + .smul 2 (f k3[i]!) + f k4[i]!)
    ⟨s[i]!.r + c (·.r), s[i]!.v + c (·.v)⟩

/-- Integrate over `span` in equal steps no longer than `h`. -/
def advance (sys : System) (h span : Float) (s : Array State) : Array State :=
  let n := (span / h - 1e-9).ceil.toUInt64.toNat
  n.fold (fun _ _ s => rk4 sys (span / n.toFloat) s) s

/-- N-body leapfrog, composed from the verified single-body `kick` and `drift`. -/
def leapfrogN (sys : System) (h : Float) (s : Array State) : Array State :=
  let kickAll (s : Array State) := (accel sys s).zipWith (kick (h / 2)) s
  kickAll ((kickAll s).map (drift h))

/-- Yoshida's fourth-order symplectic composition of three leapfrog steps. -/
def yoshida4 (sys : System) (h : Float) (s : Array State) : Array State :=
  let c := Float.pow 2 (1 / 3)
  let w1 := 1 / (2 - c)
  leapfrogN sys (w1 * h) (leapfrogN sys (-c * w1 * h) (leapfrogN sys (w1 * h) s))

/-- Total energy times G. -/
def energy (sys : System) (s : Array State) : Float := Id.run do
  let mut e := 0.0
  for i in [0:s.size] do
    e := e + 0.5 * sys.gm[i]! * s[i]!.v.dot s[i]!.v
    for j in [0:i] do
      e := e - sys.gm[i]! * sys.gm[j]! / (s[i]!.r - s[j]!.r).norm
  return e

def sumV (f : Nat → V) (n : Nat) : V := n.fold (fun i _ a => a + f i) ⟨0, 0, 0⟩
def momentum (sys : System) (s : Array State) : V := sumV (fun i => .smul sys.gm[i]! s[i]!.v) s.size
def angMomentum (sys : System) (s : Array State) : V :=
  sumV (fun i => .smul sys.gm[i]! (s[i]!.r.cross s[i]!.v)) s.size

/-! ## Two-body problem in universal variables -/

/-- Stumpff functions `C(z)`, `S(z)`. -/
def stumpff (z : Float) : Float × Float :=
  if z > 1e-2 then
    let q := z.sqrt
    let h := (q / 2).sin       -- 1 - cos q = 2 sin²(q/2) avoids cancellation near a full turn
    (2 * h * h / z, (q - q.sin) / (z * q))
  else if z < -1e-2 then
    let q := (-z).sqrt
    ((1 - q.cosh) / z, (q.sinh - q) / (-z * q))
  else
    (1/2 - z * (1/24 - z * (1/720 - z / 40320)), 1/6 - z * (1/120 - z * (1/5040 - z / 362880)))

/-- Exact two-body propagation by time `dt ≥ 0`. -/
def kepler (mu : Float) (s : State) (dt : Float) : State := Id.run do
  let r0 := s.r.norm
  let vr := s.r.dot s.v / r0
  let al := 2 / r0 - s.v.dot s.v / mu
  let q := mu.sqrt
  -- time as an increasing function of the universal anomaly
  let time (x : Float) : Float :=
    let (c, k) := stumpff (al * x * x)
    (r0 * vr / q * x * x * c + (1 - al * r0) * x * x * x * k + r0 * x) / q
  let mut hi := q * dt / r0
  while time hi < dt do hi := 2 * hi
  let x := bisect (fun x => time x - dt) 0 hi 100
  let (c, k) := stumpff (al * x * x)
  let f := 1 - x * x / r0 * c
  let g := dt - x * x * x / q * k
  let r := .smul f s.r + .smul g s.v
  let rn := r.norm
  let fd := q / (rn * r0) * x * (al * x * x * k - 1)
  let gd := 1 - x * x / rn * c
  return ⟨r, .smul fd s.r + .smul gd s.v⟩

/-- Lambert's problem, prograde, less than one revolution: departure and arrival velocities. -/
def lambert (mu : Float) (r1 r2 : V) (dt : Float) : Option (V × V) := do
  let a := r1.norm
  let b := r2.norm
  let cr := r1.cross r2
  let cosT := r1.dot r2 / (a * b)
  let sinT := cr.norm / (a * b) * (if cr.z < 0 then -1 else 1)
  let A := sinT * (a * b / (1 - cosT)).sqrt
  if A.abs < 1e-6 * a then none
  let y (z : Float) : Float := let (c, s) := stumpff z; a + b + A * (z * s - 1) / c.sqrt
  let time (z : Float) : Float :=
    let (c, s) := stumpff z
    let yz := y z
    if yz < 0 then -1 else ((yz / c).pow 1.5 * s + A * yz.sqrt) / mu.sqrt
  let top := 4 * 3.141592653589793 * 3.141592653589793 * (1 - 1e-6)
  if !(time top > dt) then none
  let z := bisect (fun z => time z - dt) (-200) top 90
  if (time z - dt).abs > 1e-6 * dt then none
  let yz := y z
  let g := A * (yz / mu).sqrt
  let f := 1 - yz / a
  let gd := 1 - yz / b
  return (.smul (1 / g) (r2 - .smul f r1), .smul (1 / g) (.smul gd r2 - r1))

/-! ## Mission analysis -/

/-- Position and velocity at `day` days, by cubic Hermite interpolation of a daily table. -/
def sample (tab : Array State) (t : Float) : State :=
  let i := min t.toUInt64.toNat (tab.size - 2)
  let a := tab[i]!
  let b := tab[i+1]!
  let u := t - i.toFloat
  let h := day
  let u2 := u * u
  let u3 := u2 * u
  let r := .smul (2 * u3 - 3 * u2 + 1) a.r + .smul ((u3 - 2 * u2 + u) * h) a.v
         + .smul (3 * u2 - 2 * u3) b.r + .smul ((u3 - u2) * h) b.v
  let v := .smul ((6 * u2 - 6 * u) / h) a.r + .smul (3 * u2 - 4 * u + 1) a.v
         + .smul ((6 * u - 6 * u2) / h) b.r + .smul (3 * u2 - 2 * u) b.v
  ⟨r, v⟩

/-- Impulsive burn from a circular orbit of radius `rp` onto a hyperbola with excess speed² `c3`. -/
def departureDv (mu rp c3 : Float) : Float := (c3 + 2 * mu / rp).sqrt - (mu / rp).sqrt

/-- Result of integrating a finite-duration departure burn. -/
structure Burn where
  /-- propellant used, kg -/
  prop : Float
  /-- rocket-equation Δv actually spent, km/s -/
  dv : Float
  time : Float
  /-- burnout altitude above the starting orbit, km -/
  climb : Float

/-- Thrust along the velocity from a circular orbit until the osculating `C3` reaches the target.
`m0` in kg, `thrust` in N, `ve` in km/s. -/
def finiteBurn (mu rp m0 thrust ve c3 : Float) (h : Float := 0.5) : Burn := Id.run do
  let mdot := thrust / (ve * 1000)
  let f (m : Float) (s : State) : State :=
    ⟨s.v, gravAcc mu s.r ⟨0, 0, 0⟩ + .smul (thrust / m / 1000 / s.v.norm) s.v⟩
  let stp (h m : Float) (s : State) : State :=
    let ax (c : Float) (k : State) : State := ⟨s.r + .smul c k.r, s.v + .smul c k.v⟩
    let k1 := f m s
    let k2 := f (m - mdot * h / 2) (ax (h / 2) k1)
    let k3 := f (m - mdot * h / 2) (ax (h / 2) k2)
    let k4 := f (m - mdot * h) (ax h k3)
    ⟨s.r + .smul (h / 6) (k1.r + .smul 2 k2.r + .smul 2 k3.r + k4.r),
     s.v + .smul (h / 6) (k1.v + .smul 2 k2.v + .smul 2 k3.v + k4.v)⟩
  let c3of (s : State) : Float := s.v.dot s.v - 2 * mu / s.r.norm
  let mut s : State := ⟨⟨rp, 0, 0⟩, ⟨0, (mu / rp).sqrt, 0⟩⟩
  let mut t := 0.0
  while t * mdot < 0.99 * m0 do
    let n := stp h (m0 - mdot * t) s
    if c3of n ≥ c3 then
      let hh := bisect (fun x => c3of (stp x (m0 - mdot * t) s) - c3) 0 h 60
      s := stp hh (m0 - mdot * t) s
      t := t + hh
      break
    s := n
    t := t + h
  return { prop := mdot * t, dv := idealDeltaV ve m0 (m0 - mdot * t), time := t, climb := s.r.norm - rp }

end Solar.Orbit
