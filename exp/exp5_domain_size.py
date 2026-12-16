"""Experiment 5: sensitivity of the basket-butterfly value to the size of the truncated domain (Section 5.4)."""

import math

import pandas as pd

from src import config
from src.convergence import target_value
from src.grids import CovBox, log_mesh_condition
from src.implicit import solve_implicit
from src.payoffs import basket_butterfly
from src.reporting import save_table


def mesh_size(width: float) -> tuple[float, float, int]:
    """Log-domain bounds of [100 - w/2, 100 + w/2] and M = ceil(log-width / h_target) (reproduces Table 10)."""
    lo, hi = config.TARGET_S - width / 2, config.TARGET_S + width / 2
    a, b = math.log(lo), math.log(hi)
    return a, b, math.ceil((b - a) / config.EXP5_TARGET_H - 1e-9)


def main() -> None:
    box = CovBox()
    rows = []
    for w in config.EXP5_WIDTHS:
        a, b, m = mesh_size(w)
        h = (b - a) / m
        assert log_mesh_condition(h, config.R, box)
        res = solve_implicit(basket_butterfly, a, b, m, config.EXP5_N, config.T, config.R, box)
        rows.append({
            "width": w, "domain_lo": config.TARGET_S - w / 2, "domain_hi": config.TARGET_S + w / 2, "M": m, "h": h,
            "V0": target_value(res["V"], a, h), "cpu_seconds": res["cpu_seconds"],
            "mean_policy_iterations": float(res["iterations"].mean()), "max_policy_iterations": int(res["iterations"].max()),
        })
        print(rows[-1], flush=True)
    table = pd.DataFrame(rows)
    v_ref = table.loc[table.width == config.EXP5_REFERENCE_WIDTH, "V0"].iloc[0]
    table["abs_diff_to_reference"] = (table.V0 - v_ref).abs()
    table["rel_diff_to_reference"] = table.abs_diff_to_reference / abs(v_ref)
    save_table(table, "exp5_domain_size.csv")
    print(table.to_string())


if __name__ == "__main__":
    main()
