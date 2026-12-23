import EPsiCalibrationBound
open EPsiCalibrationBound Finset
example : (jointRisk ⟨4,1,0,1⟩ 5)=1/6 := by decide +kernel
example : (jointNumerator ⟨4,1,0,1⟩ 5/openNumerator ⟨4,1,0,1⟩ 5)=1 := by decide +kernel
example : tieRisk ⟨1,3,1,1⟩ 2=2/3 := by decide +kernel
example : jointRisk ⟨1,3,1,1⟩ 2=2/3 := by decide +kernel
example : jointRisk ⟨1,3,1,1⟩ 4=1/3 := by decide +kernel
example : marginalRank 301 (1/20)=286 := by decide +kernel