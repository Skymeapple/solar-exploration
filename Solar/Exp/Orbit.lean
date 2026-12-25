import Solar.Orbit
/-! Experiments on orbital mechanics, including comparison with JPL ephemerides and flown spacecraft. -/
namespace Solar.Exp.Orbit
open Solar.Orbit

def pi : Float := 3.141592653589793

/-! ### Integrators on an exactly solvable orbit -/

def ecc : Float := 0.3
/-- Unit-mass, unit-semi-major-axis orbit at periapsis; the planet is massless. -/
def testOrbit : Array State :=
  let vp : Float := ((1 + ecc) / (1 - ecc)).sqrt
  #[⟨⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩, ⟨⟨1 - ecc, 0, 0⟩, ⟨0, vp, 0⟩⟩]
def unitSys : System := { gm := #[1, 0] }
def orbE (s : Array State) : Float :=
  let b := s[1]!
  0.5 * b.v.dot b.v - 1.0 / b.r.norm

/-- Position error after `orbits` revolutions with `n` steps each. -/
def closure (stp : System → Float → Array State → Array State) (n orbits : Nat) : Float :=
  let h := 2 * pi / n.toFloat
  let s := (n * orbits).fold (fun _ _ s => stp unitSys h s) testOrbit
  (s[1]!.r - testOrbit[1]!.r).norm

def integrators : IO (Array Check) := do
  let ord (stp) := (closure stp 200 1 / closure stp 400 1).log2
  -- long-run energy error, sampled each orbit
  let long (stp : System → Float → Array State → Array State) : Array Float := Id.run do
    let mut s := testOrbit
    let e0 := orbE s
    let mut out := #[]
    for _ in [0:1000] do
      s := (60 : Nat).fold (fun _ _ s => stp unitSys (2 * pi / 60) s) s
      out := out.push (relErr (orbE s) e0)
    return out
  let a := Task.spawn fun _ => long leapfrogN
  let b := Task.spawn fun _ => long yoshida4
  let c := Task.spawn fun _ => long rk4
  let (a, b, c) := (a.get, b.get, c.get)
  writeCsv "results/orbit_energy.csv" "orbit,leapfrog,yoshida4,rk4" <|
    (Array.range 1000).map fun i => #[i.toFloat + 1, a[i]!, b[i]!, c[i]!]
  -- reversibility: forward 500 steps, then back
  let h := 2 * pi / 100
  let f := (500 : Nat).fold (fun _ _ s => leapfrogN unitSys h s) testOrbit
  let g := (500 : Nat).fold (fun _ _ s => leapfrogN unitSys (-h) s) f
  let l (s : Array State) := (s[1]!.r.cross s[1]!.v).z
  let k := kepler 1 testOrbit[1]! 4.0
  let kn := (4000 : Nat).fold (fun _ _ s => rk4 unitSys 0.001 s) testOrbit
  let hyp : State := ⟨⟨1, 0, 0⟩, ⟨0.3, 1.8, 0.1⟩⟩
  let hk := kepler 1 hyp 4.0
  let hn := (4000 : Nat).fold (fun _ _ s => rk4 unitSys 0.001 s) #[testOrbit[0]!, hyp]
  -- Lambert must recover known orbits on both sides of a half revolution
  let start : State := ⟨⟨1, 0, 0⟩, ⟨0.1, 1.1, 0.05⟩⟩   -- period 2π / (2 - v²)^1.5 ≈ 9.2
  let mut lamErr := 0.0
  let mut unsolved := 0
  for i in [1:18] do
    let dt := 0.5 * i.toFloat
    let e := kepler 1 start dt
    match lambert 1 start.r e.r dt with
    | some (a, b) => lamErr := max lamErr (max (a - start.v).norm (b - e.v).norm)
    | none => unsolved := unsolved + 1
  return #[
    checkBelow "O3c" "Lambert: known orbits not solved, of 17 (short and long way)" unsolved.toFloat 0,
    checkBelow "O3d" "Lambert: worst velocity error on those orbits" lamErr 1e-7,
    checkNear "O1a" "leapfrog: observed order" (ord leapfrogN) 2 0.15,
    checkNear "O1b" "Yoshida: observed order" (ord yoshida4) 4 0.3,
    checkNear "O1c" "Runge-Kutta: observed order" (ord rk4) 4 0.5,
    checkBelow "O2a" "leapfrog: angular momentum drift over 5 orbits (theorem: 0)" (relErr (l f) (l testOrbit)) 1e-13,
    checkBelow "O2b" "leapfrog: return error after time reversal (theorem: 0)" (g[1]!.r - testOrbit[1]!.r).norm 1e-11,
    checkBelow "O2c" "Yoshida: worst energy error over 1000 orbits (rel.)" (b.foldl max 0) 1e-3,
    checkAbove "O2d" "control: Runge-Kutta's energy error grows, orbit 1000 ÷ orbit 100" (c[999]! / c[99]!) 5,
    checkBelow "O3a" "Kepler propagator vs integration, ellipse" (k.r - kn[1]!.r).norm 1e-10,
    checkBelow "O3b" "Kepler propagator vs integration, hyperbola" (hk.r - hn[1]!.r).norm 1e-10]

