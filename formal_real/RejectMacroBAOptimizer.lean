import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.NormNum
theorem false_equal_probabilities_maximize_unequal_counts :
    (1/4 : ℝ)*(3/4)^3 ≤ (1/2)^4 := by norm_num
