import EPsiTailCoverage
open EPsiTailCoverage
example : (1:ℕ) ∉ accepted (binMass 1 (1/40)) 1 (1/40) (1/40) := by
  rw [accepted_iff, lower_full, upper_tail_reflection 1 1 _ (by decide)]
  norm_num [lowerTail,bin_mass_zero]