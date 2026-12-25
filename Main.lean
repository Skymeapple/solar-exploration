import Solar.Exp.Engine
import Solar.Exp.GasDyn
import Solar.Exp.Orbit
import Solar.Exp.Mission
open Solar

def report (name : String) (cs : Array Check) : IO Unit := do
  IO.println s!"\n{name}"
  for c in cs do
    let id := c.id ++ String.ofList (List.replicate (4 - c.id.length) ' ')
    IO.println s!"  {if c.ok then "pass" else "FAIL"}  {id} {c.what}: {fmt c.value}   [{c.criterion}]"

/-- Print how long an action took, to stderr. -/
def timed (name : String) (act : IO α) : IO α := do
  let t ← IO.monoMsNow
  let r ← act
  IO.eprintln s!"[{name}: {(← IO.monoMsNow) - t} ms]"
  return r

def orbitAndMission : IO (Array Check × Array Check) := do
  let truth ← Exp.Orbit.horizons
  let gm ← Exp.Orbit.bodies.mapM Exp.Orbit.gmOf
  let gr := Task.spawn fun _ => Exp.Orbit.simulate true 24 truth[0]! gm
  let nw := Task.spawn fun _ => Exp.Orbit.simulate false 24 truth[0]! gm
  let fine := Task.spawn fun _ => Exp.Orbit.simulate true 48 truth[0]! gm
  let pg := Task.spawn fun _ => Exp.Orbit.perihelion true
  let pn := Task.spawn fun _ => Exp.Orbit.perihelion false
  let ints ← timed "integrators" Exp.Orbit.integrators
  let craft ← timed "spacecraft" <| Exp.Orbit.spacecraft gm
  let per := #[
    checkNear "O4a" "Mercury perihelion advance from relativity (arcsec/century)" pg.get 42.98 0.05,
    checkBelow "O4b" "control: same orbit, Newtonian gravity (arcsec/century)" pn.get 0.05]
  let sol ← timed "solar system" <| Exp.Orbit.solarSystem truth gr.get nw.get fine.get gm
  let mis ← timed "mission" <| Exp.Mission.suite gr.get
  return (ints ++ per ++ sol ++ craft, mis)

def usage : String := "usage: solar [engine|gas|orbit|all]   (run from the repository root)"

def main (args : List String) : IO UInt32 := do
  let which := args.headD "all"
  unless ["engine", "gas", "orbit", "all"].contains which && args.length ≤ 1 do
    IO.eprintln usage
    return 2
  IO.FS.createDirAll "results"
  let want (s : String) := which == s || which == "all"
  let e ← IO.asTask <| if want "engine" then timed "engine" Exp.Engine.suite else pure #[]
  let g ← IO.asTask <| if want "gas" then timed "gas" Exp.GasDyn.suite else pure #[]
  let (o, m) ← if want "orbit" then orbitAndMission else pure (#[], #[])
  let groups := #[("Engine thermochemistry", ← IO.ofExcept e.get), ("Gas dynamics", ← IO.ofExcept g.get),
    ("Orbital mechanics", o), ("Mission", m)].filter (!·.2.isEmpty)
  for (n, cs) in groups do report n cs
  let all := groups.flatMap (·.2)
  let bad := all.filter (!·.ok)
  if which == "all" then
    IO.FS.writeFile "results/verification.csv" <| "id,ok,value,criterion,description\n" ++
      String.join (all.toList.map fun c => s!"{c.id},{c.ok},{fmt c.value 5},{c.criterion},\"{c.what}\"\n")
  IO.println s!"\n{all.size - bad.size} of {all.size} checks passed"
  return if bad.isEmpty then 0 else 1
