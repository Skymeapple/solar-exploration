import Solar.Engine
/-! Experiments on the engine model. -/
namespace Solar.Exp.Engine
open Solar.Engine

def get (e : Except String α) : IO α := IO.ofExcept e
def pAtm : Float := 101325.0
/-- nozzle ratio of the sea-level engine, FAA/plume-report figure -/
def epsSL : Float := 34.34

/-- Equilibrium sound speed from its definition `a² = (∂p/∂ρ)_s`, by central difference. -/
def soundSpeedFD (b : Array Float) (g : Gas) : Except String Float := do
  let d := 1e-4
  let u ← equilibrate b (g.p * (1 + d)) (.entropy g.s) (some g)
  let l ← equilibrate b (g.p * (1 - d)) (.entropy g.s) (some g)
  return ((u.p - l.p) / (u.rho - l.rho)).sqrt

def cantera : IO (Array Check) := do
  let rows ← readCsv "data/ref/cantera_rocket.csv"
  let mut e := (0.0, 0.0, 0.0, 0.0)
  let mut trunc := 0.0
  let mut out := #[]
  let mut nSame := 0
  for r in rows do
    let v ← (r.extract 1 r.size).mapM num
    let q ← get <| rocket { of := v[1]! } v[2]! v[3]! (v[0]! == 1)
    if r[0]! == "same" then
      nSame := nSame + 1
      e := (max e.1 (relErr q.chamber.T v[4]!), max e.2.1 (relErr q.cstar v[6]!),
            max e.2.2.1 (relErr q.exit.p v[7]!), max e.2.2.2 (relErr q.ispVac v[9]!))
      out := out.push #[v[0]!, v[1]!, v[2]!, v[3]!, q.chamber.T, v[4]!, q.cstar, v[6]!, q.ispVac, v[9]!]
    else trunc := max trunc (q.ispVac - v[9]!).abs
  writeCsv "results/engine_vs_cantera.csv"
    "frozen,of,pc,eps,Tc,Tc_cantera,cstar,cstar_cantera,ispvac,ispvac_cantera" out 10
  return #[checkBelow "E1a" s!"chamber temperature vs Cantera, worst of {nSame} cases (rel.)" e.1 1e-6,
    checkBelow "E1b" "characteristic velocity vs Cantera (rel.)" e.2.1 1e-6,
    checkBelow "E1c" "nozzle exit pressure vs Cantera (rel.)" e.2.2.1 1e-6,
    checkBelow "E1d" "vacuum Isp vs Cantera (rel.)" e.2.2.2 1e-6,
    checkBelow "E1e" "Isp error from using 14 species, not 111 (s)" trunc 0.05]

def laws : IO (Array Check) := do
  let q : Propellant := { of := 3.6 }
  let (b, h0) := q.mix
  let r ← get <| rocket q 30e6 epsSL
  let mut el := 0.0
  for g in #[r.chamber, r.throat, r.exit] do
    for x in elements g.n, y in b do el := max el (relErr x y)
  let en := ((r.exit.h + r.uExit * r.uExit / 2 - h0) / (r.uExit * r.uExit / 2)).abs
  let a ← get <| soundSpeedFD b r.throat
  -- law of mass action for H2O + CO <-> H2 + CO2 and 2 OH <-> H2O + O
  let g := r.chamber
  let gib (nm : String) : Float :=
    match speciesTable.find? (·.name == nm) with
    | some s => let (_, h, s') := thermo s g.T; h - s' + (g.x nm).log + (g.p / pRef).log
    | none => 0.0 / 0.0
  let act := max (gib "H2O" + gib "CO" - gib "H2" - gib "CO2").abs (2 * gib "OH" - gib "H2O" - gib "O").abs
  -- standard cp from the JANAF tables at 1000 K, J/(mol K)
  let janaf := [("H2O", 41.268), ("CO2", 54.308), ("CO", 33.183), ("H2", 30.205), ("O2", 34.870)]
  let mut cpErr := 0.0
  for (nm, cp) in janaf do
    let some s := speciesTable.find? (·.name == nm) | throw <| .userError nm
    cpErr := max cpErr (relErr ((thermo s 1000).1 * R / 1000) cp)
  return #[checkBelow "E2a" "element conservation, chamber/throat/exit (rel.)" el 1e-9,
    checkBelow "E2b" "energy: h + u²/2 constant through nozzle (rel.)" en 1e-9,
    checkBelow "E2c" "entropy: exit minus chamber (rel.)" (relErr r.exit.s r.chamber.s) 1e-9,
    checkBelow "E2d" "law of mass action residual, two reactions (RT)" act 1e-8,
    checkNear "E2e" "Mach at maximum-flux point, a² = (∂p/∂ρ)ₛ" (r.uThroat / a) 1 1e-4,
    checkBelow "E2f" "cp(1000 K) of 5 gases vs JANAF tables (rel.)" cpErr 5e-3]

