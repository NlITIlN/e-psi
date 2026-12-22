# MSI isolated Phase 0 validation stack (23 December 2026)

The system Python 3.14 environment initially failed collection of check_phase0_stack.py due to missing DuckDB; Hypothesis and Z3 were also missing. This was an environment failure, not a mathematical failure. Created separate local environment phase0-env under e-psi-local; installed exactly requirements.txt and requirements-validation.txt with binary distributions only; no global Python package changes. pip check: No broken requirements found. Actual freeze attached. All requested core pinned versions installed, including SciPy 1.17.0, SymPy 1.14.0, mpmath 1.3.0, pytest 9.2.0, Hypothesis 6.177.1, Pydantic 2.13.4, DuckDB 2.0.1, z3-solver 5.5.0.0, NumPy 2.3.5.

Actual isolated MSI runs:
* unittest discover: 409/409.
* pytest check_phase0_stack.py: 4 passed in 1.65s, includes Hypothesis missing-verdict property with 150 examples, Z3 cross-check, Pydantic strict schema, DuckDB left join.
* check_t05_sympy.py: SymPy 1.14.0, 3,249 finite CNF pairs agree with DPLL2.
* check_r13_scipy.py: SciPy 1.17.0, 11,660 Clopper–Pearson comparisons, 0 near-tie skips, 393 beta-binomial comparisons.
* check_t16_sqlite.py: SQLite 3.50.4, 343 independent LEFT JOIN fixtures agreed.
* New B continuous likelihood density exact SymPy check: 7/16 and 1/16 integrate as assumed; direct enumeration and trapezoid route in independent stdlib tests.

These are separately reported test suites/check counts, not summed as scientific observations. R/WebR earlier cross-check remains separate; no claim local R was run now. The historical full T01–T22 runner still not recovered. No model training, calibration/holdout access, human gold or scientific acceptance.
