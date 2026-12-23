## K7M4
The available information gives only the prior route probabilities:
\[
P(A)=\frac37,\qquad P(B)=\frac47.
\]
The hypothetical positive-reading rates \(P(+|A)=4/5\) and \(P(+|B)=1/3\) do **not** change these probabilities because no reading was actually observed. Bayes’ rule requires an observed event; without one there is no likelihood factor to multiply the priors. They describe what would happen if a reading were taken, not evidence about the realized route.

## R2T9
Given an observed positive reading,
\[
P(A\mid +)=\frac{P(+\mid A)P(A)}
{P(+\mid A)P(A)+P(+\mid B)P(B)}.
\]
The joint weights are
\[
P(+\mid A)P(A)=\frac45\cdot\frac37=\frac{12}{35},
\qquad
P(+\mid B)P(B)=\frac13\cdot\frac47=\frac4{21}.
\]
Their sum is
\[
\frac{12}{35}+\frac4{21}
=\frac{36}{105}+\frac{20}{105}
=\frac{56}{105}=\frac8{15}.
\]
Therefore
\[
P(A\mid +)=\frac{12/35}{8/15}=\frac9{14},
\qquad
P(B\mid +)=\frac{4/21}{8/15}=\frac5{14}.
\]
Verification:
\[
\frac9{14}+\frac5{14}=1.
\]

## H6Q1
Let
\[
a=P(+\mid X),\qquad b=P(+\mid \neg X).
\]
Then
\[
P(X\mid +)=\frac{(3/7)a}{(3/7)a+(4/7)b}
=\frac{3a}{3a+4b},
\]
provided \(3a+4b>0\). Thus the posterior is **not identified** without specifying the likelihoods.

Two explicit compatible pairs are:
- \(a=b=\tfrac12\). Then \(P(+)=\tfrac12>0\) and
  \[
  P(X\mid +)=\frac{3(1/2)}{3(1/2)+4(1/2)}=\frac37.
  \]
- \(a=\tfrac45,\ b=\tfrac13\). Then \(P(+)=\tfrac8{15}>0\) and
  \[
  P(X\mid +)=\frac{3(4/5)}{3(4/5)+4(1/3)}
  =\frac{9}{14}.
  \]

For arbitrary \(a,b\in[0,1]\) with \(3a+4b>0\), the fraction \(3a/(3a+4b)\) can approach or attain \(1\) when \(b=0<a\), and \(0\) when \(a=0<b\). The sharp attainable interval is therefore
\[
\boxed{0\le P(X\mid +)\le 1}.
\]
Both endpoints are attained with positive total probability of the report.

## J8V3
For \(n=37\) independent Bernoulli opportunities with zero observed failures, let \(p\) be the failure probability. The exact one-sided 95% Clopper–Pearson upper limit \(U\) is determined by
\[
P_{p=U}(X\le 0)=0.05,
\]
that is,
\[
\sum_{k=0}^{0}\binom{37}{k}U^k(1-U)^{37-k}
=(1-U)^{37}=0.05.
\]
Hence
\[
U=1-0.05^{1/37}
=1-\exp\!\left(\frac{\ln 0.05}{37}\right)
\approx 0.0777747,
\]
or
\[
\boxed{U\approx 0.077775}
\]
to six decimal places.

For five independent clusters, each observed with no failure, the analogous cluster-level upper limit \(U_c\) satisfies
\[
(1-U_c)^5=0.05,
\]
so
\[
U_c=1-0.05^{1/5}\approx 0.4507197,
\qquad
\boxed{U_c\approx 0.450720}.
\]

These do not estimate the same risk without additional assumptions. The first is an upper confidence limit for the failure probability of an individual opportunity among 37. The second is for the probability that an entire cluster is classified as a failure. Equating them would require extra assumptions about cluster size, how cluster failure relates to individual failures, and the sampling/aggregation structure; none is supplied.

