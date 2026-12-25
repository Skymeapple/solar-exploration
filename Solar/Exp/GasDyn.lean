import Solar.GasDyn
/-! Experiments on the compressible-flow solver. -/
namespace Solar.Exp.GasDyn
open Solar.GasDyn

def γa : Float := 1.4
def pi : Float := 3.141592653589793

def sod (n : Nat) (second : Bool) : Grid × Array Prim × Float := Id.run do
  let g := uniform n 1 γa .outflow second
  let l : Prim := ⟨1, 0, 1⟩
  let r : Prim := ⟨0.125, 0, 0.1⟩
  let w0 := (Array.range n).map fun i => if g.x i < 0.5 then l else r
  let w := (run g 0.2 w0).map (toPrim γa)
  let ex := exactRiemann γa l r
  let err := n.fold (fun i _ e => e + (w[i]!.rho - (ex ((g.x i - 0.5) / 0.2)).rho).abs * g.dx) 0
  return (g, w, err)

/-- Smooth density wave carried once round a periodic domain. -/
def wave (n : Nat) : Float × Float := Id.run do
  let g := uniform n 1 γa .periodic
  -- cell averages of 1 + 0.2 sin(2πx)
  let avg (i : Nat) := 1 + 0.2 * ((2 * pi * i.toFloat * g.dx).cos - (2 * pi * (i.toFloat + 1) * g.dx).cos) / (2 * pi * g.dx)
  let w0 := (Array.range n).map fun i => (⟨avg i, 1, 1⟩ : Prim)
  let u := run g 1 w0
  let err := n.fold (fun i _ e => e + (u[i]!.m - avg i).abs * g.dx) 0
  let tot (f : Cons → Float) (u : Array Cons) := u.foldl (fun s c => s + f c) 0
  let u0 := w0.map (toCons γa)
  let drift := max (relErr (tot (·.m) u) (tot (·.m) u0)) (max (relErr (tot (·.q) u) (tot (·.q) u0)) (relErr (tot (·.e) u) (tot (·.e) u0)))
  return (err, drift)

/-- Throat at x = 1.5 in a duct of length 3, `A = 1 + 2.2 (x - 1.5)²`. -/
def ductArea (x : Float) : Float := 1 + 2.2 * (x - 1.5) * (x - 1.5)

/-- A fully supersonic exit is a steady state for any low enough back pressure, so to obtain the
shocked solution the diverging part must start subsonic. -/
def nozzle (n : Nat) (pb : Float) (tEnd : Float) (startSubsonic := false) : Grid × Array Prim :=
  let dx := 3 / n.toFloat
  let g : Grid := { n, dx, area := (Array.range (n + 1)).map fun i => ductArea (i.toFloat * dx),
                    γ := γa, bc := .nozzle 1 1 pb }
  let w0 := (Array.range n).map fun i =>
    let x := g.x i
    let M := if startSubsonic && x > 2 then 0.3 else max 0.1 (min 2 (0.1 + 0.6 * x))
    let p := pRatio γa M
    let rho := p.pow (1 / γa)
    (⟨rho, M * (γa * p / rho).sqrt, p⟩ : Prim)
  (g, (run g tEnd w0).map (toPrim γa))

def mach (w : Prim) : Float := w.u / soundSpeed γa w

def nozzleErr (g : Grid) (w : Array Prim) : Float :=
  g.n.fold (fun i _ e =>
    let x := g.x i
    e + (mach w[i]! - machOfArea γa (ductArea x) (x > 1.5)).abs / g.n.toFloat) 0

