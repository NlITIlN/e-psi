# Dev106 — finite-frame false-positive rate: exact alternative and design boundary

**Method-development/evaluation partition only. No model training, calibration, holdout or scientific admission.** RC1's Bernoulli Clopper–Pearson (CP) criterion is unchanged; this is a prospective mathematical reference for a different estimand and a different sampling mechanism.

## Distinguish two possible targets

1. **Future-case / population FPR:** the target is the probability of a false flag on an eligible negative independent family sampled from a prespecified target distribution, under a fixed decision/reference procedure. IID Bernoulli sampling assumptions are required for the existing CP result. Distinct IDs, selected public reports, or agreement of several machine reviewers do not establish this.
2. **Frozen finite-frame FPR:** a closed frame of N eligible negative families, one potential fixed binary outcome per family (including fixed model settings/randomness and reference rule), with a uniform size-n sample of distinct families without replacement. Conditional on the fixed frame and outcomes, the count X of false flags has the hypergeometric distribution, not IID binomial. The estimate and guarantee apply only to that finite frame, not future cases or stochastic reruns. Convenience selection, source hashes and a nonexhaustive lineage graph do not establish a uniform sample or frame.

## Exact reference

Let K be the number of false flags in the entire frame; the finite target is K/N.

P_K(X = x) = C(K,x) C(N-K,n-x) / C(N,n), over max(0,n-(N-K)) <= x <= min(n,K).

Let H_K(x) = P_K(X <= x) (inclusive). Couple fixed success subsets using nested first-K elements and the same uniformly sampled subset: X is nondecreasing in K, hence H_K(x) is nonincreasing in K. It is nondecreasing in x. With tail a in (0,1), reject K when H_K(x) <= a; the integer upper endpoint U(x) = max{K: H_K(x) > a}. K=0 is always retained for x>=0. For the true K, U(X)<K iff H_K(X)<=a. The rejection event is the initial support segment, whose probability is at most a. Thus P_K(K<=U(X)) >= 1-a. Discreteness is deliberately conservative; the boundary equality convention is explicit.

For cap c, U(x)/N <= c iff the smallest strictly unsafe K_bad=floor(N*c)+1 is rejected (unless cap=1, no unsafe K). This is not testing K/N>=c; equality at the allowed cap is included. At a complete census n=N, U=x exactly. For missing/unknown verdicts on already selected known-negative units, x <= true X <= x+u, yielding exact endpoint range [U(x),U(x+u)]; pass is robust only at the upper completion, unresolved if only a favorable completion passes. A missing roster entry is not an observed no-error. No sequential peeking, adaptive sample extension, stopping after enough successes or changing cap; sample sizes below are fixed-design sensitivity, not instructions to stop.

## Illustrative fixed designs, one-sided 95%

Numbers below are minimum planned n if final error count x equals the stated number. N is hypothetical, not the current examined inventory.

| cap | N | x=0 | x=1 |
|---|---:|---:|---:|
| 10% | 100 | 23 | 36 |
| 10% | 300 | 27 | 42 |
| 5% | 100 | 39 | 58 |
| 5% | 300 | 50 | 78 |
| 5% | 1000 | 56 | 88 |
| 2% | 100 | 63 | 87 |
| 1% | 100 | 78 | 98 |

IID CP 5% still requires 59 with zero errors and 93 with one (under its own assumptions); the two procedures answer different questions. A smaller finite-frame requirement is not a cheap substitute for population generalization. RC1 10% and 1–2% thresholds are different policies; 5% here connects to the team's previous example and is not an adopted new cap. Full 24-row table in receipt.

## Prospective implementation plan

Define target and eligibility (including legal use and actual independent reference) before any sample or outcomes; narrow to a closed frame only if the intended claim really is frame-specific. Freeze one unit per resolved family/lineage, stratification if justified in advance, random selection mechanism and seed, policy/model settings, negative-label protocol, sample size and final look. Blind human reference assessment to model outputs and predicted flags; preserve disagreements/missingness separately, no author or machine majority as human gold. Hold out fresh families before task variants, never reuse all 26 known rows from Dev104. If verified IID sampling cannot be justified, choose a new finite-frame estimand only with explicit design adoption, or report descriptive results without nominal population CI; do not silently substitute. No actual frame, lawful cohort, human gold or independent sample was created.

## Verification

MSI: `python -B -m unittest -v test_finite_frame_fpr_dev106` 9/9 passed, 0.754s, exit 0. 384 finite N/K/n rosters compared by direct enumeration of uniform subsets; 3,542 exact coverage checks through N=21; 3,325 inversion/cap comparisons plus monotonicity, census, missing-completion sensitivity and 24 minimum-design rows. Mathematical argument and Python exact fractions, not a new Lean theorem. Receipt SHA-256 c57239469f68ebda36c9f8afb63a5b930b1d422b131b5033f8352f93fdc9aa61.
