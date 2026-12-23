import EPsi.Bounds
set_option warningAsError true
namespace EPsi

def bayesDen (p lr : Rat) : Rat := p*lr + (1-p)
def bayesPosterior (p lr : Rat) : Option Rat :=
  if bayesDen p lr = 0 then none else some (p*lr / bayesDen p lr)

theorem bayesDenNonnegative (p lr : Rat) (hp : 0 ≤ p) (hp1 : p ≤ 1) (hl : 0 ≤ lr) :
    0 ≤ bayesDen p lr :=
  Rat.add_nonneg (Rat.mul_nonneg hp hl) ((Rat.le_iff_sub_nonneg p 1).mp hp1)

theorem bayesDenInterior (p lr : Rat) (hp : 0 ≤ p) (hp1 : p < 1) (hl : 0 ≤ lr) :
    0 < bayesDen p lr := by
  have h1 := (Rat.lt_iff_sub_pos p 1).mp hp1
  have h2 := ratAddNonnegRight (1-p) (p*lr) (Rat.mul_nonneg hp hl)
  rw [Rat.add_comm (1-p) (p*lr)] at h2
  apply Rat.lt_iff_le_and_not_ge.mpr
  constructor
  · exact Rat.le_trans (Rat.le_of_lt h1) h2
  · intro hn
    exact (Rat.not_lt.mpr (Rat.le_trans h2 hn)) h1

theorem bayesDefined (p lr : Rat) (hd : 0 < bayesDen p lr) :
    bayesPosterior p lr = some (p*lr / bayesDen p lr) := by
  simp [bayesPosterior, Rat.ne_of_gt hd]

theorem bayesRange (p lr : Rat) (hp : 0 ≤ p) (hp1 : p ≤ 1) (hl : 0 ≤ lr)
    (hd : 0 < bayesDen p lr) : 0 ≤ p*lr / bayesDen p lr ∧ p*lr / bayesDen p lr ≤ 1 :=
  ratRatioBounds _ _ (Rat.mul_nonneg hp hl) (ratAddNonnegRight _ _ ((Rat.le_iff_sub_nonneg p 1).mp hp1)) hd

theorem bayesComplement (p lr : Rat) (hd : bayesDen p lr ≠ 0) :
    p*lr / bayesDen p lr + (1-p) / bayesDen p lr = 1 := by
  simp only [Rat.div_def, ← Rat.add_mul]
  change bayesDen p lr * (bayesDen p lr)⁻¹ = 1
  exact Rat.mul_inv_cancel _ hd

theorem bayesLRNeutral (p : Rat) : bayesPosterior p 1 = some p := by
  have h : bayesDen p 1 = 1 := by
    unfold bayesDen
    rw [Rat.mul_one, Rat.add_comm, Rat.sub_add_cancel]
  have h1 : (1 : Rat) ≠ 0 := by decide
  have hdiv : p / (1 : Rat) = p := by
    simpa only [Rat.mul_one] using (Rat.mul_div_cancel (a := p) (b := 1) h1)
  simp [bayesPosterior, h, h1, Rat.mul_one, hdiv]

theorem bayesUndefinedBoundary : bayesPosterior 1 0 = none := by
  have h : bayesDen 1 0 = 0 := by
    unfold bayesDen
    simp [Rat.mul_zero, Rat.sub_self, Rat.zero_add]
  simp [bayesPosterior, h]

#print axioms bayesDenNonnegative
#print axioms bayesDenInterior
#print axioms bayesDefined
#print axioms bayesRange
#print axioms bayesComplement
#print axioms bayesLRNeutral
#print axioms bayesUndefinedBoundary

-- Endpoint contract: p=1 with positive likelihood ratio has posterior 1.
theorem bayesCertain (lr : Rat) (hl : 0 < lr) : bayesPosterior 1 lr = some 1 := by
  have h : bayesDen 1 lr = lr := by
    unfold bayesDen
    simp [Rat.sub_self, Rat.add_zero, Rat.one_mul]
  have hne := Rat.ne_of_gt hl
  simp [bayesPosterior, h, hne, Rat.one_mul, Rat.div_def, Rat.mul_inv_cancel lr hne]

theorem bayesZero (lr : Rat) : bayesPosterior 0 lr = some 0 := by
  have h : bayesDen 0 lr = 1 := by
    unfold bayesDen
    have h0 := Rat.sub_add_cancel (a := 1) (b := 0)
    rw [Rat.add_zero] at h0
    simp [Rat.zero_mul, Rat.zero_add, h0]
  have hne : (1 : Rat) ≠ 0 := by decide
  simp [bayesPosterior, h, hne, Rat.zero_mul, Rat.div_def]

theorem bayesDenPositiveOnDomain (p lr : Rat) (hp : 0 ≤ p) (hp1 : p ≤ 1) (hl : 0 ≤ lr)
    (hex : ¬ (p=1 ∧ lr=0)) : 0 < bayesDen p lr := by
  by_cases he : p=1
  · have hn : lr ≠ 0 := by intro hl0; exact hex ⟨he,hl0⟩
    have hpL : 0 < lr := Rat.lt_of_le_of_ne hl (Ne.symm hn)
    rw [he]
    unfold bayesDen
    simpa [Rat.sub_self, Rat.add_zero, Rat.one_mul] using hpL
  · exact bayesDenInterior p lr hp (Rat.lt_of_le_of_ne hp1 he) hl

#print axioms bayesCertain
#print axioms bayesZero
#print axioms bayesDenPositiveOnDomain

-- T19 exact correction: multiply all probabilities by 220.
-- 3/11 -> 60, grid step 1/20 -> 11, nearest index 5 -> 55.
def gridDistance220 (k : Nat) : Nat := (60 - 11*k) + (11*k - 60)

theorem t19NearestIndex : gridDistance220 5 = 5 ∧
    ∀ k : Nat, k ≠ 5 → gridDistance220 5 < gridDistance220 k := by
  constructor
  · decide
  · intro k hk
    unfold gridDistance220
    omega

theorem t19BayesExact : bayesPosterior (3/5) (1/4) = some (3/11) := by
  decide +kernel

theorem t19PositiveExact : bayesPosterior (3/5) 4 = some (6/7) := by
  decide +kernel

#print axioms t19NearestIndex
#print axioms t19BayesExact
#print axioms t19PositiveExact

-- Work in half-step units; at an exact midpoint only adjacent indices tie.
def halfStepDistance (n k : Nat) : Nat := ((2*n+1) - 2*k) + (2*k - (2*n+1))
def tieEvenIndex (n : Nat) : Nat := if n%2=0 then n else n+1

theorem exactMidpointNeighbors (n : Nat) :
    halfStepDistance n n = 1 ∧ halfStepDistance n (n+1) = 1 ∧
      ∀ k : Nat, k ≠ n → k ≠ n+1 → 1 < halfStepDistance n k := by
  unfold halfStepDistance
  refine ⟨?_, ?_, ?_⟩
  · omega
  · omega
  · intro k hk hk1; omega

theorem exactMidpointEven (n : Nat) : tieEvenIndex n % 2 = 0 ∧
    (tieEvenIndex n = n ∨ tieEvenIndex n = n+1) := by
  unfold tieEvenIndex
  split <;> omega

theorem exactMidpointUniqueEven (n k : Nat) (hk : k%2=0) (h : halfStepDistance n k = 1) :
    k = tieEvenIndex n := by
  unfold halfStepDistance at h
  unfold tieEvenIndex
  split <;> omega

#print axioms exactMidpointNeighbors
#print axioms exactMidpointEven
#print axioms exactMidpointUniqueEven
end EPsi
