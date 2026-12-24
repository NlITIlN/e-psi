# Dev270 — Exact synthetic B oracle, independent of source fidelity

**Method-development/evaluation partition.** Twelve fictional prompts and author reference inputs pinned before model calls (commit 025fc3a70445e45dc65363c84c8ad5034bc2a4a7). The model receives only prompt, never case ID, mathematical reference spec or answer. All 12 author keys agree exactly with closed-form Fraction computation and independent explicit finite enumeration, no approximate decimal scoring. Four families: conditional denominator, joint/independence and replacement, full-denominator unknown bounds, nonnegative half-up integer interval.

| Cases | Exact expected |
|---|---|
| B270-01–03 | 9/23; 1/6; 7/17 |
| B270-04–06 | 49/121; 21/55; 31/56 |
| B270-07–09 | [6/29,14/29]; [0,4/17]; [5/12,5/8] |
| B270-10–12 | [735,744]; [0,4]; [2450,2549] |

15/15 focused tests in 0.079 s: 4,088 additional exhaustive finite cases (1,440 conditional, 268 draw, 1,936 independent union, 224 missing, 220 rounding) match two independent calculations; 96 empty conditional cases rejected by both. Additional invalid input, exact-equivalence, approximate decimal, wrong denominator, dependence, lower/upper endpoint, missing response, duplicate-key and schema controls passed. Valid numeric string but wrong value is a semantic error; invalid JSON/schema is technical failure with unknown semantic outcome; no response is separate, never zero. Exact equivalent fractions or finite decimals accepted; no numeric tolerance or implicit extraction. Receipt SHA256 `f1862661cfc3a2aedcbbd488a7e4d6f9ac0eb34828c1f22090723a906c71ed0c`. No model calls, scientific n, human gold, training, or changes to E+Psi* metrics. Next local run requires exact artifact/runtime/prompt/seed/cutoff plan; separate A source preflight continues.
