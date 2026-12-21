# Scoring-side preflight for synthetic Task A P0.1

This checkpoint does not restore the historical runner or establish experimental acceptance. The archive is unchanged. The final gate consumes only the precommitted plan, with one case per true class per independent family. The executable preflight validates family structure, not scientific independence; the latter still requires a design and provenance review. Freeze the scoring plan before collecting outcomes and keep truth labels away from target models and blind judges. The trusted caller must store the manifest independently, and call final scoring once; this pure reference does not persist run state or prevent a caller issuing multiple final calls.

A partial result never produces a release decision. A finalized log must explicitly name all planned cases, using unknown where necessary; unknown is distinct from a recorded valid refusal. Strict R13 uses finite exact scores and an explicit early state. An inadmissible calibration has no predictions, not zero alerts.

## Evidence checked

- At true FPR 10% and independent units, a single n=46 look (accept <=1) falsely admits 4.80038% at the boundary. Adding an n=29 zero-alert opportunity raises it to 7.24124%. The exact two-look event is zero during the first 29 trials, or exactly one during the first 29 plus zero in the remaining 17.
- With 30 independent families copied 10 times each and true FPR 12%, counting the 300 rows as independent falsely admits 28.4700% vs 2.1601% under the one-unit-per-family design. This equality of row/family risks uses equal-size perfectly coupled families; it is not a general aggregation rule.
- The [source review](https://aistudio.google.com/prompts/1wLXFGIugMBedzgdq_Ys__cD5iYA3irdf) confirmed the archive can open for invalid rank 0, return all False when blocked, and reassign smoothed ties by order without changing their aggregate count in a single batch with identical RNG state. Independently reproduced an additional entry point: `exact_betabinom_fpr_pass_prob(300, 300, 0)` returns NaN, not a validated result. The archival CLI's rank selector does not emit 0.
- Six new tests and 75 local tests passed. No live holdout was opened, no historical T01–T22 acceptance is claimed.
