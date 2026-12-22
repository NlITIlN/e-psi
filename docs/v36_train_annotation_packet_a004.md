# A-004: diverse public dossier candidate intake

Preregistered 22 December 2026. **Not admitted to Train; not a validation or Holdout set.** 22 author-written candidates across five provisional roots (four classes per family plus two unknown-only probes). Different agencies/documents and fact lineages provide initial diversity, not statistical independence. Before admission, audit source lineage, near duplicates, rubric ambiguity and annotator disagreement; no majority vote as gold. No model training or performance claims.

## Sources and rules

- C: [census_2020_apportionment](https://www.census.gov/newsroom/press-releases/2021/2020-census-apportionment-results.html) (2021-04-26). Provide the 2020 US resident count and its complete reference date.
- F: [fao_sofo_2020_deforestation](https://www.fao.org/interactive/state-of-forests/2020/en/) (2020 report). State the estimated annual deforestation rate for the 2015–2020 interval, including that interval and the rate's unit.
- G: [esa_gaia_launch_factsheet](https://www.esa.int/fi/articles/about-us/directorates/science/gaia/gaia-factsheet) (2025-08-15 factsheet). Give Gaia's exact launch date and total launch mass.
- E: [eia_electricity_2023_feb2024](https://www.eia.gov/tools/faqs/faq.php?id=427&t=3) (2023 figures, preliminary February 2024). Give the 2023 utility-scale generation and additional small-scale solar PV generation, including units and scopes.
- M: [imo_sulphur_2020_historical](https://www.imo.org/en/mediacentre/pressbriefings/pages/34-imo-2020-sulphur-limit-.aspx) (2019-12-20 announcement). For January 1, 2020 as described in the dossier, state the sulfur limits outside and within designated Emission Control Areas.

The machine-readable private fixture holds closed paraphrased mini-dossiers, explicit tasks and coverage rules, author key/rationales, and independently permuted opaque dispatch IDs per annotator. The source URLs document provenance only: the machine annotator must not open them or use external knowledge. Dispatch only instructions, text dossiers, tasks, coverage rules and blind ID/family/answer records. Do not include source URLs, author key, case IDs, private manifest, project passport or prior outcomes in blind chats. Keep raw outputs and claim spans; no post-hoc corrections to original preregistration. Unknown-only X=N is diagnostic and maps to normative null[unverifiable], not class A00; X=1 may coexist with U. O is coverage, not accuracy.

## Before admission
- Reconcile exact claim spans and scope/slot judgments against the dossier.
- Preserve conflicting outputs and technical failures separately from incorrect annotation.
- Record model, settings, timestamps, order and prompt hash per reviewer.
- Exclude source-related variants from independent split counts; no source root can occur in multiple splits.
- Only a preregistered candidate packet, no human gold claims. Review by multiple models is a pilot.
