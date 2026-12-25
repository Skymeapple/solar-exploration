import IChing.Basic
/-!
# The King Wen sequence (文王卦序)

The received order of the 64 hexagrams, with their names, and the proofs that it lists
every hexagram exactly once and that it is built from pairs: each even-numbered hexagram
is its predecessor turned upside down, or, where turning changes nothing, its complement
(孔穎達: 「二二相耦，非覆即變」).
-/
namespace IChing
open Trigram

/-- The sequence as (lower, upper) trigrams. Entry `i` is hexagram number `i + 1`. -/
def kingWenTable : List Hexagram := [
  ⟨qian, qian⟩, ⟨kun, kun⟩,   ⟨zhen, kan⟩,  ⟨kan, gen⟩,   ⟨qian, kan⟩,  ⟨kan, qian⟩,  ⟨kan, kun⟩,   ⟨kun, kan⟩,
  ⟨qian, xun⟩,  ⟨dui, qian⟩,  ⟨qian, kun⟩,  ⟨kun, qian⟩,  ⟨li, qian⟩,   ⟨qian, li⟩,   ⟨gen, kun⟩,   ⟨kun, zhen⟩,
  ⟨zhen, dui⟩,  ⟨xun, gen⟩,   ⟨dui, kun⟩,   ⟨kun, xun⟩,   ⟨zhen, li⟩,   ⟨li, gen⟩,    ⟨kun, gen⟩,   ⟨zhen, kun⟩,
  ⟨zhen, qian⟩, ⟨qian, gen⟩,  ⟨zhen, gen⟩,  ⟨xun, dui⟩,   ⟨kan, kan⟩,   ⟨li, li⟩,     ⟨gen, dui⟩,   ⟨xun, zhen⟩,
  ⟨gen, qian⟩,  ⟨qian, zhen⟩, ⟨kun, li⟩,    ⟨li, kun⟩,    ⟨li, xun⟩,    ⟨dui, li⟩,    ⟨gen, kan⟩,   ⟨kan, zhen⟩,
  ⟨dui, gen⟩,   ⟨zhen, xun⟩,  ⟨qian, dui⟩,  ⟨xun, qian⟩,  ⟨kun, dui⟩,   ⟨xun, kun⟩,   ⟨kan, dui⟩,   ⟨xun, kan⟩,
  ⟨li, dui⟩,    ⟨xun, li⟩,    ⟨zhen, zhen⟩, ⟨gen, gen⟩,   ⟨gen, xun⟩,   ⟨dui, zhen⟩,  ⟨li, zhen⟩,   ⟨gen, li⟩,
  ⟨xun, xun⟩,   ⟨dui, dui⟩,   ⟨kan, xun⟩,   ⟨dui, kan⟩,   ⟨dui, xun⟩,   ⟨gen, zhen⟩,  ⟨li, kan⟩,    ⟨kan, li⟩]

theorem kingWenTable_length : kingWenTable.length = 64 := by decide

/-- Hexagram number `n + 1` of the King Wen sequence. -/
def kingWen (n : Fin 64) : Hexagram := kingWenTable[n.val]'(by rw [kingWenTable_length]; exact n.isLt)

/-- The King Wen number (1 to 64) of a hexagram. -/
def Hexagram.number (h : Hexagram) : Nat := kingWenTable.idxOf h + 1

/-- The hexagram with King Wen number `n`, if `n` is between 1 and 64. -/
def Hexagram.ofNumber? (n : Nat) : Option Hexagram := if n = 0 then none else kingWenTable[n - 1]?

