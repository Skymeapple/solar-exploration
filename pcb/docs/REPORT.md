# Multilayer PCB: electromagnetic and thermal study

Twelve numerical experiments on a 1.6 mm FR-4 multilayer board, run with four established open
solvers. Each experiment tests one physical principle, states a prediction, and is checked against
an exact solution, a second independent solver, or published measurement charts.
**74 of 74 acceptance checks pass** ([results/verification.csv](../results/verification.csv));
four deliberately planted errors are all caught
([results/negative_controls.csv](../results/negative_controls.csv)).

**What this is not.** No hardware was built or measured. "Experiment" here means a controlled
numerical experiment. The only link to bench measurement is the IPC-2221 trace-heating chart (T3),
and that agreement is within a factor of two, not a few percent. Material constants are typical
handbook values, not measured for a particular laminate.

## Tools

| Solver | Version | Method | Used for |
|---|---|---|---|
| openEMS | 0.37 (built from source) | 3-D FDTD, full-wave | plane resonances, microstrip, split ground plane |
| GetDP + Gmsh | 3.2.0 / 4.12.1 | finite elements | 2-D field solver for line impedance and coupling; heat conduction in 2-D, axisymmetric and 3-D; coupled current flow and heating |
| ngspice | 42 | circuit simulation | crosstalk waveforms, plane L-C grid, supply impedance |

## Reference board

1.6 mm FR-4, εr = 4.3, 35 µm copper. Four layers: signal / 0.2 mm prepreg / plane / core / plane /
0.2 mm prepreg / signal. Thermal: copper 385 W/m/K; FR-4 0.3 W/m/K through the thickness and
0.8 W/m/K in plane; 10 W/m²/K on each face (natural convection plus radiation).

## Results

### Electromagnetic

| # | Principle tested | Reference | Result |
|---|---|---|---|
| E1 | Line impedance follows from the 2-D static field | Exact conformal-mapping solution for stripline | FEM error falls from 8×10⁻⁴ to 1.5×10⁻⁵ with mesh refinement; under 3×10⁻⁴ for w/b from 0.1 to 2 |
| E2 | Microstrip is quasi-TEM with 1 < ε_eff < εr | Hammerstad-Jensen formula; 3-D FDTD | FEM within 0.06 % (Z0) and 0.3 % (ε_eff) of the formula; FDTD 52.3 Ω vs FEM 52.4 Ω |
| E3 | Inductive and capacitive coupling cancel at the far end only in a uniform dielectric | Weak-coupling theory vs exact modal circuit | Stripline: the two coupling ratios agree to 7×10⁻⁷, far-end crosstalk zero. Microstrip: far-end pulse negative, matches theory to 0.04 % |
| E4 | A plane pair is a cavity, f = c/(2√εr)·√((m/a)²+(n/b)²) | Exact | FDTD within 0.05 %, ngspice L-C grid within 0.15 %, four modes |
| E5 | Return current flows under the trace; a slot in its path adds inductance | Energy conservation; solid-plane control | Slot adds 1.5 nH and raises reflection at 3 GHz from −51 dB to −11 dB |
| E6 | A capacitor is a series R-L-C; unequal capacitors in parallel anti-resonate | Independent admittance calculation; resonance formulas | ngspice matches to 1.3×10⁻⁵; both anti-resonances within 2 % of formula |

![line impedance and crosstalk](em_lines.png)

**Crosstalk (E3).** On the outer layer with 50 Ω traces, near-end crosstalk is 4.1 % of the signal
at a gap of one trace width, 1.7 % at two, 0.9 % at three and 0.4 % at five. Far-end crosstalk on
microstrip grows with length and edge rate: 6 % at a gap of two widths for 50 mm and a 100 ps
edge, which is larger than the near-end figure. The same pair as stripline has no far-end
crosstalk at all, but 2.3 times the near-end crosstalk at equal gap-to-width ratio because the
inner-layer trace is narrower.

![crosstalk waveforms](em_crosstalk.png)

**Plane resonances (E4).** A 60 × 40 mm plane pair resonates at 1.205, 1.807, 2.172 and
2.410 GHz. Real open edges lower these by 0.2 to 1.5 %. At each resonance the impedance between the
planes reaches 50 to 150 Ω, so decoupling capacitors do nothing there.

