# Dev215 - adjudication of three neutral mathematics reviews

Method-development/evaluation only. Original Dev214 prompt and key are immutable. The six-question text alone was delivered to three clean chats on 24 December 2026; no code, key, project documents, or private source data. Final responses were visibly completed and read at approximately 13:26 MSK. This is a digest of the final visible answers, not a byte-complete transcript or independent scientific sample.

- [Gemini AI Studio, Neon Extra High](https://aistudio.google.com/prompts/1X0GbqQLiHfLLH5gnhNEO78tbn6bU784c)
- [Qwen4-Max, Thinking](https://chat.qwen.ai/c/18f671fd-4b7a-4ef9-b971-956d839b14ab)
- [DeepSeek, DeepThink (Search off)](https://chat.deepseek.com/a/chat/s/27858d3c-668e-468e-a17f-41f3b4f88aed)

## Per-question findings

| Q | Gemini | Qwen | DeepSeek |
|---|---|---|---|
| 1 | (0,0), path 2, ratio 0, undefined at denominator zero | same | same |
| 2 | one-hot A=(1,0), B=(0,1); net (0,0); paths 0,1 | centered A=(1,-1), B=(-1,1); net (0,0); paths 0,2; explicitly notes scale 2 | centered; net (0,0); paths 0,2 |
| 3 | -1/4 share; 1/4 or 3/4 switch with witnesses | same | same |
| 4 | 361/400 independent, sharp range [9/10,19/20], identical events 19/20 | same; adds Bonferroni | same |
| 5 | intervals [3/5,4/5],[7/10,9/10]; image [1/5,3/5]; same-projection subsets | same box and narrowed line counterexample; ancillary coverage direction issue below | same box; restricted sub-box example |
| 6 | fixed-truth only, finite four-truth example, sensitivity distinct from point estimate | fixed-truth only, two-truth example | fixed-truth only, two-truth example |

Q2 is an ambiguity in the original prompt, not proof of model arithmetic failure. All three explicitly declared encodings, both mathematically coherent, but only indicator-frequency contrasts correspond to the adapter's fixed-cohort distribution definition. The coded quantity 2p-1 differs from frequency p by an affine transformation, so differencing centered codes doubles the contrast, net and path magnitudes. Do not mix coding spaces; declare probability-vector representation and axis order in all prospective data contracts. The historical adapter uses category counts divided by planned cohort size, so no change to its calculation or prior key. No score/ranking manufactured from the 18 responses.

## New checks and limitations

Qwen wrote that the image of a 95% box "inherits at best that (unverified) joint level, not a new one". Correct direction is AT LEAST: event truth in box implies image truth in image of box. Exact independent finite witness: 19 atoms have set {(1,0)}, one has {(1,1)}, truth=(1,0), map to first coordinate. Joint set coverage 19/20, image coverage 1. Gemini correctly noted valid possibly conservative projection. A separately validated scalar procedure can also establish scalar coverage without certifying a joint box. Qwen's 39/40 per marginal is a symmetric arbitrary-dependence Bonferroni guarantee, not a necessary equal level when dependence is known; do not make a new rule from a review statement. DeepSeek's optional probability language listed p and 1-p after cases A then B while assigning p to B; binding must be explicit, A=1-p, B=p. No probabilities were supplied in Q2.

Gemini/Qwen same-marginal witness b=3/2-a, a in [3/5,4/5] produces image [1/5,1/2], strictly narrower than [1/5,3/5]. Gemini additionally gives strict subset b=a+1/10 with unchanged image. Exact extrema verified at breakpoints/endpoints; DeepSeek's sub-box [7/10,4/5] for b gives [2/5,3/5], a valid weaker witness. Fixed truth example from Gemini has 20 equally weighted draws, 19 return {(0,0)}, one returns {(1,1)}; four truths yield 19/20,0,0,1/20. Exhaustively enumerated 21 rational joint-event witnesses in [9/10,19/20] with marginals 19/20, and six final binary label assignments with switch counts 1,1,1,3,3,3. All exact independent checks run in neutral_review_reference_dev215.py. No empirical reliability, new historical ID, source admission, weight training, scientific n or calibration/holdout. Scope remains candidate technical replay, not adoption.
