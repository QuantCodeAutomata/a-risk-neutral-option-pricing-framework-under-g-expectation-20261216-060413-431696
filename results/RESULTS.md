# Results: A risk-neutral option pricing framework under G-expectation

Paper: Ziting Pei, Xingye Yue, Xiaotao Zheng, *A risk-neutral option pricing framework under G-expectation*, arXiv:2603.22831 (cs.CE).

All experiments run at the paper configuration (no reduction). No market data are used; inputs are the paper's model parameters.
Files: `exp1_butterfly_convergence.csv/.png`, `exp1_summary.json`, `exp2_digital_convergence.csv/.png`, `exp2_summary.json`,
`exp3_log_transformation.csv`, `exp3_summary.json`, `exp4_boundary_prescription.csv`, `exp5_domain_size.csv`.
Verdict rule: reproduced = within 10% of the paper's value (same sign) and the qualitative result holds; not reproduced = difference above 50% or outside the paper's stated range.

## Two-Asset Basket Butterfly Spread: Explicit and Fully Implicit Scheme Convergence (Section 5.1, Tables 1–3)

Reference value at (100,100) from the explicit scheme with M = 256, N = 16384: 6.0361102550 (paper 6.0361102550) — reproduced.

| M, N | explicit L∞ (ours / paper) | implicit L∞ (ours / paper) | explicit order (ours / paper) | implicit order (ours / paper) |
|---|---|---|---|---|
| 8, 16 | 1.0972 / 1.0972 | 1.1574 / 1.1574 | – | – |
| 16, 64 | 0.23849 / 0.23849 | 0.27048 / 0.27048 | 2.20 / 2.20 | 2.10 / 2.10 |
| 32, 256 | 0.064147 / 0.064147 | 0.073978 / 0.073978 | 1.89 / 1.89 | 1.87 / 1.87 |
| 64, 1024 | 0.015139 / 0.015139 | 0.017779 / 0.017779 | 2.08 / 2.08 | 2.06 / 2.06 |

Values at (100,100) (Table 3; explicit / implicit) equal the paper's 6.741770 / 6.783092, 6.078744 / 6.098074, 6.014005 / 6.018880, 6.026098 / 6.027366 — reproduced.
Verdicts: L∞ errors reproduced; empirical orders reproduced (all close to 2); values reproduced.

