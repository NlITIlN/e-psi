# Dev111 — four-class macro balanced-accuracy lower reference

**Method-development/evaluation partition only. No model training, calibration, holdout or scientific admission.** RC1's proposed A Level-1 criterion is BA LB95>=80%; class meanings and inference design are to be frozen prospectively. This is a conservative candidate inference method if BA is chosen as equal-weight macro recall over the prespecified four classes, not an adopted metric or substitute for binary triage/A coverage/qualifier fidelity.

Let r_j be class-j recall on a known reference class. Each class must have a positive planned eligible-family denominator n_j and one binary correct/incorrect result per family, under a valid marginal binomial model for that class. Sample dependence within a class invalidates ordinary CP; across classes, Bonferroni does not require independence of valid marginal intervals. The class list and equal weighting, one fixed look, alpha_j>0 with sum alpha_j<=.05, and numerical grid are frozen before observations. An absent class is not omitted; unknown reference class/eligibility is a different denominator problem, not an unresolved classification verdict.

For each r_j compute the exact one-sided CP lower endpoint L_j (for x>0 the unique p with P_p(Bin(n_j,p)>=x)=alpha_j; L=0 at x=0). Use exact rational tail comparisons to bracket L_j between adjacent grid points, downward lower endpoint, with exact equality detected. By union bound, simultaneously all r_j>=L_j with probability at least 1-sum alpha_j. Therefore macro BA=sum r_j/k >= sum L_j/k at the same coverage. For the selected conservative inference, a lower grid average >= target certifies conditional pass; if even upper bracket is <target the selected bound fails. If bracket intersects target, refine grid rather than silently round up or label numerical uncertainty as failure. A failed bound is not proof the true rate is below target. The procedure is potentially conservative, not the tightest possible joint lower interval.

For x_j observed correct and u_j unknown verdicts among known eligible units, completions x_j..x_j+u_j produce lower-bound range by monotonicity. Only worst-case lower grid passing gives robust conditional pass; if favorable upper is below target the selected bound is not met; otherwise preserve unresolved verdicts/numerical-boundary uncertainty. Missing eligible rows are not counted as true negatives, and unknown class labels cannot be assigned a known denominator by this formula.

## Concrete synthetic contrasts, one-sided 95% simultaneous class tails 1/80 each

- Highly imbalanced classes n=(90,3,3,4), correct=(90,0,0,0): micro accuracy 90%, macro BA 25%, conservative lower bracket [0.2381,0.238125]. Reporting 90% as four-class BA would be false.
- Balanced n=(40,40,40,40), correct=(40,40,40,30): class lower brackets [0.8962,0.8963] for each first three classes and [0.5655,0.5656] for last. Equal-weight lower average [0.813525,0.813625] passes 80%, although one class's lower bound is below 80%. This shows why Dev110's all-class lower >=80% is sufficient, **not necessary** for the selected BA bound. A separately declared per-class safety floor would be an additional condition, not implied by BA.
- Four classes each 20/20: lower bracket [0.8032,0.8033], all-class sufficient example.
- Same 40-per-class, last 23 known correct +7 unknown, other three all correct. Worst BA lower bracket [0.769025,0.769125], favorable [0.813525,0.813625], unresolved, not certified. Unknown class membership is outside this fixed known-class model.
- Grid-boundary control: two n=1,x=1 class endpoints .4 with .4 allocated tail, aggregate target .4. Grid denominator3 cannot certify or reject; denominator5 resolves exact equality, demonstrating no floating rounding threshold shortcut (toy tail, not 95% policy).

These are artificial counts, no actual family labels or population assumptions verified. The exact four-class label mapping, minimum class coverage and any additional recall floor must still be decided; metric-specific acceptance not operational.

## Verification

MSI `python -B -m unittest -v test_macro_ba_dev111`: 7/7 passed, .190s, exit 0. 1,485 exact CP bracket comparisons (n=1..30 all counts, three tails), 75 marginal one-sided coverage checks and exact equality, monotonic missing-completion sensitivity, budget validation, numerical-boundary refinement, micro/macro differences, deterministic receipt replay. Receipt SHA-256 42f258a26a8964966135fe16f07f2ccabc1dcaebe7a30263e12a5e3a8e7eda16. Mathematical reference, not new Lean theorem.
