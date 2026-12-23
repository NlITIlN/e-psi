import EPsiIntervalBridge
open EPsiIntervalBridge

example : rationalSmallLog 2 1 = ((2:ℚ)/3, (25:ℚ)/36) := by
  norm_num [rationalSmallLog, logLoop]

example : rationalLogBounds 1 1 1 = ((2:ℚ)/3, (25:ℚ)/36) := by
  norm_num [rationalLogBounds,rationalSmallLog,logLoop]

example : rationalLogBounds 1 (-1) 1 = (-(25:ℚ)/36, -(2:ℚ)/3) := by
  norm_num [rationalLogBounds,rationalSmallLog,logLoop]

example : compareLE 0 1 (1/2 : ℝ) = none := by norm_num [compareLE]
example : compareLE 0 1 (1 : ℝ) = some true := by norm_num [compareLE]
example : compareLE 0 1 (-1 : ℝ) = some false := by norm_num [compareLE]