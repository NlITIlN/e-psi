# Dev76 actual, 23 December 2026

Frozen plan commit 264becc89c5bdc58ed07615b8c0738011afc4923. 30/30 technically qualified on the same guarded 14B Q4 artifact, no missing observations, no technical/resource stop. Raw receipt SHA-256 1cfeaa459214977b6a0b2c75112a0366d06d9912c890b8832b7997bde5e209fa. Sampled minimum host 3,440,328,704 bytes, free VRAM 2909 MiB, max GPU 71.5 C. No guard relaxation; model process ended.

| Request | U reference / response | D reference / response |
|---|---|---|
| read a | 3/4 / 3/4 | 1/4 / 1/4 |
| read b | 1/6 / 1/6 | 2/3 / abstain |
| complement | 5/7 / 5/7 | 2/5 / 2/5 |
| product p*a | 3/14 / 3/14 | 3/20 / 3/20 |
| product q*b (q supplied) | 5/42 / 5/42 | 4/15 / 4/15 |
| complement and multiply | 5/42 / 5/42 | 4/15 / 2/5 |
| sum of supplied joint masses | 1/3 / 1/3 | 5/12 / 17/20 |
| divide supplied numerator by total | 9/14 / 9/14 | 9/25 / 9/25 |
| normalize supplied joint masses | 9/14 / 9/23 | 9/25 / 9/29 |
| full numeric expression | 9/14 / 3/11 | 9/25 / 3/17 |
| full context exact | 9/14 / 12/17 | 9/25 / 3/5 |
| no observation | 2/7 / 2/7 | 3/5 / 3/5 |
| missing both likelihoods | abstain / abstain | abstain / abstain |
| round supplied exact posterior | 13/20 / 7/10 | 7/20 / 1/2 |
| full context rounded | 13/20 / 12/35 | 7/20 / 9/20 |

Equivalent unreduced fractions counted as correct (three correct responses noncanonical); syntax alone is not numerical correctness. For descriptive bookkeeping 17/30 value/mode matches (U 10/15, D 7/15); not a gate or population score. In both tuples, isolated multiplication, complement, and supplied-numerator/denominator division succeeded. However normalization using both supplied joint masses failed twice. In D the supplied-mass addition and complement-plus-multiplication also failed. U addition and composite upstream passed while normalization still failed. Rounding already-given exact posterior failed twice, independent of performing the Bayesian calculation. Contextual exact and rounded tasks failed twice each; one D answer equaled the prior despite report known. Both state controls passed when symmetric explicit rules were provided; the isolated D binding request for b abstained despite explicit value. This does not isolate a unique internal cause: output fraction contract, input representation, arithmetic composition and framing are interventions; no learned-weight mechanism identified. These are one related synthetic family, not evidence for a general minimum model size, not formal/scientific acceptance and not permission to soften Dev75. No more repetitive variant generation; preserve independent source and reference work instead.
