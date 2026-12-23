# F11 / Dev86 — exact scale construction

Method-development/evaluation only; no model training, no holdout, no historical rescoring, no scientific admission. Closes the integer exponent premise of F10 for a finite list of rational weights. The Python image() implementation calculates LCM of nonzero coefficient denominators, then converts scaled rational weights into integer exponents.

## Verified on MSI, 23 December 2026

14 general named Lean theorems with only standard logical axioms; joined offline build 4,439 jobs, exit 0. Six exact kernel-reduced witnesses exit 0. The false claim that the scale of [1/3,-1/2] is 3 was rejected with goal False after proving the scale is 6. First direct attempt had a cast tactic failure; first witness attempt got stuck in the evaluator, fixed using kernel reduction. Original attempts preserved.

| Obligation | Verified theorem(s) |
|---|---|
| Empty scale is 1 and finite rational scale is positive | scale_pos and empty witness |
| LCM divides every common multiple and is minimum among positive ones | scale_dvd_iff, den_dvd_scale, scale_minimal |
| Integer exponents exact in rational and real embeddings | exponent_exact, exponent_rat_exact, scale_exponent_exact |
| Dropping zero weights does not change LCM | scale_filter_zero |
| Combined observed and target weights meet F10's exponent premise for positive bases | both_scale_pos, lift_terms_valid, both_scale_valid |
| Constructed weighted log-residual directly equals original weighted log sums | constructed_residual, lift_weighted_log, constructed_raw_residual |

Two independent Python correspondence tests passed (0.021 s): 216 finite scale/target exponent combinations, 16 mixed observed/target combinations, one empty case. Independent enumeration searches the least positive common multiple and exact Fraction powers, without relying on production math.lcm. Finite correlated checks; not independent samples. No historical scores modified.

The mathematical model now constructs scale and integer exponents, instead of assuming them. This is not a formal proof of Python execution or the actual endpoint selection/attainment of independent rounding cells. Positive log bases remain an explicit precondition. F12 should address general range and attainable endpoints, not repeat F11. The integrated Dev85 suite before F11 passed 929/930 with one historical actual-Q8 receipt-dependent skip, zero failures.

Raw source/log receipt: evidence/v36_dev86_formal_f11_scale.json. Source SHA256 9b72a2468fcd725dbaa957f94fa4989ea1de1ce879c73183cb617a589c91e020.
