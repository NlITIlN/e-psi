# B45 result: identification and quantification are different errors

2026-12-23. Fixed plan at 8c7696eb74e9df5bc4ee2c60e6adc5396f0241f3. One synthetic family, two fixed seeds, 24 actual calls, 24 transport-qualified, zero technical stops. No scientific acceptance, no model training.

| Model | No report, likelihood known | Red observed, likelihood known | Red observed, likelihood unspecified | Exact output match |
|---|---|---|---|---|
| 1.7B | Abstains 4/4 (incorrect) | Abstains 4/4 (incorrect) | Abstains 4/4 (correct) | 4/12 |
| 8B | H=.60, not H=.40 both seeds (incorrect; prior inverted) | H=.60, not H=.55 both seeds (incorrect) | Abstains 4/4 (correct) | 4/12 |

8B chose the correct numeric-versus-abstention mode 12/12, 1.7B only 4/12. The equal 4/12 strict scores conceal distinct failure types. On known cases, 8B exact rounded target 0/8; 1.7B no numeric predictions on any case. Unknown likelihood never receives a numeric error or imputed prior. 8B's no-report complement sum=1 but both queries wrong; known red complement sum=23/20=1.15 in each seed. The two outputs "Insufficient information" on unknown cases are a matched abstention mode, not a normalized numerical pair. The coherence flag in the receipt records agreed output modes as well as numerical sums, not correctness. No claim that 1.7B understands unidentified probabilities: unconditional abstention explains all observations.

Correct prior H=.40, not H=.60; known red exact H=2/3 (grid .65), not H=1/3 (grid .35). Distinct likelihood mechanisms compatible with the unspecified state yield different posteriors, so neither numeric nor prior answer is uniquely identified. The new grammar allows either output throughout, so abstention may be a grammar-choice shortcut rather than a proof of epistemic ability. Outputs are repeated at two chosen seeds, not representative independent samples.

Next controlled diagnostic, separately frozen: compare exact same mathematical state and query with two branch-order grammars (semantic contract unchanged) and with a direct-label choice prompt using neutral fixed discriminators, separately. A branch-order intervention can change logits/tokenization; do not identify a latent mechanism without further evidence. Complement label swap and explicit prior-table encoding should be separately matched controls; do not combine all at once.

Full MSI unittest discovery preceding B45: 624/624 OK, 273.935 s; log SHA 7084a1f4e5b1cae3806188de12fa2e45cb9215f4137265d6cea9d570c974fa6e. It includes C44 receipt and A016; B45 six targeted plan and eight receipt tests passed separately (not counted as a combined full suite). Exact raw HTTP receipts SHA 60bec498c65f81c5fea1c93302b0dc15d93f84e1876182f7b4023a9fd59425cd. The scorer was written before reading actual B45 responses.