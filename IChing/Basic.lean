/-!
# The I Ching (易經): lines, trigrams and hexagrams

A hexagram is six lines, each broken (yin) or solid (yang), read from the bottom up.
It is stored as two trigrams, the lower (inner) and the upper (outer).

Everything here is finite, so every theorem in this library is settled by the kernel
evaluating all cases (`decide`). No axioms are used and nothing is imported.
-/
namespace IChing

/-- A type whose elements can all be listed. This is what lets `decide` settle statements
that begin "for every hexagram". -/
class Enum (α : Type) where
  all : List α
  complete : ∀ a, a ∈ all

instance {α} [Enum α] (p : α → Prop) [DecidablePred p] : Decidable (∀ a, p a) :=
  decidable_of_iff (∀ a ∈ Enum.all, p a) ⟨fun h a => h a (Enum.complete a), fun h a _ => h a⟩

instance {α} [Enum α] (p : α → Prop) [DecidablePred p] : Decidable (∃ a, p a) :=
  decidable_of_iff (∃ a ∈ Enum.all, p a) ⟨fun ⟨a, _, h⟩ => ⟨a, h⟩, fun ⟨a, h⟩ => ⟨a, Enum.complete a, h⟩⟩

/-- A line (爻): yin ⚋ is broken, yang ⚊ is solid. -/
inductive Line | yin | yang
  deriving DecidableEq, Repr, Inhabited

namespace Line

/-- The opposite line. -/
def flip : Line → Line
  | yin => yang
  | yang => yin

/-- Yang counts 1, yin counts 0. -/
def bit : Line → Nat
  | yin => 0
  | yang => 1

instance : Enum Line := ⟨[yin, yang], fun a => by cases a <;> decide⟩

end Line

/-- A trigram (卦): three lines, bottom first. -/
structure Trigram where
  bottom : Line
  middle : Line
  top : Line
  deriving DecidableEq, Repr, Inhabited

namespace Trigram
open Line

/-- ☰ 乾 Heaven -/
def qian : Trigram := ⟨yang, yang, yang⟩
/-- ☱ 兌 Lake -/
def dui : Trigram := ⟨yang, yang, yin⟩
/-- ☲ 離 Fire -/
def li : Trigram := ⟨yang, yin, yang⟩
/-- ☳ 震 Thunder -/
def zhen : Trigram := ⟨yang, yin, yin⟩
/-- ☴ 巽 Wind -/
def xun : Trigram := ⟨yin, yang, yang⟩
/-- ☵ 坎 Water -/
def kan : Trigram := ⟨yin, yang, yin⟩
/-- ☶ 艮 Mountain -/
def gen : Trigram := ⟨yin, yin, yang⟩
/-- ☷ 坤 Earth -/
def kun : Trigram := ⟨yin, yin, yin⟩

/-- The eight trigrams in Fu Xi's order, which is also the order of the Unicode block ☰…☷. -/
def all : List Trigram := [qian, dui, li, zhen, xun, kan, gen, kun]

instance : Enum Trigram :=
  ⟨all, fun ⟨a, b, c⟩ => by cases a <;> cases b <;> cases c <;> decide⟩

def lines (t : Trigram) : List Line := [t.bottom, t.middle, t.top]

/-- Every line changed to its opposite. -/
def complement (t : Trigram) : Trigram := ⟨t.bottom.flip, t.middle.flip, t.top.flip⟩

/-- Turned upside down. -/
def invert (t : Trigram) : Trigram := ⟨t.top, t.middle, t.bottom⟩

/-- Read as a binary number, yang = 1, bottom line most significant. -/
def toNat (t : Trigram) : Nat := 4 * t.bottom.bit + 2 * t.middle.bit + t.top.bit

/-- Position in Fu Xi's order: 乾1 兌2 離3 震4 巽5 坎6 艮7 坤8. -/
def fuxi (t : Trigram) : Nat := 8 - t.toNat

end Trigram

/-- A hexagram (重卦): a lower trigram (lines 1-3) under an upper trigram (lines 4-6). -/
structure Hexagram where
  lower : Trigram
  upper : Trigram
  deriving DecidableEq, Repr, Inhabited