Implicit policy iterations (linear solves per time step): mean 2.13, 2.41, 2.84, 2.93 for M = 8…64 (paper: 2.19–2.48), maximum 3, 3, 4, 4 (paper: never above 4). Maximum: reproduced; mean: partially reproduced (M = 8 and 16 lie within or just below the paper's range, M = 32 and 64 exceed it by up to 18%; see Deviations).
CPU at the finest level: explicit 0.19 s, implicit 49.5 s (paper 0.13 s and 27.2 s): the implicit scheme is more than two orders of magnitude more expensive in both — qualitative result reproduced; absolute times depend on hardware.

## Two-Asset Joint Cash-or-Nothing Digital Call: Scheme Behavior Under a Discontinuous Payoff (Section 5.2, Tables 4–5)

Reference value at (100,100): 0.5078803383 (paper 0.5078803383) — reproduced.

| M, N | explicit L∞ (ours / paper) | implicit L∞ (ours / paper) | explicit order (ours / paper) | implicit order (ours / paper) |
|---|---|---|---|---|
| 8, 16 | 0.39499 / 0.39499 | 0.40503 / 0.40503 | – | – |
| 16, 64 | 0.24563 / 0.24563 | 0.24831 / 0.24831 | 0.69 / 0.69 | 0.71 / 0.71 |
| 32, 256 | 0.17188 / 0.17188 | 0.17213 / 0.17213 | 0.52 / 0.52 | 0.53 / 0.53 |
| 64, 1024 | 0.099838 / 0.099838 | 0.099864 / 0.099864 | 0.78 / 0.78 | 0.79 / 0.79 |

Values at (100,100) (explicit / implicit) match the paper at M = 8…64 (0.133096/0.131052, 0.338325/0.335458, 0.446612/0.446192, 0.495177/0.495116) and converge from below — reproduced.
Orders between 0.5 and 0.8 and nearly identical errors of both schemes — reproduced.
Implicit policy iterations: mean 2.06, 2.30, 2.46, 2.86 (paper 2.13, 2.86, 2.34, 2.07) — partially reproduced (M = 8 and 32 within 10%, M = 16 is 20% lower and M = 64 is 38% higher; the paper's non-monotone pattern is not matched); maxima 3, 4, 5, 4 (paper 3–4) — partially reproduced (5 at M = 32).

## Benefits of the Logarithmic Transformation: Stability-Limited Time-Step and CPU Comparison in Asset vs. Log Coordinates (Section 5.3, Tables 7–8)

Theoretical ratio (Eq. 56/63): 2.7156 (`exp3_summary.json`). Both spatial mesh conditions hold for all grids (h_X ≤ 0.19718, h_S ≤ 3.75).

| payoff | M | N_S / N_X | ratio | value S / X | paper value S / X | rel. err S / X | paper rel. err S / X |
|---|---|---|---|---|---|---|---|
| butterfly | 40 | 108 / 40 | 2.700 | 6.069822 / 6.000013 | 6.069822 / 6.000013 | 5.59e-3 / 5.98e-3 | 5.59e-3 / 5.98e-3 |
| butterfly | 80 | 432 / 160 | 2.700 | 6.044826 / 6.028316 | 6.044826 / 6.028316 | 1.44e-3 / 1.29e-3 | 1.44e-3 / 1.29e-3 |
| butterfly | 160 | 1728 / 637 | 2.713 | 6.038538 / 6.036303 | 6.038538 / 6.036303 | 4.02e-4 / 3.20e-5 | 4.02e-4 / 3.20e-5 |
| digital | 40 | 108 / 40 | 2.700 | 0.574195 / 0.467481 | 0.574195 / 0.467481 | 1.31e-1 / 7.95e-2 | 1.31e-1 / 7.95e-2 |
| digital | 80 | 432 / 160 | 2.700 | 0.540358 / 0.504831 | 0.540358 / 0.504831 | 6.39e-2 / 6.00e-3 | 6.39e-2 / 6.00e-3 |
| digital | 160 | 1728 / 637 | 2.713 | 0.523935 / 0.523633 | 0.523935 / 0.523633 | 3.16e-2 / 3.10e-2 | 3.16e-2 / 3.10e-2 |

Time-step counts, ratios and values: reproduced. The log formulation uses about 63% fewer steps (1 − 1/2.7).
CPU ratio asset/log (butterfly 3.18, 2.83, 2.12; digital 3.08, 2.99, 1.98): the paper reports about 2.8–3.2; M = 40 and 80 agree, M = 160 is lower (about 2.0–2.1) — partially reproduced (timing is hardware-dependent). In every case the log formulation is faster.
The digital value in log coordinates at M = 80 is closer to the reference than at M = 160 (relative errors 6.00e-3 vs 3.10e-2), as in the paper.

## Sensitivity of the Basket-Butterfly Value to the Artificial Boundary Prescription (Section 5.4, Table 9)

Fully implicit scheme, [50, 200]², M = 64, N = 128 (`exp4_boundary_prescription.csv`).

| prescription | V0 (ours) | V0 (paper) | |ΔV0| (ours) | |ΔV0| (paper) |
|---|---|---|---|---|
| discounted payoff | 6.058779864653 | 6.058779864653 | 0 | 0 |
| frozen payoff | 6.058779864653 | 6.058779864653 | 8.9e-16 | 2.66e-15 |
| g = 0 | 6.058779864652 | 6.058779864652 | 6.1e-13 | 6.17e-13 |
| g = 10 | 6.058780854242 | 6.058780854242 | 9.90e-7 | 9.90e-7 |
| Neumann | 6.058779864657 | 6.058779864657 | 4.28e-12 | 4.30e-12 |

All values reproduced (differences are at round-off level; the g = 10 row is the largest change, 1.63e-7 in relative terms, as in the paper). Conclusion of small sensitivity holds.

## Sensitivity of the Basket-Butterfly Value to the Size of the Truncated Log-Domain (Section 5.4, Table 10)

| w | domain | M | h | V0 (ours) | V0 (paper) | |V0 − V_ref| (ours) | (paper) | CPU s (ours) |
|---|---|---|---|---|---|---|---|---|
| 10 | [95,105] | 11 | 0.00910 | 7.62440767 | 7.62440767 | 1.583 | 1.583 | 0.21 |
| 20 | [90,110] | 21 | 0.00956 | 6.21950456 | 6.21950456 | 1.779e-1 | 1.779e-1 | 0.68 |
| 30 | [85,115] | 31 | 0.00975 | 5.91182706 | – | 1.298e-1 | – | 1.42 |
| 40 | [80,120] | 41 | 0.00989 | 5.96150889 | 5.96150889 | 8.009e-2 | 8.009e-2 | 2.78 |
| 50 | [75,125] | 52 | 0.00982 | 6.00981557 | – | 3.178e-2 | – | 5.00 |
| 60 | [70,130] | 62 | 0.00998 | 6.03078136 | – | 1.082e-2 | – | 7.28 |
| 80 | [60,140] | 85 | 0.00997 | 6.03884104 | 6.03884104 | 2.756e-3 | 2.756e-3 | 16.04 |
| 120 | [40,160] | 139 | 0.00997 | 6.04107715 | 6.04107715 | 5.200e-4 | 5.200e-4 | 59.02 |
| 160 | [20,180] | 220 | 0.00999 | 6.04159716 | 6.04159716 | 0 | 0 | 192.92 |

All tabulated rows reproduced; the difference to the w = 160 reference decreases monotonically with w, and at w = 120 it is 5.20e-4 (8.61e-5 relative). The paper's CPU times (0.3 s to 953.8 s) were measured on other hardware; ours are 0.21 s to 193 s.

## Deviations from the paper

- Policy-iteration counts (Sections 5.1–5.2): the paper does not specify the initial guess or the stopping criterion. Here the first policy is the fixed lowest-covariance control (c11, c22, c12 at their lower bounds) at every node, iteration stops when the maximising policy is unchanged (or the iterate changes by less than 1e-13), and the count is the number of linear solves per time step. On a slice (M = 8, 16, 32) starting from the maximiser at V^n gave mean counts of 1.1–1.5, while the fixed lowest-covariance start gave 2.1–2.8, much closer to the paper's 2.07–2.86; the counts therefore depend on this unspecified choice, and the remaining differences to the paper's counts (above) were not traced to a specific cause. Solution values and errors are insensitive to it.
- Mesh sizes for the widths w = 30, 50, 60 are not tabulated in the paper; M = ceil(log-width / 0.01) is used, which reproduces all six tabulated M of Table 10 and gives M = 31, 52, 62.
- Asset-coordinate scheme (Section 5.3): the paper gives the stability analysis but not the full stencil; centered differences with S-scaled coefficients and the sign-adapted mixed stencil are used, and the value at (100,100) is obtained by bilinear interpolation on the asset grid. N_X and N_S are the smallest integers satisfying the stability bounds (Eqs. 61–62), which gives the tabulated 108/40, 432/160, 1728/637.
- CPU times come from different hardware and a different sparse solver than the paper's and are not comparable in absolute terms.

## Not reproduced

Nothing to report beyond the items above: the mean and maximum policy-iteration counts (partially reproduced) and the M = 160 CPU ratio (partially reproduced) are the only metrics that deviate.
