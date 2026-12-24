import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

namespace EPsiMacroBAOptimizer
open Finset
open scoped BigOperators

theorem single_term_bound (p q w l : ℝ)
    (hp : 0 < p) (hp1 : p ≤ 1) (hq : 0 < q)
    (hw : 0 ≤ w) (hl : 0 < l)
    (hcap : q = w*l ∨ (q = 1 ∧ 1 ≤ w*l)) :
    w*(Real.log p - Real.log q) ≤ (p-q)/l := by
  have hlog := Real.log_le_sub_one_of_pos (div_pos hp hq)
  rw [Real.log_div hp.ne' hq.ne'] at hlog
  have h := mul_le_mul_of_nonneg_left hlog hw
  apply h.trans
  rcases hcap with he | ⟨he,hc⟩
  · have eq : w*(p/q-1) = (p-q)/l := by
      field_simp [hq.ne',hl.ne']
      rw [he]
      ring
    exact le_of_eq eq
  · subst q
    simp only [div_one]
    have hw' : 1/l ≤ w := (div_le_iff₀ hl).2 (by simpa using hc)
    have hneg : p-1 ≤ 0 := by linarith
    calc
      w*(p-1) ≤ (1/l)*(p-1) := mul_le_mul_of_nonpos_right hw' hneg
      _ = (p-1)/l := by ring

theorem capped_log_score_optimal {α : Type*} (s : Finset α)
    (p q w : α → ℝ) (l : ℝ)
    (hl : 0 < l)
    (hp : ∀ i ∈ s, 0 < p i)
    (hp1 : ∀ i ∈ s, p i ≤ 1)
    (hq : ∀ i ∈ s, 0 < q i)
    (hw : ∀ i ∈ s, 0 ≤ w i)
    (hcap : ∀ i ∈ s, q i = w i*l ∨ (q i = 1 ∧ 1 ≤ w i*l))
    (hbudget : (∑ i ∈ s, p i) ≤ ∑ i ∈ s, q i) :
    (∑ i ∈ s, w i*Real.log (p i)) ≤ ∑ i ∈ s, w i*Real.log (q i) := by
  have hsum : (∑ i ∈ s, w i*(Real.log (p i)-Real.log (q i))) ≤
      ∑ i ∈ s, (p i-q i)/l := by
    exact sum_le_sum (fun i hi => single_term_bound (p i) (q i) (w i) l (hp i hi) (hp1 i hi) (hq i hi) (hw i hi) hl (hcap i hi))
  simp_rw [mul_sub] at hsum
  rw [sum_sub_distrib] at hsum
  simp_rw [div_eq_mul_inv] at hsum
  rw [← sum_mul, sum_sub_distrib] at hsum
  have hright : ((∑ i ∈ s, p i) - ∑ i ∈ s, q i)/l ≤ 0 :=
    div_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr hbudget) hl.le
  exact sub_nonpos.mp (hsum.trans (by simpa [div_eq_mul_inv] using hright))

theorem capped_product_optimal_positive {α : Type*} (s : Finset α)
    (p q : α → ℝ) (n : α → Nat) (l : ℝ)
    (hl : 0 < l)
    (hp : ∀ i ∈ s, 0 < p i) (hp1 : ∀ i ∈ s, p i ≤ 1)
    (hq : ∀ i ∈ s, 0 < q i)
    (hcap : ∀ i ∈ s, q i = (n i : ℝ)*l ∨ (q i = 1 ∧ 1 ≤ (n i : ℝ)*l))
    (hbudget : (∑ i ∈ s, p i) ≤ ∑ i ∈ s, q i) :
    (∏ i ∈ s, p i ^ n i) ≤ ∏ i ∈ s, q i ^ n i := by
  have pp : 0 < ∏ i ∈ s, p i ^ n i := prod_pos (fun i hi => pow_pos (hp i hi) _)
  have pq : 0 < ∏ i ∈ s, q i ^ n i := prod_pos (fun i hi => pow_pos (hq i hi) _)
  apply (Real.log_le_log_iff pp pq).mp
  rw [Real.log_prod (fun i hi => (pow_pos (hp i hi) (n i)).ne'),
      Real.log_prod (fun i hi => (pow_pos (hq i hi) (n i)).ne')]
  simp_rw [Real.log_pow]
  exact capped_log_score_optimal s p q (fun i => (n i : ℝ)) l hl hp hp1 hq
      (fun i _ => Nat.cast_nonneg (n i)) hcap hbudget

theorem capped_product_optimal {α : Type*} (s : Finset α)
    (p q : α → ℝ) (n : α → Nat) (l : ℝ)
    (hl : 0 < l)
    (hp : ∀ i ∈ s, 0 ≤ p i) (hp1 : ∀ i ∈ s, p i ≤ 1)
    (hq : ∀ i ∈ s, 0 < q i) (hn : ∀ i ∈ s, 0 < n i)
    (hcap : ∀ i ∈ s, q i = (n i : ℝ)*l ∨ (q i = 1 ∧ 1 ≤ (n i : ℝ)*l))
    (hbudget : (∑ i ∈ s, p i) ≤ ∑ i ∈ s, q i) :
    (∏ i ∈ s, p i ^ n i) ≤ ∏ i ∈ s, q i ^ n i := by
  classical
  by_cases h : ∃ i ∈ s, p i = 0
  · obtain ⟨i,hi,he⟩ := h
    have hz : p i ^ n i = 0 := by rw [he,zero_pow (hn i hi).ne']
    rw [prod_eq_zero hi hz]
    exact prod_nonneg (fun j hj => (pow_pos (hq j hj) (n j)).le)
  · apply capped_product_optimal_positive s p q n l hl _ hp1 hq hcap hbudget
    intro i hi
    exact lt_of_le_of_ne (hp i hi) (fun he => h ⟨i,hi,he.symm⟩)

end EPsiMacroBAOptimizer
#print axioms EPsiMacroBAOptimizer.single_term_bound
#print axioms EPsiMacroBAOptimizer.capped_log_score_optimal
#print axioms EPsiMacroBAOptimizer.capped_product_optimal_positive
#print axioms EPsiMacroBAOptimizer.capped_product_optimal
