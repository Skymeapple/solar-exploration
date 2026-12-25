import IChing
open IChing

def glyph (h : Hexagram) : Char := Char.ofNat (0x4DC0 + h.number - 1)
def IChing.Trigram.glyph (t : Trigram) : Char := Char.ofNat (0x2630 + t.fuxi - 1)

def trigramName (t : Trigram) : String :=
  #["乾 Heaven", "兌 Lake", "離 Fire", "震 Thunder", "巽 Wind", "坎 Water", "艮 Mountain", "坤 Earth"][t.fuxi - 1]!

def title (h : Hexagram) : String :=
  let (zh, py, en) := names[h.number - 1]!
  s!"{h.number}. {glyph h} {zh} {py} · {en}"

def pad (s : String) (n : Nat) : String := s ++ String.ofList (List.replicate (n - s.length) ' ')

/-- Draw the six lines, top line first, marking the moving ones. -/
def draw (h : Hexagram) (moving : List (Fin 6) := []) : String :=
  String.join <| Hexagram.positions.reverse.map fun i =>
    let bar := if h.line i = .yang then "━━━━━━━" else "━━━ ━━━"
    let mark := if moving.contains i then (if h.line i = .yang then "  ○" else "  ×") else ""
    s!"  {i.val + 1}  {bar}{mark}\n"

def describe (h : Hexagram) : String :=
  s!"{title h}\n{draw h}" ++
  s!"  above  {h.upper.glyph} {trigramName h.upper}\n  below  {h.lower.glyph} {trigramName h.lower}\n" ++
  s!"  pair (覆/變)     {title h.partner}\n" ++
  s!"  inverse (綜)     {title h.invert}\n" ++
  s!"  complement (錯)  {title h.complement}\n" ++
  s!"  nuclear (互)     {title h.nuclear}\n"

def table : String :=
  String.join <| (List.finRange 64).map fun n =>
    let h := kingWen n
    let (zh, py, en) := names[n.val]!
    s!"{pad (toString (n.val + 1)) 3}{glyph h} {h.upper.glyph}/{h.lower.glyph}  {pad zh 3}{pad py 11}{en}\n"

/-- Cast one line with 49 stalks: three random divisions. -/
def castLine : IO Cast := do
  let l₁ ← IO.rand 1 47
  let n₁ := 49 - setAside 49 l₁
  let l₂ ← IO.rand 1 (n₁ - 2)
  let n₂ := n₁ - setAside n₁ l₂
  let l₃ ← IO.rand 1 (n₂ - 2)
  match Cast.ofValue? (yarrow l₁ l₂ l₃) with
  | some c => return c
  | none => throw <| IO.userError "unreachable: see IChing.yarrow_value"

def castReading (seed : Option Nat) : IO Unit := do
  let seed ← match seed with
    | some s => pure s
    | none => IO.monoNanosNow
  IO.setRandSeed seed
  let r : Reading := ⟨← castLine, ← castLine, ← castLine, ← castLine, ← castLine, ← castLine⟩
  let values := Hexagram.positions.map fun i => (r.cast i).value
  IO.println s!"yarrow stalks, seed {seed}; lines from the bottom: {values}\n"
  IO.println s!"{title r.primary}\n{draw r.primary r.moving}"
  if r.moving.isEmpty then
    IO.println "No moving lines: read the judgment of this hexagram."
  else
    IO.println s!"Moving lines {r.moving.map (·.val + 1)} (○ old yang, × old yin) change it into\n"
    IO.println s!"{title r.resulting}\n{draw r.resulting}"
  IO.println s!"nuclear (互): {title r.primary.nuclear}"

def usage : String :=
  "usage: iching [table | show N | cast [SEED]]\n" ++
  "  table      the 64 hexagrams in King Wen order (default)\n" ++
  "  show N     hexagram N (1-64) and its relatives\n" ++
  "  cast SEED  consult the oracle with yarrow stalks; SEED makes it repeatable"

def main (args : List String) : IO UInt32 := do
  match args with
  | [] | ["table"] => IO.print table; return 0
  | ["show", n] =>
    match n.toNat?.bind Hexagram.ofNumber? with
    | some h => IO.print (describe h); return 0
    | none => IO.eprintln usage; return 2
  | ["cast"] => castReading none; return 0
  | ["cast", s] =>
    match s.toNat? with
    | some s => castReading (some s); return 0
    | none => IO.eprintln usage; return 2
  | _ => IO.eprintln usage; return 2
