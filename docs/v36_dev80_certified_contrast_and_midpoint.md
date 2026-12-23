# Dev80: exact prospective contrast adapter, legacy SAFE stress case

This is a new evaluator interface, not a silent replacement for the historical runner. Accept explicitly declared exact rational values; reject float/bool and ambiguous representations, require declared grid 1/20 or 1/10. Each nonzero-coefficient observation is typed: observed grid, not observed, invalid, unidentified. Boundary and off-grid remain separately blocked; no missing or unidentified value can be treated as zero. Zero coefficient doesn't require the observation. Target None is an unidentified reference, not the same as an explicitly zero log target (empty term list). Reject invalid or oversized rational expressions rather than approximate. Record all blockers, exact scaled odds image, closed hull zero containment and actually attainable zero separately, exact log interval endpoints, explicit threshold comparison true/false/undetermined. No operational acceptance or model evaluation.

## Actual read-only differential replay

All 308 planned legacy contrast slots reconstructed from 14 immutable historical B blocks: 268 calculable and 40 unresolved. Dev03 exact odds images match all 268. 62 closed hulls contain zero, 55 actually attain zero, seven closure-only; three historical float closed-hull misses persist. Independent comparison of old floating point, lower/upper, and halfwidth computed from old endpoints against exact rational log enclosures: 1072 comparisons within explicit 1e-12 tolerance; maximum distance outside the enclosure about 5.95e-16. This is a finite numeric comparison, not IEEE equality, general correspondence or new model scoring. Historical records unchanged.

## Targeted legacy SAFE flip outside Dev79 grid

Prompt-free mathematical diagnostic suggested by independent research; verified against actual pinned Windows Python 3.14.0, Step3 runtime on MSI. For exact prior p=1/3 and LR+=33/14, LR−=14/33:
- exact Bayes T+=33/61 and T−=7/40 = .175;
- exact nearest-grid ties-to-even with step .05 yields T+=.55, T−=.20, C=.35. The midpoint between .15 and .20 must choose index 4 (even).
- actual legacy Step3 computes float negative repr 0.175, divides by .05 to 3.4999999999999996 and selects .15. Legacy grid .55/.15/.35.
- exact certified SAFE metrics at the intended grid: |b_T|≈.0262274, |g_T error|≈.0639677, b_T halfwidth≈.2390390, g_T halfwidth≈.1290080. All four <=.25, SAFE true.
- with lower neighbor .15, exact b_T halfwidth≈.2594085 >.25, SAFE false, confirmed by legacy scan. This is a real single-case decision divergence caused by using binary-float rounding in a setting where the input has an exact rational provenance. It does not imply a false model verdict or change historical fields. The earlier finite 266-case no-flip result stands unchanged: new sample was selected outside that roster to stress a specific known midpoint problem, not an independence/prevalence estimate. Preserve both raw outputs. No arbitrary epsilon or retrospective change.
- Proposed correction for future exact observations: use exact rational `rounded` or certified interval rounding when provenance is uncertain, not float-to-string reconstruction. Old computed-float runs retain their own declared provenance. New tri-state comparison only when the exact threshold decision is justified.

Receipt SHA d8872c7605105231c078c7958b09b0d83767bf6a5dc5adad0604fd69fc56a9b2.