/-! ### Mercury's perihelion -/

/-- Perihelion advance in arcsec per century, from the rotation of the eccentricity vector. -/
def perihelion (gr : Bool) : Float := Id.run do
  let a := 0.38709927 * AU
  let e := 0.20563593
  let rp := a * (1 - e)
  let vp := (muSun * (1 + e) / rp).sqrt
  let sys : System := { gm := #[muSun, 0], gr }
  let period := 2 * pi * (a * a * a / muSun).sqrt
  let evec (s : State) : V :=
    let hh := s.r.cross s.v
    .smul (1 / muSun) (s.v.cross hh) - .smul (1 / s.r.norm) s.r
  let mut s : Array State := #[⟨⟨0,0,0⟩,⟨0,0,0⟩⟩, ⟨⟨rp, 0, 0⟩, ⟨0, vp, 0⟩⟩]
  let orbits := 100
  let n := 1500
  for _ in [0:orbits * n] do s := rk4 sys (period / n.toFloat) s
  let ev := evec s[1]!
  return Float.atan2 ev.y ev.x * 206264.80624709636 * (36525 * day / period) / orbits.toFloat

/-! ### Solar system against JPL Horizons (DE441) -/

def bodies : Array String := #["Sun", "Mercury", "Venus", "Earth", "Moon", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
def gmOf (b : String) : IO Float :=
  match gmTable.lookup b with | some g => pure g | none => throw <| .userError s!"no GM for {b}"

def parseState (r : Array String) (k : Nat) : IO State := do
  let v ← (r.extract k (k + 6)).mapM num
  return ⟨⟨v[0]!, v[1]!, v[2]!⟩, ⟨v[3]!, v[4]!, v[5]!⟩⟩

/-- Reference states, indexed `[epoch][body]`, every 73 days. -/
def horizons : IO (Array (Array State)) := do
  let rows ← readCsv "data/ref/horizons.csv"
  let per ← bodies.mapM fun b => do (rows.filter (·[0]! == b)).mapM (parseState · 2)
  for p in per do if p.size != 51 then throw <| .userError "horizons.csv: expected 51 epochs per body"
  return (Array.range 51).map fun k => per.map (·[k]!)

/-- Daily states over 3650 days, from the Horizons initial condition. -/
def simulate (gr : Bool) (perDay : Nat) (init : Array State) (gm : Array Float) : Array (Array State) := Id.run do
  let sys : System := { gm, gr }
  let mut s := init
  let mut out := #[s]
  for _ in [0:3650] do
    s := advance sys (day / perDay.toFloat) day s
    out := out.push s
  return out

/-- Heliocentric position error, km. -/
def helioErr (a b : Array State) (i : Nat) : Float := ((a[i]!.r - a[0]!.r) - (b[i]!.r - b[0]!.r)).norm

def solarSystem (truth : Array (Array State)) (grT nwT fineT : Array (Array State)) (gm : Array Float) : IO (Array Check) := do
  let err (t : Array (Array State)) (i : Nat) (k : Nat) := helioErr t[73 * k]! truth[k]! i
  writeCsv "results/orbit_horizons.csv"
    ("day," ++ ",".intercalate ((bodies.extract 1 10).toList.flatMap fun b => [b ++ "_gr", b ++ "_newton"])) <|
    (Array.range 51).map fun k => #[73 * k.toFloat] ++
      (Array.range 9).flatMap fun j => #[err grT (j+1) k, err nwT (j+1) k]
  let worst (t) (i : Nat) := (Array.range 51).foldl (fun m k => max m (err t i k)) 0
  let stepErr (i : Nat) := helioErr grT[3650]! fineT[3650]! i
  let sys : System := { gm }
  let n0 := nwT[0]!
  let n1 := nwT[3650]!
  let last := (grT[3650]!)
  let moon := ((last[4]!.r - last[3]!.r) - (truth[50]![4]!.r - truth[50]![3]!.r)).norm
  return #[
    checkBelow "O5a" "Mercury, 10 years: worst position error (km)" (worst grT 1) 50,
    checkBelow "O5b" "Venus, 10 years: worst position error (km)" (worst grT 2) 50,
    checkBelow "O5c" "Earth, 10 years: worst position error (km)" (worst grT 3) 50,
    checkBelow "O5d" "Mars, 10 years: worst position error (km)" (worst grT 5) 500,
    checkBelow "O5e" "Moon relative to Earth after 10 years (km)" moon 500,
    checkAbove "O5f" "control: Mercury error without relativity ÷ with" (worst nwT 1 / worst grT 1) 20,
    checkBelow "O5g" "Mercury: change on halving the time step (km)" (stepErr 1) 5,
    checkBelow "O5h" "10-body energy drift over 10 years (rel.)" (relErr (energy sys n1) (energy sys n0)) 1e-9,
    checkBelow "O5i" "10-body angular momentum drift (rel.)"
      ((angMomentum sys n1 - angMomentum sys n0).norm / (angMomentum sys n0).norm) 1e-9]

