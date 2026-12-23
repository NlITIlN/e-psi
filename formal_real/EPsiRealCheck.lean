import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.NormNum

open Set Finset
namespace EPsiRealCheck

theorem sharp_half_log_enclosure (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x < 1) (n : ℕ) :
    let S := ∑ i ∈ range n, x ^ (2 * i + 1) / (2 * i + 1)
    S ≤ 1 / 2 * Real.log ((1 + x) / (1 - x)) ∧
      1 / 2 * Real.log ((1 + x) / (1 - x)) ≤
        S + x ^ (2 * n + 1) / ((2 * n + 1) * (1 - x ^ 2)) := by
  dsimp only
  constructor
  · exact Real.sum_range_le_log_div hx0 hx1 n
  let F (y : ℝ) : ℝ :=
    1 / 2 * Real.log ((1 + y) / (1 - y)) -
      (∑ i ∈ range n, y ^ (2 * i + 1) / (2 * i + 1))
  let K (y : ℝ) : ℝ := y ^ (2 * n + 1) / ((2 * n + 1) * (1 - x ^ 2))
  have hxD : 0 < 1 - x ^ 2 := by nlinarith [mul_pos (by linarith : 0 < 1 + x) (sub_pos.mpr hx1)]
  have hN : (0 : ℝ) < 2 * (n : ℝ) + 1 := by positivity
  have A : ∀ y ∈ Set.Icc 0 x, HasDerivAt F ((y ^ 2) ^ n / (1 - y ^ 2)) y := by
    intro y hy
    exact Real.hasDerivAt_half_log_one_add_div_one_sub_sub_sum_range n (by linarith [hy.1]) (lt_of_le_of_lt hy.2 hx1)
  have B : ∀ y : ℝ, HasDerivAt K ((y ^ 2) ^ n / (1 - x ^ 2)) y := by
    intro y
    have H := (hasDerivAt_pow (2 * n + 1) y).div_const ((2 * (n : ℝ) + 1) * (1 - x ^ 2))
    change HasDerivAt (fun z : ℝ => z ^ (2 * n + 1) / ((2 * (n : ℝ) + 1) * (1 - x ^ 2))) _ y
    refine H.congr_deriv ?_
    simp only [Nat.add_sub_cancel, Nat.cast_add, Nat.cast_mul, Nat.cast_ofNat, Nat.cast_one, pow_mul]
    field_simp [hxD.ne', hN.ne']
  let G (y : ℝ) := K y - F y
  have D : ∀ y ∈ Set.Icc 0 x, HasDerivAt G
      ((y ^ 2) ^ n / (1 - x ^ 2) - (y ^ 2) ^ n / (1 - y ^ 2)) y := by
    intro y hy
    exact (B y).sub (A y hy)
  have M : MonotoneOn G (Set.Icc 0 x) := by
    refine monotoneOn_of_hasDerivWithinAt_nonneg (convex_Icc 0 x)
      (fun y hy ↦ (D y hy).continuousAt.continuousWithinAt)
      (fun y hy ↦ (D y (interior_subset hy)).hasDerivWithinAt) ?_
    intro y hy
    have hy' := interior_subset hy
    have hy0 : 0 ≤ y := hy'.1
    have hyx : y ≤ x := hy'.2
    have hs : y ^ 2 ≤ x ^ 2 := pow_le_pow_left₀ hy0 hyx 2
    apply sub_nonneg.mpr
    exact div_le_div_of_nonneg_left (by positivity) hxD (sub_le_sub_left hs 1)
  have hG := M ⟨le_rfl, hx0⟩ ⟨hx0, le_rfl⟩ hx0
  have hzero : G 0 = 0 := by
    simp [G, K, F]
  rw [hzero] at hG
  dsimp [G, K, F] at hG
  linarith

