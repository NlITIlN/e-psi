# Dev120 - actual Treasury MTS source-only candidate

Method-development/evaluation partition only. No weights trained, no model prompt, external sharing or scientific admission. Dev119 scope frozen before local acquisition; the source's publicly rendered Table 1 was already seen and is not blind.

Official fixed [November 2026 Monthly Treasury Statement PDF](https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_202611.pdf), actual HTTP 200 on 23 December 2026 23:58:11 UTC from the exact URL; 1,125,422 bytes SHA-256 e34431818c5a3ef8bde6269f517e9566bc3bbf8c32afb4ada524b08bda3b01a5, 38 pages. Last-Modified 10 Dec 2026, 18:58:23 GMT. Local raw original only, not committed. Visual page 5 rendered and checked against official web-rendered Table 1. PyMuPDF 2.3 plain extraction has 174 nonprintable controls, garbled headings/bold YTD digits and displaced row order. This is a real extraction hazard, not a document error. The initial Python314 PDF call failed because fitz is not installed there; the existing separate PDF-read environment successfully rendered actual bytes. Actual page render and text hashes retained; no raw or photo redistribution.

| Table 1 displayed millions USD | Receipts | Outlays | Deficit/surplus (negative means surplus) |
|---|---:|---:|---:|
| FY2026 April | 837343 | 622319 | -215024 |
| FY2027 October | 368940 | 773004 | 404064 |
| FY2027 November | 357099 | 539677 | 182578 |
| FY2027 YTD | 726040 | 1312681 | 586641 |

Each displayed row satisfies outlays minus receipts. Summed October/November totals (726039,1312681,586642) differ from displayed YTD by (+1,0,-1). The source notes rounding; two exact hypothetical nearest-integer rounding worlds with added .3 or .4 to each month receipts and unchanged outlays jointly satisfy all displayed rows, monthly/YTD sums and signed deficit identities. This illustrates how the displayed discrepancy does not identify actual unrounded quantities or require an arithmetic error in the original statement. No actual rounding convention identified, and no claim that the hypothetical values are reported measurements.

Source root MTS series, one candidate, linked across all report vintages/tables/API and possibly other Treasury series, not one independent case per month. Official [Fiscal Data licensing documentation](https://fiscaldata.treasury.gov/api-documentation/) describes broad data reuse; only selected institutional tabular facts in own words, local source-only original, no blanket clearance for photos/logos/other materials. Dev105 exact diagnostic manifest screen gave no known match and remained unverified (no authenticated reviews, no independence, no actual corpus). Full historical screen pending; status not scientific admission.

4/4 targeted tests passed (0.035 s, exit 0). Receipt SHA-256 f7e5f4437ed2e13186b288e3f32f71986376f4d63c70127077a7dd9a862e2d3c. No human reference, Calibration or Holdout.