![plane-pair impedance](em_planes.png)

**Split ground plane (E5).** A 0.5 × 10 mm slot under a 50 Ω trace, and a copper bridge across
the slot at three distances from the trace:

| Case | Excess inductance | S11 at 3 GHz | S21 at 6 GHz | Power lost at 6 GHz |
|---|---|---|---|---|
| Solid plane | 0.04 nH | −51 dB | −0.01 dB | 0.2 % |
| Slot | 1.52 nH | −11 dB | −2.2 dB | 6.7 % |
| Bridge 3 mm from the trace | 1.17 nH | −13 dB | −1.1 dB | 3.2 % |
| Bridge 1 mm from the trace | 0.58 nH | −19 dB | −0.3 dB | 0.9 % |
| Bridge 0.3 mm from the trace | 0.26 nH | −26 dB | −0.07 dB | 0.5 % |

A bridge 3 mm away recovers only a quarter of the damage. It has to be within about a millimetre
(five dielectric thicknesses) to help.

![return path](em_return_path.png)

**Supply impedance (E6).** Target 0.1 Ω from 10 kHz to 200 MHz:

| Step | Worst impedance | At | Meets target |
|---|---|---|---|
| 0. Bulk capacitor only | 5.4 Ω | 199 MHz | no |
| 1. Add 4 × 100 nF | 0.34 Ω | 4.6 MHz | no |
| 2. Add 10 × 100 nF | 0.18 Ω | 3.0 MHz | no |
| 3. Spread values: 2 × 1 µF, 6 × 100 nF, 6 × 10 nF | 0.085 Ω | 199 MHz | yes |
| 4. 2 × 1 µF, 10 × 100 nF, mounting inductance 1.0 → 0.45 nH | 0.061 Ω | 1.7 MHz | yes |

Steps 1 and 2 fail at a few MHz, where the bulk capacitor's inductance resonates against the
100 nF bank; more of the same part moves the peak but does not remove it. Adding 1 µF parts fills
that gap. On the distributed plane model, four capacitors placed at the board corners give 2.2
times the impedance of the same four placed 4 mm from the IC (20 to 300 MHz); with a 0.1 mm core
between the planes the penalty drops to 1.5 times and the impedance itself falls by 2.7 times.

![supply impedance](em_pdn.png)

### Thermal

| # | Principle tested | Reference | Result |
|---|---|---|---|
| T1 | Layers in series add as t/k, plus 1/h | Exact | 1×10⁻⁹ |
| T2 | Lateral spreading is set by sheet conductance Σkt | Exact Bessel solution for a thin plate | Copper plate: 0.02 %. Real stackups 15 mm from the source: within 1.4 % |
| T3 | Joule heating with resistance rising 0.385 %/K gives ΔT₀/(1 − αΔT₀) | Closed form; IPC-2221 chart | Feedback formula to 4×10⁻⁵. Versus the chart: ratio 0.67 to 1.73, geometric mean 1.10 |
| T4 | Coupled current flow and heating; a neck concentrates both | ρL/A; energy balance; 3-D model | Resistance to 1×10⁻⁷; power in = power out to 10⁻⁶; reduced model within 8 % of 3-D |
| T5 | A via is a copper tube in parallel with the laminate | Parallel-path formula | Exact for isothermal faces; within 5 % when fed from a pad, pitch 0.6 to 2.5 mm |
| T6 | Heat capacity delays the rise | Exact series solution for a heated slab | 6×10⁻⁶; error falls 3.6 times per halving of the time step |

**Spreading (T2).** 2 W on a 10 mm disc. Two inner planes raise the sheet conductance 22 times
and cut the peak rise from 333 K to 63 K; two more planes only reach 55 K. The thin-plate formula
is accurate away from the source but under-predicts the peak (35 K vs 63 K on four layers)
because it ignores the 0.2 mm of prepreg between the source and the first plane.

**Trace heating (T3).** At the current the IPC-2221 chart allows for a 10 or 30 K rise, the model
of a bare 1.6 mm board gives 0.7 to 1.7 times the chart rise depending on width (narrow traces run
cooler than the chart, wide ones hotter). With planes under the trace the rise is 0.3 to 0.55 times
the chart value.