theorem real_log_enclosure (z : ℝ) (hz : 1 ≤ z) (n : ℕ) :
    let t := (z - 1) / (z + 1)
    let S := ∑ i ∈ range n, t ^ (2 * i + 1) / (2 * i + 1)
    2 * S ≤ Real.log z ∧
      Real.log z ≤ 2 * (S + t ^ (2 * n + 1) / ((2 * n + 1) * (1 - t ^ 2))) := by
  dsimp only
  let t := (z - 1) / (z + 1)
  have hz1 : 0 < z + 1 := by linarith
  have ht0 : 0 ≤ t := div_nonneg (by linarith) hz1.le
  have ht1 : t < 1 := (div_lt_iff₀ hz1).mpr (by linarith)
  have hRatio : (1 + t) / (1 - t) = z := by
    have hDen : 1 - t ≠ 0 := (sub_pos.mpr ht1).ne'
    apply (div_eq_iff hDen).mpr
    dsimp [t]
    field_simp [hz1.ne']; ring
  have H := sharp_half_log_enclosure t ht0 ht1 n
  dsimp only at H
  rw [hRatio] at H
  change 2 * (∑ i ∈ range n, t ^ (2 * i + 1) / (2 * i + 1)) ≤ Real.log z ∧
    Real.log z ≤ 2 * ((∑ i ∈ range n, t ^ (2 * i + 1) / (2 * i + 1)) +
      t ^ (2 * n + 1) / ((2 * n + 1) * (1 - t ^ 2)))
  constructor <;> linarith [H.1, H.2]

theorem binary_log_reduction (z : ℝ) (hz : 0 < z) (k : ℤ) :
    Real.log ((2 : ℝ) ^ k * z) = (k : ℝ) * Real.log 2 + Real.log z := by
  rw [Real.log_mul (zpow_ne_zero _ (by norm_num)) hz.ne', Real.log_zpow]

theorem binary_log_interval (z : ℝ) (hz : 0 < z) (k : ℤ)
    (lz uz l2 u2 : ℝ) (hLz : lz ≤ Real.log z) (hUz : Real.log z ≤ uz)
    (hL2 : l2 ≤ Real.log 2) (hU2 : Real.log 2 ≤ u2) :
    (if 0 ≤ k then (k : ℝ) * l2 else (k : ℝ) * u2) + lz ≤
      Real.log ((2 : ℝ) ^ k * z) ∧
    Real.log ((2 : ℝ) ^ k * z) ≤
      (if 0 ≤ k then (k : ℝ) * u2 else (k : ℝ) * l2) + uz := by
  rw [binary_log_reduction z hz k]
  by_cases hk : 0 ≤ k
  · simp only [ite_eq_left hk]
    have hkR : 0 ≤ (k : ℝ) := by exact_mod_cast hk
    exact ⟨add_le_add (mul_le_mul_of_nonneg_left hL2 hkR) hLz,
      add_le_add (mul_le_mul_of_nonneg_left hU2 hkR) hUz⟩
  · simp only [ite_eq_right hk]
    have hkR : (k : ℝ) ≤ 0 := by exact_mod_cast (le_of_lt (lt_of_not_ge hk))
    exact ⟨add_le_add (mul_le_mul_of_nonpos_left hU2 hkR) hLz,
      add_le_add (mul_le_mul_of_nonpos_left hL2 hkR) hUz⟩

noncomputable def logLower (z : ℝ) (n : ℕ) : ℝ :=
  2 * ∑ i ∈ range n, ((z - 1) / (z + 1)) ^ (2 * i + 1) / (2 * i + 1)

noncomputable def logUpper (z : ℝ) (n : ℕ) : ℝ :=
  let t := (z - 1) / (z + 1)
  logLower z n + 2 * t ^ (2 * n + 1) / ((2 * n + 1) * (1 - t ^ 2))

theorem reduced_log_enclosure (x z : ℝ) (k : ℤ) (n : ℕ)
    (hz : 1 ≤ z) (hx : x = (2 : ℝ) ^ k * z) :
    (if 0 ≤ k then (k : ℝ) * logLower 2 n else (k : ℝ) * logUpper 2 n) + logLower z n ≤ Real.log x ∧
    Real.log x ≤ (if 0 ≤ k then (k : ℝ) * logUpper 2 n else (k : ℝ) * logLower 2 n) + logUpper z n := by
  have hz0 : 0 < z := by linarith
  have H := real_log_enclosure z hz n
  have H2 := real_log_enclosure 2 (by norm_num) n
  have hLz : logLower z n ≤ Real.log z := H.1
  have hL2 : logLower 2 n ≤ Real.log 2 := H2.1
  have hUz : Real.log z ≤ logUpper z n := by
    simpa [logUpper, logLower, mul_div_assoc, mul_add] using H.2
  have hU2 : Real.log 2 ≤ logUpper 2 n := by
    simpa [logUpper, logLower, mul_div_assoc, mul_add] using H2.2
  rw [hx]
  exact binary_log_interval z hz0 k _ _ _ _ hLz hUz hL2 hU2

#print axioms sharp_half_log_enclosure
#print axioms real_log_enclosure
#print axioms binary_log_reduction
#print axioms binary_log_interval
#print axioms reduced_log_enclosure

end EPsiRealCheck
