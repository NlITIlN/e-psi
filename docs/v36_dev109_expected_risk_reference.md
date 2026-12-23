# Dev109 — expected stochastic finite-frame risk (different estimand)

**Method-development/evaluation only. No model training, calibration, holdout, real cohort or scientific admission.** Dev106/107 certify the realized fixed binary outcome vector on a frozen frame under its sampling design. They do not certify the expected error probability under repeated stochastic execution. RC1's IID CP procedure remains unchanged. This prospective reference addresses a separate, bounded stochastic design.

## Assumptions and exact certificate

There are N eligible negative families with fixed probabilities p_i in [0,1] under one frozen run/reference protocol. The estimand is p_bar = sum p_i/N, the expected false-positive probability for a uniformly selected frame family. A fixed-size n subset is uniform without replacement, independent of potential outcomes; conditional on the selected units their binary outcomes are independent Bernoulli(p_i). This is sufficient; shared latent errors, adaptive selection, changing prompts or seeds after outcomes, correlated reruns, and population generalization are not covered. One sample per distinct family, not n times the number of variants.

Let X be the observed false-positive count. For 0<=z<=1,
E[z^X] = e_n(a_1,...,a_N)/C(N,n), a_i=1-p_i+p_i*z,
where e_n is the elementary symmetric polynomial, and 0^0=1 in the zero-event identity. With fixed sum of a_i>=0, averaging two entries a,b preserves a+b and increases (or leaves) ab. With the other entries fixed, e_n = e_n(rest)+(a+b)e_(n-1)(rest)+ab*e_(n-2)(rest); the coefficients are nonnegative (out-of-range e_k=0). A maximizer on the compact nonnegative fixed-sum simplex minimizing sum a_i^2 cannot have unequal entries: averaging them preserves or improves the maximum and strictly lowers that squared sum. So e_n/C(N,n) <= (mean a)^n. Hence E[z^X] <= (1-p_bar+p_bar*z)^n. This uses independent outcomes conditional on selection and a uniform subset; no claim that unconditionally selected indicators are IID.

For fixed cap c and null p_bar>=c, the expression is <= (1-c+c*z)^n. For z in (0,1), on X<=x we have z^X>=z^x; Markov gives P(X<=x) <= (1-c+c*z)^n/z^x. The minimized bound is 1 if x>=nc; for 0<x<nc the minimizing z=x(1-c)/(c(n-x)) follows by differentiating log bound. All comparisons use exact rational powers, not floating exponentials. At x=0 directly use P(X=0)=E[0^X] <= (1-c)^n; sharp at homogeneous p_i=c, even if sample is the entire finite frame. At c=1 and x<n the bound is 0; c=0 bound 1. This is a conservative lower-tail certificate, **not an exact heterogeneous CDF or a claim that the sufficient n for x>0 is optimal across all tests**. The bound is nondecreasing in x, so a fixed-look pass when bound<=alpha controls false certification at most alpha for the null. Unknown selected outcomes carry x..x+u completion sensitivity; use worst completion. If even favorable fails then criterion not met, otherwise unresolved, not false label.

## Concrete design sensitivity (one-sided alpha=5%)

| cap | zero | one | two |
|---|---:|---:|---:|
| 10% | 29 | 56 | 74 |
| 5% | 59 | 113 | 151 |
| 2% | 149 | 285 | 382 |
| 1% | 299 | 573 | 767 |

These are minima for this particular sufficient bound, fixed final error count, not optional stopping. For homogeneous IID CP 5% cap, 59/93 still applies for zero/one errors; the conservative expected-frame certificate yields 59/113. For the realized frozen binary frame with N=100, uniform sampling without replacement gave 39/58. These procedures answer different questions; if N is smaller than the sufficient n, the present certificate cannot certify with that count. No claim that every N permits such a sample. The zero-event lower-tail worst-case at p_bar=c is homogeneous; no additional finite-population savings for that expected-rate question merely by sampling a fixed frame.

**Dependence counterexample:** Let Y_i share one Bernoulli(0.10) shock for every family. Then p_bar=.10 and P(X=0)=.90 for every positive n. Treating these as independent, or dividing variance by number of correlated runs/variants, manufactures a false reassurance. The independent Chernoff result is inapplicable. Multiple repeated runs require explicit within-family estimand (one run, fraction, any-event) and dependence/design analysis, not a row count. The current research has not established these stochastic assumptions.

## Verification

MSI `python -B -m unittest -v test_expected_frame_risk_dev109`: 8/8 passed, 1.446s, exit 0. Direct exact subset/Poisson-binomial mixtures 1,641 sample-probability rosters (N<=5, p_i in {0,1/2,1}), 6,564 transform comparisons, 6,288 lower-tail checks at true mean; additional 256 four-family vectors with probabilities {0,1/4,1/2,1} at three fixed caps, exact zero sharpness, missing sensitivity, monotonicity, invalid inputs, deterministic replay and 12 design minima. Independent mathematical proof and Python tests, not new Lean theorem. Receipt SHA-256 da4fb360b5d30c3f6cf64a0cdf6dd177c3a479403fa10b7f5c7d509972109104.
