import Lean
set_option warningAsError true

namespace EPsi

inductive Cat where
  | correct | plus | minus | neutral | unknown
  deriving DecidableEq, Repr

structure Item where
  category : Cat
  weight : Nat

-- Exact integer numerators: normalization is intentionally not implicit.
def total : List Item → Nat
  | [] => 0
  | i :: rest => i.weight + total rest

def mass : Cat → List Item → Nat
  | _, [] => 0
  | c, i :: rest => (if i.category = c then i.weight else 0) + mass c rest

theorem massPartition (xs : List Item) :
    mass .correct xs + mass .plus xs + mass .minus xs + mass .neutral xs + mass .unknown xs = total xs := by
  induction xs with
  | nil => rfl
  | cons i rest ih =>
    cases i with
    | mk c w =>
      cases c <;> simp [mass, total] <;> omega

theorem plusWithinTotal (xs : List Item) : mass .plus xs + mass .unknown xs ≤ total xs := by
  have h := massPartition xs
  omega

theorem unknownJointBounds (p m u up um : Nat) (h : up + um ≤ u) :
    p ≤ p + up ∧ p + up ≤ p + u ∧ m ≤ m + um ∧ m + um ≤ m + u := by omega

theorem notBothUpper (u up um : Nat) (hu : 0 < u) (h : up + um ≤ u) :
    ¬ (up = u ∧ um = u) := by omega

-- Numerator hull for missing binary outcomes; ratio requires n>0.
theorem manskiNumerators (n x u j : Nat) (hplan : x + u ≤ n) (hfill : j ≤ u) :
    x ≤ x + j ∧ x + j ≤ x + u ∧ x + u ≤ n := by omega

#print axioms massPartition
#print axioms notBothUpper
#print axioms manskiNumerators
end EPsi