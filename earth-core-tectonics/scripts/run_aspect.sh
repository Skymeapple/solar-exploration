#!/bin/bash
# Run one ASPECT model inside the official geodynamics/aspect image.
#   run_aspect.sh <workdir> <prm file relative to workdir> [nproc]
# WORK (the directory mounted into the container) defaults to the parent of <workdir>.
set -e
dir=$(realpath "$1"); prm=$2; np=${3:-1}
root=${WORK:-$(dirname "$dir")}
rel=${dir#$root/}
if [ "$np" -gt 1 ]; then launcher="mpirun --allow-run-as-root -np $np"; fi
docker run --rm -u root -v "$root":/work -w /work/"$rel" geodynamics/aspect:latest \
   bash -c "$launcher aspect-release $prm > log_$(basename $prm .prm).txt 2>&1; chmod -R a+rwX ."