/-! ### Flown spacecraft -/

structure Flight where
  name : String
  init : Array State          -- the ten bodies at day 0
  craft : Array State         -- every 10 days

def flights : IO (Array Flight) := do
  let rows ← readCsv "data/ref/missions.csv"
  #["Curiosity", "InSight", "Perseverance"].mapM fun m => do
    let mine := rows.filter (·[0]! == m)
    let init ← bodies.mapM fun b => do
      let some r := mine.find? (fun r => r[1]! == b && r[2]! == "0") | throw <| .userError s!"{m}/{b} missing"
      parseState r 3
    let craft ← (mine.filter (·[1]! == "Craft")).mapM (parseState · 3)
    return { name := m, init, craft }

/-- Restart from each flown state and coast 10 days under gravity plus sunlight pressure `srp`
(km/s² at 1 AU); returns the vector position miss at the end of every segment. -/
def coast (gm : Array Float) (f : Flight) (srp : Float) : Array V := Id.run do
  let sys : System := { gm := gm.push 0, gr := true, srp := some (10, srp) }
  let mut s := f.init.push f.craft[0]!
  let mut out := #[]
  for i in [0:f.craft.size - 1] do
    s := advance sys (day / 8) (10 * day) (s.set! 10 f.craft[i]!)
    out := out.push (f.craft[i+1]!.r - s[10]!.r)
  return out

def median (a : Array Float) : Float := (a.qsort (· < ·))[a.size / 2]!

/-- Burn dates found in public reports, as days after each flight's first sample. Curiosity's are
executed dates (22 Dec 2011, 11 Jan and 26 Mar 2012); of the others only each first burn is an executed
date (22 May 2018, 14 Aug 2020) and the rest are the published pre-flight plan. -/
def burns : String → Array Float
  | "Curiosity" => #[12, 32, 107]
  | "InSight" => #[2, 69, 145]
  | "Perseverance" => #[0, 44, 127]
  | _ => #[]

def hasBurn (name : String) (i : Nat) : Bool :=
  (burns name).any fun d => d ≥ 10 * i.toFloat && d < 10 * (i.toFloat + 1)

/-- Burn-free segments in the last 100 days of cruise, split into two alternating folds.
InSight's early cruise is not described by one constant sunlight term. -/
def fold (name : String) (n parity : Nat) : Array Nat :=
  let late := (Array.range n).filter fun i => i + 10 ≥ n && !hasBurn name i
  (Array.range late.size).filterMap fun k => if k % 2 == parity then late[k]? else none

