import Solar.Kernels
import Solar.Util
/-!
# Quasi-one-dimensional compressible flow

Second-order finite-volume solver (MUSCL reconstruction, HLLC Riemann flux, two-stage SSP
Runge-Kutta) for the Euler equations in a duct of varying area, together with the exact solutions
it is tested against.
-/
namespace Solar.GasDyn

/-- density, velocity, pressure -/
structure Prim where
  rho : Float
  u : Float
  p : Float
deriving Inhabited, Repr

/-- per unit volume: mass, momentum, total energy (also used for their fluxes) -/
structure Cons where
  m : Float
  q : Float
  e : Float
deriving Inhabited, Repr

def toCons (γ : Float) (w : Prim) : Cons :=
  ⟨w.rho, w.rho * w.u, w.p / (γ - 1) + 0.5 * w.rho * w.u * w.u⟩
def toPrim (γ : Float) (c : Cons) : Prim :=
  let u := c.q / c.m
  ⟨c.m, u, (γ - 1) * (c.e - 0.5 * c.q * u)⟩
def soundSpeed (γ : Float) (w : Prim) : Float := (γ * w.p / w.rho).sqrt
def physFlux (γ : Float) (w : Prim) : Cons :=
  let c := toCons γ w
  ⟨c.q, c.q * w.u + w.p, (c.e + w.p) * w.u⟩

/-- HLLC approximate Riemann flux with Einfeldt wave speeds. -/
def hllc (γ : Float) (l r : Prim) : Cons :=
  let cl := toCons γ l
  let cr := toCons γ r
  let al := soundSpeed γ l
  let ar := soundSpeed γ r
  let wl := l.rho.sqrt
  let wr := r.rho.sqrt
  let ub := (wl * l.u + wr * r.u) / (wl + wr)
  let hb := (wl * (cl.e + l.p) / l.rho + wr * (cr.e + r.p) / r.rho) / (wl + wr)
  let ab := ((γ - 1) * (hb - 0.5 * ub * ub)).sqrt
  let sl := min (l.u - al) (ub - ab)
  let sr := max (r.u + ar) (ub + ab)
  let ss := (r.p - l.p + l.rho * l.u * (sl - l.u) - r.rho * r.u * (sr - r.u)) /
            (l.rho * (sl - l.u) - r.rho * (sr - r.u))
  let star (w : Prim) (c : Cons) (s : Float) : Cons :=
    let k := w.rho * (s - w.u) / (s - ss)
    let f := physFlux γ w
    let e := k * (c.e / w.rho + (ss - w.u) * (ss + w.p / (w.rho * (s - w.u))))
    ⟨f.m + s * (k - c.m), f.q + s * (k * ss - c.q), f.e + s * (e - c.e)⟩
  if sl ≥ 0 then physFlux γ l
  else if ss ≥ 0 then star l cl sl
  else if sr > 0 then star r cr sr
  else physFlux γ r

/-- van Leer's harmonic slope limiter -/
@[inline] def limiter (a b : Float) : Float := if a * b > 0 then 2 * a * b / (a + b) else 0

inductive Boundary where
  | periodic
  /-- zero-gradient at both ends -/
  | outflow
  /-- reservoir (stagnation density, pressure) on the left; static back pressure on the right,
      ignored where the outflow is supersonic -/
  | nozzle (rho0 p0 pb : Float)
deriving Inhabited

structure Grid where
  n : Nat
  dx : Float
  /-- face areas, `n + 1` of them -/
  area : Array Float
  γ : Float
  bc : Boundary
  /-- `false` gives the first-order scheme -/
  secondOrder : Bool := true
deriving Inhabited

def Grid.x (g : Grid) (i : Nat) : Float := (i.toFloat + 0.5) * g.dx

/-- Two ghost cells on each side. -/
def ghosts (g : Grid) (w : Array Prim) : Array Prim :=
  let a := w[0]!
  let z := w[g.n - 1]!
  match g.bc with
  | .periodic => #[w[g.n - 2]!, z] ++ w ++ #[a, w[1]!]
  | .outflow => #[a, a] ++ w ++ #[z, z]
  | .nozzle rho0 p0 pb =>
    -- subsonic inflow: extrapolate velocity, take the rest from the reservoir isentropically
    let a02 := g.γ * p0 / rho0
    let u := max a.u 0
    let t := 1 - (g.γ - 1) / 2 * u * u / a02
    let i : Prim := ⟨rho0 * t.pow (1 / (g.γ - 1)), u, p0 * t.pow (g.γ / (g.γ - 1))⟩
    if z.u ≥ soundSpeed g.γ z then
      -- supersonic outflow: linear extrapolation keeps second order in the last cell
      let y := w[g.n - 2]!
      let ext (k : Float) : Prim := ⟨z.rho + k * (z.rho - y.rho), z.u + k * (z.u - y.u), z.p + k * (z.p - y.p)⟩
      let o := ext 1
      let o := if o.rho > 0 && o.p > 0 then o else z
      #[i, i] ++ w ++ #[o, o]
    else
      let o := { z with p := pb }
      #[i, i] ++ w ++ #[o, o]

/-- Mass, momentum, energy flux through each of the `n + 1` faces. -/
def faceFluxes (g : Grid) (w : Array Prim) : Array Cons :=
  let v := ghosts g w
  (Array.range (g.n + 1)).map fun i =>
    -- face i lies between v[i+1] and v[i+2]
    let a := v[i]!
    let b := v[i+1]!
    let c := v[i+2]!
    let d := v[i+3]!
    if g.secondOrder then
      let half (x y z : Float) : Float := 0.5 * limiter (y - x) (z - y)
      hllc g.γ ⟨b.rho + half a.rho b.rho c.rho, b.u + half a.u b.u c.u, b.p + half a.p b.p c.p⟩
        ⟨c.rho - half b.rho c.rho d.rho, c.u - half b.u c.u d.u, c.p - half b.p c.p d.p⟩
    else hllc g.γ b c

