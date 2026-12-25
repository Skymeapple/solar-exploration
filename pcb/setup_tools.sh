#!/usr/bin/env bash
# Install the solvers this study uses on Ubuntu 24.04 (run as root). About 15 minutes,
# most of it compiling openEMS, which is not packaged for this release.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq ngspice gmsh getdp build-essential cmake git python3-venv python3-dev \
    libhdf5-dev libvtk9-dev libboost-all-dev libcgal-dev libtinyxml-dev

python3 -m venv /opt/pcbenv
. /opt/pcbenv/bin/activate
pip install -q numpy scipy matplotlib h5py cython setuptools wheel

mkdir -p /opt/src && cd /opt/src
[ -d openEMS-Project ] || git clone --recursive --depth 1 https://github.com/thliebig/openEMS-Project.git
cd openEMS-Project
./update_openEMS.sh /opt/openEMS --disable-GUI --python --njobs="$(nproc)"

echo "Done. Activate with:  . /opt/pcbenv/bin/activate"
