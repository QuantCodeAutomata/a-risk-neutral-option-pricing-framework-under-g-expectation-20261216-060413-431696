#!/bin/sh
# Runs the tests and every experiment at the paper configuration (about 10 minutes on 4 CPUs).
set -e
python -m pytest -m "not market_data" -q
python -m exp.exp1_basket_butterfly
python -m exp.exp2_digital_call
python -m exp.exp3_log_transformation
python -m exp.exp4_boundary_prescription
python -m exp.exp5_domain_size
