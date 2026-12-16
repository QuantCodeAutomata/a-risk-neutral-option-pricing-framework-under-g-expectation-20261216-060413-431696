"""Fully implicit scheme (paper Eq. 20) solved by coefficient-freezing policy iteration (Section 4.2.2)."""

import time
from typing import Callable

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve

from src import config
from src.grids import CovBox, mesh, uniform_nodes
from src.stencils import interior_differences

# neighbour offsets (di, dj) of the 8-point stencil, Eq. (21)
_OFFSETS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]


def select_policy(u: np.ndarray, h: float, box: CovBox) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Maximising endpoint control per interior node for L_h^theta u (ties: lower c11/c22, '+' for c12).
    Returns boolean arrays (c11_high, c22_high, c12_high), each of shape (M-1, M-1)."""
    d = interior_differences(u, h)
    sel11 = 0.5 * (d["dxx"] - d["dx"]) > 0.0
    sel22 = 0.5 * (d["dyy"] - d["dy"]) > 0.0
    sel12 = box.c12_high * d["dxy_plus"] >= box.c12_low * d["dxy_minus"]
    return sel11, sel22, sel12


class ImplicitSolver:
    """Fixed-mesh implicit solver for v_tau + r v - H v = 0 in log coordinates with Dirichlet or Neumann data."""

    def __init__(self, a: float, b: float, m: int, n_steps: int, maturity: float, r: float, box: CovBox) -> None:
        self.a, self.b, self.m, self.n_steps = a, b, m, n_steps
        self.h = (b - a) / m
        self.dtau = maturity / n_steps
        self.r, self.box = r, box
        self.nodes = uniform_nodes(a, b, m)
        size = m + 1
        idx = np.arange(size * size).reshape(size, size)
        self.idx = idx
        self.interior = idx[1:-1, 1:-1].ravel()
        self.boundary_mask = np.ones((size, size), dtype=bool)
        self.boundary_mask[1:-1, 1:-1] = False
        self.neighbour_idx = [
            idx[1 + di: size - 1 + di, 1 + dj: size - 1 + dj].ravel() for di, dj in _OFFSETS
        ]
        self.boundary_idx = idx[self.boundary_mask]
        self.nearest_interior = np.clip(np.arange(size), 1, m - 1)

    def _boundary_rows(self, neumann: bool) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Rows for the boundary nodes: identity (Dirichlet) or U_b - U_nearest-interior = 0 (Neumann)."""
        rows = [self.boundary_idx]
        cols = [self.boundary_idx]
        vals = [np.ones(self.boundary_idx.size)]
        if neumann:
            ii, jj = np.nonzero(self.boundary_mask)
            near = self.idx[self.nearest_interior[ii], self.nearest_interior[jj]]
            rows.append(self.boundary_idx)
            cols.append(near)
            vals.append(-np.ones(self.boundary_idx.size))
        return np.concatenate(rows), np.concatenate(cols), np.concatenate(vals)

    def assemble(self, policy: tuple[np.ndarray, np.ndarray, np.ndarray], neumann: bool = False) -> sp.csc_matrix:
        """Matrix A_h^pi = (1 + r dtau) I - dtau L_h^pi on interior nodes; boundary rows as in _boundary_rows."""
        sel11, sel22, sel12 = policy
        box, h, r, dtau = self.box, self.h, self.r, self.dtau
        c11 = np.where(sel11, box.c11_high, box.c11_low).ravel()
        c22 = np.where(sel22, box.c22_high, box.c22_low).ravel()
        c12 = np.where(sel12, box.c12_high, box.c12_low).ravel()
        ac12 = np.abs(c12)
        # coefficients lambda_{p,q} of Eq. (22) and the diagonal-neighbour rule below it
        lam = [
            (c11 - ac12) / (2 * h ** 2) + (2 * r - c11) / (4 * h),
            (c11 - ac12) / (2 * h ** 2) - (2 * r - c11) / (4 * h),
            (c22 - ac12) / (2 * h ** 2) + (2 * r - c22) / (4 * h),
            (c22 - ac12) / (2 * h ** 2) - (2 * r - c22) / (4 * h),
        ]
        plus = np.where(c12 > 0, c12 / (2 * h ** 2), 0.0)
        minus = np.where(c12 < 0, -c12 / (2 * h ** 2), 0.0)
        lam += [plus, plus, minus, minus]
        q = sum(lam)
        rows = [self.interior]
        cols = [self.interior]
        vals = [1.0 + r * dtau + dtau * q]
        for lam_k, nb in zip(lam, self.neighbour_idx):
            rows.append(self.interior)
            cols.append(nb)
            vals.append(-dtau * lam_k)
        br, bc, bv = self._boundary_rows(neumann)
        n = self.idx.size
        mat = sp.coo_matrix(
            (np.concatenate(vals + [bv]), (np.concatenate(rows + [br]), np.concatenate(cols + [bc]))),
            shape=(n, n),
        )
        return mat.tocsc()

    def step(
        self,
        v_n: np.ndarray,
        boundary_data: np.ndarray | None,
        neumann: bool = False,
    ) -> tuple[np.ndarray, int]:
        """One implicit time step; returns the new field and the number of linear solves (policy iterations).
        Iteration starts from the fixed lowest-covariance policy; it stops when the maximising policy is unchanged (the iterate then solves
        Eq. 20 exactly) or when the iterate changes by less than POLICY_SOLUTION_TOL."""
        size = self.m + 1
        rhs = np.zeros(size * size)
        rhs[self.interior] = v_n[1:-1, 1:-1].ravel()
        if not neumann:
            rhs[self.boundary_idx] = boundary_data[self.boundary_mask]
        u = v_n.copy()
        if not neumann:
            u[self.boundary_mask] = boundary_data[self.boundary_mask]
        # initial policy: lowest covariance control, c12 = c12_low, at every interior node
        shape = (self.m - 1, self.m - 1)
        policy = (np.zeros(shape, bool), np.zeros(shape, bool), np.zeros(shape, bool))
        for k in range(1, config.POLICY_MAX_ITER + 1):
            u_new = spsolve(self.assemble(policy, neumann), rhs).reshape(size, size)
            new_policy = select_policy(u_new, self.h, self.box)
            same = all(np.array_equal(p, q) for p, q in zip(policy, new_policy))
            change = float(np.max(np.abs(u_new - u)))
            u, policy = u_new, new_policy
            if same or change < config.POLICY_SOLUTION_TOL:
                return u, k
        raise RuntimeError("policy iteration did not converge")


