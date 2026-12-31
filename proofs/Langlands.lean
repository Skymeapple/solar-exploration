import Langlands.CenterTorus
import Langlands.FiniteCodim
import Langlands.TameInertia
import Langlands.Differential
import Langlands.Exterior
import Langlands.Monodromy
import Langlands.PadicPower
import Langlands.Torus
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

/-- info: 'Langlands.Differential.even_order_derivative' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Differential.even_order_derivative

/-- info: 'Langlands.Monodromy.quasi_unipotent' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Monodromy.quasi_unipotent

/-- info: 'Langlands.Monodromy.conj_mul_pow' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Monodromy.conj_mul_pow

/-- info: 'Langlands.Monodromy.pow_commutes' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Monodromy.pow_commutes

/-- info: 'Langlands.Monodromy.conj_pow_eq_inv' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Monodromy.conj_pow_eq_inv

/-- info: 'Langlands.Torus.frob_mem' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Torus.frob_mem

/-- info: 'Langlands.Torus.frob_indep' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Torus.frob_indep

/-- info: 'Langlands.Torus.frob_finite_order' depends on axioms: [propext, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Torus.frob_finite_order

/-- info: 'Langlands.Torus.one_sub_isogeny' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Torus.one_sub_isogeny

/-- info: 'Langlands.Exterior.alternating_trace_ne_zero' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Exterior.alternating_trace_ne_zero

/-- info: 'Langlands.Monodromy.exists_padicPow' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Monodromy.exists_padicPow

/-- info: 'Langlands.Monodromy.exists_exponent' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Monodromy.exists_exponent

/-- info: 'Langlands.Monodromy.lemma_21_10_2' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Monodromy.lemma_21_10_2

/-- info: 'Langlands.FiniteCodim.lemma_17_7' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.FiniteCodim.lemma_17_7

/-- info: 'Langlands.FiniteCodim.lemma_17_7'' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.FiniteCodim.lemma_17_7'

/-- info: 'Langlands.CenterTorus.basis' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.CenterTorus.basis

/-- info: 'Langlands.CenterTorus.lemma_11_1_3' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.CenterTorus.lemma_11_1_3

/-- info: 'Langlands.CenterTorus.two_kappa' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.CenterTorus.two_kappa

/-- info: 'Langlands.CenterTorus.even_iff' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.CenterTorus.even_iff

/-- info: 'Langlands.CenterTorus.kappa_fixed' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.CenterTorus.kappa_fixed

/-- info: 'Langlands.CenterTorus.typeD4' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.CenterTorus.typeD4

/-- info: 'Langlands.CenterTorus.typeE6' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.CenterTorus.typeE6

/-- info: 'Langlands.CenterTorus.typeE7' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.CenterTorus.typeE7

/-- info: 'Langlands.Monodromy.lemma_21_10_1' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Langlands.Monodromy.lemma_21_10_1
