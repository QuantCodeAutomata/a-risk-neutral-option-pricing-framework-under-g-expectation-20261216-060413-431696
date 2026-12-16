"""Convergence study against a common fine-grid explicit reference (paper Section 5, Eqs. 57-58)."""

import math
import tempfile
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from src import config
from src.explicit import solve_explicit
from src.grids import CovBox, bilinear, convergence_orders
from src.implicit import solve_implicit

CACHE_DIR = Path(tempfile.gettempdir()) / "gexp_reference_cache"  # outside the repository


def target_value(v: np.ndarray, a: float, h: float, target: float = config.TARGET_S) -> float:
    """Value at (S1,S2)=(target,target) by bilinear interpolation in logarithmic coordinates."""
    return bilinear(v, a, h, math.log(target), math.log(target))


def reference_solution(
    name: str,
    payoff: Callable[[np.ndarray, np.ndarray], np.ndarray],
    box: CovBox,
    m_ref: int = config.M_REF,
    n_ref: int = config.N_REF,
    use_cache: bool = True,
) -> dict:
    """Explicit-scheme reference on the (m_ref, n_ref) grid in log coordinates (Section 5).
    Returns "V", "h" and "cpu_seconds"."""
    path = CACHE_DIR / f"{name}_{m_ref}_{n_ref}.npz"
    if use_cache and path.exists():
        data = np.load(path)
        return {"V": data["V"], "cpu_seconds": float(data["cpu"]), "h": float(data["h"])}
    res = solve_explicit(
        payoff, math.log(config.S_MIN), math.log(config.S_MAX), m_ref, n_ref, config.T, config.R, box, coords="log"
    )
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    np.savez(path, V=res["V"], cpu=res["cpu_seconds"], h=res["h"])
    return {"V": res["V"], "cpu_seconds": res["cpu_seconds"], "h": res["h"]}


def linf_error(v: np.ndarray, v_ref: np.ndarray) -> float:
    """E_{M,N} = max_{i,j} |V_{ij} - V^{ref}_{qi,qj}| with q = M_ref/M (Eq. 57); the grids are nested."""
    m, m_ref = v.shape[0] - 1, v_ref.shape[0] - 1
    assert m_ref % m == 0, "grids are not nested"
    q = m_ref // m
    return float(np.max(np.abs(v - v_ref[::q, ::q])))


def convergence_table(
    payoff: Callable[[np.ndarray, np.ndarray], np.ndarray],
    v_ref: np.ndarray,
    box: CovBox,
    ms: tuple[int, ...] = config.REFINEMENT_M,
    ns: tuple[int, ...] = config.REFINEMENT_N,
) -> pd.DataFrame:
    """Explicit and implicit schemes on the refinement sequence; one row per (scheme, M).
    Columns: scheme, M, N, h, nodes_per_direction, linf_error, order, value_at_100, abs_diff_to_reference,
    cpu_seconds, mean_policy_iterations, max_policy_iterations (linear solves per time step)."""
    a, b = math.log(config.S_MIN), math.log(config.S_MAX)
    v_target_ref = target_value(v_ref, a, (b - a) / (v_ref.shape[0] - 1))
    rows = []
    for scheme in ("explicit", "implicit"):
        errors = []
        scheme_rows = []
        for m, n in zip(ms, ns):
            if scheme == "explicit":
                res = solve_explicit(payoff, a, b, m, n, config.T, config.R, box, coords="log")
                mean_it = max_it = float("nan")
            else:
                res = solve_implicit(payoff, a, b, m, n, config.T, config.R, box)
                mean_it, max_it = float(res["iterations"].mean()), int(res["iterations"].max())
            value = target_value(res["V"], a, res["h"])
            errors.append(linf_error(res["V"], v_ref))
            scheme_rows.append({
                "scheme": scheme, "M": m, "N": n, "h": res["h"], "nodes_per_direction": m + 1,
                "linf_error": errors[-1], "value_at_100": value,
                "abs_diff_to_reference": abs(value - v_target_ref),
                "cpu_seconds": res["cpu_seconds"],
                "mean_policy_iterations": mean_it, "max_policy_iterations": max_it,
            })
        orders = [float("nan")] + convergence_orders(errors)
        for row, p in zip(scheme_rows, orders):
            row["order"] = p
        rows.extend(scheme_rows)
    return pd.DataFrame(rows)
