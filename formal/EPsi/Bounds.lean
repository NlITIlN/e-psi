import EPsi.Normalization
set_option warningAsError true
namespace EPsi

theorem ratDivMonotone (a b d : Rat) (hab : a ≤ b) (hd : 0 < d) : a / d ≤ b / d := by
  rw [Rat.div_def, Rat.div_def]
  exact Rat.mul_le_mul_of_nonneg_right hab (Rat.le_of_lt (Rat.inv_pos.mpr hd))

theorem ratRatioBounds (x d : Rat) (hx : 0 ≤ x) (hxd : x ≤ d) (hd : 0 < d) :
    0 ≤ x / d ∧ x / d ≤ 1 := by
  constructor
  · simpa only [Rat.div_def, Rat.zero_mul] using ratDivMonotone 0 x d hx hd
  · have hh := ratDivMonotone x d d hxd hd
    rw [Rat.div_def d d, Rat.mul_inv_cancel _ (Rat.ne_of_gt hd)] at hh
    exact hh

theorem ratAddNonnegRight (x y : Rat) (hy : 0 ≤ y) : x ≤ x + y := by
  have h := (Rat.add_le_add_left (c := x)).mpr hy
  rwa [Rat.add_zero] at h

theorem rationalManski (n x u j : Rat) (hn : 0 < n) (hx : 0 ≤ x)
    (hj : 0 ≤ j) (hju : j ≤ u) (hplan : x + u ≤ n) :
    0 ≤ x / n ∧ x / n ≤ (x + j) / n ∧ (x + j) / n ≤ (x + u) / n ∧ (x + u) / n ≤ 1 := by
  have h1 := ratAddNonnegRight x j hj
  have h2 := (Rat.add_le_add_left (c := x)).mpr hju
  have h3 := Rat.le_trans h1 (Rat.le_trans h2 hplan)
  exact ⟨(ratRatioBounds x n hx h3 hn).1, ratDivMonotone _ _ _ h1 hn,
    ratDivMonotone _ _ _ h2 hn,
    (ratRatioBounds (x+u) n (Rat.le_trans hx (Rat.le_trans h1 h2)) hplan hn).2⟩

-- Unknown mass can be allocated to plus or minus, not both in full.
theorem rationalJointNumerators (p m u up um : Rat)
    (hp : 0 ≤ up) (hm : 0 ≤ um) (h : up + um ≤ u) :
    p ≤ p+up ∧ p+up ≤ p+u ∧ m ≤ m+um ∧ m+um ≤ m+u := by
  have upu := Rat.le_trans (ratAddNonnegRight up um hm) h
  have umu : um ≤ u := by
    have hh := ratAddNonnegRight um up hp
    rw [Rat.add_comm um up] at hh
    exact Rat.le_trans hh h
  exact ⟨ratAddNonnegRight p up hp, (Rat.add_le_add_left (c := p)).mpr upu,
    ratAddNonnegRight m um hm, (Rat.add_le_add_left (c := m)).mpr umu⟩

theorem rationalJointNormalized (p m u up um d : Rat)
    (hd : 0 < d) (hp : 0 ≤ up) (hm : 0 ≤ um) (h : up + um ≤ u) :
    p/d ≤ (p+up)/d ∧ (p+up)/d ≤ (p+u)/d ∧
    m/d ≤ (m+um)/d ∧ (m+um)/d ≤ (m+u)/d := by
  obtain ⟨h1,h2,h3,h4⟩ := rationalJointNumerators p m u up um hp hm h
  exact ⟨ratDivMonotone _ _ _ h1 hd, ratDivMonotone _ _ _ h2 hd,
    ratDivMonotone _ _ _ h3 hd, ratDivMonotone _ _ _ h4 hd⟩

theorem rationalNotBothUpper (u up um : Rat) (hu : 0 < u) (h : up+um ≤ u) :
    ¬ (up=u ∧ um=u) := by
  intro ⟨e1,e2⟩
  rw [e1,e2] at h
  have hlt : u < u+u := by
    have hh := (Rat.add_lt_add_left (c := u)).mpr hu
    rwa [Rat.add_zero] at hh
  exact (Rat.not_lt.mpr h) hlt

#print axioms ratDivMonotone
#print axioms ratRatioBounds
#print axioms ratAddNonnegRight
#print axioms rationalManski
#print axioms rationalJointNumerators
#print axioms rationalJointNormalized
#print axioms rationalNotBothUpper

-- Every category is bounded by the roster total, including the zero-weight case.
theorem rationalTotalNonnegative (xs : List WeightedItem) : 0 ≤ rationalTotal xs := by
  induction xs with
  | nil => simp [rationalTotal]
  | cons i rest ih => exact Rat.add_nonneg i.nonnegative ih

theorem rationalMassLeTotal (c : Cat) (xs : List WeightedItem) : rationalMass c xs ≤ rationalTotal xs := by
  induction xs with
  | nil => exact Rat.le_refl
  | cons i rest ih =>
    unfold rationalMass rationalTotal
    split
    · exact (Rat.add_le_add_left (c := i.weight)).mpr ih
    · rw [Rat.zero_add]
      have h := ratAddNonnegRight (rationalTotal rest) i.weight i.nonnegative
      rw [Rat.add_comm (rationalTotal rest) i.weight] at h
      exact Rat.le_trans ih h

theorem rationalNormalizedRange (c : Cat) (xs : List WeightedItem) (hd : 0 < rationalTotal xs) :
    0 ≤ rationalMass c xs / rationalTotal xs ∧ rationalMass c xs / rationalTotal xs ≤ 1 :=
  ratRatioBounds _ _ (rationalMassNonnegative c xs) (rationalMassLeTotal c xs) hd

theorem rationalJointSumBound (p m u up um d : Rat) (hd : 0 < d) (h : up+um ≤ u) :
    (p+up)/d + (m+um)/d ≤ (p+m+u)/d := by
  simp only [Rat.div_def, ← Rat.add_mul]
  apply Rat.mul_le_mul_of_nonneg_right _ (Rat.le_of_lt (Rat.inv_pos.mpr hd))
  have hh := (Rat.add_le_add_left (c := p+m)).mpr h
  simpa only [Rat.add_assoc, Rat.add_left_comm, Rat.add_comm] using hh

#print axioms rationalTotalNonnegative
#print axioms rationalMassLeTotal
#print axioms rationalNormalizedRange
#print axioms rationalJointSumBound
end EPsi
