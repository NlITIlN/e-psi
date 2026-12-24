# Dev195 — independent exact local sensitivity of European aggregate displays

Method-development/evaluation only. Local arithmetic on the already captured public numerical facts, not raw source reproduction. Source-specific rights/account handling remains unresolved in [Dev173](v36_dev173_review_terms_screen.md); no model or external reviewer received source-bound material. The two original publication captures and Eurostat policy capture match the recorded SHA-256. No claims of legal clearance, source correction, model training, independent semantic gold, scientific admission, Calibration or Holdout.

## Exact cross-check and a new conditional sensitivity result

The existing [Dev163](v36_dev163_european_aggregate_intake.md), [Dev168](v36_dev168_european_author_draft.md), and Dev169 conditional inconsistency results are preserved unchanged. An independent SymPy 1.14.0 exact rational linear-programming method verifies the same relations. Represent every half-open upper bound by one common strictly positive slack (capped by 1); a finite list admits a strict witness iff such slack exists. The ratio bounds become linear after multiplying by positive generated mass. Every feasible exact witness was checked directly as rational fractions and every 2014 decision verified independently by the open ratio interval derived from generated_2014 in (g2024-d-1,g2024-d+1). The actual published quantities are not established to have these shared-scope/rounding properties.

- DfT displayed total 342.6 versus component sum 342.5: feasible hypothetical one-decimal rounding witness, total 342.55, each component shifted +0.01 (the two displayed totals can coexist; not an actual reconstructed amount).
- Eurostat 2023 and 2024 printed quantity vs rate pairs: exact hypothetical witnesses exist. Distinguish published rates from quotient of the printed amounts.
- Eurostat 2014 with the combined hypothetical scope and rounding constraints: closed relaxation infeasible when g2024=517, increase=38, recycled2014=208, percentage=43.0. As in Dev169, no simultaneous latent witness under the stated assumptions.

Sensitivity with one displayed value at a time changed by at most ±3 display steps, other three held fixed, 24 variants (not actual source modifications):

| Single changed display | Nearest feasible in the grid | Number of own display steps |
|---|---:|---:|
| generated 2024 517 | 519 | +2 |
| increase from 2014 38 | 36 | -2 |
| recycled 2014 208 | 207 | -1 |
| recycling rate 2014 43.0% | 43.2% | +2 tenths of a percentage point |

All smaller absolute perturbations in either direction fail inside this grid. Each feasible value is a counterfactual witness, not a recommended correction, a ranking of likely source mistakes, a claim of actual measurement method or a comparable cost across fields. Different aggregation/scope remains a possible explanation. No source-specific external submission. All four focused tests passed in 2.167s; exact replay, 25 independent interval checks, strict rational witness checks, scope guards. Receipt SHA-256 `bfc2d61d3e23593922615fe530137ea7a45dc2bf8393819073e5a11bbd740950`.
