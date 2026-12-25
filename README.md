# Solar exploration

Raptor-class rocket engine design and digital verification, leading to a vehicle and mission study for Mars and the wider solar system.

## The simulator

A Lean 4 program covering engine thermochemistry, compressible nozzle flow, N-body orbital mechanics and
Earth-Mars mission analysis. Every run repeats all experiments and checks them against exact solutions,
an independent code (Cantera), JPL ephemerides and flown spacecraft trajectories.
Results and analysis: **[docs/REPORT.md](docs/REPORT.md)**.

Install [elan](https://github.com/leanprover/elan), then from the repository root:

```bash
lake build
```

```bash
.lake/build/bin/solar
```

The run takes a few seconds, writes `results/*.csv`, and exits non-zero if any check fails.
Pass `engine`, `gas` or `orbit` to run one part.

The proofs are a separate package because they need Mathlib (a download of several GB):

```bash
cd proofs && lake exe cache get && lake build
```

| Path | Contents |
|---|---|
| `Solar/Kernels.lean` | formulas written once for any number type; run on `Float`, proved on `ℝ` |
| `Solar/Engine.lean`, `GasDyn.lean`, `Orbit.lean` | the physics models |
| `Solar/Exp/` | the experiments and their acceptance criteria |
| `proofs/` | theorems about the kernels, with an axiom audit |
| `data/ref/` | reference data; regenerate with `tools/fetch_*.py` and `tools/gen_cantera_ref.py` |
| `tools/mutation_test.py` | plants physics bugs and requires the checks to catch them |
| `tools/plots.py` | figures in `docs/` |

## The I Ching

A separate, self-contained Lean 4 library in `IChing/` models the Book of Changes (易經) and proves its
combinatorial structure. It imports nothing; every case analysis is replayed by Lean's kernel, and the
build fails if any theorem uses `sorry` or `native_decide` (`IChing/Audit.lean`). `lake build` checks it.

```bash
.lake/build/bin/iching
```

```bash
.lake/build/bin/iching show 11
```

```bash
.lake/build/bin/iching cast
```

The first prints the 64 hexagrams, the second one hexagram with its related hexagrams, the third consults
the oracle with yarrow stalks (add a number to make the cast repeatable).

| File | What is defined | What is proved |
|---|---|---|
| `IChing/Basic.lean` | lines, the 8 trigrams, hexagrams; complement 錯, inverse 綜, nuclear 互, changing lines 變 | |
| `IChing/KingWen.lean` | the King Wen sequence with names | it lists all 64 hexagrams once each; its 32 pairs are inversions, or complements for the 8 symmetric hexagrams (非覆即變) |
| `IChing/Structure.lean` | binary (Fu Xi) order, the 12 sovereign hexagrams, Earlier and Later Heaven trigram arrangements | the symmetries are involutions and commute; complement is `63 − n` in binary; nuclear hexagrams number 16 and iterate to 乾, 坤, 既濟 or 未濟; any hexagram changes into any other; the Luo Shu is a magic square |
| `IChing/Divination.lean` | the yarrow-stalk procedure, three coins, readings | every division of the 49 stalks yields 6, 7, 8 or 9; the odds are 1:5:7:3 for stalks and 1:3:3:1 for coins; the 4096 readings correspond one to one with ordered pairs of hexagrams |

The library covers the structure of the hexagrams and the mechanics of consultation. It does not contain
the text of the judgments and line statements, and it makes no claim about what a reading means.
The King Wen table was also compared entry by entry with Wikipedia's list of hexagrams.
