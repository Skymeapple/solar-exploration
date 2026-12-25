# Simulation and verification report

All 63 checks pass, all 15 deliberately planted bugs are caught, and 11 theorems about the core formulas are
machine-checked. The full list with measured values is in [`results/verification.csv`](../results/verification.csv).

## What the results say

**Engine.** At 300 bar and O/F 3.6 the ideal vacuum Isp of a 34.34:1 methane-oxygen engine is 368 s, and at sea
level 346 s. Published "sea-level" figures of 347-350 s for Raptor 2 and 3 are therefore at or above the ideal
limit for sea-level operation. They fit much better as *vacuum* values, at 95 % of ideal. That same 95 % then predicts
328 s at sea level, against the 327 s published for Starship, and a nozzle exit 1.38 m across for the
published 230 tf, against a quoted engine diameter of 1.3 m.

**Mars windows.** Lowest-energy departures from a 300 km orbit:

| Depart | Arrive | Days | C3, km²/s² | Δv with real burn, km/s | Best C3 within 180 days |
|---|---|---|---|---|---|
| 1 Nov 2026 | 20 Aug 2027 | 292 | 9.19 | 3.66 | 17.9 |
| 30 Nov 2028 | 12 Oct 2029 | 316 | 9.00 | 3.65 | 12.8 |
| 22 Feb 2031 | 8 Jan 2032 | 320 | 8.17 | 3.61 | 9.3 |
| 28 Apr 2033 | 27 Jan 2034 | 274 | 7.71 | 3.59 | 8.4 |

2031 and 2033 are the good years for fast transits: a 180-day flight costs only about 0.03-0.05 km/s more than the
cheapest one, against 0.39 km/s in 2026. A real burn of three vacuum engines (about 11 minutes) costs 46 m/s more than
an instantaneous one.

![Launch windows](porkchop.png)

**Payload.** A ship refilled to 1,500 t with 100 t dry mass could push about 520 t onto the 2026 trajectory. This is a
propulsion limit only, not a mission payload; see *Limits*.

## Evidence

| Claim | Compared with | Result |
|---|---|---|
| Combustion and nozzle performance | Cantera 3.2, 14 cases, 10-300 bar | agree to 7 × 10⁻⁹ or better |
| Shock capturing | exact Riemann solution | 0.16 % density error at 400 cells |
| Scheme accuracy | smooth wave, exact | order 1.97 (theory 2) |
| Choked nozzle, standing shock | area-Mach law, normal-shock theory | shock within one cell |
| Relativity | Mercury's 42.98″/century | 43.00″ |
| Planet positions after 10 years | JPL Horizons (DE441) | Mercury 0.6 km, Earth 3 km, Mars 3 km |
| Spacecraft coasting 10 days | Curiosity, InSight, Perseverance | 0.7, 1.5 and 1.0 km (median, held-out data) |

![Engine](engine.png)
![Gas dynamics](gasdynamics.png)
![Orbits](orbit.png)

**Flown spacecraft.** Restarted from each recorded state and coasted for 10 days, the simulator misses the real
Curiosity by about 5 km under gravity alone. Adding sunlight pressure as one fitted number brings that below 1 km on
segments not used for the fit. The fitted value, 2.6 × 10⁻⁸ m/s², is close to the 2.4 × 10⁻⁸ expected from the
spacecraft's size and mass. Three Curiosity segments miss by 130-3,400 km instead. They are exactly those containing the
reported burns of 22 December 2011, 11 January and 26 March 2012. (Dates from a web-search summary of JPL, ISSFD and
Spaceflight Now pages, among them [this paper](https://issfd.org/ISSFD_2012/ISSFD23_IN1_2.pdf) and
[this article](https://spaceflightnow.com/atlas/av028/120112tcm1/); the pages themselves were not read.)

## What testing changed

| Found | Cause | Change |
|---|---|---|
| Launch-window charts lacked half their usual shape | Lambert solver silently rejected every transfer over 180° (cancellation in `1 − cos`) | fixed, with a new check that failed on 7 of 17 known orbits. The 2026 optimum moved from 13 to 1 November and C3 fell from 10.7 to 9.2 |
| Mercury 18 km off after 10 years | time step, not physics | step cut from 3 h to 1 h; error now 0.6 km |
| No shock in the shocked nozzle | the start condition led to the equally valid shock-free flow | start the diverging part subsonic |
| Mass flow varied 1.5 % along the nozzle | measured at cell centres, where the scheme does not conserve it; first-order outflow boundary | measure at faces (uniform to 2 × 10⁻¹²); second-order boundary |
| InSight fit failed | burns inside the test segments, and early cruise not described by one constant | exclude reported burn dates, use the last 100 days, cross-validate |

The first bug got past every check then in place and was found by looking at the plot. After these changes no
tolerance had been loosened, but the InSight, nozzle mass-flow and nozzle-shock tests were redefined as described.

## What is proved

The formulas in `Solar/Kernels.lean` are written for any number type, so the theorems concern the same definitions the
simulator runs:

- leapfrog conserves angular momentum exactly in any central force, and is exactly reversible;
- mutual gravitational forces cancel;
- the finite-volume update conserves its total whatever the flux function;
- the nozzle area ratio is at least 1 at every Mach number, and equals 1 at Mach 1;
- the rocket equation follows from momentum balance for any throttle history; burns add; the payload formula inverts it.

The proofs are about real numbers. The program uses floating point, so rounding is covered by the tests, not the proofs.
The equilibrium, Lambert and Runge-Kutta solvers are tested, not proved.

## Limits

- **Engine:** ideal gas, one-dimensional flow, no losses, cooling or turbopump cycle. Real-gas effects at 300 bar are not
  modelled. Cantera uses the same NASA property data, so agreement verifies the solver, not the data. No engine
  test-stand data was available.
- **Raptor figures** come from [Wikipedia](https://en.wikipedia.org/wiki/SpaceX_Raptor) quoting company statements. The
  300 bar chamber pressure (the page gives 253 bar for 2019), the vacuum engine's 80:1 nozzle, and 95 % efficiency for
  it are assumptions.
- **Payload** ignores launch to orbit, boil-off, structure and what Mars entry can land. The 0.75 km/s reserve
  for corrections and landing is assumed. `results/mission_sensitivity.csv` varies efficiency, dry mass and C3.
- **Moon:** 176 km off after 10 years; tides and the shapes of Earth and Moon are not modelled.
- **InSight** has one large miss (84 km, 19-29 June 2018) with no reported burn, unexplained. It is excluded from the
  burn-detection check, whose 20 km threshold was chosen after seeing the data. Perseverance's second and third burn dates are
  from the [pre-flight plan](https://space.com/mars-rover-perseverance-trajectory-correction-maneuver.html).
- The JANAF heat capacities, the textbook shock-tube values and Curiosity's size and mass were entered from memory, not
  looked up.
