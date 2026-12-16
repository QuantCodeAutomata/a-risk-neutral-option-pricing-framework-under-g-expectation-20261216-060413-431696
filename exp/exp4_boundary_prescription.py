"""Experiment 4: sensitivity of the basket-butterfly value to the artificial boundary prescription (Section 5.4)."""

import math

import pandas as pd

from src import config
from src.convergence import target_value
from src.grids import CovBox, log_mesh_condition
from src.implicit import solve_implicit
from src.payoffs import basket_butterfly
from src.reporting import save_table

PRESCRIPTIONS = [
    ("discounted", "discounted", None),  # g = exp(-r tau) phi
    ("frozen", "frozen", None),  # g = phi
    ("zero", "constant", 0.0),  # g = 0
    ("max", "constant", config.BF_MAX_PAYOFF),  # g = ||phi||_inf = 10
    ("neumann", "neumann", None),  # dv/dn = 0
]


def main() -> None:
    box = CovBox()
    a, b = math.log(config.EXP4_S_MIN), math.log(config.EXP4_S_MAX)
    assert log_mesh_condition((b - a) / config.EXP4_M, config.R, box)
    rows = []
    for label, kind, const in PRESCRIPTIONS:
        res = solve_implicit(
            basket_butterfly, a, b, config.EXP4_M, config.EXP4_N, config.T, config.R, box,
            boundary=kind, boundary_constant=const,
        )
        rows.append({
            "prescription": label, "V0": target_value(res["V"], a, res["h"]), "cpu_seconds": res["cpu_seconds"],
            "mean_policy_iterations": float(res["iterations"].mean()), "max_policy_iterations": int(res["iterations"].max()),
        })
    table = pd.DataFrame(rows)
    base = table.loc[table.prescription == "discounted", "V0"].iloc[0]
    table["abs_diff_to_baseline"] = (table.V0 - base).abs()
    table["paper_V0"] = [config.PAPER_EXP4_V0[p] for p in table.prescription]
    save_table(table, "exp4_boundary_prescription.csv")
    print(table.to_string())


if __name__ == "__main__":
    main()
