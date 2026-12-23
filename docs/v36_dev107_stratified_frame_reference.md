# Dev107 — exact stratified finite-frame inference, synthetic reference

**Method-development/evaluation only. No training, scientific admission, actual source sampling, calibration or holdout.** Dev106 assumes uniform sampling without replacement from the entire frozen finite frame. Stratified fixed quotas do not generally satisfy that design. A naive pooled hypergeometric calculation is invalid even with equal sampling fractions; different allocation can change the support and distribution.

## Setup and proof

Disjoint strata h have known sizes N_h and fixed sample quotas n_h, with independent uniform sampling without replacement within strata. Each family has one fixed binary potential outcome. Unknown K_h false-positive counts satisfy 0<=K_h<=N_h; total K=sum K_h, N=sum N_h. The statistic is unweighted event count X=sum X_h. Its conditional distribution for an allocation k is the convolution of independent Hypergeom(N_h,K_h,n_h) distributions. X/n is not in general an unbiased estimator of K/N under unequal fractions. A weighted statistic would define a distinct procedure and is not implemented here.

For fixed total K define M_K(x)=max over feasible allocations summing to K of P_k(X<=x). This maximum, not the CDF at one guessed allocation, is the composite-nuisance lower-tail bound. M_K is nondecreasing in x. For an optimal allocation at K+1, decrease one positive K_h by one; the nested-outcome coupling in that stratum while all other samples are preserved weakly decreases X. Hence M_K >= M_(K+1). For the true allocation k, M_K(x)>=P_k(X<=x). Thus rejection when M_K(X)<=alpha implies the true lower-tail rejection, whose probability is at most alpha. Upper endpoint max{K:M_K(x)>alpha} covers total K at least 1-alpha for every allocation. Gate at cap c rejects K_bad=floor(N*c)+1. No independence of family outcomes as stochastic draws is asserted: they are held fixed; selection *across strata* must be independent and random by design. Unknown selected outcomes range x..x+u; complete roster is still necessary. Zero sampled strata retain full uncertainty and cannot be treated as event-free. Finite-frame only; general-population CP, optional stopping, adaptive quotas or stochastic rerun inference are not justified.

## Concrete discrepancy

N1=N2=50, n1=38, n2=1, zero observed errors with one-sided 5% tail, cap 5%. The wrong pooled SRS calculation N=100,n=39 gives tail 104371/2240700 (~4.66%) and passes. But a plausible unsafe allocation K1=0,K2=6 (total 6%) gives probability of zero errors 44/50=22/25=88%. The stratified worst-case tail is exactly 22/25; the gate correctly fails and exact conservative total upper endpoint is 47. If n2=0 it is 1, upper endpoint 51. Even matched fractions do not imply pooled law: two strata of size 2, one draw each, fixed K=(2,0), X=1 deterministically, while pooled SRS N=4,K=2,n=2 allows X=0 with probability 1/6.

A balanced synthetic allocation 20/19 out of 50/50 with zero errors has worst tail 78213/1612100, upper=5, passes; allocation 29/29 with one error yields 3667/78400, upper=5, passes. These are hypothetical fixed design sensitivities, not a chosen sampling plan; observe errors after freezing the design. Exact allocation enumerator capped per call at 10,000 (maximum eight strata), explicitly raises on resource cap instead of reporting a partial maximum. No real frame or rights approval follows.

## Verification

MSI: `python -B -m unittest -v test_stratified_frame_fpr_dev107 test_finite_frame_fpr_dev106` 17/17 passed (8 new), 1.371s, exit 0. Direct brute-force Cartesian sample enumeration for strata size 1–4, coverage for every allocation under those frames, monotonicity, comparison to ordinary finite-frame reference for one stratum, unequal quota counterexample, missing sensitivity, deterministic replay, fail-closed resource limit. This is a new exact mathematical reference, not a Lean theorem or adopted RC1 change.

Receipt SHA-256 63379aaa702bf7e3ef4e5ef1c04900cb29a2d5bf43f310f3aeca87217f6741ea.
