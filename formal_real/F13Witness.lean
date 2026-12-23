import EPsiTailCoverage
open EPsiTailCoverage
example : (1:ℕ) ∈ accepted (binMass 1 (1/40)) 1 (1/40) (1/40) := by
  rw [accepted_iff, lower_full, upper_tail_reflection 1 1 _ (by decide)]
  norm_num [lowerTail,bin_mass_zero]
example : (0:ℕ) ∈ accepted (binMass 1 (39/40)) 1 (1/40) (1/40) := by
  rw [accepted_iff,upper_full]
  norm_num [lowerTail,bin_mass_zero]
example : upperTail (binMass 1 (1/40)) 1 1=1/40 := by
  rw [upper_tail_reflection 1 1 _ (by decide)]
  norm_num [lowerTail,bin_mass_zero]
example : lowerTail (binMass 1 (39/40)) 0=1/40 := by
  norm_num [lowerTail,bin_mass_zero]
example : (0:ℕ) ∉ accepted (binMass 6 (1/2)) 6 (1/40) (1/40) := by
  rw [accepted_iff,upper_full]
  norm_num [lowerTail,bin_mass_zero]
example : (6:ℕ) ∉ accepted (binMass 6 (1/2)) 6 (1/40) (1/40) := by
  rw [accepted_iff,lower_full,upper_tail_reflection 6 6 _ (by decide)]
  norm_num [lowerTail,bin_mass_zero]