import Solar.Orbit
import Solar.Exp.Engine
/-! Earth-Mars launch windows, departure burn and payload, using the simulator's own ephemeris and engine. -/
namespace Solar.Exp.Mission
open Solar.Orbit

def g0 : Float := 9.80665
/-- radius of the 300 km parking orbit -/
def rPark : Float := 6378.137 + 300

/-- Calendar date of `d` days after 2026-01-01 (Howard Hinnant's algorithm). -/
def date (d : Nat) : String :=
  let z := d + 20454 + 719468
  let era := z / 146097
  let doe := z - era * 146097
  let yoe := (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365
  let doy := doe - (365 * yoe + yoe / 4 - yoe / 100)
  let mp := (5 * doy + 2) / 153
  let dd := doy - (153 * mp + 2) / 5 + 1
  let mm := if mp < 10 then mp + 3 else mp - 9
  let y := yoe + era * 400 + (if mm ≤ 2 then 1 else 0)
  let pad (n : Nat) := if n < 10 then s!"0{n}" else toString n
  s!"{y}-{pad mm}-{pad dd}"

structure Transfer where
  dep : Nat
  tof : Nat
  c3 : Float
  vinfArr : Float
deriving Inhabited

def transfer (earth mars : Array State) (dep tof : Nat) : Option Transfer := do
  let e := earth[dep]!
  let m := mars[dep + tof]!
  let (v1, v2) ← lambert muSun e.r m.r (tof.toFloat * day)
  let a := v1 - e.v
  return ⟨dep, tof, a.dot a, (v2 - m.v).norm⟩

/-- departure-day ranges, each containing one launch opportunity -/
def windows : Array (Nat × Nat) := #[(120, 600), (780, 1360), (1560, 2140), (2320, 2920)]
def tofs : Array Nat := (Array.range 151).map fun i => 90 + 2 * i

def scan (earth mars : Array State) (w : Nat × Nat) : Array Transfer :=
  (Array.range ((w.2 - w.1) / 2)).flatMap fun i =>
    tofs.filterMap fun t => transfer earth mars (w.1 + 2 * i) t

/-- Assumptions, collected in one place. -/
structure Vehicle where
  prop : Float := 1500e3        -- kg
  dry : Float := 100e3          -- kg
  /-- delivered ÷ ideal Isp; 0.95 is what the published 350 s implies for the sea-level engine -/
  eff : Float := 0.95
  epsVac : Float := 80          -- assumed expansion ratio of the vacuum engine
  engines : Float := 3
  thrust : Float := 2.53e6      -- N each, vacuum
  /-- Δv kept for course corrections and landing, km/s (assumed) -/
  reserve : Float := 0.75

structure Payload where
  payload : Float
  dvImp : Float
  dvFin : Float
  burn : Float

/-- Largest payload for departure energy `c3`, including the finite-burn loss. -/
def payload (v : Vehicle) (ideal c3 : Float) : Payload := Id.run do
  let ve := v.eff * ideal * g0 / 1000
  let imp := departureDv muEarth rPark c3
  let mut dv := imp
  let mut b : Burn := ⟨0, 0, 0, 0⟩
  let mut mf := 0.0
  for _ in [0:12] do
    mf := maxBurnoutMass ve v.prop (dv + v.reserve)
    b := finiteBurn muEarth rPark (mf + v.prop) (v.engines * v.thrust) ve c3 1
    dv := b.dv
  return { payload := mf - v.dry, dvImp := imp, dvFin := dv, burn := b.time }

def suite (daily : Array (Array State)) : IO (Array Check) := do
  -- heliocentric Earth and Mars from the N-body run
  let rel (i : Nat) := daily.map fun s => (⟨s[i]!.r - s[0]!.r, s[i]!.v - s[0]!.v⟩ : State)
  let earth := rel 3
  let mars := rel 5
  let scans := (windows.map fun w => Task.spawn fun _ => scan earth mars w).map (·.get)
  let ideal ← Exp.Engine.get <| (Engine.rocket { of := 3.6 } 30e6 80).map (·.ispVac)
  let v : Vehicle := {}
  -- plot grids: departures around each optimum
  let mut pork := #[]
  let mut lines := #["window,type,depart,arrive,tof_days,c3,vinf_arrival,dv_impulsive,dv_finite,burn_s,payload_t"]
  let mut best := #[]
  for sc in scans, k in [0:4] do
    if sc.isEmpty then throw <| .userError "empty launch window"
    let pick (ts : Array Transfer) := ts.foldl (fun a t => if t.c3 < a.c3 then t else a) ts[0]!
    let b := pick sc
    let fast := sc.filter (·.tof ≤ 180)
    for (nm, t) in [("minimum-energy", b), ("180-day", pick fast)] do
      let p := payload v ideal t.c3
      lines := lines.push <| ",".intercalate [toString (k + 1), nm, date t.dep, date (t.dep + t.tof), toString t.tof,
        fmt t.c3 4, fmt t.vinfArr 4, fmt p.dvImp 4, fmt p.dvFin 4, fmt p.burn 4, fmt (p.payload / 1000) 4]
    best := best.push b
    for t in sc do
      if t.c3 < 60 && t.dep % 4 == 0 then pork := pork.push #[k.toFloat, t.dep.toFloat, t.tof.toFloat, t.c3, t.vinfArr]
  IO.FS.writeFile "results/mission_windows.csv" ("\n".intercalate lines.toList ++ "\n")
  writeCsv "results/mission_porkchop.csv" "window,dep_day,tof,c3,vinf_arr" pork 5
  let mut sens := #[]
  for eff in [0.93, 0.95, 0.97, 0.99] do
    for dry in [85e3, 100e3, 120e3] do
      for c3 in [10.0, 15, 20] do
        let p := payload { v with eff, dry } ideal c3
        sens := sens.push #[eff, eff * ideal, dry / 1000, c3, p.dvFin, p.payload / 1000]
  writeCsv "results/mission_sensitivity.csv" "efficiency,isp,dry_t,c3,dv_finite,payload_t" sens 5
  -- fly each optimum with an independent integrator
  let mut miss := 0.0
  for b in best do
    let e := earth[b.dep]!
    let some (v1, _) := lambert muSun e.r mars[b.dep + b.tof]!.r (b.tof.toFloat * day) | throw <| .userError "lambert"
    let s := advance { gm := #[muSun, 0] } (day / 8) (b.tof.toFloat * day) #[⟨⟨0,0,0⟩,⟨0,0,0⟩⟩, ⟨e.r, v1⟩]
    miss := max miss (s[1]!.r - mars[b.dep + b.tof]!.r).norm
  -- finite burn tends to the impulsive limit as thrust grows, and loss ~ (burn time)²
  let ve := 3.6
  let imp := departureDv muEarth rPark 12
  let loss (f : Float) (h : Float) := (finiteBurn muEarth rPark 1.7e6 f ve 12 h).dv - imp
  let gap := (best[3]!.dep - best[0]!.dep).toFloat / 3
  -- payload accounting: burn departure propellant, then the reserve, and compare total Δv
  let p := payload v ideal best[1]!.c3
  let vev := v.eff * ideal * g0 / 1000
  let book := idealDeltaV vev (p.payload + v.dry + v.prop) (p.payload + v.dry) - p.dvFin - v.reserve
  return #[
    checkBelow "M4" "payload closes the Δv budget through the rocket equation (km/s)" book 1e-6,
    checkBelow "M1" "optimal transfers re-flown by integration: worst miss at Mars (km)" miss 10,
    checkNear "M2" "mean spacing of optimal windows vs synodic period (days)" gap 779.9 30,
    checkBelow "M3a" "burn at 1000× thrust: Δv minus impulsive (km/s)" (loss 7.59e9 0.001) 1e-5,
    checkNear "M3b" "burn loss scales as thrust^-2: observed exponent" ((loss 1.5e8 0.02 / loss 3e8 0.01).log2) 2 0.05,
    checkAbove "M3c" "burn loss at real thrust is positive (km/s)" (loss 7.59e6 0.5) 0]
end Solar.Exp.Mission
