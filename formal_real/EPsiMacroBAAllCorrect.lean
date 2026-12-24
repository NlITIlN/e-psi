import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum

namespace EPsiMacroBAAllCorrect

theorem pair_mean_product (a b : ℝ) : a*b ≤ ((a+b)/2)^2 := by
  nlinarith [sq_nonneg (a-b)]

theorem four_mean_product (a b c d t : ℝ)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hd : 0 ≤ d)
    (ht : 0 ≤ t) (hs : a+b+c+d ≤ 4*t) : a*b*c*d ≤ t^4 := by
  let x := (a+b)/2
  let y := (c+d)/2
  have hx : 0 ≤ x := by dsimp [x]; positivity
  have hy : 0 ≤ y := by dsimp [y]; positivity
  have h1 : a*b ≤ x^2 := pair_mean_product a b
  have h2 : c*d ≤ y^2 := pair_mean_product c d
  have hxy : x*y ≤ ((x+y)/2)^2 := pair_mean_product x y
  have hmid : 0 ≤ (x+y)/2 := by positivity
  have hmt : (x+y)/2 ≤ t := by dsimp [x,y]; linarith
  have hsq : ((x+y)/2)^2 ≤ t^2 := by
    exact pow_le_pow_left₀ hmid hmt 2
  have hxy2 : (x*y)^2 ≤ (t^2)^2 :=
    pow_le_pow_left₀ (mul_nonneg hx hy) (hxy.trans hsq) 2
  calc
    a*b*c*d = (a*b)*(c*d) := by ring
    _ ≤ x^2*y^2 := mul_le_mul h1 h2 (mul_nonneg hc hd) (sq_nonneg x)
    _ = (x*y)^2 := by ring
    _ ≤ (t^2)^2 := hxy2
    _ = t^4 := by ring

theorem balanced_all_correct_bound (a b c d t : ℝ) (n : Nat)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hd : 0 ≤ d)
    (ht : 0 ≤ t) (hs : a+b+c+d ≤ 4*t) :
    a^n*b^n*c^n*d^n ≤ t^(4*n) := by
  have h := four_mean_product a b c d t ha hb hc hd ht hs
  have hn := pow_le_pow_left₀ (by positivity : 0 ≤ a*b*c*d) h n
  rw [← pow_mul] at hn
  simpa only [mul_pow] using hn

theorem twelve_not_enough : (1/20 : ℝ) < (4/5)^12 := by norm_num
theorem sixteen_sufficient : (4/5 : ℝ)^16 ≤ 1/20 := by norm_num
theorem unequal_counterexample :
    (1+11/15+11/15+11/15 : ℝ) = 4*(4/5) ∧ (11/15 : ℝ)^3 > 1/20 := by norm_num

end EPsiMacroBAAllCorrect
#print axioms EPsiMacroBAAllCorrect.pair_mean_product
#print axioms EPsiMacroBAAllCorrect.four_mean_product
#print axioms EPsiMacroBAAllCorrect.balanced_all_correct_bound
#print axioms EPsiMacroBAAllCorrect.twelve_not_enough
#print axioms EPsiMacroBAAllCorrect.sixteen_sufficient
#print axioms EPsiMacroBAAllCorrect.unequal_counterexample
