# F9 / Dev83: exact recurrence and interval contract, 23 December 2026

**Scope:** RC1 §§4.2–4.3, the prospective rational logarithm enclosure in F7/Dev79 and Dev80/81. Method-development/evaluation only; no model training, no inference, no historic rescoring or corpus acceptance. F8/Dev82 proved the real mathematical enclosure. This step proves a mathematical model of the exact rational algorithm and performs independent finite correspondence checks against the existing Python implementation.

## Fifteen verified new general statements

| Lean theorem | Obligation |
|---|---|
| log_loop_invariant | For every finite n, accumulator equals the finite power sum and next term equals t^(2n+1), in any field |
| rat_loop_cast | Exact rational recurrence commutes with the real embedding |
| rational_small_log_sound | Computed rational recurrence endpoints enclose the real logarithm on z>=1 |
| scale_interval_sound | Multiplying by any scale, including zero and negative, is sound with sign-aware endpoint order |
| abs_interval_sound | Positive, negative and zero-spanning interval hulls enclose the absolute value |
| compare_le_true_sound | True means each possible enclosed value is <= threshold |
| compare_le_false_sound | False means each possible enclosed value is > threshold |
| compare_le_unknown_exact | None exactly when lo<=T<hi |
| rational_log_bounds_sound | Exact rational binary-composed intervals enclose real ln(x), with a valid supplied decomposition |
| normalize_once | One doubling restores [1,2) from the proved initial interval [1/2,2) |
| normalize_once_value | Decrement k and double y preserves the original rational argument |
| nat_log2_normalized | Positive natural normalized by its binary logarithm lies in [1,2) |
| bitlength_initial_window | Difference of binary logarithms for positive numerator/denominator puts the initial ratio in [1/2,2) |
| bitlength_reduction_exact | The chosen correction produces valid exact decomposition x=2^k*z with 1<=z<2 |
| ratio_bounds_sound | End-to-end model of ln_bounds encloses Real.log(a/b) for all positive natural numerator/denominator and all natural truncation orders |

For positive integers Python's bit_length() is floor(log2)+1, and subtracting the two bit lengths gives the same integral exponent as our difference of natural log2 values. The model mirrors recurrence and cast arithmetic, sign reversal, and the normalization branch. Python exact Fraction enforces n>=1; the mathematical model is even valid at n=0. This is a genuine general proof for the model. It is not a formal proof of Python interpreter semantics, memory/security, complete E+Ψ* runner equivalence, or empirical validity.

## Actual independent finite correspondence

Four focused Python tests all passed on MSI (0.341 s). The independent oracle computes powers and the finite sum directly, not the production loop; independent floor-log2 uses integer powers, not built-in bit_length, and compares exact Fraction endpoints without floating tolerances.

- 295 raw positive integer numerator/denominator pairs (including near powers of two up to exponent 256, repetitions of reduced ratios deliberately retained as correlated checks); 885 interval comparisons at n=1,3,24.
- 65 normalized small-log inputs, 195 exact recurrence/closed-form comparisons.
- 153 ordered intervals for abs, 765 scale checks with negative/zero/positive multipliers.
- 2601 threshold situations, exact tri-state <= and > agreement including equality and unknown.

No mismatch, no changed historical score. Six additional Lean concrete witnesses (rational 2/3..25/36 and its sign-reversed counterpart, true/false/unknown comparator) checked separately exit 0. Deliberately false assertion that [0,1] is certified <=1/2 is rejected after true unknown witness, exit 1, goal False.

## Reproducibility and evidence

Same installed Lean 4.36.0, same nine pinned Mathlib dependencies as F8, manifest SHA unchanged (811cac8510349ed4a1de3cf3ad75a0f384772e81f2c1d414d45fc5424fcda74c). Final direct Lean check F9 exit 0, 15 standard axiom rosters [propext, Classical.choice, Quot.sound], no diagnostics, no admitted proof or additional axioms. Joined offline build exit 0, 4433 jobs, new module explicitly built, F8 replayed, legacy-module warnings only. First and third intermediate checks had tactic/cast elaboration failures and deliberately retained logs; those are not mathematical counterexamples or accepted proofs. Successful intermediate stages were also archived, not counted as separate theorem discoveries.

Source SHA256 0c06bd1ce313d38cb7e679295504e185884b6002b28b9b118f2eb5abb5663b50. Certificate SHA256 f3f43fcb93c439b2d165bd1e9afc2028dfe14428722efa1479447adeb91d189c; raw source and outputs at [evidence](../evidence/v36_dev83_formal_f9_bridge.json). Package: [formal_real](../formal_real/README.md).

Next formal obligations: combine exact ratio bounds and interval composition for log-odds contrast/halfwidth and conservative multi-metric SAFE verdict; provenance and scientific model evaluation remain outside these proofs.
