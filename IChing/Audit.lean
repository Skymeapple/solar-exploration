import Lean
import IChing.Divination
/-!
# Axiom audit

Every theorem in the library is checked here to rest on nothing beyond Lean's three
standard axioms (`propext`, `Quot.sound`, `Classical.choice`, which enter through lemmas
of the core library). In particular nothing uses `sorry`, and nothing uses
`native_decide`, which would trust the compiler: every case analysis is replayed by the
kernel. The build fails if that stops being true.
-/
open Lean Elab Command

/-- Fail unless every theorem under the `IChing` namespace uses standard axioms only. -/
elab "#audit_iching" : command => do
  let env ← getEnv
  let allowed := [``propext, ``Quot.sound, ``Classical.choice]
  let thms := env.constants.fold (init := #[]) fun acc name info =>
    if (`IChing).isPrefixOf name && info matches .thmInfo _ && !name.isInternalDetail
    then acc.push name else acc
  let count := thms.size
  for name in thms do
    for ax in ← liftCoreM (collectAxioms name) do
      unless allowed.contains ax do
        throwError "{name} depends on the axiom {ax}"
  if count < 50 then throwError "expected the IChing theorems, found only {count}"
  logInfo m!"{count} theorems checked: standard axioms only"

#audit_iching
