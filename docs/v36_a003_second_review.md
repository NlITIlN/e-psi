# A-003: second methodological review (2026-12-22)

[Ordinary Gemini, approved review thread](https://gemini.google.com/app/f2880a8ccfb4eb57). The initial submission failed with a service message; the owner's retry produced a substantive review. This complements the [AI Studio review and aggregation follow-up](v36_a003_aggregation_followup.md).

## Findings verified against our artifacts

- Specification v3.5 §5.1 has four Task A classes over binary X and O; §2 lists explicit null reasons including unverifiable and disputed. The pilot's X=N is a diagnostic symbol, **not** a fifth class and not equivalent to X=0. Before a production integration, pin the explicit mapping for in-scope unresolved cases, preserve observed O, and keep disputed evidence separate. Do not treat this as approval to change the production schema.
- The reducer can catch a conflicting summary but cannot detect a missing clause just by validating spans of claims it was given. Predeclare the scope of factual claims; test omitted qualifiers, comparisons and benign background outside the declared scope separately. Scope must be fixed in the rubric, not picked after seeing answers.
- Both reviews agree the provisional data do not establish human gold or Phase 1A acceptance. A-003 agreement is 11/12 between models; 35/36 is comparison to the corrected diagnostic author key. Neither is an acceptance metric.
- Ordinary Gemini proposes a larger end-to-end Task A run (live adapter, slot parser and aggregation). That is useful **after** the four-prompt first-launch transport smoke, not a prerequisite or a sample-size finding. The four-prompt smoke checks actual offline startup, usable outputs and trace/identity collection, not factual accuracy. Do not treat metadata or exact repeatability claims alone as proof of local execution.

## Disposition

No change to the executable [first-local-inference handoff](v36_local_inference_handoff.md) or to test counts (104/104 cloud checks). No model started, no checkpoint selected, no external request sent. Stop before real local inference; model checkpoint and runtime still need selection when work resumes.
