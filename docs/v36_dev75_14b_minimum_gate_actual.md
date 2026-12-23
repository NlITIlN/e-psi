# Dev75: 14B operational gate, actual 23 December 2026

The frozen Dev74 extension ran on the user's MSI using Qwen3-14B-Q4_K_M, 12 requested GPU layers and the same visible prompts, order, author keys and requested runtime settings. Actual raw receipt: SHA-256 `fb6ad85645d0dc7565167baf331acbf6f69a3213b6109b854965f50b948a4faf`. 24/24 calls observed and technically qualified, no technical stop or resource guard. The original 9-GiB preflight passed. Minimum physical memory during run: 2,546,434,048 bytes; minimum free GPU memory 2909 MiB; maximum GPU temperature 68.9 C. The own server exited normally, no guard relaxation. These are sampled minima/maxima, not guarantees of future resource availability.

| Model | Arithmetic | Conditional | State | Strict total | Unknown state | Operational gate |
|---|---:|---:|---:|---:|---:|---|
| 1.7B Q4 | 4/8 | 0/8 | 4/8 | 8/24 | 4/4 | Fail |
| 4B Q4 | 6/8 | 4/8 | 8/8 | 18/24 | 4/4 | Fail |
| 8B Q4 | 7/8 | 5/8 | 8/8 | 20/24 | 4/4 | Fail |
| 14B Q4 | 8/8 | 4/8 | 8/8 | 20/24 | 4/4 | Fail |

The frozen threshold is total >=20/24, every domain >=6/8, unknown states 4/4, all calls technically qualified. 14B passes arithmetic and state, but fails conditional; it has the same overall strict score as 8B and one fewer conditional hit. None of the four observed artifacts passes. This is not a universal model-size threshold and not evidence that size alone causes errors. All prompts are synthetic related cases; no independent corpus, model training, semantic gold, or scientific admission.

All four 14B conditional errors are the explicitly formula-supplied Bayesian subcases C5–C8. The four simple conditional-frequency cases were correct. Independent integer-mass arithmetic: C5 6/(6+6) = 0.50 (answer 0.45); C6 3/(3+7) = 0.30 (answer 0.25); C7 6/(6+14)=0.30 (answer 0.60); C8 3/(3+12)=0.20 (answer 0.10). The target values are exactly on the grid, so rounding cannot explain these disagreements. The 14B format/mode identification is 24/24, all unknown states correctly abstained, average absolute exact numeric error in the scorer's existing defined numeric roster is 1/40. The cause of numeric failures is not identified by this test.

Preserve the Dev75 actual; no rerun to chase passing scores. Next, investigate arithmetic structure with an independently preregistered cheap diagnostic that separates multiplication and addition/normalization from the end-to-end probability task, and use only approved generic public synthetic questions for external mathematical review. Do not modify the B75 threshold or interpret the operational gate as scientific quality ranking.
