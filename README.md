# A risk-neutral option pricing framework under G-expectation — numerical experiments

Paper: Ziting Pei, Xingye Yue, Xiaotao Zheng, *A risk-neutral option pricing framework under G-expectation*, arXiv:2603.22831 (cs.CE).

This repository reproduces the two-asset numerical examples of Section 5: monotone explicit (Eq. 19) and fully implicit
policy-iteration (Eq. 20) finite-difference schemes for the transformed G-Black–Scholes equation (Eqs. 12–16) under a
covariance box with sign-uncertain cross-covariance. No market data are used: every input is a model parameter
of the paper (T = 0.25, r = 0.1, c11, c22 in [0.15², 0.25²], c12 in [-0.005, 0.005]), so `data/` holds only an empty package.

## Experiments

| Module | Paper section | Content |
|---|---|---|
| `exp.exp1_basket_butterfly` | 5.1 | Basket butterfly, explicit vs implicit convergence against the (M, N) = (256, 16384) explicit reference (Tables 1–3) |
| `exp.exp2_digital_call` | 5.2 | Joint cash-or-nothing digital call, same setup (Tables 4–5) |
| `exp.exp3_log_transformation` | 5.3 | Explicit scheme in asset vs logarithmic coordinates, time-step ratio and CPU (Tables 7–8) |
| `exp.exp4_boundary_prescription` | 5.4 | Five boundary prescriptions on [50, 200]², M = 64, N = 128 (Table 9) |
| `exp.exp5_domain_size` | 5.4 | Domain widths 10…160 with h ≈ 0.01, N = 128 (Table 10) |

## Usage

```
pip install -r requirements.txt
python -m pytest -m "not market_data"     # unit and workflow tests, about 10 s
python -m exp.exp1_basket_butterfly       # each experiment uses the paper configuration
python -m exp.exp2_digital_call
python -m exp.exp3_log_transformation
python -m exp.exp4_boundary_prescription
python -m exp.exp5_domain_size
sh reproduce.sh                           # tests and all experiments
```

All parameters are in `src/config.py`. The fine-grid references (M_ref = 256, N_ref = 16384) are computed once per payoff
and cached in `/tmp`. Tables and figures are written to `results/`; the findings are in `results/RESULTS.md`.
Runtime on 4 CPUs: experiments 1 and 2 about 2 minutes each, experiment 3 about 1 minute, experiment 4 about 20 seconds, experiment 5 about 3 minutes.
