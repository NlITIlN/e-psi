# Dev128 - append-only development source inventory

**Method-development/evaluation partition only.** No model training, no scientific admission, no external dispatch. Parent Dev127; Dev104 and Dev118 remain immutable.

Replayed Dev118 against five original documents, the two appended source receipts Dev120/126 against their original bytes (including Treasury visual cross-check and NLM policy bytes), and the actual historical no-match receipts Dev121/127. Exact receipt equality and SHA-256 verified. Dev127 includes the Treasury positive control and reserves the NLM root, raw SHA-256, URL, own factual summary and template. No new historical-screen computation in this inventory.

| Measure | Dev118 | Dev128 |
|---|---:|---:|
| Already-seen diagnostic records | 26 | 28 |
| Captured candidate records | 4 | 6 |
| Verified original source documents | 5 | 7 |
| Represented known components | 3 | 3 |
| Unassigned provisional candidates | 1 | 3 |
| Scientifically admitted independent units | 0 | 0 |

LOC English and Spanish are one source family; EIA linked variant remains within known EIA component; USGS known component remains represented. NARA, Treasury and NLM are provisional unassigned, not newly proven independent units. Five existing originals and their associated scope records unchanged. Two new originals are Treasury November 2026 MTS and NLM 2023 baseline personal-author aggregate table. Three verified policy documents (NARA, NLM old redirect and NLM current policy), one Treasury table PNG derivative and Treasury public policy observation are kept separate from source-document counts. No legal grant inferred. The known historical hash-only (4), summary-only (18) and restricted (6) counts are carried as historical Dev104 measures, not independent samples.

All source bytes remain local. The associated summaries teach source interpretation: displayed vs latent aggregation and correct conditional denominators, not new model scores. No dispatch, human gold, calibration or holdout access.

Receipt: evidence/v36_dev128_development_inventory_delta.json. Validation: python -B -m unittest test_development_candidate_inventory_dev128 -v.
