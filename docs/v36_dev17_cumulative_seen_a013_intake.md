# Dev17: cumulative seen-screen regression and A013 source intake

No model training, calibration, holdout, human gold or scientific admission. No historical receipt or test definition was changed.

## Actual exclusion regression

A012 `evaluate_current` recognized the A011 source summary and the A012 synthetic root, but omitted the separately pinned A011 prompt delta and raw PDF hash-only rule. For all six distinct A011 prompts, a candidate with unknown root, no aliases/URLs and unrelated template was falsely unexcluded by this exact-match screen; the A011-specific screen excluded it. The original snapshot SHA alone had the same problem. `cumulative_seen_dev17.evaluate_latest` now unions both historical screens, preserving direct and linked exclusions. An exclusion-free result is explicitly not proof of independence or admission. Three tests cover all six prompts, raw SHA, A012 retention and the unknown candidate.

## New data source candidate A013

[BTS March 14, 2025 release, December 2024 U.S. airline traffic](https://www.bts.gov/newsroom/december-2024-us-airline-traffic-data-59-december-2023). HTTP 200 HTML snapshot, 116768 bytes, 95ced5d474df4bbfbb77239715ba76b74f8d170f1145003119e385f33336b436 (retrieved 2026-12-23 01:12:17 UTC; exact cloud original retained outside Git). Parsed factual anchors were checked against this exact snapshot. Restrict reuse to attributed selected factual summaries; no claim to complete redistribution rights/lawful clearance. Source revisions possible. No third-party website assets reused.

A seasonal adjustment can leave the displayed monthly level unchanged while changing comparison rates; forecast scope and rounded observed totals are distinct. These facts will test numerical coverage, computability and exactness separately. Known roster reviewed: no BTS series or known joint dataset among previous roots. New root is excluded prospectively (48 known roots / 47 known connected components), with no independence guarantee. Source intake receipt SHA f87014efc2a72715d337028a47de339cde46217ec54e18260090d87dab2a3d50. No cases generated or sent yet.
