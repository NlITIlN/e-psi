# F2 exact interval rounding extension

Base 85f1b4d66d3e2905fa153ba209e4666bf171e733; Lean 4.36.0, core only. Prospective numerical contract, not a change to historical results.

* Adjacent nearest-grid decisions compare distances without division on an arbitrary common integer scale. Candidates farther left/right cannot beat the intervening candidate. Exact midpoint tie-to-even is covered by the preceding Bayes module.
* Integer lattice intersection and rational interval intersection are distinct. For the even-index closed cell [l,r] and nonempty closed interval [lo,hi], intersection exists iff lo<=r and l<=hi (assuming l<=r). For the odd-index open cell (l,r), intersection exists iff lo<r, l<hi, l<r. On an integer lattice the last condition must instead be l+1<r; this is not valid for continuous intervals.
* Rational midpoint lies strictly between rationals l<r. This supplies a witness when neither endpoint of the uncertainty interval is strictly inside the rounding cell.
* Prospective reference_f2_interval.py accepts exact Fraction endpoints only, closed probability interval in [0,1] and step=1/n. It returns every feasible grid output, not a forced single result. Cells at 0 and 1 retain their midpoint parity; the input domain is clipped by validation. A zero-width interval exactly at a tie returns just the even grid index; a nonzero uncertainty interval straddling a tie may return both.
* Independent finite oracle splits by all midpoint boundaries, probes each boundary and open subinterval, and chooses the nearest point by exact Fraction distance and parity. 4473 closed intervals, 6 special near-tie/boundary checks, 5 invalid inputs rejected. This is finite implementation correspondence, not an extracted Python proof.
* Do not manufacture an uncertainty radius or reinterpret a computed float as an exact decimal. The source of a justified interval bound must be independently specified; historical float runner/receipts unchanged. No model run, no training or holdout.

12 added named theorems; integrated Audit.lean covers 55 named theorems. All build/axiom checks and negative control recorded in the accompanying receipt. Formal proof of full runner wiring, real-valued logit/contrast, F3–F6 and Dev75 remain open.
