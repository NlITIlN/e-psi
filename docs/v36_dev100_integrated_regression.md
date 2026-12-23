# Dev100 — full integrated regression after Dev95–100

Method-development/evaluation partition only. Tested private repository revision 9c775ad4302c84ad77d53bd784bf7f9662001b35 on the MSI with `C:/Python314/python.exe -B -m unittest discover -v`, process-local Git safe-directory and UTF-8. 986 tests, 985 passed, one historical skip, no errors or failures, 1019.077 seconds, numeric exit code 0. Both wrapper and Python exited. No new model dispatch. This is forty more tests than Dev94's 946-test run; Dev95–100 targeted results remain immutable.

The historical skip is `test_b_quantization_dev58.TestPrecision.test_actual`, "actual Q8 pending"; not converted into a pass or counted as a new failure. Later Q8 evidence is separate; no reason to rewrite historical receipt-dependent semantics. Raw stdout, stderr, numeric exit and launch wrapper in `evidence/v36_dev100_integrated_regression.json`, SHA-256 06840572c15b24d5ff5939040ef37ca2c1be3837e0bf05392afb4414447a1. Stderr SHA-256 478b0c8e423440e3e5f62dad17f65acd972ddb604f63deca7cf00086584878b7.

The suite is not the recovered full historical runner; independent corpus, human reference, scientific protocol adoption, restricted source reviews and independent unit identification remain unresolved. No scientific acceptance, calibration or holdout, training or release authorization inferred.
