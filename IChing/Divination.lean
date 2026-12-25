import IChing.Structure
/-!
# Consulting the oracle

The yarrow-stalk procedure of the 繫辭傳 (大衍之數五十，其用四十有九) and the three-coin
method, with proofs of what they can produce and how often.
-/
namespace IChing

/-- The four kinds of line a cast can give. Old lines are about to change. -/
inductive Cast
  | oldYin     -- 6 老陰
  | youngYang  -- 7 少陽
  | youngYin   -- 8 少陰
  | oldYang    -- 9 老陽
  deriving DecidableEq, Repr, Inhabited

namespace Cast

instance : Enum Cast := ⟨[oldYin, youngYang, youngYin, oldYang], fun a => by cases a <;> decide⟩

/-- The ritual number of the line. -/
def value : Cast → Nat
  | oldYin => 6 | youngYang => 7 | youngYin => 8 | oldYang => 9

def ofValue? : Nat → Option Cast
  | 6 => some oldYin | 7 => some youngYang | 8 => some youngYin | 9 => some oldYang | _ => none

/-- The line as it stands now: odd is yang, even is yin. -/
def line : Cast → Line
  | oldYin | youngYin => .yin
  | youngYang | oldYang => .yang

/-- Whether the line is changing. -/
def moving : Cast → Bool
  | oldYin | oldYang => true
  | _ => false

/-- The line after any change has happened. -/
def after (c : Cast) : Line := if c.moving then c.line.flip else c.line

theorem ofValue_value : ∀ c : Cast, ofValue? c.value = some c := by decide

end Cast

/-! ## The yarrow stalks -/

/-- Counting a pile off by fours leaves 1, 2, 3 or 4 stalks (a full last group counts as 4). -/
def rem4 (n : Nat) : Nat := if n % 4 = 0 then 4 else n % 4

/-- One change (一變). `n` stalks are divided at random, `l` to the left; one stalk is taken
from the right pile and hung between the fingers; both piles are counted off by fours and
the remainders join it. The result is the number of stalks set aside. -/
def setAside (n l : Nat) : Nat := 1 + rem4 l + rem4 (n - 1 - l)

/-- A division is admissible if it leaves at least one stalk on the left and, once one is
taken, at least one on the right. -/
def Admissible (n l : Nat) : Prop := 1 ≤ l ∧ l + 2 ≤ n

/-- From a number of stalks one more than a multiple of four, a change removes 5 or 9. -/
theorem setAside_first (n l : Nat) (hn : n % 4 = 1) (h : Admissible n l) :
    setAside n l = 5 ∨ setAside n l = 9 := by
  obtain ⟨h1, h2⟩ := h
  unfold setAside rem4
  split <;> split <;> omega

/-- From a multiple of four, a change removes 4 or 8. -/
theorem setAside_later (n l : Nat) (hn : n % 4 = 0) (h : Admissible n l) :
    setAside n l = 4 ∨ setAside n l = 8 := by
  obtain ⟨h1, h2⟩ := h
  unfold setAside rem4
  split <;> split <;> omega

/-- Three changes make a line (三變而成爻). Starting from 49 stalks, with left piles
`l₁ l₂ l₃`, the stalks remaining are counted in fours. -/
def yarrow (l₁ l₂ l₃ : Nat) : Nat :=
  let n₁ := 49 - setAside 49 l₁
  let n₂ := n₁ - setAside n₁ l₂
  let n₃ := n₂ - setAside n₂ l₃
  n₃ / 4

/-- However the stalks are divided, the outcome is 6, 7, 8 or 9. -/
theorem yarrow_value (l₁ l₂ l₃ : Nat)
    (h₁ : Admissible 49 l₁)
    (h₂ : Admissible (49 - setAside 49 l₁) l₂)
    (h₃ : Admissible (49 - setAside 49 l₁ - setAside (49 - setAside 49 l₁) l₂) l₃) :
    yarrow l₁ l₂ l₃ ∈ [6, 7, 8, 9] := by
  simp only [yarrow, List.mem_cons, List.mem_nil_iff, or_false]
  have a := setAside_first 49 l₁ (by decide) h₁
  generalize setAside 49 l₁ = s₁ at *
  have b := setAside_later (49 - s₁) l₂ (by omega) h₂
  generalize setAside (49 - s₁) l₂ = s₂ at *
  have c := setAside_later (49 - s₁ - s₂) l₃ (by omega) h₃
  generalize setAside (49 - s₁ - s₂) l₃ = s₃ at *
  omega

/-- Only the left pile's remainder matters: moving four stalks across changes nothing. -/
theorem setAside_shift (n l : Nat) (h : l + 6 ≤ n) : setAside n (l + 4) = setAside n l := by
  unfold setAside rem4
  split <;> split <;> split <;> split <;> omega

/-- The usual idealisation: each division is equally likely to leave the left pile in each
of the four classes mod 4. One representative division per class. -/
def yarrowClass (r₁ r₂ r₃ : Fin 4) : Nat := yarrow (r₁.val + 4) (r₂.val + 4) (r₃.val + 4)