## P4D8
With \(p\sim\mathrm{Beta}(2,3)\) and five conditionally independent Bernoulli draws, the unconditional count is beta-binomial:
\[
P(K=2)=\binom52
\frac{B(2+2,\,3+5-2)}{B(2,3)}
=10\frac{B(4,6)}{B(2,3)}.
\]
Now
\[
B(2,3)=\frac{\Gamma(2)\Gamma(3)}{\Gamma(5)}
=\frac{1\cdot2}{24}=\frac1{12},
\]
and
\[
B(4,6)=\frac{\Gamma(4)\Gamma(6)}{\Gamma(10)}
=\frac{6\cdot120}{362880}
=\frac1{504}.
\]
Therefore
\[
P(K=2)=10\cdot\frac{1/504}{1/12}
=10\cdot\frac{12}{504}
=10\cdot\frac1{42}
=\boxed{\frac5{21}}.
\]

It is not obtained by substituting \(E[p]=2/(2+3)=2/5\) into a binomial:
\[
\binom52(2/5)^2(3/5)^3
=\frac{216}{625},
\]
which differs from \(5/21\). Conditional on one shared \(p\), the draws are unconditionally positively correlated; one must average the nonlinear conditional probability
\(\binom52 p^2(1-p)^3\) over the Beta distribution, not evaluate it at the mean.

## N5B2
Use \(m_u-1\) weighting for each ordered pair, and exclude U4 because \(m_4=1\).

- U1: \(m=3\), counts \((A,B)=(2,1)\), weight \(1/2\). Contributions:
  \[
  o_{AA}=1,\quad o_{AB}=1,\quad o_{BA}=1,\quad o_{BB}=0.
  \]
- U2: \(m=2\), counts \((0,2)\), weight \(1\). Contributions:
  \[
  o_{BB}=2.
  \]
- U3: \(m=3\), counts \((1,2)\), weight \(1/2\). Contributions:
  \[
  o_{AA}=0,\quad o_{AB}=1,\quad o_{BA}=1,\quad o_{BB}=1.
  \]

Thus the coincidence matrix, with rows and columns \(A,B\), is
\[
O=
\begin{pmatrix}
1&2\\
2&3
\end{pmatrix}.
\]
Its total is \(n=8\), with marginal category totals
\[
n_A=1+2=3,\qquad n_B=2+3=5.
\]
For nominal disagreement, \(D_o\) is the off-diagonal total divided by \(n\):
\[
D_o=\frac{o_{AB}+o_{BA}}{n}
=\frac{2+2}{8}
=\boxed{\frac12}.
\]
With finite-sample correction,
\[
D_e=\frac{n_An_B+n_Bn_A}{n(n-1)}
=\frac{3\cdot5+5\cdot3}{8\cdot7}
=\frac{30}{56}
=\boxed{\frac{15}{28}}.
\]
Therefore nominal Krippendorff’s
\[
\alpha=1-\frac{D_o}{D_e}
=1-\frac{1/2}{15/28}
=1-\frac{14}{15}
=\boxed{\frac1{15}}.
\]

## W1L7
A count \(c\) out of 20 corresponds to \(5c\%\). Rounding to the nearest \(10\%\), i.e. rounding \(c/2\) to the nearest integer with half-even ties, gives:

- For displayed \(30\%\) (3 tens-units): only \(c=6\) rounds to \(30\%\).  
  Indeed, \(c=5\) gives \(25\%\), tied between \(20\%\) and \(30\%\), and half-even chooses \(20\%\); \(c=7\) gives \(35\%\), tied between \(30\%\) and \(40\%\), and half-even chooses \(40\%\).
- For displayed \(40\%\) (4 tens-units): \(c=7,8,9\) all round to \(40\%\).  
  Here \(35\%\) and \(45\%\) are ties adjacent to the even multiple \(40\%\), so both go to \(40\%\).

Thus the individual compatibility sets are
\[
c_1=6,\qquad c_2=6,\qquad c_3\in\{7,8,9\}.
\]
The first two counts are individually identified; the third is not. Applying the partition constraint
\[
c_1+c_2+c_3=20
\]
gives \(12+c_3=20\), hence \(c_3=8\). Therefore the unique joint compatible count vector is
\[
\boxed{(c_1,c_2,c_3)=(6,6,8)}.
\]
The partition constraint removes the otherwise possible joint vectors \((6,6,7)\) and \((6,6,9)\), which would sum to 19 and 21.

