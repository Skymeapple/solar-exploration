import Solar.Kernels
import Solar.Util
import Solar.ThermoData
/-!
# Rocket thermochemistry

Ideal-gas chemical equilibrium by Gibbs minimisation (the reduced Newton iteration of
Gordon & McBride, NASA RP-1311), then a one-dimensional isentropic nozzle expansion with either
equilibrium ("shifting") or frozen composition.

Units: SI per kg of mixture; amounts `n` in kmol/kg.
-/
namespace Solar.Engine

def R : Float := 8314.46261815324      -- J/(kmol K)
def pRef : Float := 101325.0           -- standard pressure of the NASA-7 data
def g0 : Float := 9.80665
/-- atomic weights of C, H, O -/
def atomicWeight : Array Float := #[12.011, 1.008, 15.999]

/-- `(cp/R, h/RT, s/R)` at the reference pressure. -/
def thermo (s : Species) (T : Float) : Float × Float × Float :=
  let a := if T < s.tMid then s.low else s.high
  let c (i : Nat) := a[i]!
  (c 0 + T * (c 1 + T * (c 2 + T * (c 3 + T * c 4))),
   c 0 + T * (c 1 / 2 + T * (c 2 / 3 + T * (c 3 / 4 + T * c 4 / 5))) + c 5 / T,
   c 0 * T.log + T * (c 1 + T * (c 2 / 2 + T * (c 3 / 3 + T * c 4 / 4))) + c 6)

/-- Gas state: per-species amounts plus everything derived from them. -/
structure Gas where
  T : Float
  p : Float
  n : Array Float
  nTot : Float
  h : Float
  s : Float
  /-- mixture `cp` at fixed composition, J/(kg K) -/
  cpF : Float
deriving Inhabited

def Gas.rho (g : Gas) : Float := g.p / (g.nTot * R * g.T)
def Gas.mw (g : Gas) : Float := 1 / g.nTot
def Gas.x (g : Gas) (name : String) : Float :=
  match speciesTable.findIdx? (·.name == name) with
  | some i => g.n[i]! / g.nTot
  | none => 0.0 / 0.0

def mkGas (T p : Float) (n : Array Float) : Gas := Id.run do
  let nT := n.foldl (· + ·) 0
  let mut h := 0.0
  let mut s := 0.0
  let mut cp := 0.0
  for sp in speciesTable, nj in n do
    let (c, hh, ss) := thermo sp T
    h := h + nj * hh * R * T
    cp := cp + nj * c * R
    if nj > 0 then s := s + nj * (ss - (nj / nT).log - (p / pRef).log) * R
  return { T, p, n, nTot := nT, h, s, cpF := cp }

/-- What is held fixed besides pressure and elemental composition. -/
inductive Hold where
  | temperature (T : Float)
  | enthalpy (h : Float)
  | entropy (s : Float)

/-- Element abundances (kmol of C, H, O per kg) in a gas. -/
def elements (n : Array Float) : Array Float :=
  (Array.range 3).map fun k => (speciesTable.zipWith (fun sp nj => sp.atoms[k]! * nj) n).foldl (· + ·) 0

/-- Equilibrium composition for element abundances `b` at pressure `p`. -/
def equilibrate (b : Array Float) (p : Float) (hold : Hold) (guess : Option Gas := none) :
    Except String Gas := Id.run do
  let ns := speciesTable.size
  let mut T := match hold, guess with
    | .temperature T, _ => T
    | _, some g => g.T
    | _, none => 3500.0
  let mut lnN := match guess with | some g => g.nTot.log | none => (0.1 : Float).log
  let mut ln := match guess with
    | some g => g.n.map fun x => (max x 1e-250).log
    | none => Array.replicate ns (0.1 / ns.toFloat).log
  let lnP := (p / pRef).log
  for _ in [0:300] do
    let n := ln.map Float.exp
    let nT := lnN.exp
    let th := speciesTable.map (thermo · T)
    -- dimensionless chemical potential and entropy of each species
    let mu := (Array.range ns).map fun j => let t := th[j]!; t.2.1 - t.2.2 + ln[j]! - lnN + lnP
    let sj := (Array.range ns).map fun j => (th[j]!).2.2 - ln[j]! + lnN - lnP
    let sum (f : Nat → Float) : Float := ns.fold (fun j _ acc => acc + n[j]! * f j) 0.0
    let a (k j : Nat) : Float := (speciesTable[j]!).atoms[k]!
    let hh (j : Nat) : Float := (th[j]!).2.1
    let sumN := sum fun _ => 1
    let mut A : Array (Array Float) := #[]
    let mut rhs : Array Float := #[]
    for k in [0:3] do
      A := A.push #[sum fun j => a k j * a 0 j, sum fun j => a k j * a 1 j, sum fun j => a k j * a 2 j,
                    sum fun j => a k j, sum fun j => a k j * hh j]
      rhs := rhs.push (b[k]! - (sum fun j => a k j) + sum fun j => a k j * mu[j]!)
    A := A.push #[sum fun j => a 0 j, sum fun j => a 1 j, sum fun j => a 2 j, sumN - nT, sum hh]
    rhs := rhs.push (nT - sumN + sum fun j => mu[j]!)
    let cp := sum fun j => (th[j]!).1
    match hold with
    | .temperature _ =>
      A := A.push #[0, 0, 0, 0, 1]
      rhs := rhs.push 0
    | .enthalpy h0 =>
      A := A.push #[sum fun j => a 0 j * hh j, sum fun j => a 1 j * hh j, sum fun j => a 2 j * hh j,
                    sum hh, cp + sum fun j => hh j * hh j]
      rhs := rhs.push (h0 / (R * T) - sum hh + sum fun j => hh j * mu[j]!)
    | .entropy s0 =>
      A := A.push #[sum fun j => a 0 j * sj[j]!, sum fun j => a 1 j * sj[j]!, sum fun j => a 2 j * sj[j]!,
                    sum fun j => sj[j]!, cp + sum fun j => hh j * sj[j]!]
      rhs := rhs.push (s0 / R - (sum fun j => sj[j]!) + nT - sumN + sum fun j => sj[j]! * mu[j]!)
    let some x := linSolve A rhs | return .error s!"singular equilibrium matrix at T={T}"
    let dN := x[3]!
    let dT := x[4]!
    let d := (Array.range ns).map fun j =>
      a 0 j * x[0]! + a 1 j * x[1]! + a 2 j * x[2]! + dN + hh j * dT - mu[j]!
    -- under-relaxation as in RP-1311 §3.3
    let mut big := max (5 * dT.abs) (5 * dN.abs)
    let mut lam := 1.0
    for j in [0:ns] do
      let lx := ln[j]! - lnN
      if lx > -18.420681 then big := max big d[j]!.abs
      else if d[j]! > 0 then lam := min lam ((( -lx - 9.2103404) / (d[j]! - dN)).abs)
    lam := min lam (2 / big)
    ln := ln.zipWith (fun l dl => max (l + lam * dl) (-600.0)) d
    lnN := lnN + lam * dN
    T := T * (lam * dT).exp
    if !(T > 50 && T < 20000) then return .error s!"equilibrium diverged, T={T}"
    let err := ns.fold (fun j _ e => max e (n[j]! * d[j]!.abs / sumN)) (max dT.abs dN.abs)
    if lam == 1.0 && err < 1e-12 then return .ok (mkGas T p (ln.map Float.exp))
  return .error "equilibrium did not converge"

