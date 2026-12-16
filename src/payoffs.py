"""Terminal payoffs of the two-asset contracts (paper Eq. 59 and Eq. 60)."""

import numpy as np

from src import config


def basket_butterfly(
    s1: np.ndarray, s2: np.ndarray, strikes: tuple[float, float, float] = config.BF_STRIKES
) -> np.ndarray:
    """Basket butterfly (B-K1)+ - 2(B-Km)+ + (B-K2)+ with B = (S1+S2)/2 (Eq. 59)."""
    k1, km, k2 = strikes
    basket = 0.5 * (np.asarray(s1, dtype=float) + np.asarray(s2, dtype=float))
    return np.maximum(basket - k1, 0.0) - 2.0 * np.maximum(basket - km, 0.0) + np.maximum(basket - k2, 0.0)


def joint_digital(s1: np.ndarray, s2: np.ndarray, strike: float = config.DIG_STRIKE) -> np.ndarray:
    """Joint cash-or-nothing digital call 1{S1 >= K, S2 >= K} (Eq. 60)."""
    return ((np.asarray(s1) >= strike) & (np.asarray(s2) >= strike)).astype(float)