def solve_implicit(
    payoff: Callable[[np.ndarray, np.ndarray], np.ndarray],
    a: float,
    b: float,
    m: int,
    n_steps: int,
    maturity: float,
    r: float,
    box: CovBox,
    boundary: str = "discounted",
    boundary_constant: float | None = None,
) -> dict:
    """Fully implicit scheme (Eq. 20) with policy iteration on the log mesh [a, b]^2.

    boundary: "discounted" -> exp(-r tau) payoff; "frozen" -> payoff; "constant" -> boundary_constant;
    "neumann" -> dv/dn = 0 by copying the nearest interior value (rows of the linear system).
    Returns "V", "h", "dtau", "cpu_seconds", "iterations" (linear solves per time step), "nodes".
    """
    assert boundary in ("discounted", "frozen", "constant", "neumann")
    solver = ImplicitSolver(a, b, m, n_steps, maturity, r, box)
    x, y = mesh(solver.nodes)
    v0 = payoff(np.exp(x), np.exp(y))
    neumann = boundary == "neumann"
    start = time.perf_counter()
    v = v0.copy()
    iterations = []
    for step in range(1, n_steps + 1):
        if boundary == "discounted":
            data = np.exp(-r * step * solver.dtau) * v0
        elif boundary == "frozen":
            data = v0
        elif boundary == "constant":
            data = np.full_like(v0, boundary_constant)
        else:
            data = None
        v, k = solver.step(v, data, neumann)
        iterations.append(k)
    return {
        "V": v, "h": solver.h, "dtau": solver.dtau, "cpu_seconds": time.perf_counter() - start,
        "iterations": np.array(iterations), "nodes": solver.nodes,
    }
