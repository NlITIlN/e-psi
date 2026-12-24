# Dev126 - actual NLM aggregate author-count source candidate

Method-development/evaluation only; source-only, no inference, weight training, scientific admission or external dissemination. Actual source [NLM author-count statistics](https://www.nlm.nih.gov/bsd/authors1.html) HTTP 200 on 24 Dec 2026 00:19:02 UTC, 39,206 bytes SHA-256 `692b6ed68d1506a485fc0c6ccf6c1e6846cec5d08728442fb682b8b230cc0598`. Last-Modified 7 Oct 2026; period claimed by the publication is the 2023 baseline statistics, completed records at end of NLM 2022 production year, not a 2026 count.

The original copyright URL returned a 17,164-byte old redirect page (SHA e1541618507e6b71430670b999e49039a6397a3860bdb741a83ce43a8723311e), not the active policy text. Followed its explicit same-host redirect to [NLM Web Policies](https://www.nlm.nih.gov/web_policies.html#copyright), actual HTTP 200, 43,526 bytes SHA c8b7026b5c3fcfd1b0cb88755077f6a99a5f2159eecd42b0e7d1a5ad9b30ec55. Actual HTML confirms the agency's attribution and government/third-party distinction; preserve prior redirect and current source separately. Only selected own-word agency aggregate facts, **Source: National Library of Medicine**, no endorsement, no individual author details, abstracts or bulk data, no raw HTML external sharing, no blanket clearance.

Unique personal-author table located in actual HTML and three preregistered rows cross-checked against official rendered page. Means recomputed exactly:

| Publication date group | Records total / with personal authors / author occurrences | Display mean | If divided by all records |
|---|---|---:|---:|
| All | 34960700 / 34218945 / 150368250 | 4.39 | 4.30 |
| 2020-2023* | 4581533 / 4537573 / 28972185 | 6.38 | 6.32 |
| 2015-2019 | 5734130 / 5659731 / 33319720 | 5.89 | 5.81 |

For all three, division by records with personal author information matches the displayed mean to two decimals; division by all records does not. This is a genuine denominator distinction, not a theoretical claim of errors in the official table. In 2020-2023 the exact ratio 28972185/4537573 is below 6.385 by only 43721/907514600, so an incorrectly applied rounding or denominator can change the result. The actual source's rounding rule is not established by matching these three values. Publication date bins overlap the All row and share one baseline, not independent families.

Dev105 known-source diagnostic returned no known collision, status unverified; full current historical screen pending. 5/5 actual checks passed (0.055 s, exit 0); receipt SHA-256 51b2a2f16450fab0029d8cb5649b1cb69000d2f299ef0c6c1c493046d78c33fa. No new model call or scientific reference; source remains seen, excluded from later blind partitions.
