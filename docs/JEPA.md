# Automated validation and upgrade of JEPA world models

A JEPA predicts its own learned representation, so its training loss is graded against a target it also chooses.
This program examines a JEPA from outside, against orbital physics and flown JPL trajectories,
and uses that examination to improve the model automatically.

**Result.** Starting from a small LeWorldModel-style baseline that fails 13 to 14 of 17 checks, the loop found a recipe
that passes all 17. Position error after 120 days fell from 0.53 to 0.044 AU (a perfect model scores 0.019 with the
same noisy sensors). Eight copies retrained on unused seeds all passed.

## Use

```bash
pip install -r jepa/requirements.txt
```

| Command | Purpose | Time on 4 cores |
|---|---|---|
| `python3 -m jepa verify` | examine the shipped model on unseen data; non-zero exit on failure | 4 s |
| `python3 -m jepa faults` | plant 11 defects and require each to be caught | 3 min |
| `python3 -m jepa certify` | retrain the recipe on 8 new seeds and examine each copy | 2 min |
| `python3 -m jepa evolve -n 3` | search for a better recipe; promote only on confirmed evidence | 4 to 10 min per generation |
| `python3 -m jepa status` | version and history | 1 s |

To examine a different model, write a factory returning an object with `encode(obs) -> latent` and
`predict(latent, burn) -> latent`, then run `python3 -m jepa verify --adapter my_module:make_model`.
The exam is this spacecraft task: the model must accept its 40 sensor channels and 2 burn components.

## What recent work implies for testing

