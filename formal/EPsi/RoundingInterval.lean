import EPsi.Bayes
set_option warningAsError true
namespace EPsi

-- All numbers are on an arbitrary common integer scale; left < right.
-- The target x lies between adjacent candidates. Compare without division.
theorem adjacentNearestLeft (l r x : Int) (_hl : l ≤ x) (_hr : x ≤ r) :
    x-l < r-x ↔ 2*x < l+r := by omega

theorem adjacentNearestRight (l r x : Int) (_hl : l ≤ x) (_hr : x ≤ r) :
    r-x < x-l ↔ l+r < 2*x := by omega

theorem adjacentMidpoint (l r x : Int) : x-l = r-x ↔ 2*x = l+r := by omega

theorem outsideLeftCannotBeat (g l x : Int) (hg : g < l) (_hl : l ≤ x) :
    x-l < x-g := by omega

theorem outsideRightCannotBeat (g r x : Int) (hg : r < g) (_hr : x ≤ r) :
    r-x < g-x := by omega

-- Closed uncertainty interval [lo,hi], cell bounds scaled by 2.
-- An even-index cell includes exact midpoint endpoints; odd excludes both.
def halfEvenCell (i : Nat) (l r x : Int) : Prop :=
    if i%2=0 then l ≤ x ∧ x ≤ r else l < x ∧ x < r

theorem halfEvenCellClosedIntervalEven (i : Nat) (l r lo hi : Int)
    (he : i%2=0) (hcell : l ≤ r) (hinterval : lo ≤ hi) :
    (∃ x : Int, lo ≤ x ∧ x ≤ hi ∧ halfEvenCell i l r x) ↔ lo ≤ r ∧ l ≤ hi := by
  simp [halfEvenCell, he]
  constructor
  · intro ⟨x,h1,h2,h3,h4⟩; omega
  · intro ⟨h1,h2⟩
    by_cases h : lo ≤ l
    · exact ⟨l, h, h2, by omega, hcell⟩
    · exact ⟨lo, by omega, hinterval, by omega, h1⟩

-- On an integral scaled lattice strict endpoints remove one lattice step.
-- Not a proof of continuous real intersection; the scale is explicit.
theorem halfEvenCellClosedIntervalOdd (i : Nat) (l r lo hi : Int)
    (ho : i%2≠0) (hinterval : lo ≤ hi) :
    (∃ x : Int, lo ≤ x ∧ x ≤ hi ∧ halfEvenCell i l r x) ↔
      lo < r ∧ l < hi ∧ l+1 < r := by
  simp [halfEvenCell, ho]
  constructor
  · intro ⟨x,h1,h2,h3,h4⟩; omega
  · intro ⟨h1,h2,h3⟩
    by_cases h : lo ≤ l+1
    · exact ⟨l+1,h,by omega,by omega,h3⟩
    · exact ⟨lo,by omega,hinterval,by omega,h1⟩

#print axioms adjacentNearestLeft
#print axioms adjacentNearestRight
#print axioms adjacentMidpoint
#print axioms outsideLeftCannotBeat
#print axioms outsideRightCannotBeat
#print axioms halfEvenCellClosedIntervalEven
#print axioms halfEvenCellClosedIntervalOdd

-- Rational closed uncertainty interval and open or closed rounding cells.
-- Unlike the integer lattice, any nonempty open rational interval contains a midpoint.
theorem ratLeLt (a b c : Rat) (h1 : a ≤ b) (h2 : b < c) : a < c := by
  apply Rat.lt_iff_le_and_not_ge.mpr
  exact ⟨Rat.le_trans h1 (Rat.le_of_lt h2), fun h => (Rat.not_le.mpr h2) (Rat.le_trans h h1)⟩

theorem ratLtLe (a b c : Rat) (h1 : a < b) (h2 : b ≤ c) : a < c := by
  apply Rat.lt_iff_le_and_not_ge.mpr
  exact ⟨Rat.le_trans (Rat.le_of_lt h1) h2, fun h => (Rat.not_le.mpr h1) (Rat.le_trans h2 h)⟩

theorem ratStrictMidpoint (l r : Rat) (h : l < r) :
    l < (l+r)/2 ∧ (l+r)/2 < r := by
  have twoPos : (0 : Rat) < 2 := by decide
  constructor
  · apply (Rat.lt_div_iff twoPos).mpr
    rw [show (2 : Rat) = 1+1 by decide +kernel, Rat.mul_add, Rat.mul_one]
    exact (Rat.add_lt_add_left (c := l)).mpr h
  · apply (Rat.div_lt_iff twoPos).mpr
    rw [show (2 : Rat) = 1+1 by decide +kernel, Rat.mul_add, Rat.mul_one]
    exact (Rat.add_lt_add_right (c := r)).mpr h

def rationalHalfEvenCell (i : Nat) (l r x : Rat) : Prop :=
  if i%2=0 then l ≤ x ∧ x ≤ r else l < x ∧ x < r

theorem rationalEvenIntersection (i : Nat) (l r lo hi : Rat)
    (he : i%2=0) (hcell : l ≤ r) (hinterval : lo ≤ hi) :
    (∃ x : Rat, lo ≤ x ∧ x ≤ hi ∧ rationalHalfEvenCell i l r x) ↔ lo ≤ r ∧ l ≤ hi := by
  simp [rationalHalfEvenCell, he]
  constructor
  · intro ⟨x,h1,h2,h3,h4⟩
    exact ⟨Rat.le_trans h1 h4, Rat.le_trans h3 h2⟩
  · intro ⟨h1,h2⟩
    by_cases h : lo ≤ l
    · exact ⟨l,h,h2,Rat.le_refl,hcell⟩
    · exact ⟨lo,Rat.le_refl,hinterval,Rat.le_of_lt (Rat.not_le.mp h),h1⟩

theorem rationalOddIntersection (i : Nat) (l r lo hi : Rat)
    (ho : i%2≠0) (hinterval : lo ≤ hi) :
    (∃ x : Rat, lo ≤ x ∧ x ≤ hi ∧ rationalHalfEvenCell i l r x) ↔
      lo < r ∧ l < hi ∧ l < r := by
  simp [rationalHalfEvenCell, ho]
  constructor
  · intro ⟨x,h1,h2,h3,h4⟩
    exact ⟨ratLeLt _ _ _ h1 h4, ratLtLe _ _ _ h3 h2, ratLtLe _ _ _ h3 (Rat.le_of_lt h4)⟩
  · intro ⟨h1,h2,h3⟩
    by_cases h : l < lo
    · exact ⟨lo,Rat.le_refl,hinterval,h,h1⟩
    · by_cases hh : hi < r
      · exact ⟨hi,hinterval,Rat.le_refl,h2,hh⟩
      · obtain ⟨hl,hr⟩ := ratStrictMidpoint l r h3
        exact ⟨(l+r)/2, Rat.le_trans (Rat.not_lt.mp h) (Rat.le_of_lt hl),
          Rat.le_trans (Rat.le_of_lt hr) (Rat.not_lt.mp hh), hl, hr⟩

#print axioms ratLeLt
#print axioms ratLtLe
#print axioms ratStrictMidpoint
#print axioms rationalEvenIntersection
#print axioms rationalOddIntersection

end EPsi
