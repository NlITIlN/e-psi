import EPsiCalibrationBound
open EPsiCalibrationBound
example : jointNumerator ⟨4,1,0,1⟩ 5/openNumerator ⟨4,1,0,1⟩ 5≤1/6 := by
  have H : jointNumerator ⟨4,1,0,1⟩ 5/openNumerator ⟨4,1,0,1⟩ 5=1 := by decide +kernel
  rw [H]
  norm_num