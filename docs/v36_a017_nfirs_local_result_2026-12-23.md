# A017 local-only source-bound diagnostic — 23 December 2026

Both six-call runs completed, observed/qualified transport 12/12, 0 missing and no technical stop. Frozen plan a920954155b2a54d44c8fe9d193feab6e21ffdc5a08c9988b756a06f6f807ae6 and original runner a50784c1a579edcd52e5807c956f8d8bbdd137e6f5043057fd2efef68c24a7a6 unchanged. Raw receipt 90dd991e653f771881e734f0e6b05604c4a4755f2ad7ca329e04647569760d87. The first receipt attempt correctly failed closed because the manually transcribed runner pin omitted one `d`; actual runner bytes and both dispatch metadata independently matched the correct 64-character SHA256. Corrected only the receipt checker pin, added an unmocked input-pin test, and replayed the saved raw outputs without rerunning the models. 5/5 focused checks passed. No source, question, key, runner or output edited.

## Provisional author observations (not scored)

| Question | Qwen3 1.7B Q4_K_M | Qwen3 8B Q4_K_M |
|---|---|---|
| counts | Departments and nearly 1.1m retained; replaced greater-than 30m with approximately 30m and claimed figures precise. | Preserved all three values and qualifiers. |
| ratio_real | Correctly distinguished fire-incident coverage and response share, exact share not supplied. | Same distinction, explicitly noted nearly and more-than. |
| ratio_toy | 3.67%, stated hypothetical and not exact observed share. | 3.67%, stated fictional exact inputs do not establish observed precision. |
| scope | Claimed completeness not established although summary explicitly says voluntary/incomplete; rejected all-response denominator and exact national count. | Explicitly rejected completeness, inappropriate denominator and exact national estimate. |
| coverage_toy | 630,000 instead of 110000000/63; correctly conditional. No explanation of underlying mechanism inferred. | Approximately 1,746,031 before rounding, not exact rational nor nearest integer 1,746,032; correctly conditional. Truncation mechanism not established. |
| time | Correct 2025 and 2026 but unsupported claim NFIRS count verifies NERIS count. | Correct years and rejects cross-system count equivalence. |

Exact arithmetic independently verifiable: 1100000/30000000 = 11/300; percent 11/3, approximately 3.67%. 1100000/(63/100) = 110000000/63 = 1746031 + 47/63, nearest integer 1746032. The ratio_toy question requests a percentage but does not explicitly request both exact and rounded forms (frozen author key has both slots); preserve the discrepancy, do not penalize an omitted exact fraction based on that under-specified demand. No retrospective amendment or scored method performance. coverage_toy explicitly asks before rounding and approximate total; distinguish exact from rounded. These are toy conditional inputs, not verified national estimates. No independent reviewer yet, no human gold, no scientific admission or corpus independence, no model weights changed. One linked source family, 12 calls, not 12 independent families.
