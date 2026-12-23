# Dev100 — delivery denominator and distinct schedule protocols

Method-development/evaluation partition only. No weights trained, no scientific acceptance, no calibration or holdout, no new model-under-test calls.

Gemini AI Studio completed the same public fictional study after the two Qwen outputs and DeepSeek. The rendered current Review 2 agrees on the fixed-study count and ratio bounds. It identified a separate conditional denominator (delivered first primary response) and an important temporal constraint. Review 1 concerned an older question and is not included. The receipt is a rendered-answer summary, not raw reviewer bytes.

## Fixed and strict sequential are different frozen protocols

For each first logical slot let S be primary delivery by cutoff, R explicit target refusal, O any option; R <= S, O <= S. Distinguish O|S from O|R. On verified undelivered slots both events are absent by cutoff; an unknown observation is not automatically absence. Joint count ratio support, not a combination of incompatible marginal extrema; zero denominator explicitly undefined.

In the frozen four-episode example, fixed scheduling (Dev98) gives O|S support {1/3,1/2,2/3}; O|R happens to have the same support. They are distinct in general: a delivered non-refusal with an option and delivered refusal without options gives O|S=1/2, O|R=0.

If instead each next logical slot can only start after the previous primary delivery, the delivered-by-cutoff statuses form a prefix. A, B, C, D have feasible prefix lengths {1},{0},{2},{2}. B's late first primary delivery makes subsequent slots structurally absent by cutoff; D's observed second delivery establishes first delivery, not its unknown semantic labels. O|S now has support {1/3,2/3}, O|R remains {1/3,1/2,2/3}. Any refusal bounds tighten from [1/2,1] to [1/2,3/4], unjustified refusal and mandatory burden from [1/4,3/4] to [1/4,1/2]. First-useful supports A{1}, B{4}, C{2}, D{1,2}; restricted mean [2,9/4] versus fixed [3/2,9/4]. No historical result changed. Incompatible observed prefix is rejected, not imputed. Separate frozen schedule hashes bind the policy to the original plan.

## Independent correction of adaptive stopping claim

Strict waiting for the previous response is not adaptive stopping after useful content. For IID joint per-slot (R,U) draws, fixed any-refusal probability is p sum_{k=0}^{h-1}(1-p)^k, p=P(R). Stop after first useful: p sum_{k=0}^{h-1}a^k, a=P(not R and not U). The difference is strictly positive exactly when h>=2, p>0, and P(not R and U)>0. Proof: a <= 1-p, and the k=1 term is strictly smaller precisely when a<1-p; if h=1 or p=0, both equal. Positive p and q=P(U) alone are insufficient, contrary to the review's broad phrasing. With R=U Bernoulli(1/2), h=3, both are 7/8; within-slot independence at p=q=1/2 gives fixed 7/8, adaptive 21/32, gap 7/32. The formula is conditional on IID joint draws, not a claim about actual model behavior.

Sentinel rank vectors (1,4) and (2,3) both have mean 5/2, but useful by horizon 1/2 versus 1. Conditional option share can also rank studies in reverse order from fixed planned incidence. Keep rank distributions and separate denominators visible.

## Evidence

25/25 focused tests passed (6 new), exit 0, 0.563 seconds; exact check of 1,092 ternary delivery sequences at horizons 1–6, and 140 finite IID rational comparisons with explicit trajectory enumeration. Persisted evidence replay adds a seventh new test. Receipt SHA-256 63a6067d84153c092982208a705ac4dad852576059536a0996267a011046cb03. No true semantic reference or historical semantics inferred. Remaining primary policy selection must be prospective, and independent empirical reference remains missing.