/-- One forward-Euler stage, built on the verified kernel `fvUpdate`. -/
def stage (g : Grid) (dt : Float) (u : Array Cons) : Array Cons :=
  let w := u.map (toPrim g.γ)
  let f := faceFluxes g w
  u.mapIdx fun i c =>
    let al := g.area[i]!
    let ar := g.area[i+1]!
    let vol := 0.5 * (al + ar)
    let lam := dt / g.dx / vol
    let fl := f[i]!
    let fr := f[i+1]!
    ⟨fvUpdate lam c.m (al * fl.m) (ar * fr.m),
     -- wall pressure on the diverging side walls
     fvUpdate lam c.q (al * fl.q) (ar * fr.q) + lam * w[i]!.p * (ar - al),
     fvUpdate lam c.e (al * fl.e) (ar * fr.e)⟩

def maxDt (g : Grid) (cfl : Float) (u : Array Cons) : Float :=
  cfl * g.dx / u.foldl (fun m c => let w := toPrim g.γ c; max m (w.u.abs + soundSpeed g.γ w)) 0

/-- Advance by `dt` (Heun / SSP-RK2). -/
def step (g : Grid) (dt : Float) (u : Array Cons) : Array Cons :=
  let v := stage g dt (stage g dt u)
  u.zipWith (fun a b => ⟨0.5 * (a.m + b.m), 0.5 * (a.q + b.q), 0.5 * (a.e + b.e)⟩) v

/-- Advance to time `t`. -/
def run (g : Grid) (t : Float) (w : Array Prim) (cfl : Float := 0.45) : Array Cons := Id.run do
  let mut u := w.map (toCons g.γ)
  let mut now := 0.0
  while now < t do
    let dt := maxDt g cfl u
    let dt := if now + dt ≥ t then t - now else dt
    u := step g dt u
    now := if now + dt ≥ t then t else now + dt
    if !(dt > 1e-14 * t) then break
  return u

def uniform (n : Nat) (len γ : Float) (bc : Boundary) (secondOrder := true) : Grid :=
  { n, dx := len / n.toFloat, area := Array.replicate (n + 1) 1, γ, bc, secondOrder }

/-! ## Exact solutions -/

/-- Exact solution of the Riemann problem at similarity coordinate `x/t = s` (no vacuum). -/
def exactRiemann (γ : Float) (l r : Prim) : Float → Prim :=
  let al := soundSpeed γ l
  let ar := soundSpeed γ r
  let side (w : Prim) (a p : Float) : Float :=
    if p > w.p then
      (p - w.p) * (2 / ((γ + 1) * w.rho) / (p + (γ - 1) / (γ + 1) * w.p)).sqrt
    else 2 * a / (γ - 1) * ((p / w.p).pow ((γ - 1) / (2 * γ)) - 1)
  let ps := bisect (fun p => side l al p + side r ar p + r.u - l.u) 1e-9 (100 * (l.p + r.p)) 120
  let us := 0.5 * (l.u + r.u) + 0.5 * (side r ar ps - side l al ps)
  let g6 := (γ - 1) / (γ + 1)
  -- solution on the left of the contact; the right side is its mirror image
  let half (w : Prim) (a us s : Float) : Prim :=
    if ps > w.p then
      let sh := w.u - a * ((γ + 1) / (2 * γ) * ps / w.p + (γ - 1) / (2 * γ)).sqrt
      if s < sh then w else ⟨w.rho * (ps / w.p + g6) / (g6 * ps / w.p + 1), us, ps⟩
    else
      let ast := a * (ps / w.p).pow ((γ - 1) / (2 * γ))
      if s < w.u - a then w
      else if s > us - ast then ⟨w.rho * (ps / w.p).pow (1 / γ), us, ps⟩
      else
        let c := 2 / (γ + 1) + g6 / a * (w.u - s)
        ⟨w.rho * c.pow (2 / (γ - 1)), 2 / (γ + 1) * (a + (γ - 1) / 2 * w.u + s),
         w.p * c.pow (2 * γ / (γ - 1))⟩
  fun s =>
    if s < us then half l al us s
    else
      let m := half { r with u := -r.u } ar (-us) (-s)
      { m with u := -m.u }

/-- Mach number for a given isentropic area ratio, on the chosen branch. -/
def machOfArea (γ ar : Float) (supersonic : Bool) : Float :=
  if ar ≤ 1 then 1 else
  if supersonic then bisect (fun M => areaMach γ M - ar) 1 50 100
  else bisect (fun M => areaMach γ M - ar) 1e-6 1 100

/-- `p / p0` at Mach `M`. -/
def pRatio (γ M : Float) : Float := (1 + (γ - 1) / 2 * M * M).pow (-γ / (γ - 1))

/-- Stagnation-pressure ratio across a normal shock at upstream Mach `M`. -/
def shockP0 (γ M : Float) : Float :=
  let m2 := M * M
  ((γ + 1) * m2 / ((γ - 1) * m2 + 2)).pow (γ / (γ - 1)) *
    ((γ + 1) / (2 * γ * m2 - (γ - 1))).pow (1 / (γ - 1))

/-- Pressure `p/p0` at the exit when a normal shock stands at area ratio `aS`. -/
def exitPressureWithShock (γ aS aE : Float) : Float :=
  let k := shockP0 γ (machOfArea γ aS true)
  -- downstream the sonic area grows by 1/k
  k * pRatio γ (machOfArea γ (aE * k) false)

end Solar.GasDyn
