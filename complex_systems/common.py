"""Shared helpers: check records, log binning and power-law fits."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np


@dataclass
class Check:
    quantity: str
    predicted: float
    measured: float
    tolerance: float
    kind: str = "abs"  # "abs" | "rel" | "upper" | "lower"
    note: str = ""
    passed: bool = field(init=False)

    def __post_init__(self) -> None:
        p, m, t = self.predicted, self.measured, self.tolerance
        if self.kind == "abs":
            self.passed = bool(abs(m - p) <= t)
        elif self.kind == "rel":
            self.passed = bool(abs(m - p) <= t * abs(p))
        elif self.kind == "upper":  # measured must not exceed predicted + t
            self.passed = bool(m <= p + t)
        elif self.kind == "lower":  # measured must be at least predicted - t
            self.passed = bool(m >= p - t)
        else:
            raise ValueError(self.kind)

    def to_dict(self) -> dict:
        d = asdict(self)
        for k in ("predicted", "measured", "tolerance"):
            d[k] = float(d[k])
        return d


@dataclass
class StudyResult:
    name: str
    law: str
    relevance: str
    checks: list[Check]
    figure: str | None = None
    extra: dict = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "law": self.law,
            "relevance": self.relevance,
            "passed": self.passed,
            "checks": [c.to_dict() for c in self.checks],
            "figure": self.figure,
            "extra": self.extra,
        }


def log_binned_pdf(samples: np.ndarray, bins_per_decade: int = 8, smin: float = 1.0):
    """Probability density of positive samples on logarithmic bins."""
    s = np.asarray(samples, dtype=float)
    s = s[s >= smin]
    edges = np.logspace(np.log10(smin), np.log10(s.max() * 1.0001),
                        max(2, int(np.ceil(bins_per_decade * np.log10(s.max() / smin))) + 1))
    counts, edges = np.histogram(s, bins=edges)
    widths = np.diff(edges)
    centers = np.sqrt(edges[:-1] * edges[1:])
    pdf = counts / (widths * len(samples))
    keep = counts > 0
    return centers[keep], pdf[keep], counts[keep]


def fit_power_law(x: np.ndarray, y: np.ndarray, xmin: float, xmax: float):
    """Least-squares slope of log y vs log x on [xmin, xmax]; returns (exponent, r2)."""
    m = (x >= xmin) & (x <= xmax)
    lx, ly = np.log(x[m]), np.log(y[m])
    A = np.vstack([lx, np.ones_like(lx)]).T
    coef, *_ = np.linalg.lstsq(A, ly, rcond=None)
    pred = A @ coef
    ss_res = float(np.sum((ly - pred) ** 2))
    ss_tot = float(np.sum((ly - ly.mean()) ** 2))
    return -float(coef[0]), 1.0 - ss_res / ss_tot


def savefig(fig, outdir: Path | None, name: str) -> str | None:
    if outdir is None:
        import matplotlib.pyplot as plt
        plt.close(fig)
        return None
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / f"{name}.png"
    fig.savefig(path, dpi=130, bbox_inches="tight")
    import matplotlib.pyplot as plt
    plt.close(fig)
    return path.name
