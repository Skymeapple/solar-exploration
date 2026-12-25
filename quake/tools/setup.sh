#!/bin/bash
# Fetch and build the two established programs this study runs, at pinned commits:
#   QDYN    quasi-dynamic earthquake-cycle simulator (github.com/ydluo/qdyn)
#   CVM-S4  SCEC Southern California velocity model with its data files (github.com/SCECcode/cvms)
# Usage: tools/setup.sh [directory]     then: export QUAKE_EXT=<directory>
# Needs gfortran, an MPI Fortran wrapper (mpif90) and Python with numpy, scipy, pandas, matplotlib, termcolor.
set -euo pipefail
EXT=${1:-${QUAKE_EXT:-$PWD/ext}}
QDYN_COMMIT=cbdadd2d98acfb3c34f381f15570d02db7bb80b2
CVMS_COMMIT=96b6263e0ff41c24041616c7a698c471c200674f
mkdir -p "$EXT" && cd "$EXT"
fetch() {   # repo, directory, commit
  if [ ! -d "$2/.git" ]; then git clone -q "https://github.com/$1.git" "$2"; fi
  git -C "$2" checkout -q "$3"
}
fetch ydluo/qdyn qdyn "$QDYN_COMMIT"
fetch SCECcode/cvms scec_cvms "$CVMS_COMMIT"
# pandas >= 3 removed read_csv(delim_whitespace=True); this only touches QDYN's Python output reader
sed -i 's/delim_whitespace=True/sep=r"\\s+"/g' qdyn/src/pyqdyn.py
(cd qdyn/src && make >/dev/null 2>&1 && ls -l qdyn)
(cd scec_cvms/src && gfortran -O2 -fPIC cvms_main.f cvms_sub.f iotxt.f -o cvms_txt 2>/dev/null && ls -l cvms_txt)
echo "export QUAKE_EXT=$EXT"
