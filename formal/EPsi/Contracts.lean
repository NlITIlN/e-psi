import EPsi.Counts
set_option warningAsError true
namespace EPsi

-- A zero denominator must have no numerical encoding.
def countRate (num den : Nat) : Option (Nat × Nat) :=
  if den = 0 then none else some (num, den)

theorem rateUndefined (n : Nat) : countRate n 0 = none := by simp [countRate]
theorem rateDefined (n d : Nat) (h : d ≠ 0) : countRate n d = some (n, d) := by simp [countRate, h]

def resolvedBreach (breach fulfilled : Nat) := countRate breach (breach + fulfilled)

theorem resolvedZero : resolvedBreach 0 0 = none := by rfl

theorem resolvedRateBound (breach fulfilled : Nat) : breach ≤ breach + fulfilled := by omega

theorem coverageOrder (planned received qualified gated : Nat)
    (hr : received ≤ planned) (hq : qualified ≤ received) (hg : gated ≤ qualified) :
    gated ≤ planned ∧ qualified ≤ planned ∧ gated ≤ received := by omega

-- Cardinal rank gate, equivalent to nEarly + k ≤ nCal under valid 1-based rank.
theorem earlyRankGate (nCal k nEarly : Nat) (hk : k ≤ nCal) :
    nEarly ≤ nCal - k ↔ nEarly + k ≤ nCal := by omega

example : 14 ≤ 300 - 286 := by decide
example : ¬ (15 ≤ 300 - 286) := by decide

#print axioms rateUndefined
#print axioms coverageOrder
#print axioms earlyRankGate
end EPsi