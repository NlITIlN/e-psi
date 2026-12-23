# F4 peer adjudication and F6 projection wiring fingerprint (23 Dec 2026)

Scope: reviewers received only a generic public synthetic two-by-two linear algebra question, not project data, source, code or passport. This file records mathematical review and the verified reference boundary, not scientific results.

Peer query (identical for each): b=(3/4,1/4), P=[[0,1],[1,0]], D=P−1bᵀ, H=I−1bᵀ. Derive unrestricted least squares, feasible stochastic interval, constrained minimum, raw/constrained residual norms and dot products, skew extractor and upper bound a≤1. Explain competing estimands and KKT; do not infer mechanisms.

| Reviewer | State | Independently verified findings |
|---|---|---|
| Qwen4-Max Thinking, [thread](https://chat.qwen.ai/c/de50e402-e965-454a-a4a3-3a9325ad4a80), turn 8739b343-5feb-428d-b617-ad90f6216294 | complete | Core exact arithmetic agrees. Correct warning: H idempotent but generally not symmetric; trace H=1 differs from Frobenius squared norm 5/4. Using trace would give −3/4, not −3/5. Its statement that a point-mass b implies a=1 is false without additional conditions. |
| DeepSeek DeepThink Search off, [thread](https://chat.deepseek.com/a/chat/s/3bcb092a-a692-4f80-87fc-2db421f566ee) | complete | Core exact arithmetic, row-diagonal maximum proof (a≤1), zero-norm undefined and KKT agree. Its additional equality ambiguity for zero b entries requires refinement: all b_i<1 gives strictly positive diagonal maximum in every row, so equality requires P=I; extra equality only if a coordinate b_i=1, allowing that row to be arbitrary when others are identity. |
| Gemini AI Studio Neon Extra High [thread](https://aistudio.google.com/prompts/1anqytwruYnWUSzAgjdKyAMmqJcC4d0on), turn CA9B19FD-F600-4C8E-A6F5-3CDD46BCC18B | unavailable | Two explicit connection interruptions (initial submission and retry); no completed OLS response counted. Ordinary Gemini not used. Independent mathematical check and two completed reviews suffice to record the distinction; no majority gold. |

## Exact independently computed toy result

- dot(D,H)=−3/4, normH²=5/4, a_raw=−3/5; stochastic coefficient interval [−1/3,1].
- Raw residual E=[[-3/5,3/5],[-1/5,1/5]], SSE 4/5, dot(E,H)=0, R_01=4/5.
- Constrained a=−1/3, E=[[-2/3,2/3],[0,0]], SSE 8/9, dot(E,H)=−1/3, R_01=2/3. SSE gap 4/45, derivative +2/3 at active lower constraint.
- R=E−Eᵀ is skew-symmetric, not E itself. Both E examples have zero row sums; these are different algebraic properties.
- Upper bound: for each row H_ii=1−b_i≥0, H_ij=−b_j≤0 for j≠i. Because P is row-stochastic, dot(P,H)≤Σ(1−b_i)=n−1. Expanding D and H gives dot(D,H)≤normH²; for normH²>0 a_raw≤1. This does not establish lower feasibility.
- Point-mass counterexample to Qwen: b=(1,0), P=[[1,0],[1,0]]=1bᵀ, D=0; normH²=2, a_raw=0, both residuals zero. At an equality endpoint where clipping does not move a, orthogonality still holds. A strictly active clip changes dot(E,H).

## RC1 reference boundary

RC1 §6.2 already specifies **unclipped OLS** as the primary diagnostic, with naturally constrained fit separately retained as alternative. It does not claim that the unconstrained fit matrix must be stochastic. Keep a_raw, a_used, feasible interval, residual/antisymmetric R, norm and orientation explicit. A clipped diagnostic must never be labelled the raw residual or replace a frozen earlier result. An empirical policy choice must remain prospectively fixed.

The existing prospective test helper test_metric_denominators.py:projection exposes clip explicitly. Replayed on actual function, not a reconstruction:
- b=(4/5,1/5), swap P: raw (a_raw,a_used,a_min,R_01)=(-8/17,-8/17,-1/4,15/17), constrained (-8/17,-1/4,-1/4,3/4).
- Same b, P=[[3/4,1/4],[1,0]]: both modes yield a=-1/4, residual/skew matrix zero, an exact no-change control.
- Public reviewer toy similarly verified, and n=1 correctly returns undefined.

The historical production Ψ*/R13 projection or export entry point was not recovered. Source search found this test helper and the independently reconstructed F4 reference only; other functions named projection concern model payloads/receipts. No claim is made about historical report wiring or actual exported labels. These prospective fingerprints will detect variant confusion once a real report boundary exists. No historical run or key changed.
