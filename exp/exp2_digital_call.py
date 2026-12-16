"""Experiment 2: joint cash-or-nothing digital call under a discontinuous payoff (Section 5.2)."""

import math

from src import config
from src.convergence import convergence_table, reference_solution, target_value
from src.grids import CovBox
from src.payoffs import joint_digital
from src.reporting import plot_convergence, save_summary, save_table


def main() -> None:
    box = CovBox()
    ref = reference_solution("digital", joint_digital, box)
    v_ref = target_value(ref["V"], math.log(config.S_MIN), ref["h"])
    table = convergence_table(joint_digital, ref["V"], box)
    save_table(table, "exp2_digital_convergence.csv")
    plot_convergence(table, "Joint digital call: global convergence", "exp2_digital_convergence.png")
    summary = {
        "reference_value_at_100": v_ref,
        "paper_reference_value": config.V_REF_DIG_PAPER,
        "reference_cpu_seconds": ref["cpu_seconds"],
        "M_ref": config.M_REF,
        "N_ref": config.N_REF,
    }
    save_summary(summary, "exp2_summary.json")
    print(table.to_string())
    print(summary)


if __name__ == "__main__":
    main()