/-- How many of the 4 × 4 × 4 = 64 equally likely classes give the value `v`. -/
def yarrowWays (v : Nat) : Nat :=
  ((List.finRange 4).flatMap fun a => (List.finRange 4).flatMap fun b =>
    (List.finRange 4).filter fun c => yarrowClass a b c = v).length

/-- The yarrow odds: 6 : 7 : 8 : 9 = 1 : 5 : 7 : 3 (in sixteenths).
A yang line is three times as likely to be changing as a yin line. -/
theorem yarrow_odds : [6, 7, 8, 9].map yarrowWays = [4, 20, 28, 12] := by decide +kernel

/-- Yin and yang are nevertheless equally likely: 4 + 28 = 20 + 12. -/
theorem yarrow_balanced : yarrowWays 6 + yarrowWays 8 = yarrowWays 7 + yarrowWays 9 := by
  decide +kernel

/-! ## Three coins -/

/-- Heads counts 3 and tails 2; the three are added. -/
def coins (a b c : Bool) : Nat :=
  let v (x : Bool) := if x then 3 else 2
  v a + v b + v c

def coinWays (v : Nat) : Nat :=
  ([true, false].flatMap fun a => [true, false].flatMap fun b =>
    [true, false].filter fun c => coins a b c = v).length

theorem coins_value : ∀ a b c : Bool, coins a b c ∈ [6, 7, 8, 9] := by decide

/-- The coin odds: 6 : 7 : 8 : 9 = 1 : 3 : 3 : 1 (in eighths). The coins are symmetric
between yin and yang, where the stalks are not. -/
theorem coin_odds : [6, 7, 8, 9].map coinWays = [1, 3, 3, 1] := by decide

/-! ## A reading -/

/-- The outcome of a consultation: six casts, bottom line first. -/
structure Reading where
  c1 : Cast
  c2 : Cast
  c3 : Cast
  c4 : Cast
  c5 : Cast
  c6 : Cast
  deriving DecidableEq, Repr

namespace Reading

/-- A statement about all 4⁶ = 4096 readings is decided cast by cast. -/
instance (p : Reading → Prop) [DecidablePred p] : Decidable (∀ r, p r) :=
  decidable_of_iff (∀ a b c d e f, p ⟨a, b, c, d, e, f⟩)
    ⟨fun h ⟨a, b, c, d, e, f⟩ => h a b c d e f, fun h _ _ _ _ _ _ => h _⟩

/-- The cast at position `i`. -/
def cast (r : Reading) (i : Fin 6) : Cast :=
  match i.val with
  | 0 => r.c1 | 1 => r.c2 | 2 => r.c3 | 3 => r.c4 | 4 => r.c5 | _ => r.c6

/-- 本卦: the hexagram as cast. -/
def primary (r : Reading) : Hexagram :=
  .ofLines r.c1.line r.c2.line r.c3.line r.c4.line r.c5.line r.c6.line

/-- 之卦: the hexagram it is changing into. -/
def resulting (r : Reading) : Hexagram :=
  .ofLines r.c1.after r.c2.after r.c3.after r.c4.after r.c5.after r.c6.after

/-- The changing lines (0 is the bottom line). -/
def moving (r : Reading) : List (Fin 6) := Hexagram.positions.filter fun i => (r.cast i).moving

/-- The resulting hexagram is the primary one with the moving lines changed. -/
theorem resulting_eq : ∀ r : Reading, r.resulting = r.primary.changeAll r.moving := by
  decide +kernel

/-- The moving lines are exactly where the two hexagrams differ. -/
theorem diff_eq_moving : ∀ r : Reading, Hexagram.diff r.primary r.resulting = r.moving := by
  decide +kernel

/-- With no moving lines the hexagram stands still, and only then. -/
theorem resulting_eq_primary : ∀ r : Reading, r.resulting = r.primary ↔ r.moving = [] := by
  decide +kernel

/-- The cast that shows line `x` now and line `y` afterwards. -/
def castOf : Line → Line → Cast
  | .yin, .yin => .youngYin
  | .yin, .yang => .oldYin
  | .yang, .yang => .youngYang
  | .yang, .yin => .oldYang

/-- The reading in which `h` changes into `g`. -/
def between (h g : Hexagram) : Reading :=
  let c (i : Fin 6) := castOf (h.line i) (g.line i)
  ⟨c ⟨0, by decide⟩, c ⟨1, by decide⟩, c ⟨2, by decide⟩, c ⟨3, by decide⟩, c ⟨4, by decide⟩, c ⟨5, by decide⟩⟩

/-- Every pair of hexagrams (primary, resulting) can be cast: all 64 × 64 occur. -/
theorem between_spec : ∀ h g : Hexagram,
    (between h g).primary = h ∧ (between h g).resulting = g := by decide +kernel

/-- And each in only one way: a reading is determined by its two hexagrams. So readings
correspond one to one with ordered pairs of hexagrams, 4⁶ = 64². -/
theorem between_unique : ∀ r : Reading, between r.primary r.resulting = r := by decide +kernel

end Reading
end IChing
