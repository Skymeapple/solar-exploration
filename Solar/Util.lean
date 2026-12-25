/-! Small numeric and I/O helpers. -/
namespace Solar

/-- One verification result. `ok` is computed from `value`, `target`, `tol` by the constructors below. -/
structure Check where
  id : String
  what : String
  value : Float
  /-- the acceptance criterion, as text -/
  criterion : String
  ok : Bool
deriving Inhabited

/-- Format with `d` significant digits. -/
def fmt (x : Float) (d : Nat := 5) : String := Id.run do
  if x.isNaN then return "nan"
  if x.isInf then return if x > 0 then "inf" else "-inf"
  if x == 0 then return "0"
  let sgn := if x < 0 then "-" else ""
  let a := x.abs
  let mut e : Int := (Float.log10 a).floor.toInt64.toInt
  let scale (e : Int) : Float := a / Float.pow 10 (Float.ofInt (e - (d : Int) + 1))
  let mut m := (scale e).round.toUInt64.toNat
  if m ≥ 10 ^ d then
    e := e + 1; m := (scale e).round.toUInt64.toNat
  let digits := toString m
  let strip (s : String) : String :=
    if s.contains '.' then
      let t := (s.toList.reverse.dropWhile (· == '0')).dropWhile (· == '.')
      String.ofList t.reverse
    else s
  if e < -3 || e ≥ 7 then
    let body := strip (String.ofList (digits.toList.take 1) ++ "." ++ String.ofList (digits.toList.drop 1))
    return s!"{sgn}{body}e{e}"
  else if e < 0 then
    return sgn ++ strip ("0." ++ String.ofList (List.replicate (-e - 1).toNat '0') ++ digits)
  else
    let k := e.toNat + 1
    if k ≥ d then return sgn ++ digits ++ String.ofList (List.replicate (k - d) '0')
    return sgn ++ strip (String.ofList (digits.toList.take k) ++ "." ++ String.ofList (digits.toList.drop k))

/-- `|value| ≤ bound`. NaN fails. -/
def checkBelow (id what : String) (value bound : Float) : Check :=
  { id, what, value, criterion := s!"|x| ≤ {fmt bound 3}", ok := value.abs ≤ bound }

/-- `value > bound`; used by negative controls. NaN fails. -/
def checkAbove (id what : String) (value bound : Float) : Check :=
  { id, what, value, criterion := s!"x > {fmt bound 3}", ok := value > bound }

/-- `|value - target| ≤ tol`. NaN fails. -/
def checkNear (id what : String) (value target tol : Float) : Check :=
  { id, what, value, criterion := s!"{fmt target} ± {fmt tol 3}", ok := (value - target).abs ≤ tol }

def relErr (a b : Float) : Float := (a - b).abs / b.abs

/-- Parse a decimal such as `-4.58E+05`. -/
def parseFloat? (s : String) : Option Float := do
  let cs := s.trimAscii.toString.toList
  let (neg, cs) := match cs with
    | '-' :: t => (true, t)
    | '+' :: t => (false, t)
    | t => (false, t)
  let mant := cs.takeWhile fun c => c != 'e' && c != 'E'
  let ex := (cs.drop mant.length).drop 1
  let ip := mant.takeWhile (· != '.')
  let fp := (mant.drop ip.length).drop 1
  let m ← (String.ofList (ip ++ fp)).toNat?
  let e : Int ← if ex.isEmpty then some 0 else
    match ex with
    | '-' :: t => (String.ofList t).toNat?.map fun n => -(n : Int)
    | '+' :: t => (String.ofList t).toNat?.map fun n => (n : Int)
    | t => (String.ofList t).toNat?.map fun n => (n : Int)
  let e := e - fp.length
  let v := if e < 0 then Float.ofScientific m true (-e).toNat else Float.ofScientific m false e.toNat
  return if neg then -v else v

/-- Read a CSV with a header line. A malformed file is an error, never silently skipped. -/
def readCsv (path : String) : IO (Array (Array String)) := do
  let rows := (← IO.FS.lines path).filter (!·.isEmpty) |>.map fun l => (l.splitOn ",").toArray
  let some h := rows[0]? | throw <| .userError s!"{path}: empty"
  for r in rows do
    if r.size != h.size then throw <| .userError s!"{path}: ragged row {r}"
  return rows.extract 1 rows.size

def num (s : String) : IO Float :=
  match parseFloat? s with
  | some x => pure x
  | none => throw <| .userError s!"not a number: '{s}'"

def writeCsv (path header : String) (rows : Array (Array Float)) (digits : Nat := 9) : IO Unit := do
  let body := rows.map fun r => ",".intercalate (r.toList.map (fmt · digits))
  IO.FS.writeFile path ("\n".intercalate (header :: body.toList) ++ "\n")

/-- Bisection for a sign change of `f` on `[a, b]`. -/
@[specialize] def bisect (f : Float → Float) (a b : Float) (iters : Nat := 80) : Float := Id.run do
  let mut lo := a
  let mut hi := b
  let flo := f a
  for _ in [0:iters] do
    let m := 0.5 * (lo + hi)
    if (f m > 0) == (flo > 0) then lo := m else hi := m
  return 0.5 * (lo + hi)

/-- Golden-section maximiser: returns the argmax on `[a, b]`. -/
@[specialize] def argmax (f : Float → Float) (a b : Float) (iters : Nat := 45) : Float := Id.run do
  let g := 0.6180339887498949
  let mut a := a
  let mut b := b
  let mut c := b - g * (b - a)
  let mut d := a + g * (b - a)
  let mut fc := f c
  let mut fd := f d
  for _ in [0:iters] do
    if fc > fd then
      b := d; d := c; fd := fc; c := b - g * (b - a); fc := f c
    else
      a := c; c := d; fc := fd; d := a + g * (b - a); fd := f d
  return 0.5 * (a + b)

/-- Solve `A x = b` by Gaussian elimination with partial pivoting; `none` if singular. -/
def linSolve (A : Array (Array Float)) (b : Array Float) : Option (Array Float) := Id.run do
  let n := b.size
  let mut m := A.zipWith (fun r x => r.push x) b
  for k in [0:n] do
    let mut p := k
    for i in [k+1:n] do
      if (m[i]!)[k]!.abs > (m[p]!)[k]!.abs then p := i
    if !((m[p]!)[k]!.abs > 1e-300) then return none
    m := m.swapIfInBounds k p
    let rk := m[k]!
    for i in [k+1:n] do
      let ri := m[i]!
      let c := ri[k]! / rk[k]!
      m := m.set! i (ri.zipWith (fun a b => a - c * b) rk)
  let mut x := Array.replicate n 0.0
  for k' in [0:n] do
    let k := n - 1 - k'
    let r := m[k]!
    let mut s := r[n]!
    for j in [k+1:n] do s := s - r[j]! * x[j]!
    x := x.set! k (s / r[k]!)
  return some x

end Solar
