# F10 / Dev84 – weighted log contrasts and conservative SAFE

Scope: mathematical methodology development/evaluation only; no model training, no holdout, no scientific admission. Extends F8/F9 with a mathematical bridge for exact positive odds products and the prospective certified contrast, not the historical floating-point runner.

## Verified on MSI, 23 December 2026

Lean 4.36.0, same pinned public Mathlib revision and manifest as F8/F9. Final direct check: exit 0, 16 named general theorems, standard logical axioms only (propext, Classical.choice, Quot.sound). No sorry, admit, or additional axiom. Joined build: 4,436 jobs, exit 0. Six positive examples: exit 0. Deliberately false SAFE control: exit 1, unsolved goal False. First direct attempt failed on proof tactics; second checked intermediate 11 assertions; final checked 16. The exact attempts and logs are preserved, not reinterpreted as mathematical failures.

## Formula-to-proof ledger

| Obligation | Verified theorem(s) | Domain / remaining qualification |
|---|---|---|
| Positive weighted odds product and scaled logarithmic sum | odds_product_positive, weighted_log_product | Positive bases; integer exponents equal scale times weight. Actual LCM constructor not yet formally proved. |
| Residual and halfwidth | weighted_residual_ratio, residual_halfwidth | Positive scale and products; target cancels in width. |
| Closed hull vs strict interior vs conditional endpoint membership | residual_closed_contains, residual_strict_contains, residual_attainable_contains | Positive odds endpoints and target; endpoint flags supplied. General endpoint computation/attainment not yet formally derived from rounded observations. |
| Conservative conjunction | combine_true_iff, combine_false_iff, combine_unknown_iff | False dominates unknown; true only when every flag is true. |
| Numeric threshold soundness | safe_true_sound, safe_false_sound | Each actual metric belongs to its certified enclosure; not a statistical guarantee or model-performance claim. |
| Structural boundary gate | boundary_gate_false, safe_gate_true_iff, safe_gate_false_cases, safe_gate_unknown_iff | A forced boundary failure is structural, not proof of numeric threshold failure. |

Two independent Python correspondence tests passed (0.469 s): 48 exact weighted product combinations, 192 interval metric comparisons, 96 endpoint checks; 96 synthetic SAFE combinations, 27 structural boundaries, zero unresolved in this limited test grid. Correlated cases, not independent samples. Old results are unchanged. Formal proof of the complete Python implementation/interpreter, historical floating-point scoring, mathematical validity of scientific assumptions and empirical validity are distinct open obligations.

Raw receipt: evidence/v36_dev84_formal_f10_contrast.json (includes original source and all check outputs, SHA-256 per file). Source SHA-256: 4fbcce5201cccd3e88c6b7c3b2d97dddb449aae6d104ec93a9477b794b33e53b.
