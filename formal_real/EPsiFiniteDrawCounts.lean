import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace EPsiFiniteDrawCounts

/-- Number of length-b word transcripts yielding one fixed accepted rank,
    computed by first-word decomposition. Q is word alphabet size, M accepted words. -/
def rankCount (Q M : Nat) : Nat → Nat
  | 0 => 0
  | b+1 => Q^b + (Q-M) * rankCount Q M b

theorem rankCount_total (Q M b : Nat) (h : M ≤ Q) :
    M * rankCount Q M b + (Q-M)^b = Q^b := by
  induction b with
  | zero => simp [rankCount]
  | succ b ih =>
    simp only [rankCount, pow_succ]
    calc
      M * (Q ^ b + (Q - M) * rankCount Q M b) + (Q - M) ^ b * (Q - M)
          = M * Q ^ b + (Q - M) * (M * rankCount Q M b + (Q - M)^b) := by ring
      _ = M * Q ^ b + (Q - M) * Q ^ b := by rw [ih]
      _ = (M + (Q - M)) * Q ^ b := by ring
      _ = Q ^ b * Q := by rw [Nat.add_comm M (Q-M), Nat.sub_add_cancel h]; ring

theorem positive_rankCount (Q M b : Nat) (h : 0 < Q) :
    0 < rankCount Q M (b+1) := by
  simp only [rankCount]
  exact Nat.add_pos_left (Nat.pow_pos h) _

theorem exact_capped_three_of_four : rankCount 4 3 2 = 5 := by norm_num [rankCount]
theorem exact_capped_three_of_four_abort : (4-3 : Nat)^2 = 1 := by norm_num
theorem exact_capped_three_of_four_total : 3 * rankCount 4 3 2 + (4-3)^2 = 4^2 := by norm_num [rankCount]

#print axioms EPsiFiniteDrawCounts.rankCount_total
#print axioms EPsiFiniteDrawCounts.positive_rankCount
#print axioms EPsiFiniteDrawCounts.exact_capped_three_of_four
#print axioms EPsiFiniteDrawCounts.exact_capped_three_of_four_abort
#print axioms EPsiFiniteDrawCounts.exact_capped_three_of_four_total
end EPsiFiniteDrawCounts
