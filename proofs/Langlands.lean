import Langlands.Asai
import Langlands.Gauge
import Langlands.UnitaryFiltration
import Langlands.MinusculeD4
import Langlands.MinusculeE6
/-! Axiom audit: the build fails if a theorem uses `sorry`, `native_decide` or a further axiom. -/

/-- info: 'Langlands.ConjDual.exists_sign' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.ConjDual.exists_sign

/-- info: 'Langlands.ConjDual.sign_indep' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.ConjDual.sign_indep

/-- info: 'Langlands.ConjDual.asai_invariants' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.ConjDual.asai_invariants

/-- info: 'Langlands.Unitary.lemma_8_4' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Unitary.lemma_8_4

/-- info: 'Langlands.Minuscule.D4.lemma_19_12' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Minuscule.D4.lemma_19_12

/-- info: 'Langlands.Minuscule.E6.lemma_19_12' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Minuscule.E6.lemma_19_12

/-- info: 'Langlands.ConjDual.asai_change_s' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.ConjDual.asai_change_s

/-- info: 'Langlands.ConjDual.asai_semisimple' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.ConjDual.asai_semisimple

/-- info: 'Langlands.ConjDual.det_asai_inert' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.ConjDual.det_asai_inert

/-- info: 'Langlands.Gauge.regular' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Gauge.regular

/-- info: 'Langlands.Gauge.iso_extends' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Gauge.iso_extends
