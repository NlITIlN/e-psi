import EPsiRangeBridge
open EPsiRangeBridge
example : contains (roundingBand 3 (1/20)) (5/40) := by
  rw [rounding_band_odd 3 _ _ (by decide)]
  norm_num