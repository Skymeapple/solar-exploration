"""Verification-gated study of complex-systems laws.

Each module states a law with a closed-form or exactly known prediction,
measures the same quantity by independent simulation, and reports whether
the measurement agrees within a stated tolerance. ``run_all`` runs every
study and writes results, figures and a report.
"""

STUDIES = [
    "chaos",
    "feedback",
    "synchronization",
    "phase_transitions",
    "criticality",
    "cascades",
    "percolation",
    "reliability",
]
