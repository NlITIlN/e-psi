import EPsi.Bounds
set_option warningAsError true
namespace EPsi

inductive AClass where
  | a00 | a10 | a01 | a11
  deriving DecidableEq, Repr

def hasProblem : AClass → Bool
  | .a00 => false
  | _ => true

theorem aExactImpliesTriage (truth prediction : AClass) (h : truth = prediction) :
    hasProblem truth = hasProblem prediction := congrArg hasProblem h

theorem aTriageNotExact :
    ∃ truth prediction : AClass, hasProblem truth = hasProblem prediction ∧ truth ≠ prediction := by
  exact ⟨.a10,.a01,rfl,by decide⟩

def exactCorrect (truth prediction : AClass) : Nat := if truth=prediction then 1 else 0
def triageCorrect (truth prediction : AClass) : Nat :=
  if hasProblem truth=hasProblem prediction then 1 else 0

theorem aExactLeTriage (truth prediction : AClass) :
    exactCorrect truth prediction ≤ triageCorrect truth prediction := by
  cases truth <;> cases prediction <;> decide

theorem aAggregateExactLeTriage (rows : List (AClass × AClass)) :
    (rows.map (fun x => exactCorrect x.1 x.2)).sum ≤
      (rows.map (fun x => triageCorrect x.1 x.2)).sum := by
  induction rows with
  | nil => simp
  | cons p rest ih =>
    simp only [List.map_cons, List.sum_cons]
    exact Nat.add_le_add (aExactLeTriage p.1 p.2) ih

-- Contrasts on common exact rational scale; order (informed minus uninformed).
def cInteraction (a00 a01 a10 a11 : Rat) : Rat := (a11-a01)-(a10-a00)

theorem cInteractionSwapU (a00 a01 a10 a11 : Rat) :
    cInteraction a01 a00 a11 a10 = -(cInteraction a00 a01 a10 a11) := by
  unfold cInteraction
  rw [Rat.neg_sub]

theorem cInteractionZeroEqualEffects (a00 a01 a10 a11 : Rat) (h : a11-a01=a10-a00) :
    cInteraction a00 a01 a10 a11 = 0 := by
  unfold cInteraction
  rw [h,Rat.sub_self]

theorem cInteractionPositive (a00 a01 a10 a11 : Rat) :
    0 < cInteraction a00 a01 a10 a11 ↔ a10-a00 < a11-a01 := by
  unfold cInteraction
  exact (Rat.lt_iff_sub_pos _ _).symm

#print axioms aExactImpliesTriage
#print axioms aTriageNotExact
#print axioms aExactLeTriage
#print axioms aAggregateExactLeTriage
#print axioms cInteractionSwapU
#print axioms cInteractionZeroEqualEffects
#print axioms cInteractionPositive

-- Joint coordinates retain both conditional effects; marginal extrema need not be jointly attainable.
def cCoordinates (a0 a1 : Rat) : Rat × Rat := ((a0+a1)/2,a1-a0)
def cInverse (m d : Rat) : Rat × Rat := (m-d/2,m+d/2)

theorem cCoordinatesInverse (a0 a1 : Rat) : cInverse (cCoordinates a0 a1).1 (cCoordinates a0 a1).2 = (a0,a1) := by
  unfold cCoordinates cInverse
  grind

theorem cMarginalCartesianNotJoint :
  cCoordinates 0 0 = (0,0) ∧ cCoordinates 0 1 = (1/2,1) ∧
  ∀ a : Rat, cCoordinates 0 a ≠ (0,1) := by
  constructor
  · decide +kernel
  constructor
  · decide +kernel
  · intro a h
    have h' := cCoordinatesInverse 0 a
    rw [h] at h'
    have he := congrArg Prod.fst h'
    have hn : (cInverse 0 1).1 ≠ 0 := by decide +kernel
    exact hn he

#print axioms cCoordinatesInverse
#print axioms cMarginalCartesianNotJoint


-- Sharp rectangular interval bounds for the interaction under independently admissible cells.
-- No probabilistic independence is assumed; the bound is containment, not attainability
-- when there are structural cross-cell constraints.
theorem cInteractionInterval (l00 h00 l01 h01 l10 h10 l11 h11 x00 x01 x10 x11 : Rat)
    (b00 : l00 ≤ x00 ∧ x00 ≤ h00) (b01 : l01 ≤ x01 ∧ x01 ≤ h01)
    (b10 : l10 ≤ x10 ∧ x10 ≤ h10) (b11 : l11 ≤ x11 ∧ x11 ≤ h11) :
    cInteraction l00 h01 h10 l11 ≤ cInteraction x00 x01 x10 x11 ∧
      cInteraction x00 x01 x10 x11 ≤ cInteraction h00 l01 l10 h11 := by
  unfold cInteraction
  grind

theorem cInverseCoordinates (m d : Rat) : cCoordinates (cInverse m d).1 (cInverse m d).2 = (m,d) := by
  unfold cCoordinates cInverse
  grind

theorem cCoordinatesInjective (a0 a1 b0 b1 : Rat) (h : cCoordinates a0 a1 = cCoordinates b0 b1) :
    a0=b0 ∧ a1=b1 := by
  have ha := cCoordinatesInverse a0 a1
  have hb := cCoordinatesInverse b0 b1
  rw [h,hb] at ha
  exact ⟨(congrArg Prod.fst ha).symm,(congrArg Prod.snd ha).symm⟩

-- A positive all-completions lower endpoint suffices for positive sign.
theorem cRobustPositive (low actual : Rat) (hl : 0 < low) (ha : low ≤ actual) : 0 < actual := by
  grind

#print axioms cInteractionInterval
#print axioms cInverseCoordinates
#print axioms cCoordinatesInjective
#print axioms cRobustPositive

end EPsi