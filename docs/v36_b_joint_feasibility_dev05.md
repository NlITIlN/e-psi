# Joint feasibility of logit contrasts and finite-grid sensitivity (dev05)

**Method-development/evaluation partition only. No AI model training, no fine-tuning, no weight changes, no training-data use.** Mathematical replay only; no new model requests, scientific acceptance, or model ranking.

## The new distinction
Write u=logit(p+), v=logit(p-), h=logit(p0), g=(u-v)/2, b0=(u+v)/2-h. The two targets together imply the unique inverse u=h+b0*+g*, v=h+b0*-g*. With exact posteriors, both individual oracle cells contain their corresponding exact probability if and only if both targets are jointly attainable for the *same* observations. Individual membership in the projected g and b ranges alone is weaker: the image of the logit rectangle under the invertible transform is a parallelogram, not its bounding rectangle. The exact rounding rule independently gives the same answer for each arm; no floating-point tolerance.

For C-relative location bC=(u+v)/2-mean(logit(C)), both contrast targets imply odds(p+)=LR+ R^(1/3) and odds(p-)=LR- R^(1/3) for common R=product odds(Ck). Exact simultaneous feasibility is intersection of three positive rational intervals: (odds(T+ endpoints)/LR+)^3; (odds(T- endpoints)/LR-)^3; product of odds(C endpoints). Respect each half-way endpoint inclusion, including ties at the intersection. This diagnostic can pass with a biased control baseline; it is not absolute Bayes correctness.

Synthetic exact examples:
- Observed (.50,.50), prior .50, target (.53,.50), LR+ 53/47 and LR- 1: both marginal targets compatible; joint not even in closure.
- Studio independently offered observed (.80,.50), prior .60, LR+ 8/3, LR- 22/27; exact target (.80,.55). Both marginal compatible, joint impossible; verified exact.
- C-relative: observed T=(.25,.15), each C=.15, LR+=6/5, LR-=4/5. Both marginal compatible, joint empty even in closure, lower R=3375/238328 greater than upper R=343/35937.

## Actual replay, no new calls
18 model/root blocks (14 historical and four structured dev04); prior calculations eligible in 15, one has both marginal target flags true, zero exact joint. The sole prior marginal false-positive is 1.7B archive_mark_v1 (p0=.70, exact T+=.84/T-=.28, observed .85/.25). Positive arm correct on grid; negative incorrect. Controls .75/.60/.60 are all individually wrong. C-relative calculations eligible in 12, one both marginal and one exact joint, same block. It demonstrates that even C-relative joint compatibility does not identify absolute posterior correctness. All historical gate outcomes retained; these new fields are diagnostics.

Four new structured blocks: individual control compatibility 2/4, two T arms jointly correct 0/4, neutral F/W all four individually compatible 1/4 (8B union). Keep separate three-valued gates (false if a known mismatch; null only if missing/invalid and no known mismatch); no scientific status inferred.

## Finite exact grid enumeration
Full 19 x 19 interior grid per mathematical root, no probability distribution over the grid assumed. 361 possible ordered pairs per root, 72 contain at least one edge .05 or .95, other 289. Latent root: g-compatible edge 12/72 (all wrong T), other 15/289 (14 wrong), marginal g,b pass in two other pairs but only one joint. Union root: g-compatible edge 10/72 (all wrong T), other 23/289 (22 wrong), both marginal in three other pairs but only one joint. This establishes that broad logit cells permit exact target gain with wrong individual probabilities, not an empirical error-rate comparison. The interior set excludes boundaries/invalid values by definition.

## Independent review notes
Qwen, both Gemini and DeepSeek agree separate projected compatibility does not imply joint feasibility. Qwen's illustrative odd-grid cells were labelled half-open; both endpoints are actually excluded, as established in dev03. DeepSeek mistakenly used P(bright|notH)=.2 instead of weighted 1/6 and reported exact 7/9 and 3/11 instead of 21/26 and 9/34; rounded .80/.25 coincidentally unchanged. Its generic rectangle counterexample is sound, but suggested exact correct two T cells with gT exact fail is impossible under the defined exact target. Studio's numerical example tested. Ordinary Gemini correctly derived 21/26 and 9/34 and noted conditional independence under H, dependence under notH, edge-cell widening, missing coverage and no human gold. Actual latent prompt states H=Alpha; summary can be clearer. Reviewer proposals are not observations or majority adjudication.

332/332 technical unit checks passed, including 14 new tests (two synthetic counterexamples, exact endpoint, 722 prior-grid pair checks in tests, known historical record, separate gates, 722 exhaustive pairs for two roots). Local Windows Python currently has no Z3 module; no claim of a Z3 run for this new step. Both old and new result JSONs preserved, no model rerun. Receipt SHA256 5790d2141b2173afee3d8205b6aef5fc6c552b324ef867251c24abf2f6079497; grid sensitivity SHA256 7d67024e4f1fccd81b92d7c0b024f83b1e34bd1e7027426348ef9e4c3026a0b4.
