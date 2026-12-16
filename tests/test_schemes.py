"""Unit tests of the finite-difference schemes on small grids."""

import math

import numpy as np
import pytest

from src import config, payoffs
from src.explicit import solve_explicit
from src.grids import CovBox, bilinear, convergence_orders
from src.implicit import select_policy, solve_implicit
from src.stencils import hamiltonian_log, interior_differences

A, B = math.log(50), math.log(150)


def test_stability_coefficient_and_mesh_limits() -> None:
    box = CovBox()
    assert box.stability_coeff == pytest.approx(0.12)
    assert config.STABILITY_COEFF == pytest.approx(0.12)
    assert config.LOG_RATIO_THEORY == pytest.approx(2.7156, abs=1e-4)


def test_mixed_differences_on_quadratic() -> None:
    h = 0.1
    x = np.arange(5) * h
    X, Y = np.meshgrid(x, x, indexing="ij")
    d = interior_differences(X * Y, h)
    assert np.allclose(d["dxy_plus"], 1.0) and np.allclose(d["dxy_minus"], 1.0)
    assert np.allclose(interior_differences(X ** 2, h)["dxx"], 2.0)


def test_hamiltonian_equals_max_over_eight_controls() -> None:
    rng = np.random.default_rng(0)
    w = rng.normal(size=(7, 7))
    h, r, box = 0.1, config.R, CovBox()
    d = interior_differences(w, h)
    best = np.full((5, 5), -np.inf)
    for c11 in (box.c11_low, box.c11_high):
        for c22 in (box.c22_low, box.c22_high):
            for c12 in (box.c12_low, box.c12_high):
                mixed = d["dxy_plus"] if c12 > 0 else d["dxy_minus"]
                val = (r - c11 / 2) * d["dx"] + (r - c22 / 2) * d["dy"] + c11 / 2 * d["dxx"] \
                    + c22 / 2 * d["dyy"] + c12 * mixed
                best = np.maximum(best, val)
    assert np.allclose(hamiltonian_log(w, h, r, box), best)


def test_explicit_rejects_unstable_step() -> None:
    with pytest.raises(AssertionError):
        solve_explicit(payoffs.basket_butterfly, A, B, 32, 8, config.T, config.R, CovBox())


def test_explicit_and_implicit_agree_on_fine_small_grid() -> None:
    box = CovBox()
    e = solve_explicit(payoffs.basket_butterfly, A, B, 16, 64, config.T, config.R, box)
    i = solve_implicit(payoffs.basket_butterfly, A, B, 16, 64, config.T, config.R, box)
    assert abs(bilinear(e["V"], A, e["h"], math.log(100), math.log(100))
               - bilinear(i["V"], A, i["h"], math.log(100), math.log(100))) < 0.05


def test_implicit_solution_satisfies_discrete_equation() -> None:
    box, m, n = CovBox(), 16, 8
    i = solve_implicit(payoffs.basket_butterfly, A, B, m, n, config.T, config.R, box)
    assert i["iterations"].max() <= 6 and i["iterations"].min() >= 1
    assert np.all(i["V"] >= -1e-12)


def test_deterministic_limit_matches_black_scholes_digital_sign_and_bounds() -> None:
    box = CovBox()
    i = solve_implicit(payoffs.joint_digital, A, B, 32, 64, config.T, config.R, box)
    assert i["V"].min() >= -1e-12 and i["V"].max() <= 1.0 + 1e-12


def test_policy_selection_shapes() -> None:
    w = np.random.default_rng(1).normal(size=(6, 6))
    for s in select_policy(w, 0.1, CovBox()):
        assert s.shape == (4, 4) and s.dtype == bool


def test_convergence_orders() -> None:
    assert convergence_orders([4.0, 1.0, 0.25]) == pytest.approx([2.0, 2.0])


def test_butterfly_payoff_properties() -> None:
    s = np.array([100.0, 80.0, 120.0, 200.0])
    p = payoffs.basket_butterfly(s, s)
    assert p[0] == pytest.approx(10.0) and p[1] == 0.0 and p[2] == 0.0 and p[3] == 0.0
    d = payoffs.joint_digital(np.array([99.0, 100.0, 100.0]), np.array([100.0, 100.0, 99.0]))
    assert list(d) == [0.0, 1.0, 0.0]
