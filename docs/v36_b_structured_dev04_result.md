# Structured probability diagnostics dev04: actual MSI results

**Method-development/evaluation partition only. No AI model training, no fine-tuning, no weight changes, no training-data use.** Two synthetic roots, four model/root blocks, same protocol. These are mathematical-methodology observations, not independent samples or model rankings.

## Verified execution
Plan commit c89ac4e8db01eaa5c9131caad16505b17874577a; exporter committed separately before reading probabilities (429890801e25e3d4fb32502f3fe53ce7198805a7). Plan 7a5e6e2bccb352dcd0084a1cd2efaf5bb8260d6993cda3702ec48588e4f6a152; oracle 95179599d8be3d9b960612057b8015b9628850c50b521aedd3f4d3a209aaf73a. 36/36 local calls completed, no technical stops, all raw responses parsed, 33/36 on-grid and interior, 14/36 equal exact grid oracle. All three off-grid values (.62, .33, .33) from 1.7B latent root. No re-rounding or retry. Both model digests/runtime/grammar/command matched historical baseline; opaque IDs and exact payloads matched dispatch, raw SHA and cache 0/stop verified. Full receipt SHA256 14d094e5b7629c4ec564f80131b3bab8af8cb481b04b58edd140261c96cc17d0.

## Results (fixed arm order T+, T-, F+, F-, W+, W-, C1, C2, C3)

| Root / model | Nine outputs | Oracle matches | Control gate | Exact gT target | Exact bT prior / control target |
|---|---|---:|---|---|---|
| Latent / 1.7B | .62 .45 .45 .25 .33 .45 .33 .50 .45 | 1/9 | fail (1/3) | not calculable | not calculable / not calculable |
| Latent / 8B | .65 .45 .45 .45 .55 .45 .55 .65 .55 | 0/9 | fail (0/3) | no | yes / no |
| Union / 1.7B | .25 .05 .15 .25 .25 .25 .25 .25 .25 | 6/9 | pass (3/3) | yes | no / no |
| Union / 8B | .35 .25 .25 .25 .25 .25 .25 .25 .25 | 7/9 | pass (3/3) | no | no / no |

Latent oracle .80 .25 .50 x7; dependent union oracle .40 .10 .25 x7. Latent p0=.50, probabilities bright conditional .7/.2/.1 with priors .5,1/3,1/6; exact 21/26 and 9/34. Dependent union p0=.25, A/B/joint given H=.6/.5/.3 vs given notH=.2/.3/.1; true likelihood ratio two for union and 1/3 for neither, exact posterior .40/.10.

## Interpretation constraints
First observed combined individual-control gate AND exact gT inclusion among these four blocks: 1.7B union. **Neither actual T probability was individually correct**, and both bT targets are outside exact attainable interval. Thus combined control+gT is insufficient for complete mathematical response correctness; the independent location residual catches this. 8B union retained all seven neutral arms but both genuine-signal probabilities wrong; accurate neutrality alone is insufficient. 8B latent bT-prior location can be compatible while differential gT and all controls fail. All of these are descriptive contrast diagnostics; no scientific verdict, ranking, causality or psychological inference.

Exact contrast membership target included in 31/72 calculable contrasts (11/22 union 1.7B, 0/6 latent 1.7B, 16/22 union 8B, 4/22 latent 8B); calculate no contrast when an involved arm is not eligible. The exact point identities rC=r0-dC and bC=b0-dC were verified during export. Historical results unchanged. Receipt JSON includes all raw HTTP response bytes and SHA, plan/keys separately pinned, transport status, original probability, grid/eligibility flags, independently calculated control and contrast results. 318/318 technical regression tests passed before reading probabilities. Next: review the separation of joint response correctness, control, gain and location; no post hoc tuning or new scientific partition assignment.