/-- Mixture-ratio and expansion-ratio sweeps, and comparison with published Raptor figures. -/
def design : IO (Array Check) := do
  let mut rows := #[]
  for i in [0:26] do
    let of := 2.5 + 0.1 * i.toFloat
    let s ← get <| rocket { of } 30e6 epsSL
    let f ← get <| rocket { of } 30e6 epsSL true
    rows := rows.push #[of, s.chamber.T, s.cstar, s.ispVac, f.ispVac, s.isp pAtm]
  writeCsv "results/engine_mixture.csv" "of,Tc,cstar,isp_vac_eq,isp_vac_frozen,isp_sl_eq" rows
  rows := #[]
  for i in [0:29] do
    let eps := 10 * Float.pow 20 (i.toFloat / 28)
    let s ← get <| rocket { of := 3.6 } 30e6 eps
    let f ← get <| rocket { of := 3.6 } 30e6 eps true
    rows := rows.push #[eps, s.ispVac, f.ispVac, s.isp pAtm, s.exit.p, s.exit.T]
  writeCsv "results/engine_expansion.csv" "eps,isp_vac_eq,isp_vac_frozen,isp_sl_eq,p_exit,T_exit" rows
  -- published figures against the thermodynamic ceiling
  let r1 ← get <| rocket { of := 3.6 } 25.3e6 epsSL
  let r2 ← get <| rocket { of := 3.6 } 30e6 epsSL
  rows := #[]
  for (pc, q, thrustSL) in [(25.3e6, r1, 1.814e6), (30e6, r2, 2.256e6), (35e6, ← get (rocket { of := 3.6 } 35e6 epsSL), 2.452e6)] do
    -- throat size that yields the published thrust at 95 % of ideal vacuum Isp
    let isp := 0.95 * q.ispVac - pAtm * epsSL / q.flux / g0
    let mdot := thrustSL / (isp * g0)
    let at_ := mdot / q.flux
    rows := rows.push #[pc, q.ispVac, q.isp pAtm, isp, mdot, 2 * (at_ / 3.141592653589793).sqrt,
      2 * (at_ * epsSL / 3.141592653589793).sqrt]
  writeCsv "results/engine_sizing.csv" "pc,isp_vac_ideal,isp_sl_ideal,isp_sl_95pct,mdot,d_throat,d_exit" rows 6
  return #[checkNear "E3a" "quoted 350 s Isp ÷ ideal vacuum Isp (253 bar)" (350 / r1.ispVac) 0.95 0.04,
    checkAbove "E3b" "quoted 350 s minus ideal sea-level Isp at 253 bar (s): not a sea-level value" (350 - r1.isp pAtm) 0,
    checkAbove "E3c" "quoted 347 s minus ideal sea-level Isp at 300 bar (s): not a sea-level value" (347 - r2.isp pAtm) 0]

def suite : IO (Array Check) := return (← cantera) ++ (← laws) ++ (← design)
end Solar.Exp.Engine
