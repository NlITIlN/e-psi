import EPsiRealCheck

-- A correct boundary check followed by a deliberately false proposition.
example : ¬ (0 < Real.log 1) := by simp

theorem deliberately_false_log_one : 0 < Real.log 1 := by
  rw [Real.log_one]
  norm_num