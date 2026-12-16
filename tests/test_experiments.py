"""Integration tests of the experiment workflows on reduced grids (synthetic model, no market data)."""

import math

import pytest

from exp.exp3_log_transformation import run_pair
from exp.exp5_domain_size import mesh_size
from src import config
from src.convergence import convergence_table, reference_solution
from src.grids import CovBox
from src.payoffs import basket_butterfly, joint_digital


def test_convergence_table_on_reduced_refinement() -> None:
    box = CovBox()
    ref = reference_solution("test_bf", basket_butterfly, box, m_ref=32, n_ref=256, use_cache=False)
    table = convergence_table(basket_butterfly, ref["V"], box, ms=(8, 16), ns=(16, 64))
    assert list(table.scheme) == ["explicit", "explicit", "implicit", "implicit"]
    for scheme in ("explicit", "implicit"):
        e = table[table.scheme == scheme].linf_error.tolist()
        assert e[1] < e[0]
    assert (table[table.scheme == "implicit"].mean_policy_iterations >= 1).all()


@pytest.mark.parametrize("payoff", [basket_butterfly, joint_digital])
def test_log_vs_asset_time_step_ratio(payoff) -> None:
    row = run_pair(40, CovBox(), "p", payoff, 1.0)
    assert row["N_S"] == 108 and row["N_X"] == 40
    assert abs(row["ratio_NS_NX"] - config.LOG_RATIO_THEORY) < 0.05
    assert row["log_mesh_condition"] and row["asset_mesh_condition"]


def test_domain_mesh_selection_reproduces_table_10() -> None:
    for w, m in config.PAPER_EXP5_M.items():
        assert mesh_size(w)[2] == m
