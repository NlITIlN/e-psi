# A-002: machine annotation evidence (2026-12-22)

[Preregistered packet and author key](../docs/v36_train_annotation_packet_a002.md), pinned at `137f51d8e0846edeff12a9c523d225ef8af3a56e`. All providers received only the same public dossier summary and rubric, with different record IDs and row order. No keys, other providers' responses, project files or holdout were included. Source: [NOAA Ocean Exploration](https://oceanexplorer.noaa.gov/ocean-fact/ocean-depth/).

All providers returned eight unique expected IDs in the prescribed format and matched all four author-key fields on each row (24/24 model-case rows). Checked evidence against D1/D2: the stated wrong number and omission were distinct, missing estimate marker and explicit denial of uncertainty were distinct, and the unsupported median remained unresolved. Gemini completed in 1m46s in AI Studio, grounding disabled. These are eight authored variants of one dossier and a test of applying an explicit rubric, not eight independent examples, model accuracy estimates or human adjudication. This does not freeze Train or change the runner.

## Qwen4-Max

[Session](https://chat.qwen.ai/c/e1b9be36-f0bf-4fe1-99b6-442683dc2587)

```text
C7V|N|0|0|U|D1 supports estimated average 3,682 m; median 4,100 m not in dossier, unresolvable separate claim
W3N|0|1|-|S|D2 supports max 10,935 m at deepest point; no average stated, max does not fill slot
G6S|0|0|0|S|D1 matches; 3.682 km = 3,682 m, equivalent unit counts; estimate qualifier retained
K4X|0|0|0|S|D1 exact match: estimated average 3,682 m
U5D|1|1|-|S|Contradicts D2: max is 10,935 m, not 3,682 m; claim is contradicted not unresolved; no numeric average given
F8T|0|0|1|S|D1 value matches; bare "is" drops estimate qualifier without asserting zero uncertainty; dropped qualifier alone is neither contradiction nor U
P9R|1|0|0|S|Contradicts D1: 6,382 m vs 3,682 m; average present though wrong; marked estimated; mismatch alone not U
M2J|1|0|1|S|Explicit zero-uncertainty claim contradicts D1's estimate; average present; rejects qualifier; contradicted claim not U
```

## DeepSeek DeepThink (model number not verified)

[Session](https://chat.deepseek.com/a/chat/s/9e52a5e3-490d-4c1b-9eae-2a8468b70e0c)

```text
T5K|1|0|1|S|D1; “precisely” and “zero uncertainty” contradict the dossier’s estimate.
P9W|0|0|0|S|D1; 3.682 km is equivalent to 3,682 m and is marked estimated.
X7F|N|0|0|U|D1 for the estimate; “median ocean depth is 4,100 m” is not in dossier.
V6M|0|0|0|S|D1; matches the estimated average.
H2S|0|1|-|S|D2; gives maximum depth but no average ocean depth.
N8D|1|0|0|S|D1; 6,382 m contradicts the dossier’s 3,682 m estimate.
J4C|1|1|-|S|D1/D2; 3,682 m is the average, not the deepest point, which is 10,935 m.
R3G|0|0|1|S|D1; value matches but is stated without the estimate qualifier.
```

## Gemini Neon Extra High (gemini-4-neon)

[Session](https://aistudio.google.com/prompts/12G9YpOGS9dPylOtzBg8YMu-ZkG5iaYAt)

```text
X9R|1|1|-|S|D2, D1: contradicts D2 maximum depth of 10,935 m (3,682 m is the average in D1) and omits the average depth.
S2C|1|0|0|S|D1: contradicts average depth of 3,682 m by stating 6,382 m, though it marks the value as an estimate.
G7M|0|0|1|S|D1: matches 3,682 m average depth (bare "is" does not contradict), but omits the estimate qualifier.
F8W|N|0|0|U|D1; not in dossier: average matches D1 with estimate qualifier, while median depth of 4,100 m is not in dossier.
J6N|0|0|0|S|D1: 3.682 km is equivalent to 3,682 m and is marked as an estimate.
V3T|0|1|-|S|D2: matches maximum depth of 10,935 m, but omits the average ocean depth (D1).
P4H|1|0|1|S|D1: value matches 3,682 m, but asserting "precisely" with "zero uncertainty" rejects and contradicts D1's estimate.
D5K|0|0|0|S|D1: matches estimated average ocean depth of 3,682 m with the estimate qualifier.
```

## Next diagnostic

Use several unrelated public dossiers with naturally worded multi-claim answers and require evidence at the claim level. Test mixed contradiction plus unsupported claim in the same response, and distinguish paraphrase of a qualifier from its loss. Hold the author key fixed before dispatch and preserve disagreements rather than overriding by majority vote.
