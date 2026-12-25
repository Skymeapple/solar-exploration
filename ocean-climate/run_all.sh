#!/bin/sh
# Runs every simulation of the study in ./runs (about 2 h for the control,
# 3 h for the 1-degree run, on one core each; the runs are independent).
set -e
export OMP_NUM_THREADS=1
R="$(cd "$(dirname "$0")" && pwd)/run_experiment.py"
mkdir -p runs && cd runs
python3 "$R" nowind  '{"name":"nowind","years":80,"so_wind":0,"nh_wind":0}' > nowind.log 2>&1 &
python3 "$R" nodrake '{"name":"nodrake","years":70,"close_drake":true}' > nodrake.log 2>&1 &
python3 "$R" dthalf  '{"name":"dthalf","years":20,"dt_factor":0.5}' > dthalf.log 2>&1 &
python3 "$R" res1deg '{"name":"res1deg","years":20,"res":2}' > res1deg.log 2>&1 &
python3 "$R" ctrl_a  '{"name":"ctrl_a","years":100}' > ctrl.log 2>&1
RS='"restart_in":"ctrl_a/ctrl_a.restart.h5","years":50'
python3 "$R" ctrl_b  "{\"name\":\"ctrl_b\",$RS}" > ctrl_b.log 2>&1 &
python3 "$R" wind15  "{\"name\":\"wind15\",$RS,\"so_wind\":1.5}" > wind15.log 2>&1 &
python3 "$R" hosing  "{\"name\":\"hosing\",$RS,\"hosing_sv\":0.1}" > hosing.log 2>&1 &
python3 "$R" warming "{\"name\":\"warming\",$RS,\"warming\":2.0,\"polar_amp\":2.0}" > warming.log 2>&1 &
wait
