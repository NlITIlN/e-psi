# First local inference: technical handoff

The cloud-side capture path has passed the fake adapter round trip. It has not loaded any model and cannot establish inference, quality or Phase 1A acceptance. Four authored synthetic Train-only prompts, including non-ASCII and a missing-evidence prompt, are fixed in `fixtures/local_interface_smoke_v1.json` (SHA-256 `297350b3c28024d2d0501b343795e28cbf7044dedaec15766a0c6188ac42f379`). They are not four independent evaluation families. No release metrics or holdout are used.

## Reproducible cloud checks

```sh
python -B -m unittest -v test_local_interface_smoke
python -B -m unittest -q
python -B local_interface_smoke.py prepare smoke-run-01
python -B local_interface_smoke.py verify smoke-run-01/private_plan.json smoke-run-01/public_dispatch.json
```

Preparation is deliberately randomized for run/dispatch IDs; the prompt bytes are invariant. Use a fresh directory; never reuse an old response batch. The fake end-to-end CLI test verified shuffled join, four returned records and strict scope flags. Separate tests verified prompt substitution, unknown/duplicate/cross-run IDs, non-JSON values, refusal, timeout, truncation and a missing record without changing the planned denominator.

## Stop here before the real run

Required selection for the executable adapter: approved local checkpoint/model ID and revision plus the runtime and version (including tokenizer/chat template, quantization and execution environment). No exact checkpoint or runtime was pinned by the current v3.5 passport/spec; Phase 2's broad 1B–14B band is not an executable selection. The owner did not authorize launching the live test yet. Do not select or download weights for the owner, substitute a cloud provider or use any holdout.

When approved:

1. Record model artifact identity/hash (for integrity only), runtime version and startup log, tokenizer/template, quantization, chosen device, generation settings and timeout. Observe actual offline load of the selected artifact, rule out automatic cloud fallback, and do not treat model-authored IDs/token claims as proof.
2. Run the four verified inputs through the selected adapter with no keys or mapping supplied to the model. The adapter receives only prompt text; transport retains run and dispatch IDs. Record actual prompt, raw output, completion/stop reason, timings, token counts if the runtime exposes them, and process/backend evidence separately. Map one terminal transport status per observed row to `ok`, `refusal`, `timeout`, `truncated`, or `error`. No observation must remain absent in the input log, becoming `not_observed` at collection. Do not infer valid refusal from an uncaptured response.
3. Produce UTF-8 JSONL with four keys per observed row: `run_id`, `dispatch_id`, `status`, `raw_text`. Keep the separate private plan inside the analysis environment; the collector does not check sandboxing. Join via:

```sh
python -B local_interface_smoke.py collect smoke-run-01/private_plan.json smoke-run-01/responses.jsonl smoke-run-01/report.json
```

4. Engineering pass requires independently observed local inference, verified prompt bytes, validated run mapping, raw evidence and returned model text for all four ordinary prompts (report failure states rather than deleting them). A joined transport report is not an inference attestation or measured content-quality score; it never declares release acceptance. Step 3 calibration, actual scientific Train freeze, Phase 1A 12–15 dossiers plus parser assessment and historical runner coverage, and Holdout remain separate.
