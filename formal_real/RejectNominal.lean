import EPsiNominal
open EPsiNominal
example : rawAlpha [[some 0,some 1],[some 0,some 1]]=some 1 := by
  have H : rawAlpha [[some 0,some 1],[some 0,some 1]]=some (-1/2) := by decide +kernel
  rw [H]
  norm_num