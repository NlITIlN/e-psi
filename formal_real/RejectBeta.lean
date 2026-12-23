import EPsiBetaMass
open EPsiBetaMass
example : (betaMass 2 1 1 1 : ℚ)=1/2 := by
  have H : (betaMass 2 1 1 1 : ℚ)=1/3 := by decide +kernel
  rw [H]
  norm_num