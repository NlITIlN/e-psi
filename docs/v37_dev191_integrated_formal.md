# Dev191 — v3.7 draft integrated formal audit

**Method-development/evaluation partition only. No scientific admission, model weight training, Calibration or Holdout.** Pinned Dev190 `b290a0a0f1875a807600d91b0d012ecb837e1f5c` plus the six new candidate formal sources/config/control files. Source history remains unchanged, including every Dev93 historical source SHA. The candidate alternate `formal_real/v37_lakefile.toml` keeps the original build configuration intact; Mathlib local dependency and cached artifacts were reused. This is a joint package build, not a fully clean independent rebuild of the entire dependency tree.

## Integration problem detected and resolved

`EPsiEvidenceRefinement.lean` includes the verbatim existing `EPsiSourceSemantics.lean` declarations (16 historical standalone assertions) and then 11 new refinement assertions. Importing both as separate modules would duplicate names. The candidate integration uses `EPsiEvidenceRefinementIntegrated.lean` with `import EPsiSourceSemantics` and the exact original refinement suffix; the original standalone source remains unmodified. `EPsiV37Audit.lean` imports 17 libraries and explicitly prints each of the 274 real theorem axioms; `Dev191CoreAudit.lean` prints all 203 core theorem axioms. No new mathematical assertions counted; this integrates 67 previously separate assertions and rechecks the previous 410.

## Actual MSI results, 24 December 2026

| Check | Result |
|---|---|
| `lake -f v37_lakefile.toml --no-cache --fail-fast build` | Exit 0, 4481 build jobs, 27.965 s, 274 unique actual named theorem entries. |
| `lake --no-cache --fail-fast build` core | Exit 0, 0.304 s (existing build cache). |
| `lake lean Dev191CoreAudit.lean` | Exit 0, 10.110 s, 203 unique actual named theorem entries. |
| Core `lake lean Reject.lean` | Exit 1, proposition proved false by decide. |
| Real `lake -f v37_lakefile.toml lean Dev191RejectIntegrated.lean` | Exit 1, false numerical proposition left as unsolved False. |

477 distinct names across two packages, actual stdout verified exactly against the audit source, no nonstandard axioms (only standard propext, Classical.choice, Quot.sound or none); no sorryAx. The 4481 jobs include dependency jobs and do not mean 4481 project proofs. Both negative controls reject. Source manifest 40 artifacts, raw binary stdout/stderr/metadata and sha256 preserved. Receipt `evidence/v37_dev191_integrated_formal_receipt.json`, SHA-256 `16c513c3f5d557bdc0fce4a8e8a575ed4ef02bcf4ab547ff70b456c852c3c8d9`. Five focused integrity tests passed in 0.047s.

This completes the integration step in the Dev189 plan, not a complete formal proof of runtime semantics, statistical applicability, source independence, or historical runner equivalence. Scientific gate remains unchanged. Full Python regression on the later pinned consolidated revision still required. No additional generation or source dispatch.
