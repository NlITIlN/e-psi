# F1 formal proof ledger, 2026-12-23

Base RC1 + Dev snapshot `154ea4c6006a288f9ac0b399ea78a7b0676497d3`. Lean 4.36.0, core/Std only. Scope: mathematical method-development/evaluation, not model training or scientific acceptance. Proofs concern explicit propositions and domains; they do not prove Python semantics. The complete proof build and axiom inspection is recorded in `evidence/v36_formal_f1_2026-12-23.json`. 16 named theorems, 10 build jobs, negative proposition rejected. All no-sorry audits pass; standard logical axioms are recorded per theorem in the receipt. No new axioms or Mathlib. Failed tactic attempts were repaired without weakening propositions; their failed outputs are not proof evidence.

| Spec | Statement / assumptions | Lean theorem | Status / implementation correspondence |
|---|---|---|---|
| 3.1 | Each planned item belongs to exactly one category; nonnegative integer weights | Counts.massPartition | Proved; planned_mass_dev30.resolve has positive Fraction weights; finite correspondence only |
| 3.1 | plus + unknown <= total | Counts.plusWithinTotal | Proved; integer numerator bound |
| 3.1 | unknown allocation u+,u- with u+ + u- <= u, individual bounds | Counts.unknownJointBounds | Proved; natural numerator relaxation; joint_plus_minus finite comparison does not imply continuous simplex attainability |
| 3.1 | u>0 rules out two simultaneous upper endpoints | Counts.notBothUpper | Proved; natural numerators only |
| 7 | x+u<=n, j<=u; x<=x+j<=x+u<=n | Counts.manskiNumerators | Proved; counts, not ratio or missingness mechanism |
| 3.2 | zero denominator maps to none | Contracts.rateUndefined | Proved, verified finite against obligation_dev23.resolved_rate for nonempty roster |
| 3.2 | nonzero denominator maps to exact pair | Contracts.rateDefined | Proved, pair representation; not quotient identity |
| 3.2 | breach=fulfilled=0 gives none | Contracts.resolvedZero | Proved, verified finite |
| 3.2 | breach<=breach+fulfilled | Contracts.resolvedRateBound | Proved, count bound; quotient ordering separately checked on finite reference fixtures |
| 5.2/7 | gated<=qualified<=received<=planned implies indicated inequalities | Contracts.coverageOrder | Proved, conditional counts only; implementation linkage open |
| 8 | k<=nCal: nEarly<=nCal-k iff nEarly+k<=nCal | Contracts.earlyRankGate | Proved arithmetic equivalence; rank validity and finite threshold theorem not established |
| 3.1 | five rational masses sum to common nonzero d, divided sum=1 | Normalization.fiveMassNormalization | Proved; no positivity assumption needed for identity |
| 3.1 | normalization of arbitrary finite Nat roster with positive total | Normalization.natMassNormalization | Proved |
| 3.1 | exact Rat roster partition, with per-item nonnegative weight | Normalization.rationalPartition | Proved by list induction |
| 3.1 | category mass nonnegative in Rat | Normalization.rationalMassNonnegative | Proved by list induction |
| 3.1 | exact Rat normalized mass sum=1 for nonzero total | Normalization.rationalMassNormalization | Proved; matches Fraction definition after classification, not classification correctness |

`formal/reference_f1.py`: 3,615 synthetic rational-weight rosters, 9,177 attainable joint points, 9,330 resolved-denominator rosters, exact Fraction comparison. These cases are correlated finite fixtures, not independent samples. Empty roster handling remains representation-specific: planned_mass_dev30 returns None, obligation_dev23 rejects an empty roster. No inference about empirical accuracy, score validity, or model selection. F1 open: general normalized quotient bounds, exact rational joint completion, ratio Manski and implementation trace through full runner. F2 onward pending. Negative control deliberately excluded from build; must fail separately.
