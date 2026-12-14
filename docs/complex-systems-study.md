# Laws and interactions of complex systems: a verified study

**Purpose.** Before designing a Raptor-class engine, a clustered stage and a
mission, set down the system-level laws that will govern their behaviour: laws
about how *interacting* parts behave together, which no component analysis
shows. Each law here is
stated with a closed-form or exactly known prediction, measured by an
independent simulation, and gated: the study passes only if measurement and
prediction agree within a stated tolerance. Code: `complex_systems/`. Results
table: `results/complex_systems/RESULTS.md`. Reproduce with

```bash
pip install -r requirements.txt && python -m complex_systems.run_all
```

and run the quick-mode gates with `pytest tests`.

## 1. A taxonomy: six mechanisms

Complex-systems behaviour comes from a small number of mechanisms. They
recur across physics, biology and engineering because the mathematics, not
the material, decides the outcome (universality). The study covers one
canonical, exactly solvable instance of each:

| Mechanism | What interacts | Canonical law tested | Study |
|---|---|---|---|
| Nonlinear amplification | a system with itself, through time | Feigenbaum universality; Lyapunov exponents | `chaos` |
| Delayed feedback | a state and its own delayed response | Rayleigh criterion, exact Hopf boundary | `feedback` |
| Coupling and synchronization | many oscillators through a mean field | Kuramoto K_c = 2/(πg(0)), self-consistency | `synchronization` |
| Cooperative ordering | neighbours through local alignment | Onsager–Yang solution; finite-size scaling | `phase_transitions` |
| Self-organization to criticality | thresholds through slow driving and redistribution | BTW exact stationary state; Dhar's mean avalanche | `criticality` |
| Propagation of failure | load or damage through links | Daniels σ_c = 1/4; burst law Δ^-5/2; ER giant component; percolation thresholds | `cascades`, `percolation` |

A seventh study, `reliability`, combines them on an engineering object: an
illustrative clustered-engine stage where independent failures, common-cause
coupling and neighbour damage all act at once.

## 2. Results

RESULTS_PLACEHOLDER

## 3. How the laws interact

The mechanisms are not separate topics. They are linked by a few shared
concepts, and the links are what make a system "complex":

```
            delay / phase                    coupling strength vs. diversity
 feedback ───────────────► oscillation ─────────────────────► synchronization
    │                         │  (Hopf)                            │
    │ nonlinearity            │ period doubling                    │ order parameter
    ▼                         ▼                                    ▼
  chaos ◄──── sensitive dependence        critical point ◄──── phase transition
                                              ▲    ▲
                       slow drive + threshold │    │ connectivity
                                criticality ──┘    └── percolation / cascades
                                                        │
                                                        ▼
                                              system reliability
```

1. **Thresholds are generic.** Every study has one control parameter with a
   sharp threshold: 2ζ against β·cos(Ωτ) (feedback), K_c (synchronization),
   T_c (Ising), p_c (percolation), mean degree c = 1 (networks), σ_c = 1/4
   (load sharing). Below threshold, perturbations stay local and decay. Above
   it, they become collective. *Design margins should be stated as distance
   to the relevant threshold, not as a multiple of the nominal load.*
2. **Near a threshold, size and the tails take over.** Binder cumulants for
   different L cross only at T_c. Spanning curves collapse only with
   ν = 4/3. The cascade loss curve sharpens as the cluster grows (37 → 217
   engines). Small samples and subscale tests systematically misstate
   full-scale behaviour near criticality. Extrapolating them needs
   finite-size scaling, not linear scaling.
3. **Interactions cap the value of redundancy.** Independent redundancy
   improves reliability exponentially in k. A common-cause coupling β puts
   a floor of βp under it. A neighbour-coupling q turns more parts into
   more exposure as q approaches p_c. More parts help only while couplings
   are kept below threshold.
4. **Diversity is a stabilizer.** In Kuramoto, the frequency spread (1/g(0))
   sets K_c, so more spread means more coupling is needed to lock. In the
   fibre bundle, spread in strengths gives the gradual burst regime before
   collapse. In reliability, diversity lowers β. Uniformity is efficient but
   brings the collective threshold closer.
