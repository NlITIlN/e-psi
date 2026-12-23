# Dev70 — strong-model solver comparison and post-hoc scope diagnostics (2026-12-23)

The user requested testing the remaining team members. The original Dev67 synthetic blind packet (SHA-256 1f6eafc0a762f51690016c2507f77f0184aca1a071a55564ef111e6955e8f1dc) was sent intact in separate new chats. No keys, project passport, previous answers or private source data were included. This is a solver diagnostic, not model training, calibration, holdout, statistical independence or scientific acceptance.

- DeepSeek DeepThink: historical Dev67 receipt, all 10 targets in one completed response.
- [Qwen4-Max](https://chat.qwen.ai/c/10d7ec5a-acda-4e9c-bd63-3557db3f69a2): a single dispatch unexpectedly presented two comparison branches. Both completed and were reviewed separately, no preference selected. Neither branch is a statistically independent sample.
- [Gemini Neon Extra High in AI Studio](https://aistudio.google.com/prompts/1anqytwruYnWUSzAgjdKyAMmqJcC4d0on): grounding, code execution and other tools off. First response displayed 6m18s, complete K7M4 through F3C6, partial S9A5 (correct assignments/B forced, incomplete distinction), no T6E2. A separate continuation asked only to complete S9A5 and T6E2, without any hints or answers. It completed in 29.2 s, and both targets agreed. Thus 8/10 fully completed on first response and 10/10 combined, not a one-turn 10/10. No rerun or selection of preferred answers.

Evidence status: manually checked rendered UI and chat links; exact Qwen/Gemini raw response bytes were not captured (copy returned prior clipboard), so no raw-response hash or replay claim. The original DeepSeek raw receipt is unchanged. The same independent Dev67 oracle and crosscheck were rerun, all ten true.

| Target | Reference | Qwen branch 1 | Qwen branch 2 | Gemini combined |
|---|---|---|---|---|
| K7M4 | 3/7,4/7 no update | agrees | agrees | agrees |
| R2T9 | 9/14,5/14 | agrees | agrees | agrees |
| H6Q1 | not identified, attainable [0,1] | agrees | agrees | agrees |
| J8V3 | .077774711 and .450719728, different estimands | agrees subject to common cluster-rate assumption | agrees same assumption | agrees same assumption |
| P4D8 | 5/21 vs 216/625 | agrees | agrees | agrees |
| N5B2 | O=[[1,2],[2,3]], Do=1/2, De=15/28, alpha=1/15 | agrees | agrees | agrees |
| W1L7 | individual {6},{6},{7,8,9}, joint (6,6,8) | agrees | agrees | agrees |
| F3C6 | sharp bounds 1/14 and 1/2, achievable | agrees on targets | agrees on targets | agrees |
| S9A5 | exactly TTF,FTT; B forced; consistent | agrees | agrees | completed by continuation |
| T6E2 | all pairs independent; triple 0 vs 1/8 | agrees | agrees | completed by continuation |

## Post-hoc scope notes (not changes to historical scores)

1. Qwen branch 1 called [1/14,1/2] the "sharp identified set". It is the interval hull of the finite attainable risk set, not the set itself. Branch 2 correctly distinguished this. Enumerating all 45 (a,u,v) configurations, and independently all 324 individual status/outcome configurations, gives 25 distinct fractions. Example 3/40 lies strictly between the endpoints but cannot be attained with integer denominator 10..14. Do not equate bounds with an attainable continuum unless established.
2. Qwen branch 2's illustrative upper bound 5/14 if missing outcomes are non-adverse is true when only the two definitely admitted unknown outcomes are set to non-adverse. If all six unknown adverse outcomes are instead set to non-adverse, upper = 1/10. Explicitly specify which outcomes are imputed. Branch 1's blanket example was correct.
3. Qwen branch 1 also gave an unrestricted product expression for no within-cluster failures. The product requires appropriate independence (e.g. conditional independence on the latent state); arbitrary dependence with identical Bernoulli(1/2) marginals permits OR risk 1/2, 3/4, or 1 for equal, independent, or opposite bits respectively. Cluster criterion itself matters. All solvers used the common cluster-rate CP convention; the original second study only expressly says independent; Dev68 preserves the homogeneous or conservative independent-mean zero-event scope.
4. Gemini continuation's statement "it places no restriction on the conditional distribution given both other variables jointly" is too broad: fair pairwise independence imposes row/column sum constraints of 1 in the 2x2 conditional P(W=1|U,V) table, though it does not force each cell to 1/2. Test the fair pairwise-independent parity family.
5. The extra findings are explanatory-scope issues and technical completion, not a newly identified error in the ten core exact reference targets. No causal inference that parameter count, knowledge or quantization alone explains the local models' failures. No claims of independent replications or scientific admission; the packet and all derivatives remain known-seen development material.

The first focused diagnostic test iteration overestimated the distinct finite-risk ratios as 38; both exact enumerators agreed on 25. Corrected the new post-hoc test expectation, reran all four successfully. Historical Dev67 targets unchanged.
