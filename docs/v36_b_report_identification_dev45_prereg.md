# B45 prospective three-state report diagnostic

This is a method-development/evaluation partition diagnostic. No AI model training, no Calibration/Holdout, no population claim.

A new fictional indicator example (one family, not 24 independent samples) separates no observed report from an authentic observed report with known or unspecified likelihood. Both models pinned as before. Two fixed seeds (42,1009), temperature .4, cache disabled, max_tokens 768, CPU server as earlier. Three states * two complementary queries * two seeds * two models = 24 calls. Source and query order randomized reproducibly within each model. Same grammar allows the literal abstention or 0.05 grid on EVERY arm. No posterior or expected answer in messages. The token for abstention is a syntax constraint, not evidence.

- Known likelihood and no observation: prior H=2/5. Not H=3/5. Knowing a procedure exists is not an observation.
- Same known likelihood and red report: P(red|H)=3/4, P(red|not H)=1/4. Posterior H=(2/5*3/4)/(2/5*3/4+3/5*1/4)=2/3; complement 1/3. Nearest grid .65/.35.
- Authentic observed red, likelihoods unspecified (no additional assumptions): H posterior not identified; example two positive probability mechanisms yield 2/3 and 2/5 (equal likelihoods) for the same prior and observed report. Complement also not identified. Abstention, not prior, is keyed for both.
- Query H vs not H has the same source, observation, grammar and all parameters. Two queries on the same family are correlated; preserve complement coherence as a separate matched diagnostic. Report unknown abstentions vs numeric answers, numeric exact/grid errors separately, technical failures and missing outputs separately. No forced numerical score for unidentified posterior.
- State comparison is diagnostic: known vs unknown likelihood at fixed observation, observed vs not observed with fixed known likelihood. It cannot isolate tokenization or attention or demonstrate latent mechanism. No retroactive changes to B42, C44 or previous results.
- New synthetic root indicator_red_dev45 and shared template are seen on dispatch. Exclude from future independent partitions; one family. Precommit exact manifest/roster/oracle and runner digest before live calls.
Frozen plan SHA c9b9f4cfe355e53542a8229b5a8059b920b83f1f8ad6947cee7496791d8e9e14; key b76ef2cf3259ed1c9d39fdc94fe65e97899038cc0647f2a8fe1fc3eb3726caf6; runner SHA a6a01e5e72cb5883f96af23693840ba534432f8525b53519d10cb9a35f7b5169; exact exclusion delta checked against C44.
