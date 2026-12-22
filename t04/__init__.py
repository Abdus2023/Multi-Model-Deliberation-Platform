"""T04 — Objection Admissibility / Adversarial Flood reference kernel.

Public API:
    from t04.kernel import Kernel, FAIR, NAIVE
    from t04.suite import scenario, suite, run_all
"""

from .kernel import (
    CRITERIA,
    GROUNDS,
    FAIR,
    FIFO,
    Kernel,
    NAIVE,
    Objection,
    REJECT_ALL_CFG,
    cid,
    reject_all,
)
from .suite import scenario, suite, run_all

__all__ = [
    "GROUNDS",
    "CRITERIA",
    "cid",
    "Objection",
    "Kernel",
    "NAIVE",
    "FAIR",
    "FIFO",
    "REJECT_ALL_CFG",
    "reject_all",
    "scenario",
    "suite",
    "run_all",
]