structure FlightFit where
  name : String
  /-- sunlight acceleration at 1 AU inferred from the median segment, km/s² -/
  srp : Float
  before : Array Float
  after : Array Float
  /-- misses on segments not used for the fit that predicted them (two-fold cross-validation) -/
  heldOut : Array Float
deriving Inhabited

def fitFlight (gm : Array Float) (f : Flight) : FlightFit :=
  let m0 := coast gm f 0
  let unit := 1e-10
  let m1 := coast gm f unit
  let n := m0.size
  -- response of each segment to `unit`, projected on the miss
  let fit (seg : Array Nat) := median <| seg.map fun i =>
    let resp := m0[i]! - m1[i]!
    unit * m0[i]!.dot resp / resp.dot resp
  let (f0, f1) := (fold f.name n 0, fold f.name n 1)
  let test (a : Float) (seg : Array Nat) := let c := coast gm f a; seg.map fun i => c[i]!.norm
  let a := fit (f0 ++ f1)
  { name := f.name, srp := a, before := m0.map (·.norm), after := (coast gm f a).map (·.norm),
    heldOut := test (fit f0) f1 ++ test (fit f1) f0 }

def spacecraft (gm : Array Float) : IO (Array Check) := do
  let fl ← flights
  let fits := (fl.map fun f => Task.spawn fun _ => fitFlight gm f).map (·.get)
  let mut rows := #[]
  for f in fits, k in [0:3] do
    for i in [0:f.before.size] do
      rows := rows.push #[k.toFloat, 10 * i.toFloat, f.before[i]!, f.after[i]!, if hasBurn f.name i then 1 else 0]
  writeCsv "results/orbit_flights.csv" "mission,day,miss_gravity_km,miss_with_srp_km,reported_burn" rows
  IO.FS.writeFile "results/orbit_flights_srp.csv" <| "mission,srp_1au_m_s2\n" ++
    String.join (fits.toList.map fun f => s!"{f.name},{fmt (f.srp * 1000) 4}\n")
  -- Lambert between two flown positions 60 days apart (days 100 and 160), heliocentric, two-body
  let mut lam := 0.0
  for f in fl do
    let bodiesAt (d : Float) := advance { gm, gr := true } (day / 4) (d * day) f.init
    let s1 := (bodiesAt 100)[0]!
    let s2 := (bodiesAt 160)[0]!
    let some (v, _) := lambert muSun (f.craft[10]!.r - s1.r) (f.craft[16]!.r - s2.r) (60 * day)
      | throw <| .userError "Lambert failed on flown arc"
    lam := max lam (v - (f.craft[10]!.v - s1.v)).norm
  let mb := fits.map fun f =>
    median ((fold f.name f.before.size 0 ++ fold f.name f.before.size 1).map (f.before[·]!))
  let ma := fits.map fun f => median f.heldOut
  -- blind burn detection: does "miss > 20 km" pick exactly the segments containing reported burns?
  let wrong := #[fits[0]!, fits[2]!].foldl (init := 0) fun c f =>
    (Array.range f.after.size).foldl (init := c) fun c i =>
      if (f.after[i]! > 20) == hasBurn f.name i then c else c + 1
  let cs := (Array.range 3).flatMap fun i =>
    #[checkBelow s!"O6{["a","c","e"][i]!}" s!"{fits[i]!.name}: median 10-day miss, gravity only (km)" mb[i]! 100,
      checkBelow s!"O6{["b","d","f"][i]!}" s!"{fits[i]!.name}: median held-out miss with fitted sunlight pressure (km)" ma[i]! 5]
  return cs.push (checkBelow "O6g" "Lambert vs flown velocity, 60-day arcs, worst of 3 (km/s)" lam 0.02)
    |>.push (checkBelow "O6h" "burn detection, Curiosity + Perseverance: misclassified segments of 39" wrong.toFloat 0)
    -- 4.56 µN/m² × 1.3 (reflection) × 15.9 m² / 3893 kg for Curiosity's 4.5 m wide cruise stage
    |>.push (checkNear "O6i" "Curiosity: inferred sunlight acceleration (1e-8 m/s²) vs size and mass" (fits[0]!.srp * 1e11) 2.4 1)

end Solar.Exp.Orbit
