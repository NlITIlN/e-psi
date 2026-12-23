import EPsiBetaMass
open EPsiBetaMass Finset
example : (betaMass 2 1 1 1 : ℚ)=1/3 := by decide +kernel
example : (urnMass 2 1 1 1 : ℚ)=1/3 := by decide +kernel
example : (loopAcc 1 1 1 2 2 : ℚ)=1/3 := by decide +kernel
example : (betaMass 2 2 2 3 : ℚ)=1/5 := by decide +kernel
example : (betaMass 2 0 2 3 : ℚ)=2/5 := by decide +kernel
example : ∑ k ∈ range 6, (loopAcc k 2 3 ((5:ℕ).choose k : ℝ) 5)=1 :=
  loop_mass_normalized 5 2 3 (by norm_num) (by norm_num)