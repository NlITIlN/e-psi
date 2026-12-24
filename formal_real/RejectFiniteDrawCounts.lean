import Mathlib.Tactic.NormNum

def rankCount (Q M : Nat) : Nat → Nat
  | 0 => 0
  | b+1 => Q^b + (Q-M) * rankCount Q M b

example : rankCount 4 3 2 = 6 := by norm_num [rankCount]