/-- Isentropic state at pressure `p` with composition frozen. -/
def frozenAt (c : Gas) (p : Float) : Gas := Id.run do
  let mut T := c.T * (p / c.p).pow (c.nTot * R / c.cpF)
  let mut g := mkGas T p c.n
  for _ in [0:60] do
    let dl := (c.s - g.s) / g.cpF
    T := T * dl.exp
    g := mkGas T p c.n
    if dl.abs < 1e-14 then break
  return g

structure Propellant where
  /-- oxidiser-to-fuel mass ratio -/
  of : Float
  /-- enthalpies of the liquids at their normal boiling points, J/kmol (NASA CEA reactant library) -/
  hFuel : Float := -89.233e6
  hOx : Float := -12.979e6

def mCH4 : Float := 12.011 + 4 * 1.008
def mO2 : Float := 2 * 15.999

/-- Element abundances and enthalpy per kg of CH4/O2. -/
def Propellant.mix (q : Propellant) : Array Float × Float :=
  let nf := 1 / mCH4 / (1 + q.of)
  let no := q.of / mO2 / (1 + q.of)
  (#[nf, 4 * nf, 2 * no], nf * q.hFuel + no * q.hOx)

/-- Ideal performance of a chamber plus nozzle. -/
structure Perf where
  chamber : Gas
  throat : Gas
  exit : Gas
  /-- throat mass flux, kg/(m² s) -/
  flux : Float
  uThroat : Float
  uExit : Float
  eps : Float
  cstar : Float
  /-- vacuum specific impulse, s -/
  ispVac : Float
deriving Inhabited

/-- Specific impulse against ambient pressure `pa`. -/
def Perf.isp (q : Perf) (pa : Float) : Float := q.ispVac - pa * q.eps / q.flux / g0

/-- The one-parameter family of isentropic states below the chamber. -/
def expand (b : Array Float) (c : Gas) (frozen : Bool) (p : Float) : Except String Gas :=
  if frozen then .ok (frozenAt c p) else equilibrate b p (.entropy c.s) (some c)

def velocity (c g : Gas) : Float := (max (2 * (c.h - g.h)) 0).sqrt

/-- Solve chamber, throat (maximum mass flux) and exit at area ratio `eps`. -/
def rocket (q : Propellant) (pc eps : Float) (frozen : Bool := false) : Except String Perf := do
  let (b, h0) := q.mix
  let c ← equilibrate b pc (.enthalpy h0)
  -- evaluate once at each end so a solver failure is reported, not swallowed as 0
  discard <| expand b c frozen (0.7 * pc)
  discard <| expand b c frozen (1e-5 * pc)
  let flux (p : Float) : Float := match expand b c frozen p with
    | .ok g => g.rho * velocity c g
    | .error _ => 0.0 / 0.0
  let pt := argmax flux (0.4 * pc) (0.7 * pc)
  let t ← expand b c frozen pt
  let fm := flux pt
  let lpe := bisect (fun lp => fm / flux lp.exp - eps) (1e-5 * pc).log (0.98 * pt).log 60
  let e ← expand b c frozen lpe.exp
  let ue := velocity c e
  return { chamber := c, throat := t, exit := e, flux := fm, uThroat := velocity c t, uExit := ue, eps,
           cstar := pc / fm, ispVac := (ue + e.p * eps / fm) / g0 }

end Solar.Engine