def suite : IO (Array Check) := do
  -- independent runs go to separate threads
  let s := [100, 200, 400].map fun n => Task.spawn fun _ => sod n true
  let s1 := Task.spawn fun _ => sod 400 false
  let wv := [32, 64, 128].map fun n => Task.spawn fun _ => wave n
  let nz := [50, 100].map fun n => Task.spawn fun _ => nozzle n 0.0 40
  let aS := 1.8
  let pb := exitPressureWithShock γa aS (ductArea 3)
  let sh := Task.spawn fun _ => nozzle 200 pb 60 true
  let s := s.map (·.get)
  let wv := wv.map (·.get)
  let nz := nz.map (·.get)
  let (g, w, _) := s[2]!
  let ex := exactRiemann γa ⟨1, 0, 1⟩ ⟨0.125, 0, 0.1⟩
  let (_, w1, e1) := s1.get
  writeCsv "results/gas_sod.csv" "x,rho,u,p,rho_first_order,rho_exact,u_exact,p_exact" <|
    (Array.range g.n).map fun i =>
      let e := ex ((g.x i - 0.5) / 0.2)
      #[g.x i, w[i]!.rho, w[i]!.u, w[i]!.p, w1[i]!.rho, e.rho, e.u, e.p]
  let (gs, ws) := sh.get
  let (gn, wn) := nz[1]!
  let xsExact := 1.5 + ((aS - 1) / 2.2).sqrt
  writeCsv "results/gas_nozzle.csv" "x,area,mach_exact,mach_shock,p_shock" <|
    (Array.range gs.n).map fun i =>
      let x := gs.x i
      #[x, ductArea x, machOfArea γa (ductArea x) (x > 1.5), mach ws[i]!, ws[i]!.p]
  -- captured shock: the last sonic crossing, linearly interpolated
  let xs := gs.n.fold (fun i _ acc =>
    if i > 0 && mach ws[i-1]! ≥ 1 && mach ws[i]! < 1 then
      gs.x (i-1) + gs.dx * (mach ws[i-1]! - 1) / (mach ws[i-1]! - mach ws[i]!) else acc) (0.0/0.0)
  -- the scheme conserves the flux through faces, so that is where mass flow is measured
  let mdots := (faceFluxes gn wn).mapIdx fun i c => c.m * gn.area[i]!
  let mdotExact := γa.sqrt * Float.pow (2 / (γa + 1)) ((γa + 1) / (2 * (γa - 1)))
  let mdErr := mdots.foldl (fun e m => max e (relErr m mdotExact)) 0
  let mdSpread := mdots.foldl (fun e m => max e (relErr m mdots[0]!)) 0
  let exact := ex 0
  writeCsv "results/gas_convergence.csv" "n_sod,err_sod,n_wave,err_wave" <|
    ([100.0, 200, 400].zip (s.map (·.2.2)) |>.zip ([32.0, 64, 128].zip (wv.map (·.1)))).toArray.map
      fun ((a, b), (c, d)) => #[a, b, c, d]
  let order (a b : Float) := (a / b).log2
  return #[
    checkNear "G1a" "exact Riemann solver: Sod star pressure (Toro, table 4.2)" exact.p 0.30313 1e-5,
    checkNear "G1b" "exact Riemann solver: Sod star velocity (Toro)" exact.u 0.92745 1e-5,
    checkBelow "G2a" "Sod tube, 400 cells: density L1 error" s[2]!.2.2 0.003,
    checkAbove "G2b" "Sod tube: observed order, 200→400 (theory ≤ 1 with shocks)" (order s[1]!.2.2 s[2]!.2.2) 0.7,
    checkAbove "G2c" "control: first-order scheme error ÷ second-order error" (e1 / s[2]!.2.2) 2,
    checkNear "G3a" "smooth wave: observed order of accuracy, 64→128" (order wv[1]!.1 wv[2]!.1) 2 0.35,
    checkBelow "G3b" "mass, momentum, energy drift after one period (rel.)" wv[2]!.2 1e-12,
    checkBelow "G4a" "choked nozzle: mean Mach error vs area-Mach law" (nozzleErr nz[1]!.1 nz[1]!.2) 0.002,
    checkAbove "G4b" "choked nozzle: observed order, 50→100" (order (nozzleErr nz[0]!.1 nz[0]!.2) (nozzleErr nz[1]!.1 nz[1]!.2)) 1.5,
    checkBelow "G4c" "choked nozzle: mass flow vs exact choked value (rel.)" mdErr 0.005,
    checkBelow "G4d" "choked nozzle: mass-flow variation along duct (rel.)" mdSpread 1e-10,
    checkNear "G5" "shock in nozzle: position vs normal-shock theory" xs xsExact gs.dx]
end Solar.Exp.GasDyn
