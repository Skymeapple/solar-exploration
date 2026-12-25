# Crustal structure and earthquakes near Los Angeles

**Under Los Angeles, earthquakes reach about 3 km deeper beneath sedimentary basins than beneath bedrock, and in an
earthquake-cycle simulator a deeper seismogenic layer gives larger, rarer earthquakes while a stiffer crust gives
more frequent ones.** The first guess about how strongly, a constant stress drop, was wrong: the simulator follows a
square-root law, which then held on runs made after it was written down. The link from simulated earthquake size to
the observed mix of small and large earthquakes across the city was not found.

The gate issued 33 verdicts: 23 confirmed, 7 refuted, 3 inconclusive. All 11 checks of the simulator itself are among
the confirmed. Every verdict with its numbers is in [`results/ledger.csv`](../results/ledger.csv).

## What the catalog shows

74,077 earthquakes from 1981 to 2025 in a box from Ventura to San Bernardino, set against the SCEC CVM-S4 velocity
model. The catalog is complete above magnitude 2.2 (8,070 events, b = 0.98 ± 0.01).

| Pattern | Measured | Verdict |
|---|---|---|
| Base of seismicity (depth above which 95 % of events lie) under sediment at least 1 km thick, against bedrock | 17.6 ± 0.1 km against 14.3 ± 0.1 km | confirmed |
| Same, tile by tile: deeper base where sediment is thicker | rank correlation +0.58 over 18 tiles, p = 0.011 | confirmed |
| Fewer small earthquakes per large one (lower b) over thick sediment, aftershocks removed | 0.90 ± 0.05 against 1.04 ± 0.03 | inconclusive |
| Lower b below 12 km than above 8 km, aftershocks removed | 0.91 ± 0.03 against 1.04 ± 0.03 | inconclusive |
| Magnitude 4 and larger start in the lower half of the seismogenic layer | median position 0.54 ± 0.09 (46 events) | inconclusive |
| Sediment is nearly free of earthquakes | 18 % of events start inside it; 21 % expected if depth were uniform | refuted |

The two b-value differences point the expected way but sit within two standard errors of the 0.05 threshold set for
them. With aftershocks removed, bedrock also hosts fewer events: 2.0 per 1,000 km² per year above magnitude 2.2,
against 3.2 to 4.3 over sediment.

![Observed patterns](observed.png)

## What the simulator shows

QDYN models a fault as a vertical column with a slip-weakening layer between a stable cover and a stable root, loaded
at 1 mm/yr. Structure enters as the top and base of that layer and the rigidity of the rock.

| Change in the column | Effect on a full rupture |
|---|---|
| Base of the layer from 10 to 18 km | magnitude 6.6 to 7.0; interval 2,700 to 3,500 years |
| Rigidity from 16 to 48 GPa | interval 4,500 to 2,800 years; stress drop 2.4 to 3.7 MPa; magnitude 6.8 to 7.0 |
| Stable cover from 0 to 8 km | magnitude 7.0 to 6.3; interval 3,500 to 1,600 years; rupture stays buried once cover reaches 4 km |

Magnitudes assume the rupture is as long as it is wide; doubling the length adds 0.2.

**First hypothesis, refuted.** With a constant stress drop the interval should scale with layer width to the power 1
and with rigidity to the power −1. Measured: +0.60 and −0.44. Moment per event should not depend on rigidity; it rises
with exponent +0.43.

**Second hypothesis, confirmed on fresh runs.** A rupture crosses the whole layer once the elastic energy it releases
matches the energy needed to break the fault, which makes the interval scale as √(normal stress × weakening
distance × width / rigidity). This was formed from the runs above, so those do not test it. Two parameters not yet
varied were then swept:

| Varied | Predicted exponent | Measured |
|---|---|---|
| Slip-weakening distance, 4 to 16 mm | +0.5 | +0.50 |
| Effective normal stress, 30 to 80 MPa | +0.5 | +0.46 |

A companion prediction failed: stress drop should also scale as the square root of weakening distance, and the
measured exponent is +0.33. The interval law holds; the stress-drop reasoning behind it is only partly right.

![Simulations](simulated.png)

## Simulation against the city

Each of 18 tiles with at least 150 well-located events got its own column: top and base of the weakening layer from
the tile's seismicity, rigidity from CVM-S4.

