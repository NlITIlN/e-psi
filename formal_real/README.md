# E+Psi real-analysis proofs (separate Lean package)

This package verifies the mathematical log enclosure used in the prospective F7 reference, independently of the dependency-free `../formal` package. It does not replace that package or the Python runner.

Prerequisites: Lean 4.36.0 (commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9), Git, matching Mathlib pinned in `lake-manifest.json`. The actual verification on Windows built the required public source modules without downloading precompiled caches; 4,425 dependency jobs, then 4,430 for the joined build. Transitive dependency revisions are pinned and recorded in the evidence. Keep `.lake/` local; don't commit dependency sources or caches.

For a fresh workspace, use the matching Lean/Lake binaries on PATH, set environment variable `MATHLIB_NO_CACHE_ON_UPDATE=1`, materialize the pinned dependencies if missing, and check each checkout against the manifest before building. Run:

```text
lake --no-cache --fail-fast build
lake env lean EPsiRealCheck.lean
lake env lean Reject.lean
```

The first two must exit 0. The third is a **deliberately false negative control**, expected exit 1 with unsolved goal `False`, and is excluded from the build. Do not treat a missing dependency or unrelated error as a valid negative control. The actual joined build has legacy-module compatibility warnings only; direct proof check is diagnostic-free.

Axiom checks for all five named theorems use only standard Lean logical axioms `propext`, `Classical.choice`, and `Quot.sound`. No admitted proof or additional axioms. See the [F8/Dev82 ledger](../docs/v36_dev82_real_log_lean.md) and [raw certificate](../evidence/v36_dev82_real_log_lean.json).

The real bounds are a mathematical result for all inputs in the theorem domains (including all natural truncation orders). They are not code extraction, a proof of Python implementation equivalence, or a claim of model/empirical validity.


## F9 / Dev83 implementation-model extension

The new EPsiIntervalBridge proves the exact recurrence, rational-to-real embedding, full bit-length normalization and interval comparison algebra. It is included in the joined package build; the old EPsiRealCheck source and pinned dependencies are unchanged. Additionally run:

```text
 lake env lean EPsiIntervalBridge.lean
 lake env lean F9Witness.lean
 lake env lean RejectInterval.lean
```
The first two should exit 0; the third should exit 1 with goal False, not a missing dependency. Four independent finite Python correspondence tests: python -m unittest -v test_formal_f9_bridge_dev83 from repository root. See docs/v36_dev83_formal_f9_bridge.md and evidence/v36_dev83_formal_f9_bridge.json. Exact mathematical model and finite source correspondence, not formal Python interpreter verification.

## F10 / Dev84 weighted contrast and SAFE

The joined build also verifies EPsiContrastBridge (16 general theorems). Additional direct checks:

```text
lake env lean EPsiContrastBridge.lean
lake env lean F10Witness.lean
lake env lean RejectContrast.lean
```

The first two must exit 0; the deliberately false third must exit 1 with goal False. From repository root: python -m unittest -v test_formal_f10_contrast_dev84. See docs/v36_dev84_formal_f10_contrast.md and evidence/v36_dev84_formal_f10_contrast.json. Endpoint attainability is conditional on valid flags; LCM construction and full Python semantics are not proved here.

## F11 / Dev86 scale construction

EPsiScaleBridge constructs the common positive LCM and exact integral exponents for rational weights, and proves the bridge to F10. Run:

```text
lake env lean EPsiScaleBridge.lean
lake env lean F11Witness.lean
lake env lean RejectScale.lean
```

The first two must exit 0; the deliberately false third must exit 1 with goal False. From repository root: python -m unittest -v test_formal_f11_scale_dev86. See docs/v36_dev86_formal_f11_scale.md and evidence/v36_dev86_formal_f11_scale.json.

## F12 / Dev87 attainable range

EPsiRangeBridge proves the exact continuous signed weighted logit image of finite valid independent-coordinate rounding cells, including zero weights, open and closed endpoints. Run:

```text
lake env lean EPsiRangeBridge.lean
lake env lean F12Witness.lean
lake env lean RejectRange.lean
```

The first two must exit 0; the deliberately false third must exit 1 with goal False. From repository root: python -m unittest -v test_formal_f12_range_dev87. See docs/v36_dev87_formal_f12_range.md and evidence/v36_dev87_formal_f12_range.json.

## F13 / Dev89 conditional Clopper-Pearson coverage and inversion

EPsiTailCoverage proves finite inclusive-tail coverage, binomial normalization and recurrence, monotonicity and unique internal roots, interval closure and cap/floor comparisons under the stated assumptions. Run:

```text
lake env lean EPsiTailCoverage.lean
lake env lean F13Witness.lean
lake env lean RejectTail.lean
```

The first two must exit 0; the deliberately false third must exit 1 with goal False. From repository root: python -m unittest -v test_formal_f13_cp_dev89. See docs/v36_dev89_formal_f13_cp.md and evidence/v36_dev89_formal_f13_cp.json. This does not establish empirical independence, source validity or selection-adjusted coverage.

## F14 / Dev90 exact beta-binomial recurrence and loop

EPsiBetaMass proves the normalized rising-product form, grouped Pólya recursion, and invariant of the exact multiplicative loop over a linearly ordered field. Run:

```text
lake env lean EPsiBetaMass.lean
lake env lean F14Witness.lean
lake env lean RejectBeta.lean
```

The first two must exit 0; the deliberately false third must exit 1 with goal False. From repository root: python -m unittest -v test_formal_f14_beta_dev90. See docs/v36_dev90_formal_f14_beta.md and evidence/v36_dev90_formal_f14_beta.json.

## F15 / Dev91 nominal Krippendorff agreement

EPsiNominal proves the histogram/ordered-pair count identity, observed and expected disagreement bounds, handling of genuinely missing ratings, and alpha undefined/range semantics. Run:

```text
lake env lean EPsiNominal.lean
lake env lean F15Witness.lean
lake env lean RejectNominal.lean
```

The first two must exit 0; the deliberately false third must exit 1 with goal False. From repository root: python -m unittest -v test_formal_f15_nominal_dev91. See docs/v36_dev91_formal_f15_nominal.md and evidence/v36_dev91_formal_f15_nominal.json.

## F16 / Dev92 marginal calibration under uniform held-out index

EPsiCalibrationBound proves exact rank and tie budget for an admissible fixed full-multiset profile, joint/open finite sums, ceil bound, conservative unsmoothed policy, and a conditional-risk counterexample. Run:

```text
lake env lean EPsiCalibrationBound.lean
lake env lean F16Witness.lean
lake env lean RejectCalibration.lean
```

The first two must exit 0; the deliberately false third must exit 1 with goal False. From repository root: python -m unittest -v test_formal_f16_calibration_dev92. See docs/v36_dev92_formal_f16_calibration.md and evidence/v36_dev92_formal_f16_calibration.json.
