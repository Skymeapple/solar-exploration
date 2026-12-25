# Ocean circulation, ocean temperature and their effect on climate

A simulation study using established models: the [Veros](https://veros.readthedocs.io) ocean
general circulation model (a Python port of pyOM2), the [climlab](https://climlab.readthedocs.io)
energy-balance climate model, and the TEOS-10 seawater library (GSW) as an independent reference
for the equation of state. Observed sea-surface temperature (NOAA OISST v2.1) is used as a
reality check for the climate model.

## Main findings

1. **The simulated circulation obeys the physical laws it should.** Heat and salt are conserved to
   round-off, the heat budget closes, and the gyres, the vertical shear and the Southern Ocean
   overturning match Sverdrup balance, thermal wind and the zonal momentum balance (table below).
2. **Results do not depend on the time step.** Halving it changes transports by less than 0.1 %.
   Doubling the resolution changes the overturning by 6 % after 20 years.
3. **Wind over the Southern Ocean and an open circumpolar passage set the deep circulation.**
   Closing the passage removes the circumpolar current (222 → 6 Sv), weakens the northern
   overturning by 40 % and reverses the cross-equatorial heat transport from northward to southward.
4. **Freshening or warming the northern sinking region weakens the overturning.** 0.1 Sv of
   freshwater cuts it by 42 % and the cross-equatorial heat transport by 44 %; a surface warming
   of 2 K (4 K in the far north) cuts it by 57 % after 50 years.
5. **Ocean heat transport matters for climate.** In the energy-balance model, removing it warms the
   tropics by 1.7 K and cools 50–70°N by 4.8 K, moving the northern ice edge from 74°N to 66°N.
   Removing only the cross-equatorial (overturning) part cools 50–70°N by 0.9 K and warms 50–70°S
   by 2.6 K; the atmosphere compensates 43 % of the lost transport at the equator.

6. **A realistic global ocean run agrees with observations and with the idealised results.** Its
   zonal-mean surface temperature is within 0.9 K of satellite observations, its Atlantic
   overturning is 15.7 Sv, its peak heat transport is 1.4 PW, and 2 K of surface warming weakens
   the overturning by 28 % in 20 years.

The main ocean model is an idealised single-basin sector, not the real ocean, and its deep ocean is
not in equilibrium after 150 years. See [Limitations](#limitations) before using any absolute number.

## What was simulated

**Ocean (Veros 1.7.0, `oceansim/sector.py`).** The standard Veros `ACCSetup`, extended with
switches for the experiments: a 60°-wide basin from 40°S to 44°N with a re-entrant channel south
of 20°S (an idealised Atlantic plus Southern Ocean), 2060 m deep, 15 levels, 2° resolution.
Zonal wind stress is prescribed, surface temperature is restored to a prescribed profile on a
30-day time scale, and eddies are parameterised (Gent–McWilliams with an eddy-energy closure).
A realistic global setup is used as a cross-check (see below).

| Run | Change from control | Length |
|---|---|---|
| Control | — | 150 years |
| Southern wind ×1.5 | wind stress south of the basin scaled by 1.5 | years 101–150 |
| Freshwater hosing | 0.1 Sv added north of 30°N, compensated elsewhere | years 101–150 |
| Warming | restoring temperature +2 K, rising to +4 K at the northern wall | years 101–150 |
| No wind | wind stress removed everywhere | 80 years from rest |
| Passage closed | land bridge across the channel | 70 years from rest |
| Half time step | all time steps halved | 20 years from rest |
| 1° resolution | grid spacing halved (viscosity scales with the grid) | 20 years from rest |

The three branch experiments start from the control's year-100 restart file and are compared with
the control over the same years (141–150), so the control's remaining drift cancels.

**Climate (climlab 0.9.2, `oceansim/climate.py`).** A one-dimensional energy-balance model:
absorbed sunlight, outgoing longwave radiation linear in temperature, ice–albedo feedback, and
diffusive atmospheric heat transport. Ocean heat transport is prescribed as a flux convergence
with an observed-like shape (1.8 PW peak, 0.4 PW northward across the equator). The overturning
experiments enter by scaling the cross-equatorial part.

## Validation against physical laws

Diagnosed from the control, years 91–100 (`figures/fig2_physical_laws.png`):

| Law | Test | Result |
|---|---|---|
| Heat conservation | no surface flux: change in total heat content | relative change ~1e-15 |
| Heat budget | content change vs. integrated surface flux | closes to ~1e-12 |
| Salt conservation | compensated hosing: change in total salt | closes to 1e-5 (round-off limit) |
| Rest state | stratified, unforced ocean | stays exactly at rest |
| Sverdrup balance | gyre transport vs. wind-stress curl | slope 0.87, r = 0.99 |
| Thermal wind | f ∂v/∂z vs. −(g/ρ₀) ∂ρ/∂x below 250 m | slope 0.99, r = 0.94 |
| Channel momentum balance | deep northward transport vs. wind stress | 0.80 of frictionless theory, 1.02 with lateral friction |
| Heat transport closure | transport implied by surface flux at the northern wall | residual 0.003 PW (peak 0.23 PW) |
| Equation of state | Veros vs. TEOS-10 expansion coefficients | within 10 % |
| Restart | split run vs. continuous run | identical to 1e-10 |

Two deviations are explained rather than hidden:

- Thermal wind fails above about 150 m (r < 0.3). That is the wind-driven Ekman layer, where
  friction, not geostrophy, balances the flow. It is also weaker between 1100 and 1300 m
  (r ≈ 0.7), where the shear itself is small.
- The channel overturning is 20 % below the frictionless Ekman prediction. With no bottom
  topography, the model's large lateral viscosity takes up part of the wind stress; including
  that term closes the balance to 2 %.

![Physical-law checks](figures/fig2_physical_laws.png)

## Numerical tests

`tests/` holds 19 automated tests (about one minute): seven run short Veros simulations against
the conservation and balance laws above, seven check the analysis functions on synthetic fields
with known answers, and five check the energy-balance model (energy conservation, balance at the
top of the atmosphere, transport equal to integrated net radiation, sign of the response to
removing ocean transport).

| Convergence test, years 16–20 | Control | Test | Difference |
|---|---|---|---|
| Half time step: circumpolar transport | 250.98 Sv | 251.00 Sv | 0.004 % |
| Half time step: overturning | 20.44 Sv | 20.43 Sv | 0.08 % |
| Half time step: zonal-mean SST | | | 0.011 K rms |
| 1° grid: circumpolar transport | 251.0 Sv | 252.0 Sv | 0.4 % |
| 1° grid: overturning | 20.44 Sv | 19.22 Sv | 6 % |
| 1° grid: zonal-mean SST | | | 0.39 K rms |

The resolution test covers only the first 20 years (a 1° year costs seven times a 2° year), so it
tests the upper-ocean adjustment, not the equilibrium.

## Control state

Years 91–100 (`figures/fig1_control_state.png`):

| Quantity | Value |
|---|---|
| Circumpolar transport | 206 Sv, still falling by about 50 Sv per century |
| Northern overturning (residual) | 15.5 Sv, falling by 1.8 Sv per century |
| Subtropical / subpolar gyre | +37 / −38 Sv |
| Peak northward heat transport | 0.23 PW at 32°N; 0.15 PW across the equator |
| Net surface heat flux | +0.7 W m⁻² (from −57 W m⁻² in year 1) |
| Deep temperature (below 1000 m) | 2.9 °C, warming by 0.8 K per century |

![Control state](figures/fig1_control_state.png)

## Experiments

Changes relative to the control over the same years. Interannual variability of the control is
below 0.03 Sv, so every change listed is far outside the noise.

| Experiment | Circumpolar transport | Northern overturning | Heat transport at equator | SST north of 30°N |
|---|---|---|---|---|
| Southern wind ×1.5 | +62 Sv (+34 %) | +1.1 Sv (+7 %) | 0.14 → 0.20 PW | +0.11 K |
| Freshwater hosing 0.1 Sv | +9 Sv | −6.5 Sv (−42 %) | 0.14 → 0.08 PW | −0.10 K |
| Warming +2 K (+4 K north) | +21 Sv | −8.8 Sv (−57 %) | 0.14 → 0.08 PW | +2.8 K |
| No wind | −190 Sv (217 → 26) | −2.4 Sv (−15 %) | 0.16 → 0.08 PW | −0.26 K |
| Passage closed | −216 Sv (222 → 6) | −6.6 Sv (−40 %) | 0.17 → −0.11 PW | −0.63 K |

- **Wind.** The wind-driven transport in the channel rises by 1.49, as the 1.5× stress demands.
  The circumpolar current rises by only 1.34 because parameterised eddies strengthen by 1.19 and
  offset part of the increase. Real-ocean models with resolved eddies show stronger
  compensation; here the flat bottom leaves friction to set the current.
- **Hosing.** The overturning falls for about 30 years and then levels off at 8.9 Sv. Surface
  temperature changes are small (−0.8 K at 27°N, +0.4 K at 41°N) because the model restores
  surface temperature; the heat transport change is the meaningful output.
- **Warming.** The overturning collapses to 3.5 Sv within four years of the abrupt warming and
  recovers to 6.7 Sv by year 150. The ocean takes up 340 ZJ more than the control over 50 years
  (4.0 W m⁻² on average, 7.8 in the first decade and 2.2 in the last), and thermal expansion
  raises sea level by 0.24 m.
- **No wind and closed passage.** Both lose the Southern Ocean upwelling cell (6.4 → 0.2 Sv) and
  cool the whole ocean by 0.8–1.0 K. With the passage closed, a southern sinking cell replaces
  the cross-equatorial one and the southern channel warms by up to 1.8 K. Both runs started from
  rest and are compared with the control at years 61–80, earlier in the adjustment than the
  branch experiments.

![Experiment time series](figures/fig4_experiment_timeseries.png)
![Overturning](figures/fig5_overturning.png)
![Heat transport and SST](figures/fig6_heat_transport_sst.png)

## Effect on climate

The reference energy-balance climate has a global mean of 14.0 °C, ice edges at 64°S and 74°N and
a peak atmospheric transport of 3.9 PW. It is 2.7 K colder than observed SST between 50°S and
50°N.

| Scenario | Tropics | 50–70°N | 50–70°S | Northern ice edge |
|---|---|---|---|---|
| All ocean heat transport removed | +1.7 K | −4.8 K | −0.5 K | 74°N → 66°N |
| Cross-equatorial part removed | +0.2 K | −0.9 K | +2.6 K | unchanged |
| Cross-equatorial part halved | +0.1 K | −0.4 K | +1.3 K | unchanged |
| Reduced by 44 % (Veros hosing result) | +0.1 K | −0.4 K | +1.3 K | unchanged |

When the cross-equatorial ocean transport (0.4 PW) is removed, the atmosphere carries an extra
0.17 PW northward across the equator. The southern warming is amplified by sea-ice retreat
(64°S → 68°S).

![Climate impact](figures/fig7_climate_impact.png)

## Cross-check with a realistic global ocean

The idealised sector cannot be compared with observations, so the same questions were put to
Veros' standard global 4° setup (real coastlines and depths, 15 levels, observed wind, heat-flux
and salinity climatologies). It was run for 40 years from observed temperature and salinity,
with a +2 K surface-warming branch over years 21–40 (`run_global.py`, `make_global_report.py`,
`results/global_summary.json`).

| Quantity, years 31–40 | Veros global 4° | Observed (approximate) |
|---|---|---|
| Zonal-mean SST vs. NOAA OISST | rms difference 0.94 K, bias −0.23 K, r = 0.999 | — |
| Atlantic overturning | 15.7 Sv | about 17 Sv |
| Peak northward heat transport | 1.41 PW at 20°N | 1.5–2 PW |
| Peak southward heat transport | 0.94 PW at 16°S | about 1 PW |
| Atlantic heat transport at 26°N (resolved flow only) | 0.80 PW | about 1.2 PW |
| Drake Passage transport | 97 Sv | 135–170 Sv |
| Heat transport closure at the northern boundary | residual 0.0001 PW | — |

- **Warming.** Raising the surface temperature target by 2 K weakens the Atlantic overturning
  from 15.7 to 11.3 Sv (−28 %) within 20 years, with the same sign as the sector experiment
  (−57 % after 50 years with extra polar warming). The ocean takes up 4.5 W m⁻² more than the
  control (970 ZJ in 20 years) and thermal expansion raises sea level by 0.13 m.
- **Climate.** Feeding the simulated global heat transport into the energy-balance model in
  place of the prescribed profile cools the tropics by 1.2 K and warms 50–70°N by 6.4 K
  relative to no ocean transport. The northern figure includes the loss of the model's Arctic
  ice cap (66°N → none), an abrupt ice–albedo transition that this simple model exaggerates.

The model is still adjusting after 40 years (net surface flux +2.5 W m⁻², mean temperature
drifting by 0.5 K per century), and at 4° it under-resolves boundary currents, which is one
reason the Drake Passage and Atlantic heat transports are low.

![Global cross-check](figures/fig8_global.png)

## Limitations

- **Idealised geometry.** One 60°-wide, 2-km-deep basin with a flat bottom. Heat transport
  (0.23 PW) is several times smaller than the observed Atlantic's, and the circumpolar transport
  (about 200 Sv) is above the observed 135–170 Sv because there is no topography to slow it.
- **Not in equilibrium.** The deep ocean needs thousands of years; these runs cover 150. The
  control still drifts, which is why experiments are compared with the control over the same
  years. The no-wind and closed-passage numbers are 70–80-year transients.
- **Surface temperature is restored.** There is no interactive atmosphere, so ocean surface
  temperature cannot respond freely, and salinity starts uniform.
- **The ocean-to-climate link is one-way.** The sector's heat transport is too small to drive
  the climate model directly, so only the fractional change from the hosing run is carried
  over. The global run's transport is used directly, but the climate does not feed back on the
  ocean in either case.
- **The climate model is one-dimensional**, with no clouds, seasons or dynamics, and it has more
  than one equilibrium near the chosen diffusivity. Perturbation runs start from the reference
  state for that reason.

## Reproducing

```bash
pip install -r requirements.txt
```

```bash
python -m pytest tests
```

```bash
./run_all.sh
```

```bash
python make_report.py runs results/oisst_zonal_mean.nc
```

```bash
python run_global.py global/g_a g_a 20 && python run_global.py global/g_b g_b 20 0 global/g_a/g_a.restart.h5 && python run_global.py global/g_warm g_warm 20 2 global/g_a/g_a.restart.h5
```

```bash
python make_global_report.py global
```

`run_all.sh` runs the nine simulations in `./runs` and lists the configuration of each. A single
run is `python run_experiment.py OUTDIR '{"name": ..., "years": ...}'`; the keys are `so_wind`,
`nh_wind`, `hosing_sv`, `warming`, `polar_amp`, `close_drake`, `dt_factor`, `res` and `restart_in`
(see `DEFAULTS` in `oceansim/sector.py`). A 2° model year
takes a little over a minute on one core. Do not run `make_report.py` on output a simulation is
still writing: the HDF5 lock stops the model.

`results/summary.json` holds every number quoted here; `results/timeseries_*.csv` hold annual
series for each run. `fetch_reduce_oisst.py` rebuilds the observed zonal-mean SST from 36 daily
OISST fields (2013, 2016, 2019).
