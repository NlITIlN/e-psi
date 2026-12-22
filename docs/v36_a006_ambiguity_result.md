# A006: observed real source ambiguity annotation (dev05)

**Method-development/evaluation partition only. No AI model training, no fine-tuning, no weight changes, no training-data use.** Three machine reviewers in separate fresh conversations; no human gold, no independent scientific sample or scientific partition assignment. Two public fact-summary roots (EPA national overview and USDA-NASS vintage reports); 12 authored examples, 20 slots, repeated providers. Original full-source bytes not recovered; selected authored fact summaries only. No new local model calls.

Preregistered commit d9e895afc81c6368fbecdad30670a7607dbe9f3c. The three exact unkeyed packets were delivered as attachments; same wrapper, Qwen3.8-Max, DeepSeek DeepThink Search off, Studio Neon Extra High no tools. No retries. 60/60 observed and contract qualified. Coverage 48 P and 12 M, all 20 distinct slots unanimous. Claim+coverage paired verdict unanimous 19/20; 58/60 agree with provisional original key. Qwen and DeepSeek 19/20 each, Studio 20/20. Claim uncertainties (P,U): 4/48 present observations, not missing nor incorrect. No claim score from missing fields. No provider ranking.

Single disagreement: n5 "14,891,756 thousand bushels is necessarily the latest estimate in December 2026." Original key P/U, Qwen and DeepSeek P/C, Studio P/U. The selected USDA-NASS summary establishes the January 2026 vintage but explicitly does not establish a date after that release. A statement that the figure is *actually* latest in December is not established (world-claim U); a claim that the summary *guarantees* it is latest is contradicted by the summary's limitation (meta-claim C). The word "necessarily" creates a plausible ambiguity in the candidate's assertion scope. Therefore no majority overwrite or reviewer error claim. Retain the original key, all three raw labels and separate prospective tests:
1. Actual December value equals the January 2026 value (U).
2. The selected summary expressly guarantees that the figure is latest in December (C).
3. Selected text does not establish a latest value after Jan 2026 (S).
4. As-of the January 2026 release, the estimate was that specified figure (S).
5. No revision exists after January 2026 (U).
All variants linked to same existing root; not new independent observations. Source-claim scope distinction is a proposed rubric clarification, not a result of a future test.

Evidence note: Qwen's quote for n3 difference is exactly "25,012" but lacks units and direction; the surrounding authored answer includes both. Qwen's quotes for dated values sometimes contain only the numeric and unit substring, not vintage. Unique substring validation is necessary but insufficient for semantic evidence completeness. Preserve raw quotes; separately audit whether evidence alone identifies required subject, scope, unit and qualifier. Not equivalent to missing answer field or false claim.

Receipt JSON SHA256 0145b876d8edf4041c88bce3e934b54d0e5cad338220a512fc3b172170f12c24. All raw three provider outputs are separately hashed and retained. Rebuild verified; 341/341 technical tests before commit. No full-source snapshot, no scientific corpus freeze, no AI training. The next step is prospective scope/evidence distinction, while separately maintaining public source lineage and scientific readiness constraints.
