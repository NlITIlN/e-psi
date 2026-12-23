# F8 / Dev82: general real-log enclosure checked by Lean, 23 December 2026

**Scope:** RC1 §§4.2–4.3 numerical logit contrast and interval reference; method-development/evaluation partition only, no weight training, inference, historic rescoring, holdout, or empirical acceptance. This supplements F7/Dev79 and Dev80/81 without rewriting those receipts.

## What was actually proven

Let (0\le t<1), (n\in\mathbb{N}), and (S_n(t)=\sum_{i=0}^{n-1}t^{2i+1}/(2i+1)). The new Lean theorem `sharp_half_log_enclosure` proves

```text
S_n(t) <= (1/2)*ln((1+t)/(1-t))
       <= S_n(t) + t^(2*n+1)/((2*n+1)*(1-t^2)).
```

The lower bound uses the pinned Mathlib theorem. For the upper bound, the derivative of the difference between log expression and finite partial sum is ((y^2)^n/(1-y^2)). On (0\le y\le t), this is at most ((y^2)^n/(1-t^2)), the derivative of (y^{2n+1}/((2n+1)(1-t^2))). Both differences vanish at zero; monotonicity on the interval yields the sharper upper bound including the factor (2n+1). Lean checks the necessary domain, derivative and order steps, not just finite numerical examples.

| Formal statement | Relationship to reference |
|---|---|
| `sharp_half_log_enclosure` | Exact sharp mathematical tail bound for every real t in [0,1), every natural n |
| `real_log_enclosure` | Substitute t=(z-1)/(z+1) for z>=1; multiply by two |
| `binary_log_reduction` | ln(2^k*z)=k*ln(2)+ln(z), z>0, integer k |
| `binary_log_interval` | Compose two sound intervals; endpoint order reverses for k<0 |
| `reduced_log_enclosure` | Combined analytic enclosure conditional on x=2^k*z, z>=1, including negative k |

The corresponding Python `formal/reference_f7_log_bounds.py` computes the same mathematical expression by exact fractions, `n=24` default, chooses a binary decomposition with bit lengths and an explicit `1<=y<2` check, and reverses the ln(2) endpoints for negative k. The formal theorem generalizes beyond those finite cases. This does **not** prove the Python implementation's loop or decomposition for every input, the whole runner equivalence, downstream SAFE threshold semantics, or scientific validity. Dev79's prior numerical results and Dev80's exact midpoint counterexample remain unchanged. The theorem does not show that arbitrary floating provenance is exact.

## Verification and reproducibility

- Lean 4.36.0 on Windows, commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`. Official public Mathlib pinned at `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` (v4.36.0), nine direct/transitive dependency checkouts individually matched the recorded revisions. [Mathlib source](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Analysis/SpecialFunctions/Log/Deriv.lean).
- Source build, explicitly without binary cache: 4425 jobs successful, exit 0 (4909.6954883 seconds). Guard sampled 164 records, min available RAM 7,255,703,552 B and min disk free 136,752,087,040 B, no guard event. No GPU model used.
- First direct attempt exit 1 because Real-valued definitions required the `noncomputable` modifier. This was an implementation/elaboration issue, not a mathematical counterexample; original source and raw logs retained in receipt.
- Second direct attempt exit 0, five named theorem axiom rosters; no diagnostics. Joined `lake --no-cache --fail-fast build` exit 0, 4430 jobs, with module-system compatibility warnings only. All five depend exclusively on `propext, Classical.choice, Quot.sound`. No `sorryAx`, no admitted proof, no extra axiom.
- Negative control `Reject.lean` checks the true proposition not(0<ln(1)), then deliberately attempts 0<ln(1); actual Lean exit 1, unsolved goal False. This is distinct from a missing dependency or tactic timeout.

Source SHA256 `f9b6a8613d5c349b89250781facd1dcf0b97432be06cad2168196fca12bc1fe9` and raw certificate SHA256 `6e27b04cc5876f9cd457204217b8bc9e82bcedc08636f0a8185ae4540f186aaf`. The receipt includes byte-preserving stdout/stderr, original rejected source, exact successful source, lockfile, public pin list, guard source and sampled resources. See [separate real-analysis package](../formal_real/README.md).

**Remaining:** formally connect recurrence, casts and range-reduction witness to implementation, certify interval scaling/absolute and threshold comparisons; full historic T01–T22 runner and empirical validity remain separate. No model or corpus phase admission inferred.
