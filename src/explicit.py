"""Explicit scheme (paper Eq. 19): (1 + r dtau) V^{n+1} = V^n + dtau H_h V^n, discounted-payoff Dirichlet data."""

import time
from typing import Callable

import numpy as np

from src.grids import CovBox, mesh, uniform_nodes
from src.stencils import hamiltonian_asset, hamiltonian_log


def solve_explicit(
    payoff: Callable[[np.ndarray, np.ndarray], np.ndarray],
    a: float,
    b: float,
    m: int,
    n_steps: int,
    maturity: float,
    r: float,
    box: CovBox,
    coords: str = "log",
) -> dict:
    """Explicit scheme on the uniform mesh h=(b-a)/m with dtau=T/n_steps.

    coords="log": the grid is in x = ln S on [a, b] (Eq. 13); stability dtau*coeff <= h^2 (Assumption 4.2).
    coords="asset": the grid is in S on [a, b] (Eq. 10); stability dtau*coeff*b^2 <= h^2 (Eq. 62).
    Boundary data: exp(-r tau) * payoff on the boundary nodes at every time level.
    Returns the final field "V" (shape (m+1, m+1)), "h", "dtau", "cpu_seconds" and "nodes".
    """
    assert coords in ("log", "asset")
    h = (b - a) / m
    dtau = maturity / n_steps
    s_bound = b if coords == "asset" else 1.0
    assert dtau * box.stability_coeff * s_bound ** 2 <= h ** 2 * (1 + 1e-9), "explicit stability bound violated"
    nodes = uniform_nodes(a, b, m)
    x, y = mesh(nodes)
    s1, s2 = (np.exp(x), np.exp(y)) if coords == "log" else (x, y)
    v0 = payoff(s1, s2)
    boundary = np.ones_like(v0, dtype=bool)
    boundary[1:-1, 1:-1] = False
    v0_boundary = v0[boundary]

    start = time.perf_counter()
    v = v0.copy()
    v_next = v0.copy()
    inv = 1.0 / (1.0 + r * dtau)
    for step in range(1, n_steps + 1):
        if coords == "log":
            hv = hamiltonian_log(v, h, r, box)
        else:
            hv = hamiltonian_asset(v, h, r, box, nodes)
        v_next[1:-1, 1:-1] = (v[1:-1, 1:-1] + dtau * hv) * inv
        v_next[boundary] = np.exp(-r * step * dtau) * v0_boundary
        v, v_next = v_next, v
    return {"V": v, "h": h, "dtau": dtau, "cpu_seconds": time.perf_counter() - start, "nodes": nodes}
