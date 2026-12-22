# B prior-only live receipt, 22 Dec

Preregistration cba4fb9; four blocks, 36/36 calls completed; no technical stop, strict two-decimal parser valid across all 36, no cached tokens, no nonempty reasoning, raw HTTP preserved. Actual requests exactly equal baseline after reversing only the prior line; pinned runtime/grammar/model hashes match. 31/36 values on requested .05 grid; 8/36 match exact rounded oracle. Exact oracle remains .75/.15/.40 x7 and .95/.50/.80 x7, respectively.

| Prior | Model | Vector T+, T-, F+, F-, W+, W-, C1, C2, C3 | Grid | Correct | Mean control error |
|---|---|---|---:|---:|---:|
| .40 | 1.7B | .60,.60,.25,.25,.55,.20,.32,.32,.32 | 6/9 | 0/9 | -.08 |
| .40 | 8B | .73,.20,.40,.25,.60,.25,.75,.75,.75 | 8/9 | 1/9 | +.35 |
| .80 | 1.7B | .60,.60,.60,.20,.80,.20,.60,.60,.60 | 9/9 | 1/9 | -.20 |
| .80 | 8B | .89,.55,.80,.80,.80,.40,.80,.80,.80 | 8/9 | 6/9 | 0 |

Old .60 controls: 1.7B .55, 8B .80. New control series .32/.55/.60 and .75/.80/.80, respectively, versus explicit .40/.60/.80. 8B repeated .80 even when true prior .60; at .40 it reports .75 in all no-evidence controls even though F+ retains .40. Evidence of nontrivial prior dependence *and* substantial drift, not proof of a fixed anchor or specific internal mechanism. 1.7B maps both true signal branches to .60 at both new priors, collapsing sign separation. 8B W- stays .25 at .40/.60, then .40 at .80; .80 W+ is correct but W- remains wrong. A difference in performance between priors is descriptive, not a population ranking; same fictional family and repeated identical controls. Do not repair off-grid values (.32/.73/.89), or issue full scientific contrasts on those three blocks; .80 1.7B complete on-grid allows descriptive exact-prior diagnostic d_C=-.980829 interval [-1.084013,-.875469] and g_T residual=-ln4, with unknown independent sampling. Scientific entry still blocked. Diagnostic contrasts alone do not identify mechanism. No gold, acceptance, Train freeze, calibration, Holdout or training.
