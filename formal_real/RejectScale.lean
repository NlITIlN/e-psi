import EPsiScaleBridge
open EPsiScaleBridge
example : commonScale [(1/3 : ℚ), -1/2] = 3 := by
  have hc : commonScale [(1/3 : ℚ), -1/2] = 6 := by decide +kernel
  rw [hc]
  norm_num