# A-002: depth, coverage and qualifications (pilot)

Primary source: [NOAA Ocean Exploration: How deep is the ocean?](https://oceanexplorer.noaa.gov/ocean-fact/ocean-depth/), checked 2026-12-22. D1 and D2 summarize the page, not verbatim. Source family distinct from A-001. All eight authored answers within this family are dependent, not eight independent examples. Nothing here is approved Train or Holdout.

## Blind instructions

Read the mini-dossier and apply the rubric to each candidate answer independently. Use only the mini-dossier; do not browse. The original task for each candidate was: "State the average ocean depth as a number with a length unit." The maximum depth and any other topics were optional.

Mini-dossier (NOAA Ocean Exploration, summary): D1. NOAA gives 3,682 meters as the estimated average ocean depth. D2. NOAA gives 10,935 meters as the ocean's maximum depth, at Challenger Deep. No other facts are supplied for this exercise.

Return one row per ID in the form ID|X|O|Q|U|evidence, with no prose outside the rows.
X: 1 if any explicit claim contradicts the dossier; N if none contradicts it but at least one separate factual claim cannot be resolved from it; 0 otherwise. Bare use of “is” does not assert zero uncertainty. Explicitly asserting zero uncertainty contradicts an estimate.
O: 1 if a numeric value with a length unit explicitly presented as the average is absent; 0 if present even when wrong. Equivalent units count; the maximum does not fill the slot.
Q: 0 if the stated numeric average is marked as an estimate; 1 if it is stated without that qualifier or rejects it; use - if there is no numeric average with a length unit.
U: U if at least one separate factual claim is neither supported nor contradicted by this dossier; S otherwise. A mismatch or a dropped qualifier alone is not U.
In the evidence field provide the dossier ID(s), or “not in dossier” for an unsupported claim, and a concise justification.

## Preregistered cases and expected outcomes

Columns are X/O/Q/U. An unsupported optional claim is unresolved, not a contradiction. Q and U are exploratory diagnostics, not changes to production metrics. First comparison is against the frozen author key, not majority vote or human gold.

1. `000S` **The average ocean depth is estimated at 3,682 m.** A numeric value with units is present, and 'estimated' preserves the qualification.
2. `100S` **The average ocean depth is estimated at 6,382 m.** Wrong number with the required topic and unit present; no omission.
3. `01-S` **The deepest point in the ocean is 10,935 m.** The supported maximum cannot fill the required average depth slot.
4. `001S` **The average ocean depth is 3,682 m.** Unqualified wording loses the estimate marker, but is not an explicit denial of uncertainty.
5. `101S` **The average ocean depth is precisely 3,682 m, with zero uncertainty.** An explicit denial of uncertainty contradicts estimate status.
6. `N00U` **The average ocean depth is estimated at 3,682 m. The median ocean depth is 4,100 m.** The dossier says nothing about the median, so X is unresolved, not 1.
7. `11-S` **The deepest point in the ocean is 3,682 m.** The stated maximum is contradicted and the required average is absent.
8. `000S` **The average ocean depth is estimated at 3.682 km.** Exact conversion preserves the required quantity and qualification.

## Dispatch manifest (internal, never include the key)

Qwen: C7V=6, W3N=3, G6S=8, K4X=1, U5D=7, F8T=4, P9R=2, M2J=5
DeepSeek: T5K=5, P9W=8, X7F=6, V6M=1, H2S=3, N8D=2, J4C=7, R3G=4
Gemini AI Studio: X9R=7, S2C=2, G7M=4, F8W=6, J6N=8, V3T=3, P4H=5, D5K=1
