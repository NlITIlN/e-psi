import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity

namespace EPsiDependenceEnvelope
open Finset
open scoped BigOperators

theorem power_constraint_iff (z p : ℝ) (n e L : Nat)
    (hz : 0 ≤ z) (hp : 0 ≤ p) (hn : 0 < n) (he : e*n = L) :
    z^L ≤ p^n ↔ z^e ≤ p := by
  rw [← he, pow_mul]
  exact pow_le_pow_iff_left₀ (pow_nonneg hz e) hp hn.ne'

theorem root_budget_necessary {α : Type*} (s : Finset α)
    (p : α → ℝ) (n e : α → Nat) (L : Nat) (z B : ℝ)
    (hz : 0 ≤ z) (hp : ∀ i ∈ s, 0 ≤ p i)
    (hn : ∀ i ∈ s, 0 < n i) (he : ∀ i ∈ s, e i*n i = L)
    (hprob : ∀ i ∈ s, z^L ≤ p i^n i)
    (hbudget : (∑ i ∈ s, p i) ≤ B) :
    (∑ i ∈ s, z^e i) ≤ B := by
  exact (sum_le_sum (fun i hi =>
    (power_constraint_iff z (p i) (n i) (e i) L hz (hp i hi) (hn i hi) (he i hi)).mp
      (hprob i hi))).trans hbudget

theorem root_budget_sufficient {α : Type*} (s : Finset α)
    (n e : α → Nat) (L : Nat) (z B : ℝ)
    (hz : 0 ≤ z) (hz1 : z ≤ 1) (he : ∀ i ∈ s, e i*n i = L)
    (hbudget : (∑ i ∈ s, z^e i) ≤ B) :
    ∃ p : α → ℝ, (∀ i ∈ s, 0 ≤ p i ∧ p i ≤ 1 ∧ p i^n i = z^L) ∧
      (∑ i ∈ s, p i) ≤ B := by
  refine ⟨fun i => z^e i, ?_, hbudget⟩
  intro i hi
  refine ⟨pow_nonneg hz _, ?_, ?_⟩
  · simpa only [one_pow] using pow_le_pow_left₀ hz hz1 (e i)
  · rw [← pow_mul, he i hi]

theorem robust_equal_13_not_enough : (1/20 : ℝ) < (4/5)^13 := by norm_num
theorem robust_equal_14_sufficient : (4/5 : ℝ)^14 ≤ 1/20 := by norm_num
theorem robust_equal_four_insufficient : (1/20 : ℝ) < (4/5)^4 := by norm_num

end EPsiDependenceEnvelope
#print axioms EPsiDependenceEnvelope.power_constraint_iff
#print axioms EPsiDependenceEnvelope.root_budget_necessary
#print axioms EPsiDependenceEnvelope.root_budget_sufficient
#print axioms EPsiDependenceEnvelope.robust_equal_13_not_enough
#print axioms EPsiDependenceEnvelope.robust_equal_14_sufficient
#print axioms EPsiDependenceEnvelope.robust_equal_four_insufficient
