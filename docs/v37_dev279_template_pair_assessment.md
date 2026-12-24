# Dev279 — freeze the paired comparison before local execution

Dev276 is still not dispatched because the MSI resource preflight is below the predetermined RAM/VRAM thresholds. No change to its frozen plan, model, runtime, prompt, parameters, or previous evidence.

The new offline paired evaluator replays the eight fixed historical cases against Dev274/275, preserves independent A/B groups and distinguishes raw strict JSON validity from an auxiliary exact-empty-envelope-only diagnostic. It does not repair malformed output, treat missing or truncated text as a semantic error, or infer correctness from valid syntax. It compares normalized values only where both sides are parseable. A transition from invalid to valid may therefore be a format-only change with the same incorrect answer.

Before actual inference, freeze the baseline and test strict correct/wrong values, exact envelope, malformed wrappers, duplicate keys, truncation/no dispatch, format-only change vs content change, and A X/O vs full flag agreement. After Dev276 completes, the evaluator requires pinned plan/runner identity, exact dispatch/result/HTTP evidence and server exit. The future receipt keeps strict and auxiliary results distinct, does not aggregate A/B, and has actual scientific n=0. No external A disclosure, gold, ranking, or causal claims.

At 18:45 MSK free RAM 3069.1 MiB, free GPU memory 4762 MiB, utilization 27%, temperature 64.2 C; no server or run directory. User processes remain untouched.
