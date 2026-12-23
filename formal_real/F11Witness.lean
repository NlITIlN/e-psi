import EPsiScaleBridge
open EPsiScaleBridge
example : commonScale [] = 1 := by decide +kernel
example : commonScale [0, (1/3 : ℚ), -1/2, 1/6] = 6 := by decide +kernel
example : commonScale [(2/3 : ℚ), 4/6, 1/10, -1/15] = 30 := by decide +kernel
example : scaledExponent 6 (-1/2) = -3 := by decide +kernel
example : scaledExponent 30 (2/3) = 20 := by decide +kernel
example : scaledExponent 1 0 = 0 := by decide +kernel