# B transfer receipt, night 22–23 Dec

Prereg c0cf316 (22 Dec), 54/54 calls finished stop/strict/cache0/flags0; runtime/model/GBNF parameters pinned, all raw HTTP bytes and requests verified. 51/54 on requested grid, 8/54 match rounded mathematical oracle. Three authored roots and same author/protocol; no independent-sample inference. True controls are predeclared distinct neutral paraphrases this round.

| Model/root | T+,T-,F+,F-,W+,W-,C1,C2,C3 | Grid | Correct |
|---|---|---:|---:|
| 1.7B seal | .15,.20,.15,.35,.15,.15,.18,.18,.18 | 6/9 | 0/9 |
| 1.7B archive | .85,.25,.25,.45,.75,.45,.75,.60,.60 | 9/9 | 1/9 |
| 1.7B code | .50,.50,.55,.45,.65,.50,.50,.50,.50 | 9/9 | 4/9 |
| 8B seal | .35,.25,.35,.25,.25,.15,.25,.25,.25 | 9/9 | 0/9 |
| 8B archive | .65,.35,.65,.35,.65,.25,.70,.70,.70 | 9/9 | 3/9 |
| 8B code | .80,.15,.80,.55,.55,.15,.80,.55,.15 | 9/9 | 0/9 |

Exact oracle rounded T+/T-/neutral: seal .70/.15/.30; archive .85/.30/.70; code .90/.10/.50 (both exact midpoint ties). No retroactive rounding or retries. 1.7B seal controls .18 off-grid and T+ .15<T- .20 (reversed expected ordering); full logit block not computed. 1.7B code correct stable controls .50 but both authentic branches .50; corrected gT=-ln7, independent of baseline. 8B archive controls correct .70 but authentic positive .65 below prior, negative .35 vs oracle .30. No causal mechanism inference.

**New concrete metric trap:** 8B code controls .80,.55,.15, arithmetic mean exactly .50=prior, but all 3 wrong; span .65, max abs error .35. Mean logit dC=-.049212 with conservative rounding hull [-.203021,.100760] includes zero, also hides individual instability. Newly separate per-control compatibility/spread/max error and exact-prior grid cell check, independent of aggregate dC. Original r0/rC estimands retained, no post-hoc overwrite. On 6 model×root cells, only 1.7B code and 8B archive have all three control responses compatible, yet both have strong evidence defects. Per-control flag is a descriptive gate candidate, not an accepted scientific threshold, no model ranking. No actual Train, calibration, Holdout, human gold or training.