5. **Predictability is bounded, statistics are not.** Lyapunov exponents
   limit trajectory prediction to a few Lyapunov times. The same systems
   still obey exact statistical laws (Onsager energy, BTW height
   probabilities, burst exponent 5/2). Digital verification of chaotic or
   critical subsystems should target distributions and thresholds, not
   time histories.
6. **Phase, not magnitude, decides feedback stability.** In the
   thermoacoustic model, heat release that is 4× the damping is harmless
   at the wrong phase. The first-order Rayleigh estimate cos(ωτ) puts the
   window edges up to ~0.4 rad wrong. The exact boundary uses the shifted
   frequency Ω.

## 4. Consequences for this project

| Engineering question | Governing law | Study implication |
|---|---|---|
| Combustion stability of the main chamber and preburners | delayed feedback, Rayleigh | Screen injector designs by their heat-release delay against acoustic modes. Use the exact characteristic equation, not cos(ωτ). Add damping where β·cos(Ωτ) > 2ζ. |
| Coherent oscillation across injector elements or clustered engines | Kuramoto | Element-to-element frequency spread is a stability lever. Estimate the coupling through the shared manifold or thrust structure, and compare it with 2/(πg(0)). |
| Structural and joint margins under load redistribution | fibre bundle | Redundant load paths collapse at a fraction of average strength. Size margins on σ_c of the strength distribution. Burst statistics are precursors. |
| Engine-out strategy for a cluster | beta-factor, percolation | Engine-out tolerance is worth something only if β and per-neighbour damage q are controlled. Containment shielding and design diversity have larger leverage than adding k. |
| Turbomachinery and feed-system dynamics in the digital twin | chaos | Validate the statistics and stability boundaries. Do not expect long-horizon trajectory agreement in chaotic regimes. |
| Subscale test extrapolation | finite-size scaling | Near thresholds, test at several scales and extrapolate with scaling forms. |

## 5. Method and verification discipline

* **Independent prediction and measurement.** Each prediction is a closed form
  or a theorem (Onsager, Daniels, Dhar, Sykes–Essam, Kuramoto). Each
  measurement is a simulation that does not use the predicted value.
* **Pre-stated tolerances**, set from the statistical or discretisation error
  of the simulation. Two tolerances were changed after seeing data, and both
  changes are recorded rather than hidden:
  * The **first-order Rayleigh rule** mispredicted the sign of the growth
    rate for about 5% of delays, all near window edges. The gate now uses
    the exact form β·cos(Ωτ) = 2ζ. The first-order agreement is reported as
    a finding.
  * The **BTW avalanche exponent** τ has no closed form, and its effective
    value drifts with L. The range check was widened to [0.95, 1.35] after
    an L = 32 smoke run gave 0.98. It is the weakest check in the study.
* **The gate caught a real simulator bug.** The first version of the
  cascade Monte Carlo used a NumPy fancy-indexed `|=` with repeated indices,
  which silently drops updates. It gave P_loss = 0.141, while the exact
  formula gave 0.220. The gate failed. After the fix, Monte Carlo gives
  0.2201. Without the closed-form check, the wrong number would have looked
  plausible.
* **Seeds are fixed** (default 0 for the full run, 1 for tests). Quick mode
  runs in `pytest`. Full mode is the run reported above.

## 6. Limitations and next steps

* The models are canonical, not engine-specific. The `reliability` stage
  uses illustrative values (p = 0.01, β = 0.05), not data from any vehicle.
* The thermoacoustic model is a single-mode linear n–τ model. Next steps:
  nonlinear saturation (limit-cycle amplitude), multiple acoustic modes,
  and distributed delays.
* Synchronization and feedback are studied separately. A natural next study
  couples N thermoacoustic oscillators (one per engine) through a shared
  structure, to find when cluster-wide coherent instability appears.
* Networks are Erdős–Rényi and planar lattices. Real dependency graphs
  (avionics, propellant feed, power) are heterogeneous. Scale-free graphs
  have p_c → 0 under random failure but are fragile to targeted failure,
  which is worth testing on the actual system architecture once it exists.
