#!/usr/bin/env bash
# Checks the laws on small universes (about a minute; jobs run one per core).  usage: verify.sh [workdir]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); w=${1:-$(mktemp -d)}; mkdir -p "$w"/{back,nudge,coarse,fine}
gcc -Ofast -march=native -fopenmp "$here/universe.c" -o "$w/universe" -lm
export OMP_NUM_THREADS=1; cd "$w"
p=()
./universe 4096 3 0.04 0.18 0.02  56 18 5 back   1 > back/log   & p+=($!)   # out and back
./universe 4096 3 0.04 0.18 0.02  56 18 5 nudge  2 > nudge/log  & p+=($!)   # same, control: one grain moved 2^-20 at the turn
./universe 4096 3 0.04 0.18 0.04  56 9  5 coarse 0              & p+=($!)   # energy error must fall ~4x per halving of dt
./universe 4096 3 0.04 0.18 0.01  56 36 5 fine   0              & p+=($!)
for q in "${p[@]}"; do wait "$q"; done
cat back/log nudge/log
python3 - <<'P'
import csv
def led(d): return [{k: (v if k == "hash" else float(v)) for k, v in r.items()} for r in csv.DictReader(open(d + "/ledger.csv"))]
def drift(r): return max(abs(q["H"] - r[0]["H"]) for q in r) / max(abs(q["potential"]) for q in r)
c, m, f = (drift(led(d)) for d in ("coarse", "back", "fine")); r = led("back")
mom = max(abs(q["momentum"] - r[0]["momentum"]) for q in r); hue = max(abs(q["hue_momentum"]) for q in r)
ang = max(abs(q["angular_momentum"] - r[0]["angular_momentum"]) for q in r)
print(f"energy drift / peak binding: dt=.04 {c:.1e}, .02 {m:.1e}, .01 {f:.1e}")
print(f"largest change in momentum {mom:.1e}, angular momentum {ang:.1e}, hue momentum {hue:.1e}")
assert m < 5e-3 and f < m < c and mom < 1e-6 and ang < 1e-6 and hue < 1e-6
nud = open("nudge/log").read(); lost = 4096 - int(nud.split("exactly ")[1].split("/")[0]); worst = float(nud.split("worst ")[1])
print(f"control: moving one grain by 1e-6 loses {lost} of 4096 grains, worst miss {worst:.1e}")
assert lost > 3000 and "exactly 4096/4096" in open("back/log").read()
print("ok")
P
