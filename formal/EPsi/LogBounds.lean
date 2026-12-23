import EPsi.Bayes
set_option warningAsError true
namespace EPsi
-- These are rational arithmetic certificates only. The analytic interpretation
-- as a real logarithm remainder enclosure is justified separately, not in Lean.
def logT (x : Rat) : Rat := (x-1)/(x+1)
def logPartial4 (x : Rat) : Rat :=
  let t := logT x
  2 * (t + t^3/3 + t^5/5 + t^7/7)
def logTail4 (x : Rat) : Rat :=
  let t := logT x
  2*t^9 / (9*(1-t^2))
def logUpper4 (x : Rat) : Rat := logPartial4 x + logTail4 x
def oddsExact (p : Rat) : Rat := p/(1-p)
def bRatio (tplus tminus ctrl : Rat) : Rat :=
  oddsExact tplus * oddsExact tminus / (oddsExact ctrl)^2
theorem t19CorrectedProduct : bRatio (17/20) (1/4) (3/5) = 68/81 := by decide +kernel
theorem t19HistoricalProduct : bRatio (17/20) (3/10) (3/5) = 68/63 := by decide +kernel
theorem t19CorrectedHullProducts :
    bRatio (33/40) (9/40) (25/40) = 2673/5425 ∧
    bRatio (35/40) (11/40) (23/40) = 22253/15341 ∧
    (2673/5425 : Rat) < 1 ∧ (1 : Rat) < 22253/15341 := by decide +kernel
theorem t19HistoricalHullProducts :
    bRatio (33/40) (11/40) (25/40) = 3267/5075 ∧
    bRatio (35/40) (13/40) (23/40) = 26299/14283 ∧
    (3267/5075 : Rat) < 1 ∧ (1 : Rat) < 26299/14283 := by decide +kernel
-- log(68/81) = log(136/81) - log 2, divide by 2.
theorem t19CorrectedPointCertificate :
    (-(9/100 : Rat)) < (logPartial4 (136/81) - logUpper4 2)/2 ∧
    (logUpper4 (136/81) - logPartial4 2)/2 < -(3/100 : Rat) := by
  decide +kernel
theorem t19HistoricalPointCertificate :
    (3/100 : Rat) < logPartial4 (68/63)/2 ∧
    logUpper4 (68/63)/2 < (4/100 : Rat) := by decide +kernel
-- Both halfwidths exceed 1/4 under the declared hull semantics.
-- scaled odds upper/lower = 2*y for each; halfwidth = log(2*y)/4.
def correctedWidthY : Rat := (22253/15341)/(2673/5425)/2
def historicalWidthY : Rat := (26299/14283)/(3267/5075)/2
theorem t19WidthRangeReduction :
    (1 : Rat) ≤ correctedWidthY ∧ correctedWidthY < 2 ∧
    (1 : Rat) ≤ historicalWidthY ∧ historicalWidthY < 2 := by decide +kernel
theorem t19HalfwidthCertificates :
    (1/4 : Rat) < (logPartial4 2 + logPartial4 correctedWidthY)/4 ∧
    (1/4 : Rat) < (logPartial4 2 + logPartial4 historicalWidthY)/4 := by decide +kernel
#print axioms t19CorrectedProduct
#print axioms t19HistoricalProduct
#print axioms t19CorrectedHullProducts
#print axioms t19HistoricalHullProducts
#print axioms t19CorrectedPointCertificate
#print axioms t19HistoricalPointCertificate
#print axioms t19WidthRangeReduction
#print axioms t19HalfwidthCertificates
end EPsi
