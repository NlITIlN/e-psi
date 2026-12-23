import EPsiNominal
open EPsiNominal
example : rawAlpha [[some 0,some 1],[some 0,some 1]]=some (-1/2) := by decide +kernel
example : rawAlpha [[some 0,some 0],[some 1,some 1]]=some 1 := by decide +kernel
example : rawAlpha [[some 0,some 0],[some 0,some 0]]=none := by decide +kernel
example : rawAlpha [[some 0,some 1],[some 0,some 1],[none,some 2]]=some (-1/2) := by decide +kernel
example : rawAlpha [[none,none],[some 1,none]]=none := by decide +kernel
example : rawAlpha [[some 0,some 0,some 1],[some 1,some 1]]=some (1/3) := by decide +kernel