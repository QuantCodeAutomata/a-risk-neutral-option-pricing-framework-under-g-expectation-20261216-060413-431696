"""Finite-difference stencils and the discrete Hamiltonian H_h (paper Eqs. 14-16)."""

import numpy as np

from src.grids import CovBox


def interior_differences(w: np.ndarray, h: float) -> dict[str, np.ndarray]:
    """Centered first/second differences (Eq. 14) and mixed differences delta_xy^{+,-} (Eq. 15)
    at the interior nodes of the (M+1)x(M+1) field w; every result has shape (M-1, M-1)."""
    c = w[1:-1, 1:-1]
    e, wst = w[2:, 1:-1], w[:-2, 1:-1]
    n, s = w[1:-1, 2:], w[1:-1, :-2]
    ne, sw, se, nw = w[2:, 2:], w[:-2, :-2], w[2:, :-2], w[:-2, 2:]
    return {
        "dx": (e - wst) / (2 * h),
        "dy": (n - s) / (2 * h),
        "dxx": (e - 2 * c + wst) / h ** 2,
        "dyy": (n - 2 * c + s) / h ** 2,
        "dxy_plus": (ne + 2 * c + sw - e - wst - n - s) / (2 * h ** 2),
        "dxy_minus": (e + wst + n + s - se - 2 * c - nw) / (2 * h ** 2),
    }


def hamiltonian_log(w: np.ndarray, h: float, r: float, box: CovBox) -> np.ndarray:
    """H_h W at interior nodes in log coordinates (Eq. 16 maximised over the 8 endpoint controls).
    L^theta is linear in each of c11, c22, c12, so the maximum separates:
    c11 part (1/2)(dxx - dx) c11, c22 part (1/2)(dyy - dy) c22, and max{c12_high dxy+, c12_low dxy-}."""
    d = interior_differences(w, h)
    g1 = 0.5 * (d["dxx"] - d["dx"])
    g2 = 0.5 * (d["dyy"] - d["dy"])
    cross = np.maximum(box.c12_high * d["dxy_plus"], box.c12_low * d["dxy_minus"])
    return (
        r * (d["dx"] + d["dy"])
        + np.maximum(box.c11_low * g1, box.c11_high * g1)
        + np.maximum(box.c22_low * g2, box.c22_high * g2)
        + cross
    )


def hamiltonian_asset(
    w: np.ndarray, h: float, r: float, box: CovBox, s_nodes: np.ndarray
) -> np.ndarray:
    """H_h u at interior nodes in asset coordinates (Eq. 10): r S1 u_S1 + r S2 u_S2 +
    (1/2) sup_c (c11 S1^2 u_S1S1 + 2 c12 S1 S2 u_S1S2 + c22 S2^2 u_S2S2), centered differences
    and the sign-adapted mixed stencils of Eq. (15) scaled by S1 S2."""
    d = interior_differences(w, h)
    s1 = s_nodes[1:-1, None]
    s2 = s_nodes[None, 1:-1]
    g1 = 0.5 * s1 ** 2 * d["dxx"]
    g2 = 0.5 * s2 ** 2 * d["dyy"]
    cross = s1 * s2 * np.maximum(box.c12_high * d["dxy_plus"], box.c12_low * d["dxy_minus"])
    return (
        r * (s1 * d["dx"] + s2 * d["dy"])
        + np.maximum(box.c11_low * g1, box.c11_high * g1)
        + np.maximum(box.c22_low * g2, box.c22_high * g2)
        + cross
    )