/-- Chinese name, pinyin and an English gloss, by King Wen number. -/
def names : Array (String × String × String) := #[
  ("乾", "Qián", "The Creative"), ("坤", "Kūn", "The Receptive"),
  ("屯", "Zhūn", "Difficulty at the Beginning"), ("蒙", "Méng", "Youthful Folly"),
  ("需", "Xū", "Waiting"), ("訟", "Sòng", "Conflict"),
  ("師", "Shī", "The Army"), ("比", "Bǐ", "Holding Together"),
  ("小畜", "Xiǎo Xù", "Small Taming"), ("履", "Lǚ", "Treading"),
  ("泰", "Tài", "Peace"), ("否", "Pǐ", "Standstill"),
  ("同人", "Tóng Rén", "Fellowship"), ("大有", "Dà Yǒu", "Great Possession"),
  ("謙", "Qiān", "Modesty"), ("豫", "Yù", "Enthusiasm"),
  ("隨", "Suí", "Following"), ("蠱", "Gǔ", "Work on the Decayed"),
  ("臨", "Lín", "Approach"), ("觀", "Guān", "Contemplation"),
  ("噬嗑", "Shì Kè", "Biting Through"), ("賁", "Bì", "Grace"),
  ("剝", "Bō", "Splitting Apart"), ("復", "Fù", "Return"),
  ("无妄", "Wú Wàng", "Innocence"), ("大畜", "Dà Xù", "Great Taming"),
  ("頤", "Yí", "Nourishment"), ("大過", "Dà Guò", "Great Exceeding"),
  ("坎", "Kǎn", "The Abysmal Water"), ("離", "Lí", "The Clinging Fire"),
  ("咸", "Xián", "Influence"), ("恆", "Héng", "Duration"),
  ("遯", "Dùn", "Retreat"), ("大壯", "Dà Zhuàng", "Great Power"),
  ("晉", "Jìn", "Progress"), ("明夷", "Míng Yí", "Darkening of the Light"),
  ("家人", "Jiā Rén", "The Family"), ("睽", "Kuí", "Opposition"),
  ("蹇", "Jiǎn", "Obstruction"), ("解", "Xiè", "Deliverance"),
  ("損", "Sǔn", "Decrease"), ("益", "Yì", "Increase"),
  ("夬", "Guài", "Breakthrough"), ("姤", "Gòu", "Coming to Meet"),
  ("萃", "Cuì", "Gathering Together"), ("升", "Shēng", "Pushing Upward"),
  ("困", "Kùn", "Oppression"), ("井", "Jǐng", "The Well"),
  ("革", "Gé", "Revolution"), ("鼎", "Dǐng", "The Cauldron"),
  ("震", "Zhèn", "The Arousing Thunder"), ("艮", "Gèn", "Keeping Still"),
  ("漸", "Jiàn", "Gradual Progress"), ("歸妹", "Guī Mèi", "The Marrying Maiden"),
  ("豐", "Fēng", "Abundance"), ("旅", "Lǚ", "The Wanderer"),
  ("巽", "Xùn", "The Gentle Wind"), ("兌", "Duì", "The Joyous Lake"),
  ("渙", "Huàn", "Dispersion"), ("節", "Jié", "Limitation"),
  ("中孚", "Zhōng Fú", "Inner Truth"), ("小過", "Xiǎo Guò", "Small Exceeding"),
  ("既濟", "Jì Jì", "After Completion"), ("未濟", "Wèi Jì", "Before Completion")]

theorem names_size : names.size = 64 := by decide

/-! ## The sequence is a complete listing without repeats -/

/-- Every hexagram appears in the King Wen sequence. -/
theorem kingWen_surjective : ∀ h : Hexagram, ∃ n, kingWen n = h := by decide +kernel

/-- No hexagram appears twice. -/
theorem kingWen_injective : ∀ m n : Fin 64, kingWen m = kingWen n → m = n := by decide +kernel

/-- `number` recovers the position: hexagram `n + 1` has number `n + 1`. -/
theorem number_kingWen : ∀ n : Fin 64, (kingWen n).number = n.val + 1 := by decide +kernel

/-- `ofNumber?` undoes `number`. -/
theorem ofNumber_number : ∀ h : Hexagram, Hexagram.ofNumber? h.number = some h := by decide +kernel

/-- King Wen numbers run from 1 to 64. -/
theorem number_range : ∀ h : Hexagram, 1 ≤ h.number ∧ h.number ≤ 64 := by decide +kernel

/-! ## The pairs -/

/-- The hexagram that follows `h` within its King Wen pair: `h` turned upside down,
or its complement when `h` looks the same either way up. -/
def Hexagram.partner (h : Hexagram) : Hexagram := if h.invert = h then h.complement else h.invert

/-- 非覆即變. Hexagrams `2k + 1` and `2k + 2` are partners, for all 32 pairs. -/
theorem kingWen_pairs : ∀ k : Fin 32,
    kingWen ⟨2 * k.val + 1, by omega⟩ = (kingWen ⟨2 * k.val, by omega⟩).partner := by decide +kernel

/-- The eight hexagrams unchanged by inversion, as King Wen numbers:
乾 坤 頤 大過 坎 離 中孚 小過. These are the four pairs formed by complement. -/
theorem symmetric_hexagrams :
    ((List.finRange 64).filter fun n => (kingWen n).invert = kingWen n).map (·.val + 1)
      = [1, 2, 27, 28, 29, 30, 61, 62] := by decide +kernel

/-- So 28 pairs are formed by inversion and 4 by complement: 36 distinct shapes in all,
which is why the 64 hexagrams can be drawn with 36 figures. -/
theorem pair_counts :
    ((List.finRange 32).filter fun k : Fin 32 =>
      (kingWen ⟨2 * k.val, by omega⟩).invert ≠ kingWen ⟨2 * k.val, by omega⟩).length = 28 := by
  decide +kernel

/-- The eight doubled trigrams (八純卦) and where they stand. -/
theorem pure_hexagrams :
    Trigram.all.map (fun t => (Hexagram.mk t t).number) = [1, 58, 30, 51, 57, 29, 52, 2] := by
  decide +kernel

end IChing