## F3C6
Let \(a\in\{0,1,2\}\) be the number of adverse outcomes among the two definitely admitted cases with unknown outcome. Let \(k\in\{0,\ldots,4\}\) be the number admitted among the four additional cases, and let \(b\in\{0,\ldots,k\}\) be the number adverse among those admitted. Then
\[
R=\frac{1+a+b}{10+k}.
\]
The denominator is always at least 10, hence nonzero.

Minimum: take \(a=0\), \(k=4\), \(b=0\), giving all 14 admitted with only the one known adverse:
\[
R_{\min}=\frac1{14}.
\]
Maximum: for fixed \(k\), maximize \(a=2\) and \(b=k\), yielding
\[
R=\frac{3+k}{10+k}.
\]
This increases with \(k\), so its maximum is at \(k=4\):
\[
R_{\max}=\frac{7}{14}=\frac12.
\]
Thus the sharp bounds are
\[
\boxed{\frac1{14}\le R\le\frac12}.
\]
Feasible configurations attaining them are:
- Lower: both admitted unknown outcomes non-adverse; all four additional cases admitted and non-adverse; \(1/14\).
- Upper: both admitted unknown outcomes adverse; all four additional cases admitted and adverse; \(7/14=1/2\).

No assumption that missing outcomes are non-adverse is made.

## S9A5
Exactly two of \(A,B,C\) true gives only the three candidate assignments
\[
(T,T,F),\qquad (T,F,T),\qquad (F,T,T).
\]
Apply \(A\Rightarrow B\) and \(C\Rightarrow\neg A\):

- \((T,T,F)\): satisfies both implications.
- \((T,F,T)\): violates both \(A\Rightarrow B\) and \(C\Rightarrow\neg A\).
- \((F,T,T)\): satisfies both, since \(A\) is false and \(C\) true implies \(\neg A\).

Hence the satisfying assignments are
\[
\boxed{(A,B,C)=(T,T,F)\quad\text{or}\quad(F,T,T)}.
\]
Across both models:
- \(B\) is forced true.
- \(A\) is not forced (true in one model, false in the other).
- \(C\) is not forced (false in one, true in the other).
- Exactly one of \(A,C\) is true, so \(A\oplus C\) is forced true.

The system is consistent but **underdetermined** regarding \(A\) and \(C\): both truth values occur across satisfying models. This differs from an inconsistent system, which would have no satisfying assignment at all. For example, requiring \(B\) false, or requiring both \(A\) and \(C\) true, would make the constraints inconsistent rather than merely underdetermined.

## T6E2
Let \(U,V\) be independent fair bits and \(W=U\oplus V\).

- \((U,V)\) is independent by construction.
- For \((U,W)\), the four equally likely input pairs \((U,V)\) map bijectively to
  \[
  (0,0),(0,1),(1,1),(1,0),
  \]
  so each \((U,W)\) combination has probability \(1/4\). Hence \(U\) and \(W\) are independent fair bits.
- The same argument shows \((V,W)\) is pairwise independent.

Thus all three pairs are pairwise independent:
\[
(U,V),\quad (U,W),\quad (V,W).
\]
However,
\[
(U=1,V=1)\implies W=1\oplus1=0,
\]
so
\[
\boxed{P(U=1,V=1,W=1)=0}.
\]
If \(U,V,W\) were mutually independent fair bits, the product rule would give
\[
P(U=1,V=1,W=1)=P(U=1)P(V=1)P(W=1)
=\left(\frac12\right)^3=\frac18.
\]
The discrepancy occurs because pairwise independence does not imply mutual independence. Mutual independence requires the joint distribution to factor over all three variables, including triple intersections; here \(W\) is a deterministic parity function of \(U,V\), making the triple event impossible.