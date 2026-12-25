# Does the Earth's core drive plate tectonics?

A simulation study with two established community codes:

| part | code | what it solves |
|---|---|---|
| liquid outer core | [MagIC](https://github.com/magic-sph/magic) 6.3 (built from source) | rotating Boussinesq convection in a spherical shell |
| mantle and plates | [ASPECT](https://aspect.geodynamics.org) 3.2.0-pre (official `geodynamics/aspect` image) | Stokes flow + heat transport with temperature-, depth- and stress-dependent (viscoplastic) viscosity |

Both codes were first checked against published benchmarks, then used for
numerical experiments. **No laboratory or field experiment was performed**;
"experiment" below means a controlled numerical experiment, and the comparison
with the real Earth is against published observational estimates.

## Answer in brief

1. **The core's fluid motion does not reach the plates; only its temperature does.**
   Core flow is so fast that it needs lateral temperature differences of only
   about 10⁻⁴ K at the core-mantle boundary (CMB) to carry the core's heat,
   against hundreds of kelvin on the mantle side. To the mantle the core is a
   uniform-temperature, slippery hot plate. Its influence is one number: T_cmb.
2. **That number sets how fast plates move, not whether they move.** In the
   plate-like regime, raising T_cmb from 0.8 to 1.1 (in units of the reference
   temperature drop) raised plate speed from 57 to 108 and surface heat flow
   from 5.9 to 10.2. With no core heat at all, plates still moved (speed 16).
   The lithosphere strength at which plates lock stayed at σ_y ≈ 2.5–3 for
   every core condition tested.
3. **The stronger influence runs the other way.** Whether the lid moves decides
   how much heat the core can lose: 5.8 with plates against 0.9 under a stagnant
   lid at the same T_cmb. And a mantle-imposed heat-flux pattern at the CMB
   reorganises the core flow and CMB temperature.
4. **How the mantle is heated matters more than T_cmb for the regime.** At fixed
   T_cmb, a mantle heated only from the core kept moving plates up to σ_y = 4,
   while doubling internal heating (H = 6) broke steady plate motion already at
   σ_y = 1. The H = 6 runs are poorly resolved, so this point is the least secure.

These are results of a simplified 2-D model at convective vigour well below the
Earth's. They show directions and mechanisms; they are not predictions of
Earth's numbers. See [Limitations](#limitations).

## 1. Verification of the codes

`python3 scripts/verification.py` rebuilds this table from `results/verification/`.

| quantity | this study | reference | deviation |
|---|---|---|---|
| Blankenbach 1a, 16×16: v_rms | 42.8657 | 42.8649 | +0.00 % |
| Blankenbach 1a, 32×32: Nu | 4.8844 | 4.8844 | +0.00 % |
| Blankenbach 1b, 16×16: Nu | 10.4949 | 10.5341 | −0.37 % |
| Blankenbach 1b, 32×32: v_rms | 193.2146 | 193.2145 | +0.00 % |
| Blankenbach 1b, 32×32: Nu | 10.5339 | 10.5341 | −0.00 % |
| Christensen et al. (2001) case 0, MagIC: kinetic energy density | 58.3480 | 58.348 | −0.00 % |
| Tosi et al. (2015) case 4, 32×32: ⟨T⟩ | 0.5273 | 0.5275 | −0.04 % |
| Tosi et al. (2015) case 4, 32×32: Nu | 6.6115 | 6.615 | −0.05 % |
| Tosi et al. (2015) case 4, 32×32: v_rms | 79.03 | 79.09 | −0.08 % |

- Blankenbach reference values are those shipped with ASPECT. The Christensen
  value is the published benchmark value.
- **The Tosi reference values are quoted from memory of the paper.** I could not
  reach the journal from this environment to confirm them. Treat that row as
  "agrees with what I recall", and check it against Table 2 of the paper.
- Physical-law checks inside the Tosi case-4 run: viscous dissipation equals
  buoyancy work to 0.9 %, and heat in at the bottom equals heat out at the top
  to 0.02 %.

### A defect found in the stock ASPECT benchmark plugin

The Tosi material model shipped in this ASPECT image evaluates the linear
viscosity as `viscolin(eta_T, eta_Z, temperature, 0)`: depth is hard-coded to
zero, so the depth-dependent viscosity of cases 3–5 is silently switched off.
`mantle/plugin/tosi.cc` is the same file with a four-line fix (it passes the
true depth). At the same model time and with the case-4 input, the stock plugin
gave ⟨T⟩ = 0.566, v_rms = 131, close to the depth-independent case 2 (0.563,
118) and far from the patched run (0.517, 77), which then converges to the
case-4 reference above. All mantle experiments use the patched plugin. This has
not been reported upstream.

## 2. Core experiments (MagIC)

Setup: Ekman number 10⁻³, Prandtl number 1, radius ratio 0.35, stress-free
boundaries, fixed temperature at the inner boundary and **fixed heat flux at the
CMB**, because the slow mantle dictates how much heat it accepts.

![core scaling](figures/fig4_core_scaling.png)

| run | Ra | Pe | t_end | δT mid-shell | δT at CMB | F_conv | C = δT·Pe / F_conv | flux balance |
|---|---|---|---|---|---|---|---|---|
| f_ra1e5_c | 1e5 | 20.4 | 3.49 | 0.211 | 0.141 | 1.13 | 3.8 | 0.96 |
| f_ra2e5_c | 2e5 | 33.1 | 3.10 | 0.201 | 0.144 | 1.77 | 3.8 | 1.09 |
| f_ra4e5 | 4e5 | 62.1 | 0.36 | 0.151 | 0.127 | 2.67 | 3.5 | 1.40 |
| f_ra1e6 | 1e6 | 133 | 0.11 | 0.242 | 0.299 | 3.96 | 8.2 | 1.95 |
| f_ra2e6 | 2e6 | 190 | 0.20 | 0.091 | 0.108 | 3.04 | 5.7 | 1.39 |

δT is the lateral RMS temperature deviation, F_conv the convective heat flux
⟨u_r T′⟩ at mid shell, Pe the Péclet number of the flow. "Flux balance" is
(convective + conductive flux at mid shell) / (flux leaving through the CMB); it
is 1 in thermal equilibrium.

- **Tested relation:** δT ≈ C · F_conv / (ρ c_p U). The identity
  F_conv = ρ c_p ⟨u_r T′⟩ is exact; the simulations supply C. Over a ninefold
  range of flow speed C stayed between 3.5 and 8.2.
- **Only the two long runs are in thermal equilibrium** (flux balance within
  10 %). The other three were stopped while the shell was still warming, which
  is why their flux balance exceeds 1. The relation is local in time, so they
  still test it, but they are weaker evidence, and f_ra1e6 is the weakest.
- **Energy conservation:** when the two low-Ra runs were continued to t ≈ 3, the
  flux balance moved from 1.15 and 1.34 to 0.96 and 1.09, and inner- and
  outer-boundary heat flows closed to within 6 %.
- CMB temperature contrast was 0.7–1.2 times the mid-shell contrast.

Scaled to the Earth (`python3 core/earth_scaling.py`; ρ = 10⁴ kg m⁻³,
c_p = 850 J kg⁻¹ K⁻¹, U = 4×10⁻⁴ m s⁻¹ from geomagnetic secular variation,
CMB heat flow 5–15 TW):

| estimate | lateral δT at the CMB, core side |
|---|---|
| heat-transport relation, C = 3–10 | 3×10⁻⁵ to 3×10⁻⁴ K |
| independent thermal-wind balance, 2ΩU/(αg) | 4.5×10⁻⁴ K |
| mantle side, for comparison | several 100 K |

The extrapolation spans seven orders of magnitude in Péclet number, so C is not
known for the real core. The conclusion needs C to be wrong by a factor of 10⁶
to fail. Core overturn takes about 180 years, mantle overturn about 70 million.

### The mantle imprints itself on the core

![core maps](figures/fig5_core_maps.png)

With a Y₂₂ heat-flux pattern imposed at the CMB (right column), CMB temperature
anticorrelates with heat flux (r = −0.41 at the weaker amplitude, −0.75 at the
stronger), its lateral contrast doubles (0.13 → 0.25), and narrow downwelling
sheets sit at the two heat-flux maxima. Maps are averages of three snapshots, so
the flow panel is indicative, not a converged time mean.

## 3. Mantle experiments (ASPECT)

Setup: the Tosi et al. case-4 rheology in a unit box, free-slip walls. Viscosity
falls by 10⁵ from cold to hot, rises by 10 with depth, and the lid yields
plastically at stress σ_y. Uniform internal heating H. The CMB is either
isothermal at T_cmb (what section 2 says a liquid core provides) or insulating
(no core heat). 16×16 Q2 elements for the sweep, 32×32 to check.
"Plate speed" is the RMS surface velocity; mobility M is plate speed / v_rms.

![regimes](figures/fig1_regimes.png)

### Regime map (H = 3, 16×16; regime and mobility M)

| σ_y | insulating | T_cmb = 0.8 | T_cmb = 0.9 | T_cmb = 1.0 | T_cmb = 1.1 |
|---|---|---|---|---|---|
| 0.5 | mobile (1.10) | mobile (1.04) | | mobile (0.98) | |
| 1 | mobile (1.03) | mobile (1.01) | mobile (0.97) | mobile (0.92) | mobile (0.85) |
| 2 | mobile (0.80) | mobile (0.88) | | mobile (0.77) | |
| 2.25 | mobile (0.62) | mobile (0.83) | | mobile (0.74) | |
| 2.5 | mobile (0.49) | mobile (0.77) | episodic (0.13) | mobile (0.70) | |
| 2.75 | episodic (0.41) | episodic (0.17) | | episodic (0.06) | |
| 3 | stagnant (0.08) | stagnant (0.05) | stagnant (0.02) | stagnant (0.03) | |
| 4 | stagnant (0.03) | stagnant (0.03) | stagnant (0.01) | stagnant (0.01) | stagnant (0.01) |
| 8 | stagnant (0.02) | stagnant (0.02) | | stagnant (0.01) | |

Plates lock between σ_y = 2.5 and 3 in four of the five columns, with no trend
in T_cmb. T_cmb = 0.9 is already episodic at 2.5, so the boundary is uncertain
by about ±0.5 and that column breaks the pattern.

### Plate-like regime at σ_y = 1

![core supply](figures/fig2_core_supply.png)

| core condition | H | plate speed | surface heat flow | core heat flow | core share | mean T |
|---|---|---|---|---|---|---|
| insulating | 3 | 16.2 | 3.01 | 0 | 0 % | 0.429 |
| T_cmb = 0.8 | 3 | 57.5 | 5.94 | 3.04 | 51 % | 0.551 |
| T_cmb = 0.9 | 3 | 75.1 | 7.30 | 4.32 | 59 % | 0.609 |
| T_cmb = 1.0 | 3 | 92.9 | 8.72 | 5.83 | 67 % | 0.663 |
| T_cmb = 1.1 | 3 | 108.0 | 10.23 | 7.29 | 71 % | 0.737 |
| T_cmb = 1.0 | 0 | 74.8 | 6.58 | 6.59 | 100 % | 0.527 |

Insulating, 0.8 and 1.0 are 32×32 runs; 0.9, 1.1 and H = 0 are 16×16. The T_cmb = 1.1,
σ_y = 4 run in the regime map was stopped at t = 0.49 of 0.6.

### Plates decide how fast the core cools

![fields](figures/fig3_fields.png)
![time series](figures/fig6_timeseries.png)

At T_cmb = 1.0 (32×32), core heat flow is 5.83 with plates (σ_y = 1), 4.92 at
σ_y = 2, and 0.86 under a stagnant lid (σ_y = 4). At T_cmb = 0.8 the stagnant-lid
mantle becomes hotter than the core and heat flows *into* the core
(−0.2 to −0.3). The stagnant-lid 32×32 runs ended at t = 0.3 with heat budgets
still open by 6–19 %, so those values are not final; the 16×16 runs to t = 0.6
closed to about 1 % and give 0.68.

### Internal heating and starting condition (T_cmb = 1.0, 16×16)

| H | start | σ_y | regime | M | surface heat flow | core heat flow | mean T |
|---|---|---|---|---|---|---|---|
| 0 | hot | 1 | mobile | 0.95 | 6.58 | 6.59 | 0.527 |
| 0 | hot | 2.5 | mobile | 0.74 | 5.19 | 5.20 | 0.565 |
| 0 | hot | 4 | episodic | 0.21 | 3.73 | 3.77 | 0.657 |
| 3 | hot | 1 | mobile | 0.92 | 8.74 | 5.77 | 0.668 |
| 3 | hot | 2.5 | mobile | 0.70 | 7.45 | 4.49 | 0.727 |
| 3 | hot | 4 | stagnant | 0.01 | 3.66 | 0.68 | 0.834 |
| 6 | hot | 1 | episodic | 0.17 | 6.67 | 1.15 | 0.886 |
| 6 | hot | 2.5 | stagnant | 0.00 | 4.99 | −0.58 | 0.916 |
| 3 | cold | 2 | episodic | 0.11 | 5.57 | 2.66 | 0.788 |

The H = 6, σ_y = 2.5 run was stopped at t = 0.26 and the cold-start run at
t = 0.51 (of 0.6) because they had become too slow; a planned H = 6, σ_y = 4 run
and a second cold-start run were not done.

- More internal heating makes the interior hotter and weaker, which lowers the
  stress available to break the lid. That is the likely reason the regime
  boundary responds to H and not to T_cmb, but the stress was not measured
  directly, so this is an interpretation.
- **Starting condition matters.** The case H = 3, σ_y = 2 gives steady plates
  (M = 0.77) from a hot conductive start and episodic overturn (M = 0.11) from a
  cold, thick-lid start. The regime map above is for hot starts only.
- **The H = 6 runs are not trustworthy in detail.** Their mechanical-energy
  mismatch on the 16×16 mesh is about 100 %, and they were not repeated on the
  fine mesh. Read them as "plates are harder to sustain", nothing more precise.

### Resolution check (16×16 against 32×32)

| case | M | v_rms | surface heat flow | core heat flow | energy mismatch |
|---|---|---|---|---|---|
| T_cmb = 0.8, σ_y = 1 | 1.007 / 1.006 | 57.8 / 57.2 | 6.00 / 5.94 | 3.02 / 3.04 | 0.50 / 0.014 |
| T_cmb = 1.0, σ_y = 1 | 0.918 / 0.923 | 100.9 / 100.7 | 8.74 / 8.72 | 5.77 / 5.83 | 0.28 / 0.001 |
| T_cmb = 1.0, σ_y = 2 | 0.775 / 0.778 | 83.3 / 82.8 | 7.81 / 7.77 | 4.85 / 4.92 | 0.21 / 0.016 |
| T_cmb = 1.0, σ_y = 3 | 0.032 / 0.065 | 82.5 / 80.0 | 4.04 / 4.27 | 1.18 / 1.63 | 0.48 / 0.015 |
| T_cmb = 1.0, σ_y = 4 | 0.013 / 0.018 | 93.5 / 85.7 | 3.66 / 3.64 | 0.68 / 0.86 | 0.41 / 0.013 |
| insulating, σ_y = 1 | 1.032 / 1.030 | 16.0 / 15.3 | 3.02 / 3.01 | 0 / 0 | 0.23 / 0.18 |
| insulating, σ_y = 3 | 0.083 / 0.179 | 22.7 / 15.2 | 2.70 / 2.53 | 0 / 0 | 0.09 / 0.004 |

Mobile-lid results change by under 5 % between the two meshes. The coarse mesh
gets the regimes right but its mechanical-energy balance (dissipation against
buoyancy work) is off by 10–50 %, against about 1 % on the fine mesh, so
coarse-only numbers carry that caveat. Near the transition (σ_y = 3) the two
meshes disagree on regime labels and by up to a factor of two in M.

## 4. Comparison with observations

| observation (published estimates) | model result | agreement |
|---|---|---|
| CMB heat flow is 5–15 TW of about 46 TW at the surface | plates move with zero core heat | consistent: the core is a secondary energy source for plate motion |
| Venus and Mars have no moving plates and no present-day dynamo | stagnant lid cuts core heat loss about sevenfold | consistent in direction |
| The geomagnetic field has features tied to lower-mantle structure | imposed CMB heat-flux pattern locks core temperature and flow | consistent in direction |
| Core share of Earth's heat loss is about 13–35 % | 51–71 % in the H = 3 series | **does not match**: the main series is too strongly core-heated |

The mismatch in the last row matters. The H = 6, σ_y = 1 run has an Earth-like core
share (17 %) but is episodic and poorly resolved. An Earth-like case needs the
regime mapped at H = 6 on the fine mesh, which was not done.

## Limitations

- 2-D unit box with reflecting walls: one convection cell, no plumes rising
  separately from slabs, no spherical geometry.
- Effective Rayleigh number about 10⁵–10⁶, against 10⁷–10⁸ for the Earth. Model
  speeds are not Earth speeds.
- Constant T_cmb. The core does not cool in response to the heat it loses, so
  there is no thermal evolution, inner-core growth, or feedback over time.
- No continents, melting, phase changes, compressibility or chemical layering.
- T_cmb = 1.2 could not be run: viscosity at the base reaches the lower cutoff
  and time steps collapse. The 32×32 attempt was abandoned at t = 0.01.
- Core runs are at Ekman number 10⁻³ (Earth: 10⁻¹⁵), without a magnetic field,
  with at most six stored snapshots per run and three used per average.
- Mantle runs generated before a time-step cap was added (all except T_cmb = 0.9,
  1.1, H = 6 and the cold start) took one very large first step (Δt ≈ 0.07–0.14).
  It changes only the starting state, but it means "hot start" is not exactly
  the same state in every run.
- Regimes depend on the starting state (see above); each cell of the regime map
  is one run from one initial condition.

## Reproducing

```bash
# mantle: needs docker and the geodynamics/aspect image
cd mantle/plugin && cmake -DAspect_DIR=/home/dealii/aspect/build . && make   # inside the image
python3 mantle/make_cases.py <dir> 4 0.6 core=ins,T0.8,T1.0 H=3 sy=0.5,1,2,3,4,6,8
scripts/run_aspect.sh <dir> <case>.prm
python3 mantle/analyze_sweep.py <dir> results/mantle_sweep.csv

# core: needs MagIC built with gfortran, OpenMPI, FFTW, LAPACK
python3 core/run_core.py <dir> <magic.exe> f_ra4e5 4.0D5 1.0D-3 32 33 1.0D-4 15000
python3 core/analyze_core.py <dir> <magic>/python results/core_runs.csv f_ra4e5 ...

# tables and figures from the stored results
python3 scripts/verification.py
python3 scripts/summary_tables.py
python3 scripts/make_figures.py
```

`<dir>` must contain `Tosi_base.prm` (from ASPECT's
`benchmarks/tosi_et_al_2015_gcubed`, with `Max nonlinear iterations` set to 15)
and the compiled `libtosi_benchmark.release.so`.

## References

- Blankenbach et al. (1989), Geophys. J. Int. 98, 23–38.
- Christensen et al. (2001), Phys. Earth Planet. Inter. 128, 25–34.
- Tosi et al. (2015), Geochem. Geophys. Geosyst. 16, 2175–2196.
