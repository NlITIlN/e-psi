# A005 blind machine annotation receipt (2026-12-22)

19 authored candidates, four provisional public dossier roots. Each Qwen4-Max, DeepSeek DeepThink (Search off), Gemini Neon Extra High Studio (grounding and URL context off) received its own shuffled opaque IDs, without author keys. All 57 final rows returned.
- X/O/U: 57/57 agreement with the provisional author key.
- Per-slot coverage: 57/57 whole vectors. Not 57 independent examples or human agreement.
- Qualifier: 56/57. Qwen QV6N2 (a005_03) calls the qualifier omitted on a publication-only answer; DeepSeek, Gemini and author key label not_applicable, because no requested filing amount was stated. Keep all original labels; explicitly define applicability by in-scope value rather than by family-level qualifier instruction in the next rubric revision, not retrospectively.
- Exact span check: one DeepSeek span D96WI drops the word 'in' from '10.3 percentage points higher than in March'. Meaning agrees but quotation is not exact; exact offsets cannot be accepted for this span. Preserve the observed string, not a silently repaired quote.
- Evidence summaries and transcribed spans are in the receipt JSON, complete original responses in recorded provider chat links. Not a byte-exact export. No human gold, no representative Train, no model accuracy inference or Phase 1A approval.

The dossier contrast between bare world claim and literal claim about a supplied complete mini-dossier preserved X=N vs X=1. The percent vs percentage-point error fills the named slot but remains contradicted. Historical March-only and publication-only statements fill none of the requested slots. No Holdout or Calibration touched.

