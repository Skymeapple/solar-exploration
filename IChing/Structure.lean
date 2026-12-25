import IChing.KingWen
/-!
# Structure of the hexagrams

Symmetries, binary order, nuclear hexagrams, changing lines, the twelve sovereign
hexagrams, and the two arrangements of the trigrams.
-/
namespace IChing
open Trigram
namespace Hexagram

/-! ## Counting -/

theorem trigram_count : Trigram.all.length = 8 := by decide
theorem hexagram_count : Hexagram.all.length = 64 := by decide
theorem all_nodup : Hexagram.all.Nodup := by decide +kernel

/-- A hexagram is determined by its six lines. -/
theorem ofList_lines : ∀ h : Hexagram, ofList h.lines = h := by decide +kernel

/-! ## The symmetries 錯 綜 交 -/

theorem complement_complement : ∀ h : Hexagram, h.complement.complement = h := by decide +kernel
theorem invert_invert : ∀ h : Hexagram, h.invert.invert = h := by decide +kernel
theorem swap_swap : ∀ h : Hexagram, h.swap.swap = h := by decide +kernel

/-- Complement and inversion commute, so 錯 and 綜 generate a group of four operations. -/
theorem complement_invert : ∀ h : Hexagram, h.complement.invert = h.invert.complement := by
  decide +kernel

/-- No hexagram is its own complement. -/
theorem complement_ne : ∀ h : Hexagram, h.complement ≠ h := by decide +kernel

/-- Complementing exchanges yang and yin lines. -/
theorem yangCount_complement : ∀ h : Hexagram, h.yangCount + h.complement.yangCount = 6 := by
  decide +kernel

/-- Inversion keeps the number of yang lines. -/
theorem yangCount_invert : ∀ h : Hexagram, h.invert.yangCount = h.yangCount := by decide +kernel

/-- The partner within a King Wen pair is again a pairing: applying it twice returns. -/
theorem partner_partner : ∀ h : Hexagram, h.partner.partner = h := by decide +kernel

/-- The hexagrams with `k` yang lines number "6 choose k". -/
theorem yangCount_distribution :
    (List.range 7).map (fun k => (Hexagram.all.filter (·.yangCount = k)).length)
      = [1, 6, 15, 20, 15, 6, 1] := by decide +kernel

/-! ## Binary order (先天 / Fu Xi / Shao Yong) -/

theorem toNat_lt : ∀ h : Hexagram, h.toNat < 64 := by decide +kernel
theorem ofNat_toNat : ∀ h : Hexagram, ofNat ⟨h.toNat, toNat_lt h⟩ = h := by decide +kernel
theorem toNat_ofNat : ∀ n : Fin 64, (ofNat n).toNat = n.val := by decide +kernel

/-- A hexagram and its complement are the binary numbers `n` and `63 - n`. -/
theorem toNat_complement : ∀ h : Hexagram, h.toNat + h.complement.toNat = 63 := by decide +kernel

/-- Counting 0, 1, 2, … in binary gives 坤 剝 比 觀 豫 晉 萃 否 …, the first row of
Shao Yong's square, and ends at 乾. -/
theorem binary_order_start :
    (List.finRange 8).map (fun n : Fin 8 => (ofNat ⟨n.val, by omega⟩).number)
      = [2, 23, 8, 20, 16, 35, 45, 12] ∧ (ofNat 63).number = 1 := by decide +kernel

/-! ## Nuclear hexagrams 互卦 -/

/-- Only 16 hexagrams arise as nuclear hexagrams, each from exactly four hexagrams. -/
theorem nuclear_image :
    (Hexagram.all.filter fun g => ∃ h : Hexagram, h.nuclear = g).length = 16 ∧
    ∀ g : Hexagram, (Hexagram.all.filter (·.nuclear = g)).length = 0 ∨
      (Hexagram.all.filter (·.nuclear = g)).length = 4 := by decide +kernel

/-- Taking the nuclear hexagram twice always lands on 乾 (1), 坤 (2), 既濟 (63) or 未濟 (64). -/
theorem nuclear_nuclear : ∀ h : Hexagram, h.nuclear.nuclear.number ∈ [1, 2, 63, 64] := by
  decide +kernel

/-- 乾 and 坤 are the only hexagrams that are their own nuclear hexagram. -/
theorem nuclear_fixed : ∀ h : Hexagram, h.nuclear = h ↔ h = ⟨qian, qian⟩ ∨ h = ⟨kun, kun⟩ := by
  decide +kernel

/-- 既濟 and 未濟 are each other's nuclear hexagram. -/
theorem nuclear_jiji_weiji :
    (Hexagram.mk li kan).nuclear = ⟨kan, li⟩ ∧ (Hexagram.mk kan li).nuclear = ⟨li, kan⟩ := by decide

/-! ## Changing lines 變卦 -/

/-- Changing a line twice restores the hexagram. -/
theorem change_change : ∀ (i : Fin 6) (h : Hexagram), (h.change i).change i = h := by decide +kernel

/-- Changing one line changes exactly one line. -/
theorem distance_change : ∀ (i : Fin 6) (h : Hexagram), distance h (h.change i) = 1 := by
  decide +kernel

