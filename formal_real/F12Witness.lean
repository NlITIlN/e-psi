import EPsiRangeBridge
open EPsiRangeBridge
example : contains (roundingBand 2 (1/20)) (3/40) := by
  rw [rounding_band_even 2 _ _ (by decide)]; norm_num
example : ¬contains (roundingBand 3 (1/20)) (5/40) := by
  rw [rounding_band_odd 3 _ _ (by decide)]; norm_num
example : contains (addBand ⟨0,1,false⟩ ⟨0,1,true⟩) 1 := by
  norm_num [contains, addBand]
example : ¬contains (addBand ⟨0,1,false⟩ ⟨0,1,true⟩) 0 := by
  norm_num [contains, addBand]
example : contains (scaleBand (-2) ⟨0,1,true⟩) (-2) := by
  norm_num [contains, scaleBand]
example : contains (scaleBand 0 ⟨0,1,false⟩) 0 := by
  norm_num [contains, scaleBand,zeroBand]