| Claim | Measured | Verdict |
|---|---|---|
| Tiles with larger simulated earthquakes have lower observed b | rank correlation −0.23, p = 0.35 | refuted |
| Simulated ruptures start at the same relative depth as observed magnitude 4 and larger | 0.66 against 0.54 ± 0.09 | confirmed |
| No tile has recorded an earthquake above its simulated full rupture | closest is Northridge, 6.7 against 6.9 | confirmed |

A bedrock column (base 14.3 km, 38 GPa) gives magnitude 6.9 every 3,100 years; a basin column (17.6 km, 33 GPa)
gives 7.0 every 3,400 years. Per unit of loading, the basin column releases about 1.4 times the moment per event, 10 %
less often. The last claim in the table is weak: 45 years of catalog cannot contradict earthquakes that recur over
thousands of years.

Eleven runs with a nucleation length four times shorter produced ruptures that stop partway, of magnitude 5.3 to
6.3, between full ones. They appear once the weakening layer is wider than about 15 nucleation lengths (rank
correlation +0.67, confirmed). Softer rock shortens the nucleation length, so a soft, thick layer produces a broader
range of sizes. These runs hold only 5 to 9 events each, including spin-up, so they show a threshold, not a
magnitude-frequency curve.

![Los Angeles columns](la_columns.png)

## Is the simulator right

| Check | Compared with | Result |
|---|---|---|
| Onset of stick-slip in a spring-slider | Ruina's critical stiffness | ratio 0.99995 |
| Strength change after a tenfold velocity step | σ(a−b)ln 10 | equal to 6 digits |
| Long-term slip rate at every depth | loading rate | within 0.04 % |
| Stress change of an event | independent dislocation kernel with free-surface image | within 2.7 % of peak, worst element |
| Stress drop of a surface-breaking rupture | crack theory | within 7 % in every uncovered run |
| Recurrence interval | cell size halved; solver tolerance tightened 100-fold | changes 0.02 % and under 0.001 % |
| QDYN's Tse & Rice benchmark | frozen results shipped with QDYN | 5 of 5 events, times equal to 6 × 10⁻⁸ of a cycle |

QDYN's own test suite passes its unit tests and spring-slider benchmarks but flags its single-asperity and Tse & Rice
comparisons as failed in this build. Those compare time series point by point at 10⁻⁴. The Tse & Rice case was
re-examined as above and matches; the single-asperity case was not re-examined.

## What testing changed

| Found | Cause | Change |
|---|---|---|
| Rupture widths half of the depth range they spanned | QDYN's depth coordinate is centred on the fault, not zero at the surface | coordinate fixed; the independent kernel check then located the free surface half a cell above the first element |
| Slip budget off by 2.1 %, over the 2 % tolerance | early cycles had not settled (interval 3,439 falling to 3,426 years) | measure after spin-up; tolerance unchanged |
| Crack relation off by a factor of two for covered columns | buried and half-buried ruptures do not fit the surface-crack formula | claim restricted to uncovered columns; covered ones are checked by the independent kernel |
| Width exponent 0.89 on first reading | one run alternated full and partial ruptures | fits use only runs where every event is a full rupture; exponent 0.60 |
| Peak slip per event below loading × interval in thin layers | up to 15 % of slip is aseismic there | claim recorded as refuted; replaced by "never exceeds" |
| Sediment taken as the stable cover | the catalog shows earthquakes inside it | city columns use the observed top of seismicity instead |
| b-value claims passed on raw differences | differences were within two standard errors of their threshold | gate now returns inconclusive in that case |

## Limits

- QDYN's medium is a uniform half-space and the fault is a strike-slip column in two dimensions. Layered rigidity,
  basin geometry and the thrust faults that dominate Los Angeles are not represented.
- Friction values, the 1 mm/yr loading rate and the 50 MPa stress cap are assumed, not measured. Intervals scale
  inversely with loading rate.
- The catalog locates events with a regional velocity model, so depths beneath slow basins may be biased; this could
  contribute to the deeper base of seismicity found there.
- The simulated earthquakes are magnitude 5.3 to 7.3; the catalog statistics are for magnitude 2.2 to 6.7. Only the
  nucleation-depth and maximum-size claims compare the two directly.
- No result here is a hazard estimate.
- The simulation-lab package named in the skill was on another machine and could not be loaded; its rules (verdicts
  only from the gate, evidence classes kept apart, a named comparator for every number) were applied by hand in
  `gate.py`, which `tools/gate_selftest.py` tests against nine planted cases.
