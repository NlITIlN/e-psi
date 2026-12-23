import EPsiIntervalBridge
open EPsiIntervalBridge

-- A threshold strictly between the endpoints must remain unresolved.
example : compareLE 0 1 (1/2 : ℝ) = none := by
  norm_num [compareLE]

theorem deliberately_false_threshold : compareLE 0 1 (1/2 : ℝ) = some true := by
  norm_num [compareLE]