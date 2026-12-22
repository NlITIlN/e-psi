# A-003: third blind pilot, final comparison (2026-12-22)

[Preregistered packet](../docs/v36_train_annotation_packet_a003.md), pinned at `8bb658259d92600b20d6df02fc5c6841f5dc7671`. Only the public dossiers, rubric and permuted opaque ID/candidate pairs were sent. The [erratum](v36_a003_preregistered_key_erratum.md) was committed before reading Gemini. Both keys are scored; raw answers remain unchanged in the links below.

| Provider | Original key | Rubric-consistent key |
|---|---:|---:|
| [Qwen4-Max](https://chat.qwen.ai/c/82accdf6-e440-456d-ad53-32e924221900) | 11/12 | 12/12 |
| [DeepSeek DeepThink](https://chat.deepseek.com/a/chat/s/73b311c0-63f0-4155-86ee-7ee340ad2c3f) | 12/12 | 11/12 |
| [Gemini Neon Extra High](https://aistudio.google.com/prompts/1YI6PoorfzxMCs99MrP65fcoF0ZTvok1I) | 11/12 | 12/12 |

11/12 cases unanimous; 34/36 original-key matches and 35/36 corrected-key matches. Complete IDs, no refused/missing cases. The 12 variants are clustered into three source dossiers; repeated judgments are not independent observations. Do not infer general model accuracy, inter-rater reliability or Train acceptance.

## Final labels by source case

| Case | Original | Corrected | Qwen ID / row | DeepSeek ID / row | Gemini ID / row |
|---:|---|---|---|---|---|
| 1 | 00S | 00S | B7M / 00S | Y5C / 00S | V2F / 00S |
| 2 | 10U | 10U | P4V / 10U | D8M / 10U | Q3J / 10U |
| 3 | 01S | 01S | C9R / 01S | F3T / 01S | M6P / 01S |
| 4 | 01U | N1U | E6J / N1U | T9G / 01U | Z8L / N1U |
| 5 | 00S | 00S | S8Q / 00S | K6D / 00S | N7D / 00S |
| 6 | 10U | 10U | U3D / 10U | J2P / 10U | P5H / 10U |
| 7 | 11S | 11S | G5W / 11S | E8L / 11S | B2G / 11S |
| 8 | 01S | 01S | H1Z / 01S | R4Q / 01S | C8K / 01S |
| 9 | 00S | 00S | L2F / 00S | C1H / 00S | G4V / 00S |
| 10 | 01S | 01S | K4T / 01S | W7S / 01S | S6Y / 01S |
| 11 | 10U | 10U | A7X / 10U | U2Y / 10U | H3R / 10U |
| 12 | 11U | 11U | N6P / 11U | Z9B / 11U | F7W / 11U |

## Evidence audit

The three recognized W1 vs W2's distinct denominators, T1 vs T2's distinct quantities, and L1 vs L2's distinct objects. Mixed cases 2, 6, 11 and 12 preserved a direct contradiction and an independently unsupported claim on separate spans. In case 4 all three supported the majority statement using W1 and marked the annual remeasurement unsupported, and all found the mandatory numeric slot absent. DeepSeek's final T9G prose agrees with those observations but its X field remains 0; Qwen E6J and Gemini Z8L used N. Original key printed 0 erroneously. This is a label aggregation discrepancy, not an evidentiary dispute. Evidence coverage here was manually inspected, not measured by an independent human panel. Preserve evidence and structured labels separately.

Recommended deterministic regression: from individual claim states derive X and U, cross-check reported summaries, quarantine contradictions between fields without overwriting raw output. Validate coverage separately from claim truth. Use real local inference only at the separately defined deployment smoke-test boundary.