| Finding | Consequence here |
|---|---|
| Every global optimum of a JEPA or LeJEPA loss can discard the information a task needs ([2612.26987](https://arxiv.org/abs/2612.26987)) | the loss is never a criterion; a loud, irrelevant background is built into the sensors as a trap |
| Rank, covariance and probe accuracy do not certify an out-of-distribution score, which can even be inverted ([2612.41268](https://arxiv.org/abs/2612.41268)) | those are diagnostics only; surprise is tested directly |
| Latents are defined only up to a rotation ([2612.24874](https://arxiv.org/abs/2612.24874)) | mixing an encoder and predictor from different versions is a planted fault |
| SIGReg gives a stable two-term objective ([2511.08544](https://arxiv.org/abs/2511.08544), [2603.19312](https://arxiv.org/abs/2603.19312)) | the baseline; surprise tests follow the second paper |
| Residual prediction ([2612.30832](https://arxiv.org/abs/2612.30832)), multi-step rollout with inverse dynamics ([2612.40732](https://arxiv.org/abs/2612.40732)), PairSIGReg ([2612.24874](https://arxiv.org/abs/2612.24874)) | candidate upgrades for the loop |

The upgrades are small adaptations of those ideas, so results here say nothing about the papers' own systems.
The December 2026 items are recent preprints; only 2612.26987 and 2612.24874 were read beyond the abstract, and those in part.

## The test world

A spacecraft orbits the Sun between 0.45 and 2.4 AU and fires random burns of up to 3 km/s per axis. The model sees 16 position
channels, 16 Doppler channels and 8 background channels, noisy and mixed together. One step is 10 days, matching the
JPL data. The planar, Sun-only physics stays within 0.0034 AU of Curiosity, InSight and Perseverance over 120 days,
about 13 times finer than the model's own error.

## Checks

Limits were set as usefulness targets before any recipe met them, after a one-seed pilot. Values are from
eight copies trained on seeds the search never used (`results/jepa_certificate.csv`).

| | Check | Median | Worst | Limit |
|---|---|---|---|---|
| W1 | world: energy drift over 240 days of coasting | 1.6e-07 | 2.5e-07 | < 1e-05 |
| W2 | world: worst 120-day position error against JPL flown trajectories (AU) | 0.0034 | 0.0034 | < 0.005 |
| I1 | information: unexplained variance of position read from the latent | 0.00033 | 0.00037 | < 0.01 |
| I2 | information: unexplained variance of velocity read from the latent | 0.00059 | 0.0007 | < 0.02 |
| D1 | dynamics: 120-day rollout position error with burns, median (AU) | 0.045 | 0.046 | < 0.1 |
| D2 | dynamics: the same error relative to straight-line motion from the true state | 0.03 | 0.032 | < 0.25 |
| D3 | dynamics: 120-day rollout velocity error, median (km/s) | 1.4680 | 1.5030 | < 3 |
| A1 | action: effect of a changed burn, regression slope against truth, distance from 1 | 0.031 | 0.05 | < 0.1 |
| A2 | action: effect of a changed burn, unexplained variance | 0.036 | 0.046 | < 0.1 |
| P1 | physics: energy change over a coasting rollout, relative, median | 0.057 | 0.064 | < 0.1 |
| P2 | physics: angular momentum change over a coasting rollout, relative, median | 0.03 | 0.033 | < 0.05 |
| S1 | surprise: AUROC for a 0.1 AU teleport | 0.9999 | 0.9998 | > 0.95 |
| S2 | surprise: AUROC for an unreported 3 km/s burn | 0.9998 | 0.9996 | > 0.95 |
| S3 | surprise: false alarms at a threshold calibrated to 5% | 0.049 | 0.052 | < 0.07 |
| C1 | planning: median miss after planning 60 days of burns (AU) | 0.018 | 0.021 | < 0.05 |
| C2 | planning: that miss relative to coasting | 0.24 | 0.27 | < 0.35 |
| T1 | flown: 80-day coasting position error on JPL trajectories, median (AU) | 0.023 | 0.026 | < 0.08 |

A physics oracle that inverts the sensors passes every check, so the exam can be passed; an untrained network fails.

## Do the checks catch real faults?

All 11 planted faults were caught and the sound model was accepted (`results/jepa_faults.csv`).

| Fault | Training loss | Rank | SIGReg | Checks failed |
|---|---|---|---|---|
| sound model: no defect | 0.00143 | 12.9 | 5.83 | none |
| collapse: nothing in the loss prevents a constant latent | 1.04e-05 | 29.6 | 112.05 | I1 I2 D1 D2 D3 A1 A2 P1 P2 S1 S2 C1 C2 T1 |
| background only: encoder keeps the loud predictable background and drops the spacecraft | 0.000261 | 12.4 | 6.12 | I1 I2 D1 D2 D3 A1 A2 P1 S1 S2 C1 C2 T1 |
| blind to velocity: encoder ignores the Doppler channels | 0.000361 | 11.2 | 7.37 | I1 I2 D1 D2 D3 A1 A2 P1 S1 S2 C1 C2 T1 |
| ignores burns: predictor never receives the action | 0.00291 | 10.7 | 7.47 | D1 D3 A1 A2 S2 C1 C2 |
| shuffled time: training pairs a state with another episode's future | 3.85e-05 | 11.0 | 104.67 | I1 I2 D1 D2 D3 A1 A2 P1 P2 S1 S2 C1 C2 T1 |
| wrong gravity: training world has 20% stronger gravity | 0.00176 | 12.3 | 6.16 | D1 D2 D3 A2 P1 C1 C2 T1 |
| burn sign flipped: action convention reversed after an interface change | (same model) | 12.9 | 5.83 | D1 D2 D3 A1 A2 S1 S2 C1 C2 |
| burn off by 20%: action unit or scale error | (same model) | 12.9 | 5.83 | A1 |
| nothing moves: predictor returns its input | (same model) | 12.9 | 5.83 | D1 D2 D3 A1 A2 S1 S2 C1 C2 T1 |
| mixed versions: new encoder deployed with the old predictor | (same model) | 13.0 | 5.40 | D1 D2 D3 A1 A2 P1 P2 S1 S2 C1 C2 T1 |
| damaged weights: 5% noise on every weight | (same model) | 12.9 | 5.93 | D3 P1 P2 C2 |

**Internal measures would have misled us.** The model that sees only the background has a training loss five times
*lower* than the sound one, with matching rank and SIGReg, yet knows nothing about the spacecraft. In the other direction, the
physics oracle's latent looks unhealthy (effective rank 2.5, SIGReg 21) although it is the best model.

The checks have a margin, so a burn-scale error is noticed by them only at about 20%. A second test covers the shipped
file: it must reproduce its certified values to 1%, which catches a burn-scale error of 1%.

## How the loop decides

1. **Propose** every recipe one step away from the champion, and a combination of the best three.
2. **Screen** each on 2 seeds shared with the champion.
3. **Confirm** the best on 6 new seeds, paired against the champion retrained on the same seeds.
4. **Promote** only if error falls by over 5%, a paired t-test passes a significance budget that totals 5% over all
   generations, and the checks do not object. A released champion's successor must pass every check on at least as many seeds.
5. **Record** every decision in `jepa/registry/ledger.jsonl`. The first confirmation seed ships, not the luckiest.

| Generation | Change | Error change | p (needed) | Outcome | Error, AU |
|---|---|---|---|---|---|
| 0 | baseline |  |  | v1, 0 of 6 seeds pass all | 0.53024 |
| 1 | rollout 1 -> 2 + residual False -> True + width 128 -> 256 | -28% | 1.48e-05 (0.0304) | v2, 0 of 6 seeds pass all | 0.36465 |
| 2 | lam 0.1 -> 0.03 + rollout 2 -> 4 + inverse 0.0 -> 0.1 | -64% | 7.68e-07 (0.0076) | v3, 0 of 6 seeds pass all | 0.13114 |
| 3 | lam 0.03 -> 0.01 + rollout 4 -> 8 | -53% | 2.96e-05 (0.00338) | v4, 5 of 6 seeds pass all | 0.05849 |
| 4 | lam 0.01 -> 0.003 + zdim 16 -> 32 | -28% | 0.000865 (0.0019) | v5, 6 of 6 seeds pass all | 0.0438 |
| 5 | none screened better |  |  | stopped |  |

Generation 5 found nothing better and stopped. Three things stood out in the final recipe:

- Predicting the change in the latent is essential: without it, screening error was 6.7 times higher.
- SIGReg is still needed, but at 3% of the baseline weight. With it removed, all 4 of 4 seeds failed.
- PairSIGReg did not help here (8% worse in the last screen, on 2 seeds).

Editing the world or the checks voids the certificate: `verify` fails until `certify` is rerun.
On GitHub, every pull request touching this code runs the unit tests, `verify` and `faults`. The upgrade loop runs on
request and uploads its result for a person to review; it does not commit by itself.

## Limits

- One simulated task with vector sensors and a 169,000-parameter model. It does not test pixels or large pretrained models such as V-JEPA 2.
- The flown trajectories are real but the sensor readings along them are simulated.
- The promotion rule changed once during development. The first version let a single marginal check veto a 30% gain
  over a champion that was failing most checks. That run was discarded and restarted from the baseline on new seeds.
- After the search, the false-alarm check S3 was given four times more data to remove chance failures, and the model
  was recertified on new seeds. The history above was run with the smaller sample.
- The search is greedy, and rollout length, width, latent size and SIGReg weight all ended at the edge of the allowed range. Better recipes may lie beyond it.
- A slightly wrong world is hard to notice from one step: 10% stronger gravity gives a surprise AUROC of only about 0.7.
