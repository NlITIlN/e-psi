import Mathlib.Data.Finset.Card
import Mathlib.Order.Interval.Finset.Nat
open Finset
-- Deliberately false: full-period union capped by observed-snapshot union.
example : (Icc 1 277 ∪ Icc 278 1277 : Finset ℕ).card ≤ 277 := by
  have hu : (Icc 1 277 ∪ Icc 278 1277 : Finset ℕ) = Icc 1 1277 := by
    ext x
    simp only [mem_union, mem_Icc]
    omega
  rw [hu]
  simp [Nat.card_Icc]
