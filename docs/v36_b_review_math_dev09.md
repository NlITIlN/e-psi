# B07/A010 peer review and dev09 mathematical checks (23 December 2026)

Scope: mathematical method-development/evaluation only; no model training, no fine-tuning, no downstream training-data use, no scientific acceptance. Three independent service sessions returned actual final text at 03:05 MSK; machine reviews are advisory, not independent samples or formal proofs.

## Review receipt (faithful summary, not verbatim raw export)
- [Gemini AI Studio, Gemini Neon Extra High](https://aistudio.google.com/prompts/1wLXFGIugMBedzgdq_Ys__cD5iYA3irdf), current round 02:51 MSK, five pinned attachments: confirmed arithmetic of both B families, 34/36 grid, 5/36 oracle, A010 distinct coverage across two waves; flagged need to bind suite counts to commits. Gave the mean-logit vs mean-probability counterexample below. Suggested reproducible offline checks joining content lock, appended exclusion delta, environment pins and test commits; fresh sources with full snapshots/rights before case creation, distinguish locating and standalone-sufficient citations, preserve mixed-effort waves.
- [Qwen3.8-Max](https://chat.qwen.ai/c/1ff6cb5c-be7d-4522-9c94-887589c85695): independently recomputed both posterior pairs and 5 matches, endorses separate prior-relative descriptive values and invalid control flag without attributing motives. Suggested symbolic inverse identity proof, implemented below. A control-referenced diagnostic cannot be computed where any control is ineligible; neither a prior-relative diagnostic nor a complete control baseline alone establishes causal effects.
- [DeepSeek DeepThink, search off](https://chat.deepseek.com/a/chat/s/62123ab2-cb6d-42e5-b1b1-23703e942a31): independently recomputed likelihood integrals, proposed double-midpoint adversary, implemented below. Caution: gT and prior-anchored bT can be calculated descriptively independent of C when their own T observations qualify; lack of C validity prohibits causal or baseline-valid interpretation, not mathematical evaluation. The statement that joint SED error is more important than the omitted product is an opinion, not a weighting decision.

## Exact result 1: scales can disagree throughout the rounding cells
Studio proposed p0=3/5 with q=.95,.20. Point mean 23/40=.575, full mean interval (11/20,3/5) strictly below p0; odds product 19/4, full interval (259/99,351/31) strictly above target 9/4. Both endpoints open because .95 is odd index. Thus mean logit shift is always positive while mean probability shift is always negative. Logit(mean probability) has the latter sign by monotonicity.

We extended to the actual three-control count: q=.30,.45,.95. Full mean interval (13/24,71/120) entirely below .60; product interval (6919/2001,3211/189) entirely above 27/8. The mirror q=.70,.55,.05 with p0=.40 reverses both signs. Exact rational arithmetic, no approximate logs needed. These are authored diagnostic counterexamples, not new model observations.

Do NOT enforce a symmetric logit halfwidth as an extra gate (suggestion in Studio text): with p0=.625 and q=.60, ties-to-even makes all three controls correct, yet the difference from logit(q) to logit(p0) exceeds half the logit-cell width. The current exact prior membership gate is correct. Never replace mean logit with mean probability, or infer one sign from the other.

## Exact result 2: fixed-prior joint feasibility theorem
Let positive prior odds r, positive finite LR u,v. Exact posterior probabilities are ru/(1+ru), rv/(1+rv). With a=log r, g=(log u-log v)/2, b=(log u+log v)/2, inversion is L+=a+b+g, L-=a+b-g. SymPy reduces all six differences (two posterior odds identities, two logit identities, two sigmoid reconstructions) to exact zero. Since map is invertible, simultaneous exact membership iff both oracle probabilities lie in their corresponding observed cells, including tie parity. C-relative feasibility remains a separate problem. No numerical comparison constitutes a population performance measure.

## Exact result 3: realizable double midpoint, no rounding tolerance
DeepSeek proposed p0=1/2, LR+=33/7, LR-=9/31. Built a valid joint distribution independently: P(+|H)=121/160, P(+|not H)=77/480, both in [0,1]; complements give LR-=9/31. Joint event-count algebra yields exact posteriors 33/40 and 9/40. Correct pair .80,.20 (even indices) is feasible; wrong .85,.25 (odd indices) has closure-only joint membership, exact false. All three exact controls .50 admit the correct pair. This proves it is a realizable binary test, not just arbitrary LRs.

## Descriptive probability-error ledger
Replayed pinned B07 36/36 parsed numbers against exact posterior; 36 numeric absolute errors retained (two off-grid C1 errors 3/25 and 1/25), actual oracle-grid score unchanged and neither invalid response is counted as a valid grid answer. No aggregated model ranking, no replacement of historical records, no new model calls. Prior and control-referenced metrics remain separate.

## Historic suite counts, not contradictory
| Run (isolated MSI) | Verified code/base commit of recorded milestone | unittest |
|---|---|---:|
| Initial pinned environment, B07 pre-registration milestone | 4a3d748b3c5c46d270155c69ada2a2d95f4c26e3 | 409 |
| New B07 actual results | 88b914310c3caccd450af8c4b0744c4d956788b6 | 420 |
| A010 annotation receipt | e161fc3e27ac81b5b30ef8f5ea5114d2fa96c818 | 422 |
| B08 partial-control exact check | 4771c4ca5cf9bb7f6877af5205c014d4b9953e97 | 431 |

These counts describe distinct local code snapshots; earlier test runs preceded commit creation. Independent stack checks (SymPy, SciPy, DuckDB, R/WebR etc.) separately reported. Historical complete T01-T22 remains unverified. Next technical objective: a reproducible offline verification entrypoint with explicit hash pins and no mutation of lock or receipts; fresh source admission requires full source rights/provenance and independent adjudication, not just machine agreement. Human gold deferred by owner; no Holdout or Calibration touched.