/-- Any hexagram becomes any other by changing exactly the lines in which they differ.
These are the 64 × 64 = 4096 situations of the 焦氏易林. -/
theorem changeAll_diff : ∀ h g : Hexagram, h.changeAll (diff h g) = g := by decide +kernel

/-- Changing all six lines gives the complement. -/
theorem changeAll_six : ∀ h : Hexagram, h.changeAll positions = h.complement := by
  decide +kernel

/-- From any hexagram, the number of hexagrams reached by changing `k` lines is "6 choose k". -/
theorem distance_distribution : ∀ h : Hexagram,
    (List.range 7).map (fun k => (Hexagram.all.filter (distance h · = k)).length)
      = [1, 6, 15, 20, 15, 6, 1] := by decide +kernel

/-! ## The twelve sovereign hexagrams 十二消息卦 -/

/-- Yang rises from the bottom line by line until the hexagram is full (復 to 乾),
then yin rises in the same way (姤 to 坤). One hexagram for each month. -/
def sovereign (k : Fin 12) : Hexagram :=
  ofList ((List.range 6).map fun i =>
    if k.val < 6 then (if i ≤ k.val then .yang else .yin)
    else (if i ≤ k.val - 6 then .yin else .yang))

/-- They are 復 臨 泰 大壯 夬 乾 姤 遯 否 觀 剝 坤. -/
theorem sovereign_numbers :
    (List.finRange 12).map (fun k => (sovereign k).number)
      = [24, 19, 11, 34, 43, 1, 44, 33, 12, 20, 23, 2] := by decide +kernel

/-- Hexagrams six months apart are complements. -/
theorem sovereign_opposite : ∀ k : Fin 6,
    sovereign ⟨k.val + 6, by omega⟩ = (sovereign ⟨k.val, by omega⟩).complement := by decide +kernel

/-- Each month differs from the next in exactly one line, all the way round the year. -/
theorem sovereign_step : ∀ k : Fin 12,
    distance (sovereign k) (sovereign ⟨(k.val + 1) % 12, Nat.mod_lt _ (by decide)⟩) = 1 := by
  decide +kernel

end Hexagram

/-! ## The arrangements of the eight trigrams -/
namespace Trigram

theorem complement_complement : ∀ t : Trigram, t.complement.complement = t := by decide

/-- 先天八卦. In Fu Xi's arrangement opposite trigrams are complements, and their
numbers (乾1 兌2 離3 震4 巽5 坎6 艮7 坤8) add to nine. -/
theorem fuxi_opposite : ∀ t : Trigram, t.fuxi + t.complement.fuxi = 9 := by decide

theorem fuxi_order : Trigram.all.map fuxi = [1, 2, 3, 4, 5, 6, 7, 8] := by decide

/-- 後天八卦. King Wen's arrangement puts the trigrams on the Luo Shu (洛書) numbers:
坎1 坤2 震3 巽4 乾6 兌7 艮8 離9, with 5 at the centre. -/
def luoshu (t : Trigram) : Nat :=
  if t = kan then 1 else if t = kun then 2 else if t = zhen then 3 else if t = xun then 4
  else if t = qian then 6 else if t = dui then 7 else if t = gen then 8 else 9

/-- The Luo Shu as a square, south at the top:
```
巽4 離9 坤2
震3  5  兌7
艮8 坎1 乾6
``` -/
def luoshuSquare : List (List Nat) :=
  [[xun.luoshu, li.luoshu, kun.luoshu], [zhen.luoshu, 5, dui.luoshu], [gen.luoshu, kan.luoshu, qian.luoshu]]

/-- Each number 1-9 other than 5 belongs to exactly one trigram. -/
theorem luoshu_bijective :
    ∀ n ∈ [1, 2, 3, 4, 6, 7, 8, 9], (Trigram.all.filter (·.luoshu = n)).length = 1 := by decide

/-- It is a magic square: every row, column and diagonal adds to 15. -/
theorem luoshu_magic :
    let s := luoshuSquare
    let cell (r c : Nat) := (s.getD r []).getD c 0
    (∀ r ∈ [0, 1, 2], cell r 0 + cell r 1 + cell r 2 = 15) ∧
    (∀ c ∈ [0, 1, 2], cell 0 c + cell 1 c + cell 2 c = 15) ∧
    cell 0 0 + cell 1 1 + cell 2 2 = 15 ∧ cell 0 2 + cell 1 1 + cell 2 0 = 15 := by decide

/-- The family of trigrams (說卦傳): a son has one yang line, a daughter one yin line,
and its height gives the birth order: bottom is eldest, top is youngest. -/
def soleLine (t : Trigram) (l : Line) : Option Nat :=
  match (t.lines.map (· == l)) with
  | [true, false, false] => some 1
  | [false, true, false] => some 2
  | [false, false, true] => some 3
  | _ => none

/-- 震 坎 艮 are the eldest, middle and youngest sons; 巽 離 兌 the daughters;
乾 and 坤, father and mother, have no single odd line. -/
theorem family :
    [zhen, kan, gen].map (soleLine · .yang) = [some 1, some 2, some 3] ∧
    [xun, li, dui].map (soleLine · .yin) = [some 1, some 2, some 3] ∧
    [qian, kun].map (fun t => (soleLine t .yang, soleLine t .yin)) = [(none, none), (none, none)] := by
  decide

end Trigram
end IChing
