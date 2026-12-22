# First live local inference: Qwen3 1.7B, 2026-12-22

This is a technical Train-only transport/inference smoke run, not model training, a representative evaluation, or Phase 1A acceptance. No Holdout was read. The historical integrated T01–T22 runner remains unconfirmed.

## Windows portability
- A regression against the original JSONL collector failed on literal U+0085, U+2028, U+2029 in a valid JSON string. The LF-only framing fix passed LF, CRLF, no-final-LF, invalid blank-line rejection, and empty-file missingness cases.
- A full Windows run then reached 105 tests and found three errors due to CP1251 defaults: redirected Step 3 multilingual CLI output and implicit Train fixture decoding. Explicit UTF-8 CLI streams and file decoding fixed these failures; 105/105 unittest tests passed on Python 3.14.0. No mathematical formula changed. The two frozen fixture byte digests remained unchanged.
- See `.gitattributes` for their exact byte-preservation rules.

## Live run
- Qwen3-1.7B Q4_K_M weights (pinned ggml-org revision daeb8e2d528a760970442092f6bf1e55c3b659eb, SHA-256 d2387ca2dbfee2ffabce7120d3770dadca0b293052bc2f0e138fdc940d9bc7b5).
- llama.cpp b13171, commit 88405c1af, CPU, four threads, 2048 context, one slot; offline and bound only to 127.0.0.1. Model startup and four HTTP completions independently observed. Temperature 0, seed 42, max_tokens 256, reasoning off.
- Transport: 4 planned, 4 captured, 4 OK, each finish_reason stop. About 2.7–7.4 seconds per response. No cloud API. The process was stopped after collection.
- Content: fan correctly 42 W; lock mechanical and no documented interval; conversion correctly 125 cm. The fourth response retains the estimate of 12 L but introduces unsupported low-volume classification, low-to-moderate range, and clinical/environmental leakage framing. This confirms why transport OK and semantic fidelity must remain distinct. Empty think tags were also retained verbatim.
- [Evidence JSON](../evidence/v36_local_smoke_qwen_2026-12-22.json) includes exact raw HTTP bodies, requests, stop reasons, timings and provenance. The source and raw logs are preserved separately. There is no release score and no independence claim for four synthetic prompts.

## Reproduction on a fresh machine
Copy the two exact scripts in `tools/local_windows` to a new dedicated parent folder containing an `e-psi` checkout, pinned GGUF and verified CPU runtime directory `llama-b13171`. The scripts expect these relative names. First execute `python -B check_readiness.py` (health only). When authorized, execute `python -B run_first_smoke.py --start-approved`, which creates a fresh randomized dispatch directory, isolates the private plan from the model, and captures raw output. No automatic retry of a model response; absent observations remain absent. The local adapter uses ensure_ascii=True for its JSONL output; the corrected CLI collector independently handles unescaped Unicode separators.
