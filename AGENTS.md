# Guide for coding agents

Implements the numerical examples of Pei, Yue, Zheng, *A risk-neutral option pricing framework under G-expectation* (arXiv:2603.22831), Section 5.

## Layout
- `src/` flat library modules: `config.py` (all parameters), `grids.py` (covariance box, meshes, stability/mesh conditions), `stencils.py` (Eqs. 14–16 differences and Hamiltonian), `explicit.py` (Eq. 19, log and asset coordinates), `implicit.py` (Eq. 20, policy iteration with scipy.sparse), `convergence.py` (reference solution, Eq. 57 error, Eq. 58 order), `payoffs.py`, `reporting.py`.
- `exp/` one script per experiment (`python -m exp.<name>`), `tests/` pytest suites, `results/` aggregate tables, `.png` figures and `RESULTS.md`.
- `data/` has only an empty package: the experiments use model parameters, not market data.

## Commands
- Setup: `pip install -r requirements.txt`
- Tests: `python -m pytest -m "not market_data"`
- Experiments: `python -m exp.exp1_basket_butterfly` … `python -m exp.exp5_domain_size` (paper configuration; no reduced mode is needed). `sh reproduce.sh` runs everything.

## Conventions
- Parameters live only in `src/config.py` as module-level variables.
- Tests use synthetic inputs and reduced grids; no API keys are needed.
- Reruns overwrite the files in `results/`; numbers and verdicts in `results/RESULTS.md` must be checked against the new files and updated by hand.
- The reference-solution cache is written outside the repository (`/tmp`); never commit time series or `.html` files.
