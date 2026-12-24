# Dev278 — independent review of four synthetic B cases

All three reviewers completed the same frozen Dev277 fictional mathematics packet. Each obtained four exact answers and rejected all four proposed answers (the lower bound of the last proposal was correct).

| Case | Exact result | Local diagnostic proposed answer | Qwen / DeepSeek / Gemini |
|---|---|---|---|
| B270-01 | 9/23 | 3/7 | all correct |
| B270-04 | 49/121 | 7/11 | all correct |
| B270-07 | [6/29,14/29] | [0,6] | all correct |
| B270-10 | [735,744] | [735,745] | all correct |

Independent labeled enumeration agrees with the frozen rational and finite oracles and author keys. A proposed wrong denominator can be identified algebraically (3/7=9/21), but not the actual causal reasoning used by the local model; that is not established by review.

The 12 judgments are three reviews of four exposed synthetic cases, not independent scientific observations. They do not establish benchmark validity or model-size effects. This is separate from Dev274 strict format failures and Dev275 retrospective empty-envelope diagnostics; neither is changed. Dev276 still has zero calls because the MSI resource preflight remains below both fixed minimums (18:35 MSK available RAM approximately 3300 MiB, GPU free 4763 MiB; utilization 29%, temperature 68 C). No other applications were closed.

See the pinned packet, normalized visible final observations, and deterministic receipt. No human gold, scientific admission, actual model training or scientific n.
