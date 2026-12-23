# F12 / Dev87 — exact attainable interval image

Method-development/evaluation only; no model training, no holdout, no historical rescoring, no scientific admission. Extends F8–F11: actual continuous range of a finite sum of signed weighted logits from independent allowed rounding cells, not merely a closed enclosure. Coordinate independence here means the allowed Cartesian product of cells, not statistical independence of observations.

## Verified on MSI, 23 December 2026

40 general named Lean theorems, standard logical axioms only, no admitted proof. Joined offline build 4,442 jobs, exit 0. Six exact witnesses exit 0. Deliberately false inclusion of an odd-index midpoint endpoint was rejected with goal False (exit 1). All eight source attempts and real diagnostics are preserved; the final attempt was diagnostic-free. Interim tactic errors are not mathematical counterexamples.

| Obligation | Verified theorem(s) |
|---|---|
| Sum of two bands exactly equals attainable Minkowski sum, including singleton bands | valid_order, contains_bounds, lower_self_iff, upper_self_iff, valid_add, interpolate_mem, add_contains, add_contains_iff |
| All finite sums and closure flags, including empty sum | sum_valid, sum_contains_iff, sum_closed_iff, sum_lower_attainable, sum_upper_attainable |
| Strict monotonicity and inverse of logit/sigmoid on interior probability domain | sigmoid_interior, log_odds_monotone, sigmoid_logodds, log_odds_inverse, log_odds_lt_iff, log_odds_eq_iff |
| Exact image of a probability band under logit | log_band_valid, log_band_contains, log_band_image |
| Positive, negative, zero weight image | scale_band_valid, scale_band_nonzero_mem, scale_band_image |
| Full finite weighted image; endpoint attainable iff every nonzero cell has closed bounds | cell_band_valid, cell_band_image, weighted_band_valid, weighted_band_image, cell_closed_iff, weighted_closed_iff, weighted_lower_attainable, weighted_upper_attainable |
| Explicit lower/upper expression agrees with choosing endpoints according to the sign of the coefficient | cell_lower_expr, cell_upper_expr, weighted_lower_expr, weighted_upper_expr |
| Even/odd half-even rounding cell membership | rounding_band_valid, rounding_band_even, rounding_band_odd |

The exact image theorem covers strict interior targets, both endpoints, zero weights and empty lists under the stated admissibility/independent-coordinate assumptions. F11 constructs exact integral exponents for rational weights; F10 links scaled odds products and real weighted logs. F12 proves the endpoint selection and closure flags used by that construction. F2 already covers nearest/midpoint inequalities on the relevant exact grids. These are mathematical proofs of the model, not verification of the full Python interpreter/runtime or historical floating-point outputs.

Two independent Python correspondence tests passed (0.084 s): 540 constructed joint endpoint/interior witnesses across three cells and four signed/zero weight patterns; 57 individual midpoint tests, three invalid cells and an empty case. All cases are correlated synthetic checks, not independent samples. No historical scores modified.

Raw source/log receipt: evidence/v36_dev87_formal_f12_range.json. Source SHA256 127ea95dd72e3faaa601bf0d49fd68eccc6bc387272014ac6866157d04eccac3. Integrated suite before F11/F12 was 929 passed, one historical actual-Q8 receipt-dependent skip, zero failures (Dev85); F11/F12 targeted checks separately passed.
