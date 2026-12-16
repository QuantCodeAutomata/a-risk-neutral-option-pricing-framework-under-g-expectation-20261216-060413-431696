"""Uniform tensor grids, bilinear interpolation and mesh/stability conditions."""

import math

import numpy as np

from src import config


class CovBox:
    """Independent-entry covariance box c11 in [lo,hi], c22 in [lo,hi], c12 in [lo,hi] (Eq. 9)."""

    def __init__(
        self,
        c11: tuple[float, float] = (config.C11_LOW, config.C11_HIGH),
        c22: tuple[float, float] = (config.C22_LOW, config.C22_HIGH),
        c12: tuple[float, float] = (config.C12_LOW, config.C12_HIGH),
    ) -> None:
        assert 0 < c11[0] <= c11[1] and 0 < c22[0] <= c22[1] and c12[0] <= 0 <= c12[1]
        self.c11_low, self.c11_high = c11
        self.c22_low, self.c22_high = c22
        self.c12_low, self.c12_high = c12

    @property
    def stability_coeff(self) -> float:
        """c11_high + c22_high - min{c12_high, -c12_low} (Assumption 4.2)."""
        return self.c11_high + self.c22_high - min(self.c12_high, -self.c12_low)


def uniform_nodes(a: float, b: float, m: int) -> np.ndarray:
    """m+1 equidistant nodes on [a, b]."""
    assert m >= 2 and b > a
    return a + (b - a) * np.arange(m + 1) / m


def mesh(nodes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """2D arrays X[i,j] = nodes[i], Y[i,j] = nodes[j]."""
    return np.meshgrid(nodes, nodes, indexing="ij")


def bilinear(values: np.ndarray, a: float, h: float, x: float, y: float) -> float:
    """Bilinear interpolation of a field on the uniform grid a + i*h (same in both directions)."""
    m = values.shape[0] - 1
    fx, fy = (x - a) / h, (y - a) / h
    assert -1e-9 <= fx <= m + 1e-9 and -1e-9 <= fy <= m + 1e-9, "target outside the grid"
    i, j = min(int(math.floor(fx + 1e-12)), m - 1), min(int(math.floor(fy + 1e-12)), m - 1)
    wx, wy = fx - i, fy - j
    return float(
        (1 - wx) * (1 - wy) * values[i, j] + wx * (1 - wy) * values[i + 1, j]
        + (1 - wx) * wy * values[i, j + 1] + wx * wy * values[i + 1, j + 1]
    )


def log_mesh_condition(h: float, r: float, box: CovBox) -> bool:
    """Assumption 4.1: c11-|c12| >= (h/2)|2r-c11| and c22-|c12| >= (h/2)|2r-c22| for all endpoint controls."""
    for c11 in (box.c11_low, box.c11_high):
        for c22 in (box.c22_low, box.c22_high):
            for c12 in (box.c12_low, box.c12_high):
                if c11 - abs(c12) < 0.5 * h * abs(2 * r - c11) - 1e-15:
                    return False
                if c22 - abs(c12) < 0.5 * h * abs(2 * r - c22) - 1e-15:
                    return False
    return True


def max_log_mesh_step(r: float, box: CovBox) -> float:
    """Largest h satisfying Assumption 4.1 (about 0.19718 for the stated bounds)."""
    best = math.inf
    for c11 in (box.c11_low, box.c11_high):
        for c12 in (box.c12_low, box.c12_high):
            for c in (c11,):
                if abs(2 * r - c) > 0:
                    best = min(best, 2 * (c - abs(c12)) / abs(2 * r - c))
    return best


def max_asset_mesh_step(r: float, s_min: float, s_max: float, box: CovBox) -> float:
    """Largest h_S with c11 S1 - |c12| S2 >= r h_S and c22 S2 - |c12| S1 >= r h_S on [s_min, s_max]^2
    (worst case S1 = s_min, S2 = s_max); 3.75 for the stated bounds (Section 5.3)."""
    c12 = max(abs(box.c12_low), abs(box.c12_high))
    return min(box.c11_low * s_min - c12 * s_max, box.c22_low * s_min - c12 * s_max) / r


def asset_mesh_condition(h: float, r: float, s_min: float, s_max: float, box: CovBox) -> bool:
    """Axial coefficients nonnegative in asset coordinates (see max_asset_mesh_step)."""
    return h <= max_asset_mesh_step(r, s_min, s_max, box) + 1e-12


def steps_log(T: float, h: float, box: CovBox) -> int:
    """Smallest N with dtau = T/N <= h^2 / coeff (Eq. 61), with a tolerance for exact ratios."""
    return math.ceil(T * box.stability_coeff / h ** 2 - 1e-9)


def steps_asset(T: float, h: float, s_max: float, box: CovBox) -> int:
    """Smallest N with dtau = T/N <= h_S^2 / (coeff * S_max^2) (Eq. 62)."""
    return math.ceil(T * box.stability_coeff * s_max ** 2 / h ** 2 - 1e-9)


def convergence_orders(errors: list[float]) -> list[float]:
    """Empirical orders p = ln(E_coarse/E_fine)/ln 2 between successive refinements (Eq. 58)."""
    return [math.log(errors[k] / errors[k + 1]) / math.log(2.0) for k in range(len(errors) - 1)]
