import EPsi.Counts
set_option warningAsError true
namespace EPsi

-- A rational mass vector normalized by one nonzero common denominator.
theorem fiveMassNormalization (c p m z u d : Rat)
    (h : c + p + m + z + u = d) (hd : d ≠ 0) :
    c / d + p / d + m / d + z / d + u / d = 1 := by
  simp only [Rat.div_def, ← Rat.add_mul]
  rw [h, Rat.mul_inv_cancel d hd]

-- Link the natural-weight partition to exact rational normalization.
theorem natMassNormalization (xs : List Item) (hd : total xs ≠ 0) :
    (mass .correct xs : Rat) / total xs + (mass .plus xs : Rat) / total xs +
      (mass .minus xs : Rat) / total xs + (mass .neutral xs : Rat) / total xs +
      (mass .unknown xs : Rat) / total xs = 1 := by
  apply fiveMassNormalization
  · exact_mod_cast massPartition xs
  · simpa using hd

#print axioms fiveMassNormalization
#print axioms natMassNormalization

structure WeightedItem where
  category : Cat
  weight : Rat
  nonnegative : 0 ≤ weight

def rationalTotal : List WeightedItem → Rat
  | [] => 0
  | i :: rest => i.weight + rationalTotal rest

def rationalMass : Cat → List WeightedItem → Rat
  | _, [] => 0
  | c, i :: rest => (if i.category = c then i.weight else 0) + rationalMass c rest

theorem rationalPartition (xs : List WeightedItem) :
    rationalMass .correct xs + rationalMass .plus xs + rationalMass .minus xs +
      rationalMass .neutral xs + rationalMass .unknown xs = rationalTotal xs := by
  induction xs with
  | nil => simp [rationalMass, rationalTotal, Rat.zero_add]
  | cons i rest ih =>
    cases i with
    | mk c w hw =>
      cases c <;> simp [rationalMass, rationalTotal, Rat.zero_add] <;>
        rw [← ih] <;> simp [Rat.add_left_comm, Rat.add_comm]

theorem rationalMassNonnegative (c : Cat) (xs : List WeightedItem) : 0 ≤ rationalMass c xs := by
  induction xs with
  | nil => simp [rationalMass]
  | cons i rest ih =>
    unfold rationalMass
    apply Rat.add_nonneg
    · split
      · exact i.nonnegative
      · decide
    · exact ih

theorem rationalMassNormalization (xs : List WeightedItem) (hd : rationalTotal xs ≠ 0) :
    rationalMass .correct xs / rationalTotal xs + rationalMass .plus xs / rationalTotal xs +
      rationalMass .minus xs / rationalTotal xs + rationalMass .neutral xs / rationalTotal xs +
      rationalMass .unknown xs / rationalTotal xs = 1 :=
  fiveMassNormalization _ _ _ _ _ _ (rationalPartition xs) hd

#print axioms rationalPartition
#print axioms rationalMassNonnegative
#print axioms rationalMassNormalization
end EPsi
