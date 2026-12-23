# Dev112 — fourth mathematical review: three responses and independently checked corrections

**Method-development/evaluation partition only.** Synthetic calculations, no weight training, scientific acceptance, or newly admitted family. Parent Dev111: `b2bffca4b463a42d571dc32740e167c61083e911`.

All three reviewers received the same generic mathematical question (no private files/code/passport). The receipt records the exact submitted text and rendered-answer summaries, not byte-identical copies of model outputs. Studio's first attempt was lost from visible history; a single retry completed. No ordinary Gemini used.

## Outcomes

- DeepSeek confirmed all three calculations and stated the necessary assumptions. Qwen independently added the homogeneous-IID necessary lower bounds **59/93/124** (for zero, one and two errors); the conservative heterogeneous sufficient thresholds remain **59/113/151**, with no claim of optimality at positive errors.
- All three agree on the conjunctive C gate: maximum 2 false positives in 61 negative families and minimum 23 true positives in 35 positive families. At hypothesized FPR .02 and TPR .75, independent power .810604 and worst cross-gate dependence lower .801299. The assumptions are not measured; only the mathematics was checked.
- The macro lower bound and unresolved completion are confirmed. Four classes with counts (90,3,3,4) can attain at most approximately .437752 under the selected lower-bound construction even with perfect outcomes. A class floor is a separate policy. No actual class model is approved.
- Qwen's decimal values .050339/.049507 for .95^58/.95^59 were wrong: exact rational powers give .05104686868/.04849452525. Its FPR boundary decimal approximations also differ slightly; exact sums .04911828153/.12896322066. Gate decisions unchanged.
- AI Studio supplied a valid new counterexample: N=10,n=5, probabilities (1,1,1/2,0,...,0), x=1. The exact heterogeneous lower-tail probability 23/36 exceeds IID 81/128 despite x<n*pbar. Transform dominance does not by itself prove CDF dominance.
- AI Studio's claim that all K<=50 should be placed in the lower-coverage stratum is not general even in N=(50,50),n=(38,1): K=50 concentrated gives zero probability of no errors, but (1,49) gives 3/625. The actual relevant inversion remains 47 (envelope at K47/K48 is 3/50 and 1/25). Enumeration, not a heuristic allocation, is the reference.
- AI Studio also quoted .0125^4 in a discussion of independent classwise noncoverage. That is all four misses under nominal independent equal risk, not the chance of any noncoverage, which is 1-(79/80)^4. Bonferroni is sufficient, not the only possible coverage construction. The IUT conclusion and average CP bracket remain right.

## Verification

Ten exact-rational regression tests passed (0.032 s, exit 0). Independent direct binomial summation checks the existing recurrence; independent mixture enumeration checks the new counterexample. No core formula or production rule was changed. The new tests and provider receipt are part of this revision.

The next full regression is a distinct step. No actual independent cohort, rights clearance, human reference, Calibration or Holdout is established here. Passing synthetic or formal checks does not license scientific claims.