![spreading and trace heating](th_spreading_trace.png)

**Power trace with a neck (T4).** 8 A through a 3 mm trace on the outer layer, 35 µm copper:

| Case | Peak rise, 3-D | Reduced model | Voltage drop |
|---|---|---|---|
| A. Uniform 3 mm trace | 18 K | 18 K | 72 mV |
| B. Neck 0.5 × 6 mm | 70 K | 73 K | 130 mV |
| C. Neck 0.5 × 2 mm | 33 K | 35 K | 92 mV |
| D. Neck 1.0 × 6 mm | 33 K | 34 K | 93 mV |
| E. Neck 0.5 × 6 mm in 70 µm copper | 26 K | 27 K | 59 mV |
| F. Case B on a two-layer board | 144 K | 155 K | 155 mV |
| G. Case F with resistance held constant | 99 K | 104 K | 110 mV |

Shortening the neck to 2 mm or widening it to 1 mm each halve the rise. Without planes the same
neck runs at 144 K above ambient, and the resistance feedback alone accounts for 45 K of that.

![power trace](th_electrothermal.png)

**Thermal vias (T5, T6).** 2 W on a 5 × 5 mm pad, 70 × 70 mm four-layer board:

| Case | Pad rise |
|---|---|
| A. No vias | 100 K |
| B. 4 vias | 61 K |
| C. 9 vias | 54 K |
| D. 16 vias | 51 K |
| E. 25 vias | 49 K |
| F. 9 vias and copper pours on both faces | 40 K |
| G. Case F on a two-layer board | 53 K |
| H. Case F with a heat sink on the back (100 W/m²/K) | 24 K |

The first nine vias remove 46 K; the next sixteen remove 5 K. Copper pours are worth 2.7 times as
much as those sixteen extra vias. For case F the pad reaches 63 % of its final rise in 55 s and
90 % in 284 s.

![vias and transient](th_vias_transient.png)

## What the validation caught

Each of these produced a wrong number that looked plausible, and each was found by a check
rather than by inspection.

| Found by | Error | Size | Fix |
|---|---|---|---|
| E1 convergence stalling | Reference formula used 120π for the impedance of free space | 0.07 % | Use μ₀c |
| E1 first run | Second-order basis functions not constrained on conductors | 6 % | Constrain them |
| E4 vs exact | openEMS places a magnetic wall half a cell inside the outermost mesh line | 1.3 % in frequency | Start the mesh half a cell outside |
| E4, open edges | Dielectric ending flush with the plane edge is averaged with air in the edge cells | resonances shifted up, not down | Extend the laminate 1 mm past the planes, as on a real board |
| Air-filled control for E5 | Trace edges between mesh lines give a comb-like strip that slows the wave | 8 % in velocity, 22 % in ε_eff | Put copper edges on mesh lines, one third of a cell inside the true edge |
| E3 stripline | ngspice's coupled-line model fails when both modes have the same velocity | meaningless waveforms | Exact even/odd-mode circuit from ideal lines |
| E4 circuit model | Loops of ideal inductors have no DC solution | solver ran without converging | Add the planes' sheet resistance |
| T4 cross-model check | Single-temperature plan-view model ignores the path through the prepreg | 16 % low on a uniform trace, 56 % low at the neck (30 K vs 70 K) | Two-temperature model, calibrated from the cross-section solution |

The last row is the one that would have mattered in a design: the first coupled model passed
its energy balance and resistance checks exactly and still under-predicted the neck temperature
by more than half. A per-length correction then over-predicted (111 K) because it ignored heat
flowing along the copper. Only the 3-D solution settled it.

## Limits

- No bench measurements. A test coupon measured with a network analyser and a thermal camera
  is the missing step.
- Conductor and dielectric loss are left out of the line and crosstalk models; FDTD copper is a
  perfect conductor.
- The 3-D reference in T4 assumes uniform current density in each section of the trace. The
  reduced model, which solves for the current, reads 3 to 8 % higher.
- Thermal vias at board level are represented by an effective conductivity under the pad.
- A single film coefficient stands for convection and radiation. Lowering it from 10 to
  7 W/m²/K raises the bare-board trace rise by 14 to 27 %.
