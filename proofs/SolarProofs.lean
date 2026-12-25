import SolarProofs.Orbit
import SolarProofs.Flow
import SolarProofs.Rocket
/-! Axiom audit: the build fails if any theorem uses `sorry` or a non-standard axiom. -/

/-- info: 'Solar.angMom_leapfrog' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.angMom_leapfrog

/-- info: 'Solar.gravAcc_central' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.gravAcc_central

/-- info: 'Solar.leapfrog_reversible' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.leapfrog_reversible

/-- info: 'Solar.gravAcc_action_reaction' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.gravAcc_action_reaction

/-- info: 'Solar.fvUpdate_total' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.fvUpdate_total

/-- info: 'Solar.fvUpdate_periodic' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.fvUpdate_periodic

/-- info: 'Solar.areaMach_one' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.areaMach_one

/-- info: 'Solar.one_le_areaMach' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.one_le_areaMach

/-- info: 'Solar.rocket_equation' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.rocket_equation

/-- info: 'Solar.idealDeltaV_add' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.idealDeltaV_add

/-- info: 'Solar.maxBurnoutMass_spec' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms Solar.maxBurnoutMass_spec
