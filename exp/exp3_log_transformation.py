"""Experiment 3: stability-limited time steps and CPU, asset vs logarithmic coordinates (Section 5.3)."""

import math

import pandas as pd

from src import config
from src.convergence import target_value
from src.explicit import solve_explicit
from src.grids import (
    CovBox, asset_mesh_condition, bilinear, log_mesh_condition, steps_asset, steps_log,
)
from src.payoffs import basket_butterfly, joint_digital
from src.reporting import save_summary, save_table


def run_pair(m: int, box: CovBox, payoff_name: str, payoff, v_ref: float) -> dict:
    """Explicit scheme in asset and log coordinates with the same M and stability-limited steps."""
    a_log, b_log = math.log(config.S_MIN), math.log(config.S_MAX)
    h_x = (b_log - a_log) / m
    h_s = (config.S_MAX - config.S_MIN) / m
    n_x = steps_log(config.T, h_x, box)
    n_s = steps_asset(config.T, h_s, config.S_MAX, box)
    res_x = solve_explicit(payoff, a_log, b_log, m, n_x, config.T, config.R, box, coords="log")
    res_s = solve_explicit(payoff, config.S_MIN, config.S_MAX, m, n_s, config.T, config.R, box, coords="asset")
    value_x = target_value(res_x["V"], a_log, h_x)
    value_s = bilinear(res_s["V"], config.S_MIN, h_s, config.TARGET_S, config.TARGET_S)
    return {
        "payoff": payoff_name, "M": m, "h_X": h_x, "h_S": h_s,
        "log_mesh_condition": log_mesh_condition(h_x, config.R, box),
        "asset_mesh_condition": asset_mesh_condition(h_s, config.R, config.S_MIN, config.S_MAX, box),
        "N_S": n_s, "N_X": n_x, "ratio_NS_NX": n_s / n_x, "theoretical_ratio": config.LOG_RATIO_THEORY,
        "value_S": value_s, "value_X": value_x, "reference": v_ref,
        "rel_err_S": abs(value_s - v_ref) / v_ref, "rel_err_X": abs(value_x - v_ref) / v_ref,
        "cpu_S": res_s["cpu_seconds"], "cpu_X": res_x["cpu_seconds"],
        "cpu_ratio_S_over_X": res_s["cpu_seconds"] / res_x["cpu_seconds"],
    }


def main() -> None:
    box = CovBox()
    rows = []
    for name, payoff, v_ref in (
        ("butterfly", basket_butterfly, config.V_REF_BF_PAPER),
        ("digital", joint_digital, config.V_REF_DIG_PAPER),
    ):
        for m in config.EXP3_M:
            rows.append(run_pair(m, box, name, payoff, v_ref))
    table = pd.DataFrame(rows)
    save_table(table, "exp3_log_transformation.csv")
    save_summary({
        "theoretical_ratio": config.LOG_RATIO_THEORY,
        "stability_coefficient": box.stability_coeff,
        "max_h_X": config.EXP3_H_X_MAX,
        "max_h_S": config.EXP3_H_S_MAX,
    }, "exp3_summary.json")
    print(table.to_string())


if __name__ == "__main__":
    main()
