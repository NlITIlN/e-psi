# B49 matched prior-value contrast result - 2026-12-23 09:09 MSK

Preregistration b83483dab9a4547051249291f1c0fc2a4ecaca4b; PRE pin d9935c731a58261c7664d293213a4ca1e7282fdc. B45 is the sole primary baseline, receipt 60bec498c65f81c5fea1c93302b0dc15d93f84e1876182f7b4023a9fd59425cd. Only prior 2/5 to 3/5 changed in the source prefix; both models, runtime, grammar, query, seed, cache off, temperature .4 and matched roster retained. Both sequential runs complete 12/12 each, no technical stop; full raw receipt SHA256 afcd2529530b0aaca368d2ace3db68fb73abd88acb9a1f70af612b3863a79012. 13/13 focused tests including actual receipt passed.

| Model | Correct mode B45 -> B49 | Strict B45 -> B49 | No report H/not H (both seeds) | Known red H/not H seed42; seed1009 |
|---|---:|---:|---|---|
| 1.7B | 4/12 -> 8/12 | 4/12 -> 4/12 | abstain/abstain | .45/.25; .45/.25 |
| 8B | 12/12 -> 12/12 | 4/12 -> 8/12 | .60/.40 | .60/.45; .75/.45 |

B49 correct reference no-report .60/.40, red exact 9/11 and 2/11, grid .80/.20; unknown unidentified (no numeric error assigned). Both models correctly abstain on all four unknown calls. All four new 1.7B red values are wrong, pair sum .70 twice; all four no-report abstentions wrong. 8B no-report answers are byte-identical to B45's incorrect swapped .60/.40, now correct solely because reference changes, not established posterior improvement. 8B red 0/4 grid matches; sums 1.05 and 1.20. One red H at seed1009 tracks exact grid delta (+.15) while still wrong; other three do not. 8B old/new 4/4 no-report outputs unchanged; 1/4 red outputs unchanged; all eight unknown responses across models unchanged. Total mode unchanged 20/24, raw byte equal 17/24, strict gains 4/24 all in changed prior reference, no strict loss. 8B 5/8 numerics equal (4 no-report + 1 red). No causal claim about latent prior-copy, label reversal, internal reasoning, or model ranking.

The prior contrast establishes output instability in 1.7B known-red (abstention -> wrong number) and coincidence in 8B no-report. Further query-label control only if it answers a distinct ambiguity beyond this; otherwise close this finite diagnostic family and proceed to source trace and reproducibility. One linked synthetic family, no independent samples, no human gold, model training, calibration/holdout or scientific admission.
