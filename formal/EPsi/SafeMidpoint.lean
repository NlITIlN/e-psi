import EPsi.LogBounds
set_option warningAsError true
namespace EPsi
-- Finite exact witnesses for the Dev80 stress, independent of binary float.
theorem dev80PosteriorPair :
    bayesPosterior (1/3) (33/14) = some (33/61) ∧
    bayesPosterior (1/3) (14/33) = some (7/40) := by
  decide +kernel
theorem dev80Midpoint :
    (7/40 : Rat) - 3/20 = 1/5 - 7/40 ∧
    (7/40 : Rat) - 3/20 = 1/40 ∧ (4 : Nat)%2 = 0 ∧ (3 : Nat)%2 = 1 := by
  decide +kernel
def stressBCorrectLo : Rat := bRatio (21/40) (7/40) (15/40)
def stressBCorrectHi : Rat := bRatio (23/40) (9/40) (13/40)
def stressBWrongLo : Rat := bRatio (21/40) (5/40) (15/40)
def stressBWrongHi : Rat := bRatio (23/40) (7/40) (13/40)
def stressGRatio (a b : Rat) : Rat := oddsExact a / oddsExact b
def stressGLo : Rat := stressGRatio (21/40) (9/40)
def stressGHi : Rat := stressGRatio (23/40) (7/40)
theorem dev80BProducts :
    bRatio (11/20) (1/5) (7/20) = 1859/1764 ∧
    stressBCorrectLo = 1225/1881 ∧ stressBCorrectHi = 150903/89063 ∧
    stressBWrongLo = 25/57 ∧ stressBWrongHi = 39123/31603 := by decide +kernel
theorem dev80GProducts :
    stressGRatio (11/20) (1/5) = 44/9 ∧
    stressGLo = 217/57 ∧ stressGHi = 759/119 ∧
    ((33/14 : Rat)^2) = 1089/196 := by decide +kernel
def stressBWidthY : Rat := stressBCorrectHi/stressBCorrectLo/2
def stressBWrongWidthY : Rat := stressBWrongHi/stressBWrongLo/2
def stressGWidthY : Rat := stressGHi/stressGLo
def stressGPointY : Rat := (44/9)/(1089/196)*2
theorem dev80RangeReduction :
    (1 : Rat) ≤ stressBWidthY ∧ stressBWidthY < 2 ∧
    (1 : Rat) ≤ stressBWrongWidthY ∧ stressBWrongWidthY < 2 ∧
    (1 : Rat) ≤ stressGWidthY ∧ stressGWidthY < 2 ∧
    (1 : Rat) ≤ stressGPointY ∧ stressGPointY < 2 := by decide +kernel
theorem dev80CorrectedPoints :
    (0 : Rat) ≤ logPartial4 (1859/1764)/2 ∧
    logUpper4 (1859/1764)/2 < (1/4 : Rat) ∧
    -(1/4 : Rat) < (logPartial4 stressGPointY-logUpper4 2)/2 ∧
    (logUpper4 stressGPointY-logPartial4 2)/2 < 0 := by decide +kernel
theorem dev80CorrectedWidths :
    (logUpper4 2 + logUpper4 stressBWidthY)/4 < (1/4 : Rat) ∧
    logUpper4 stressGWidthY/4 < (1/4 : Rat) := by decide +kernel
theorem dev80WrongNeighborWidth :
    (1/4 : Rat) < (logPartial4 2 + logPartial4 stressBWrongWidthY)/4 := by decide +kernel
#print axioms dev80PosteriorPair
#print axioms dev80Midpoint
#print axioms dev80BProducts
#print axioms dev80GProducts
#print axioms dev80RangeReduction
#print axioms dev80CorrectedPoints
#print axioms dev80CorrectedWidths
#print axioms dev80WrongNeighborWidth
end EPsi
