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

Full run, seed 0: **33 of 33 checks pass across 8 studies**, about 10 minutes on
4 cores. Every check, with its tolerance, is in
[`results/complex_systems/RESULTS.md`](../results/complex_systems/RESULTS.md).
Headline numbers:

| Law | Exact prediction | Simulation |
|---|---|---|
| Feigenbaum δ (12 superstable orbits) | 4.6692016 | 4.66920 (rel. err < 1e-5) |
| Feigenbaum α | 2.5029079 | 2.50291 |
| Lyapunov exponent, logistic r = 4 | ln 2 = 0.693147 | 0.693149 |
| Lyapunov exponent, Lorenz | 0.9056 | 0.902 (Lyapunov time ≈ 1.1 time units) |
| Thermoacoustic growth rate vs characteristic root (40 delays) | Re s* | max error 1.8e-5 |
| Exact Rayleigh/Hopf rule β·cos(Ωτ) = 2ζ | neutral at boundary | \|Re s*\| = 6e-17; sign right at 40/40 delays |
| First-order Rayleigh rule cos(ωτ) | — | sign right at only 95% of delays (window edges 1.05 / 5.24 vs exact 1.14 / 4.80) |
| Kuramoto critical coupling (Gaussian, σ = 1) | √(8/π) = 1.5958 | 1.5958 |
| Kuramoto r(K) above 1.25 K_c | self-consistency | max error 2.2e-4 |
| Ising T_c (Binder crossing, L = 16/32) | 2.2692 | 2.2678 |
| Ising M(T = 2.0) / u(T = 2.0) | 0.91132 / −1.74556 | 0.91120 / −1.74540 |
| BTW bulk P(z = 0) | 2/π² − 4/π³ = 0.07364 | 0.07394 (L = 128) |
| BTW mean height | 2.12529 | 2.12441 |
| Dhar mean avalanche, L = 32 / 64 / 128 | 40.58 / 153.04 / 593.89 | 40.71 / 153.59 / 594.04 |
| BTW avalanche exponent τ (no closed form) | range 0.95–1.35 | 1.048 (R² = 0.996 over 3.5 decades) |
| Fibre bundle critical load (2×10⁶ fibres × 10) | 1/4 | 0.25005 |
| Burst-size exponent | 5/2 | 2.54 |
| ER giant component, c ≥ 1.5 | S = 1 − e^(−cS) | max error 0.0016 |
| Square / triangular bond p_c (L = 128 spanning) | 0.5 / 0.34730 | 0.5006 / 0.3478 |
| Finite-size collapse, ν = 4/3 vs ν = 1/2 | ν = 4/3 collapses | spread ratio 0.17 |
| Stage loss, independent, k = 1 (2×10⁶ flights) | 0.052878 | 0.052955 |
| Stage loss, β = 0.05, k = 3 | 9.186e-4 | 9.29e-4 |
| Stage loss, neighbour cascade q = 0.2, k = 1 | 0.22024 | 0.22016 |

Engineering readings from the reliability design sweeps (illustrative
parameters: p = 0.01 per engine per flight, 37 engines):

* **Redundancy saturates.** With independent failures only, each extra
  engine-out level cuts loss probability about 10× (k = 3 gives 5e-4,
  k = 6 gives 8e-8). With common-cause β = 0.05, loss is stuck at the floor
  βp = 5e-4 from k ≈ 4 onwards. Beyond k = 3, engine-out capability buys
  essentially nothing unless β falls.
* **Cascades have a threshold.** If a quarter of the engines may be lost and
  at least one engine fails, P(loss) stays below 1% for q ≤ 0.2 on a
  217-engine cluster. It reaches 43% at q = 0.3 and 91% at q = 0.4, around
  the triangular bond threshold 0.347. The smaller 37-engine cluster shows
  a softer version of the same transition.

![reliability](../results/complex_systems/figures/reliability.png)
![feedback](../results/complex_systems/figures/feedback.png)
![synchronization](../results/complex_systems/figures/synchronization.png)
![phase transitions](../results/complex_systems/figures/phase_transitions.png)
![criticality](../results/complex_systems/figures/criticality.png)
![cascades](../results/complex_systems/figures/cascades.png)
![percolation](../results/complex_systems/figures/percolation.png)
![chaos](../results/complex_systems/figures/chaos.png)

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
* **An estimator bias was caught by looking at the figure.** The first
  T_c estimate fitted a single line to the Binder-cumulant difference and
  gave 2.247, within the 1% gate but visibly off the crossing in the plot.
  The difference is curved. Interpolating across the sign change gives
  2.2678 from the same samples. Passing a gate is not the same as being
  right.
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