namespace Hexagram

/-- All 64 hexagrams in Fu Xi's order, from ䷀ 乾 (all yang) down to ䷁ 坤 (all yin). -/
def all : List Hexagram := Trigram.all.flatMap fun l => Trigram.all.map fun u => ⟨l, u⟩

instance : Enum Hexagram :=
  ⟨all, fun ⟨⟨a, b, c⟩, ⟨d, e, f⟩⟩ => by
    cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases f <;> decide⟩

/-- The six lines, bottom first. -/
def lines (h : Hexagram) : List Line := h.lower.lines ++ h.upper.lines

/-- Build a hexagram from six lines given bottom first. -/
def ofLines (a b c d e f : Line) : Hexagram := ⟨⟨a, b, c⟩, ⟨d, e, f⟩⟩

/-- Build a hexagram from a list of lines, bottom first; missing lines are yin. -/
def ofList (l : List Line) : Hexagram :=
  let g (i : Nat) := l.getD i .yin
  ofLines (g 0) (g 1) (g 2) (g 3) (g 4) (g 5)

/-- 錯卦: every line changed to its opposite. -/
def complement (h : Hexagram) : Hexagram := ⟨h.lower.complement, h.upper.complement⟩

/-- 綜卦: the hexagram turned upside down. -/
def invert (h : Hexagram) : Hexagram := ⟨h.upper.invert, h.lower.invert⟩

/-- 交卦: the two trigrams exchanged. -/
def swap (h : Hexagram) : Hexagram := ⟨h.upper, h.lower⟩

/-- 互卦, the nuclear hexagram: lines 2-3-4 below lines 3-4-5. -/
def nuclear (h : Hexagram) : Hexagram :=
  ⟨⟨h.lower.middle, h.lower.top, h.upper.bottom⟩, ⟨h.lower.top, h.upper.bottom, h.upper.middle⟩⟩

/-- The six line positions; 0 is the bottom line. -/
def positions : List (Fin 6) :=
  [⟨0, by decide⟩, ⟨1, by decide⟩, ⟨2, by decide⟩, ⟨3, by decide⟩, ⟨4, by decide⟩, ⟨5, by decide⟩]

/-- The line at position `i`. -/
def line (h : Hexagram) (i : Fin 6) : Line :=
  match i.val with
  | 0 => h.lower.bottom | 1 => h.lower.middle | 2 => h.lower.top
  | 3 => h.upper.bottom | 4 => h.upper.middle | _ => h.upper.top

/-- 變卦: line `i` changed. -/
def change (i : Fin 6) (h : Hexagram) : Hexagram :=
  match i.val with
  | 0 => { h with lower.bottom := h.lower.bottom.flip }
  | 1 => { h with lower.middle := h.lower.middle.flip }
  | 2 => { h with lower.top := h.lower.top.flip }
  | 3 => { h with upper.bottom := h.upper.bottom.flip }
  | 4 => { h with upper.middle := h.upper.middle.flip }
  | _ => { h with upper.top := h.upper.top.flip }

/-- Change several lines. -/
def changeAll (is : List (Fin 6)) (h : Hexagram) : Hexagram := is.foldl (fun h i => h.change i) h

/-- The positions at which two hexagrams differ. -/
def diff (h g : Hexagram) : List (Fin 6) := positions.filter fun i => h.line i != g.line i

/-- How many lines differ. -/
def distance (h g : Hexagram) : Nat := (diff h g).length

/-- Number of yang lines. -/
def yangCount (h : Hexagram) : Nat := (h.lines.map Line.bit).sum

/-- Read as a binary number, yang = 1, bottom line most significant (Shao Yong's order,
the one Leibniz recognised as binary counting). -/
def toNat (h : Hexagram) : Nat := 8 * h.lower.toNat + h.upper.toNat

/-- The hexagram with a given binary value. -/
def ofNat (n : Fin 64) : Hexagram :=
  let b (k : Nat) : Line := if n.val / k % 2 = 1 then .yang else .yin
  ofLines (b 32) (b 16) (b 8) (b 4) (b 2) (b 1)

end Hexagram
end IChing
