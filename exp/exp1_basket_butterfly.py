"""Experiment 1: two-asset basket butterfly, explicit and fully implicit scheme convergence (Section 5.1)."""

import math

from src import config
from src.convergence import convergence_table, reference_solution, target_value
from src.grids import CovBox
from src.payoffs import basket_butterfly
from src.reporting import plot_convergence, save_summary, save_table


def main() -> None:
    box = CovBox()
    ref = reference_solution("butterfly", basket_butterfly, box)
    v_ref = target_value(ref["V"], math.log(config.S_MIN), ref["h"])
    table = convergence_table(basket_butterfly, ref["V"], box)
    save_table(table, "exp1_butterfly_convergence.csv")
    plot_convergence(table, "Basket butterfly: global convergence", "exp1_butterfly_convergence.png")
    summary = {
        "reference_value_at_100": v_ref,
        "paper_reference_value": config.V_REF_BF_PAPER,
        "reference_cpu_seconds": ref["cpu_seconds"],
        "M_ref": config.M_REF,
        "N_ref": config.N_REF,
    }
    save_summary(summary, "exp1_summary.json")
    print(table.to_string())
    print(summary)


if __name__ == "__main__":
    main()
