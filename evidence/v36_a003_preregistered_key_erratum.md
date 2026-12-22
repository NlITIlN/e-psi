# A-003: author-key erratum for case 4

Original pinned packet: [8bb6582](https://github.com/NlITIlN/e-psi/blob/8bb658259d92600b20d6df02fc5c6841f5dc7671/docs/v36_train_annotation_packet_a003.md). Do not alter the original key, dispatch or raw outputs. Found during first readback, before the final Gemini answer was read. Score against both original and corrected key in the final pilot evidence.

Case 4 says the named ice group stores most freshwater and that researchers remeasure the share every January. W1 supports the first claim because 68.7% exceeds half; no numeric share was supplied, so O=1. The schedule claim is unresolved and no claim contradicts the provided dossier, so U=U and the preregistered **rule** yields X=N. The row printed in the author key is `01U`, which is internally inconsistent. Corrected row: `N1U`. The rubric itself is unchanged.

- Qwen E6J: `N1U`, agrees with rule; the original row would have marked it as a mismatch.
- DeepSeek T9G: `01U`, correctly identifies unresolved evidence in prose but the X field fails to propagate it. This is a label inconsistency against the rule, not evidence that the underlying claim is false. Matching the original row does not make it correct.
- Gemini Z8L: pending when erratum was recorded.

No other row is re-keyed. Structural invariant for this pilot: `X=0` requires `U=S`; `X=N` requires `U=U`; contradiction `X=1` may coexist with either value of U. This is a prospective consistency check, not permission to silently repair provider records.
