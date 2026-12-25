"""Helpers to read ASPECT 'statistics' files by column name."""
import re
import numpy as np


def read_statistics(path):
    names = {}
    rows = []
    with open(path) as f:
        for line in f:
            if line.startswith("#"):
                m = re.match(r"#\s*(\d+):\s*(.*)", line)
                if m:
                    names[int(m.group(1)) - 1] = m.group(2).strip()
            else:
                rows.append(line.replace('""', "x").split())
    ncol = max(names) + 1
    rows = [r for r in rows if len(r) == ncol]
    cols = {}
    for i, n in names.items():
        try:
            cols[n] = np.array([float(r[i]) for r in rows])
        except ValueError:
            pass  # non-numeric column (file names)
    return cols


def col(cols, *fragments):
    """Return the unique column whose name contains all given fragments."""
    hits = [n for n in cols if all(fr in n for fr in fragments)]
    if len(hits) != 1:
        raise KeyError(f"{fragments} matched {hits}")
    return cols[hits[0]]


def time_average(t, y, t0):
    """Trapezoidal time average of y(t) for t >= t0."""
    m = t >= t0
    if m.sum() < 2:
        return float(y[-1])
    return float(np.trapezoid(y[m], t[m]) / (t[m][-1] - t[m][0]))
