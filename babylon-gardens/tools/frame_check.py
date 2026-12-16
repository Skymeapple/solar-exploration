#!/usr/bin/env python3
"""tools/frame_check.py <framesdir> [thresh]
Flags raw render frames whose mean luma departs from the mean of their two neighbours by more than
`thresh` (default 1.5) while the neighbours agree with each other -- i.e. one-frame flashes from a
stale/restarted render worker. Exits 1 if any are found (delete them and re-render that shot)."""
import sys, glob, os
import numpy as np
from PIL import Image
d = sys.argv[1]; th = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
bad = []
for sd in sorted(glob.glob(os.path.join(d, 'shot*'))):
    fs = sorted(glob.glob(os.path.join(sd, 'f*.jpg')))
    L = [np.asarray(Image.open(f).convert('L').reduce(4), np.float32).mean() for f in fs]
    for i in range(1, len(L) - 1):
        nb = 0.5 * (L[i - 1] + L[i + 1])
        if abs(L[i] - nb) > th and abs(L[i - 1] - L[i + 1]) < th:
            bad.append((fs[i], round(L[i] - nb, 2)))
for f, dv in bad: print('OUTLIER', f, dv)
print(f'{len(bad)} outlier frame(s)')
sys.exit(1 if bad else 0)
