"""All experiment parameters (paper: "A risk-neutral option pricing framework under G-expectation")."""

import math

# ---------------------------------------------------------------- common model (Section 5)
T = 0.25  # maturity in years (Section 5)
R = 0.1  # risk-free rate, per year (Section 5)
C11_LOW = 0.15 ** 2  # lower bound of c11 (variance of asset 1) (Section 5)
C11_HIGH = 0.25 ** 2  # upper bound of c11 (Section 5)
C22_LOW = 0.15 ** 2  # lower bound of c22 (Section 5)
C22_HIGH = 0.25 ** 2  # upper bound of c22 (Section 5)
C12_LOW = -0.005  # lower bound of the covariance c12 (Section 5)
C12_HIGH = 0.005  # upper bound of the covariance c12 (Section 5)
S_MIN = 50.0  # lower end of the truncated asset-price domain (Section 5)
S_MAX = 150.0  # upper end of the truncated asset-price domain (Section 5)
TARGET_S = 100.0  # target point (S1, S2) = (100, 100), asset price (Section 5)

# ---------------------------------------------------------------- payoffs (Eq. 59, 60)
BF_STRIKES = (90.0, 100.0, 110.0)  # (K1, Km, K2) basket-butterfly strikes (Eq. 59)
DIG_STRIKE = 100.0  # strike K of the joint digital call (Eq. 60)
BF_MAX_PAYOFF = 10.0  # sup-norm of the butterfly payoff, used as Dirichlet data g_max (Section 5.4)

# ---------------------------------------------------------------- Experiments 1 and 2 (Sections 5.1, 5.2)
REFINEMENT_M = (8, 16, 32, 64)  # spatial intervals per direction (Section 5)
REFINEMENT_N = (16, 64, 256, 1024)  # time steps, N = 4 x (M/8)^2 (Section 5)
M_REF = 256  # reference spatial intervals per direction (Section 5)
N_REF = 16384  # reference time steps (Section 5)
V_REF_BF_PAPER = 6.0361102550  # paper's reference value at (100,100), butterfly (Section 5.1)
V_REF_DIG_PAPER = 0.5078803383  # paper's reference value at (100,100), digital (Section 5.2)
POLICY_MAX_ITER = 50  # safeguard on policy iterations per time step (not specified in the paper)
POLICY_SOLUTION_TOL = 1e-13  # max-norm change of successive iterates regarded as "unchanged" (not specified in the paper)

# Paper's reported results (Tables 1-5), used only for the comparison tables
PAPER_EXP1_EXPLICIT_ERR = (1.0972e0, 2.3849e-1, 6.4147e-2, 1.5139e-2)  # Table 1
PAPER_EXP1_IMPLICIT_ERR = (1.1574e0, 2.7048e-1, 7.3978e-2, 1.7779e-2)  # Table 2
PAPER_EXP1_EXPLICIT_VALUE = (6.741770, 6.078744, 6.014005, 6.026098)  # Table 3
PAPER_EXP1_IMPLICIT_VALUE = (6.783092, 6.098074, 6.018880, 6.027366)  # Table 3
PAPER_EXP2_EXPLICIT_ERR = (3.9499e-1, 2.4563e-1, 1.7188e-1, 9.9838e-2)  # Table 4
PAPER_EXP2_IMPLICIT_ERR = (4.0503e-1, 2.4831e-1, 1.7213e-1, 9.9864e-2)  # Table 5
PAPER_EXP2_EXPLICIT_VALUE = (0.133096, 0.338325, 0.446612, 0.495177)  # Section 5.2
PAPER_EXP2_IMPLICIT_VALUE = (0.131052, 0.335458, 0.446192, 0.495116)  # Section 5.2

# ---------------------------------------------------------------- Experiment 3 (Section 5.3)
EXP3_M = (40, 80, 160)  # spatial intervals per direction (Section 5.3)
EXP3_THEORETICAL_RATIO = 2.7156  # N_S / N_X, Eq. (56)/(63)
EXP3_H_X_MAX = 0.19718  # spatial bound in log coordinates, Assumption 4.1 (Section 5.3)
EXP3_H_S_MAX = 3.75  # spatial bound in asset coordinates (Section 5.3)
PAPER_EXP3_N_S = (108, 432, 1728)  # tabulated time steps, asset coordinates (Table 7)
PAPER_EXP3_N_X = (40, 160, 637)  # tabulated time steps, log coordinates (Table 8)
PAPER_EXP3_BF_S = (6.069822, 6.044826, 6.038538)  # butterfly value, asset coordinates
PAPER_EXP3_BF_X = (6.000013, 6.028316, 6.036303)  # butterfly value, log coordinates
PAPER_EXP3_DIG_S = (0.574195, 0.540358, 0.523935)  # digital value, asset coordinates
PAPER_EXP3_DIG_X = (0.467481, 0.504831, 0.523633)  # digital value, log coordinates

# ---------------------------------------------------------------- Experiment 4 (Section 5.4)
EXP4_S_MIN = 50.0  # lower end of the asset domain (Section 5.4)
EXP4_S_MAX = 200.0  # upper end of the asset domain (Section 5.4)
EXP4_M = 64  # spatial intervals per direction (Section 5.4)
EXP4_N = 128  # time steps (Section 5.4)
PAPER_EXP4_V0 = {  # Table 9: value at (100,100) per boundary prescription
    "discounted": 6.058779864653,
    "frozen": 6.058779864653,
    "zero": 6.058779864652,
    "max": 6.058780854242,
    "neumann": 6.058779864657,
}

# ---------------------------------------------------------------- Experiment 5 (Section 5.4)
EXP5_WIDTHS = (10, 20, 30, 40, 50, 60, 80, 120, 160)  # domain widths w, domain [100-w/2, 100+w/2]^2 (Section 5.4)
EXP5_REPORTED_WIDTHS = (10, 20, 40, 80, 120, 160)  # widths tabulated in Table 10
EXP5_N = 128  # time steps (Section 5.4)
EXP5_TARGET_H = 0.01  # target log-price spatial step; M = ceil(log-width / h) reproduces Table 10 (Section 5.4)
EXP5_REFERENCE_WIDTH = 160  # widest domain [20, 180]^2 used as reference (Section 5.4)
PAPER_EXP5_M = {10: 11, 20: 21, 40: 41, 80: 85, 120: 139, 160: 220}  # Table 10
PAPER_EXP5_V0 = {  # Table 10
    10: 7.62440767, 20: 6.21950456, 40: 5.96150889,
    80: 6.03884104, 120: 6.04107715, 160: 6.04159716,
}
PAPER_EXP5_DIFF = {10: 1.583, 20: 1.779e-1, 40: 8.009e-2, 80: 2.756e-3, 120: 5.200e-4, 160: 0.0}  # Table 10

# ---------------------------------------------------------------- derived constants
STABILITY_COEFF = C11_HIGH + C22_HIGH - min(C12_HIGH, -C12_LOW)  # Assumption 4.2; equals 0.12
LOG_RATIO_THEORY = S_MAX ** 2 * math.log(S_MAX / S_MIN) ** 2 / (S_MAX - S_MIN) ** 2  # Eq. (56)
