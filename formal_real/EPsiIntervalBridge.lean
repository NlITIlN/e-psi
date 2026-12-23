import EPsiRealCheck

open Set Finset
namespace EPsiIntervalBridge

/-- The state recurrence in small_log: accumulated terms and next odd power. -/
noncomputable def logLoop {K : Type*} [Field K] (t : K) : ℕ → K × K
  | 0 => (0, t)
  | n + 1 =>
    let st := logLoop t n
    (st.1 + 2 * st.2 / (2 * (n : K) + 1), st.2 * (t ^ 2))

/-- The same invariant for exact rational and real arithmetic. -/
theorem log_loop_invariant {K : Type*} [Field K] (t : K) (n : ℕ) :
    logLoop t n = (2 * ∑ i ∈ range n, t ^ (2*i+1) / (2 * (i : K) + 1),
      t ^ (2*n+1)) := by
  induction n with
  | zero => simp [logLoop]
  | succ n ih =>
    rw [logLoop, ih]
    simp only [Finset.sum_range_succ, Nat.mul_succ]
    congr 1
    · ring
    · rw [show 2*n+2+1 = (2*n+1)+2 by omega, ← pow_add]

/-- Cast of exact rational loop state commutes with the real recurrence. -/
theorem rat_loop_cast (t : ℚ) (n : ℕ) :
    (((logLoop t n).1 : ℝ), ((logLoop t n).2 : ℝ)) = logLoop (t : ℝ) n := by
  induction n with
  | zero => simp [logLoop]
  | succ n ih =>
    rw [logLoop, logLoop]
    have h1 := congrArg Prod.fst ih
    have h2 := congrArg Prod.snd ih
    simp only at h1
    simp only at h2
    push_cast
    rw [h1, h2]

/-- Rational endpoints returned by the corresponding small_log recurrence. -/
noncomputable def rationalSmallLog (z : ℚ) (n : ℕ) : ℚ × ℚ :=
  let t := (z-1)/(z+1)
  let st := logLoop t n
  (st.1, st.1 + 2 * st.2 / ((2 * (n : ℚ) + 1) * (1-t^2)))

/-- The actual recurrence's rational endpoints are sound after embedding into ℝ. -/
theorem rational_small_log_sound (z : ℚ) (hz : 1 ≤ z) (n : ℕ) :
    ((rationalSmallLog z n).1 : ℝ) ≤ Real.log (z : ℝ) ∧
      Real.log (z : ℝ) ≤ ((rationalSmallLog z n).2 : ℝ) := by
  have hzR : (1 : ℝ) ≤ (z : ℝ) := by exact_mod_cast hz
  have H := EPsiRealCheck.real_log_enclosure (z : ℝ) hzR n
  dsimp only at H
  have hcast := rat_loop_cast ((z-1)/(z+1)) n
  have h1 := congrArg Prod.fst hcast
  have h2 := congrArg Prod.snd hcast
  simp only at h1
  simp only at h2
  push_cast at h1 h2
  dsimp [rationalSmallLog]
  push_cast
  rw [h1, h2, log_loop_invariant]
  simp only
  constructor
  · exact H.1
  · simpa [mul_add, mul_div_assoc] using H.2

/-- Scaling an interval is monotone for positive scale and reverses for negative. -/
theorem scale_interval_sound (lo hi x c : ℝ) (hl : lo ≤ x) (hu : x ≤ hi) :
    (if 0 ≤ c then lo*c else hi*c) ≤ x*c ∧
      x*c ≤ (if 0 ≤ c then hi*c else lo*c) := by
  by_cases hc : 0 ≤ c
  · simp only [ite_eq_left hc]
    exact ⟨mul_le_mul_of_nonneg_right hl hc, mul_le_mul_of_nonneg_right hu hc⟩
  · simp only [ite_eq_right hc]
    have hc' : c ≤ 0 := le_of_lt (lt_of_not_ge hc)
    exact ⟨mul_le_mul_of_nonpos_right hu hc', mul_le_mul_of_nonpos_right hl hc'⟩

/-- An interval hull for absolute value, including intervals spanning zero. -/
theorem abs_interval_sound (lo hi x : ℝ) (hl : lo ≤ x) (hu : x ≤ hi) :
    (if 0 ≤ lo then lo else if hi ≤ 0 then -hi else 0) ≤ |x| ∧
    |x| ≤ (if 0 ≤ lo then hi else if hi ≤ 0 then -lo else max (-lo) hi) := by
  by_cases hL : 0 ≤ lo
  · simp only [ite_eq_left hL, abs_of_nonneg (le_trans hL hl)]
    exact ⟨hl,hu⟩
  · simp only [ite_eq_right hL]
    by_cases hU : hi ≤ 0
    · simp only [ite_eq_left hU, abs_of_nonpos (le_trans hu hU)]
      exact ⟨neg_le_neg hu,neg_le_neg hl⟩
    · simp only [ite_eq_right hU]
      refine ⟨abs_nonneg x, abs_le.mpr ⟨?_,?_⟩⟩
      · exact le_trans (neg_le_neg (le_max_left (-lo) hi)) (by simpa using hl)
      · exact le_trans hu (le_max_right (-lo) hi)

/-- True when every possible value is below/equal, false when all strictly above. -/
noncomputable def compareLE (lo hi T : ℝ) : Option Bool :=
  if hi ≤ T then some true else if T < lo then some false else none

theorem compare_le_true_sound (lo hi x T : ℝ) (hx : x ≤ hi)
    (h : compareLE lo hi T = some true) : x ≤ T := by
  unfold compareLE at h
  split at h
  · exact le_trans hx ‹hi ≤ T›
  · split at h <;> contradiction

theorem compare_le_false_sound (lo hi x T : ℝ) (hx : lo ≤ x)
    (h : compareLE lo hi T = some false) : T < x := by
  unfold compareLE at h
  split at h
  · contradiction
  · split at h
    · exact lt_of_lt_of_le ‹T < lo› hx
    · contradiction

/-- Unresolved iff both sides of the comparison can occur in the closed interval. -/
theorem compare_le_unknown_exact (lo hi T : ℝ) (_h : lo ≤ hi) :
    compareLE lo hi T = none ↔ lo ≤ T ∧ T < hi := by
  unfold compareLE
  by_cases h1 : hi ≤ T
  · simp [h1, not_lt.mpr h1]
  · have hh : T < hi := lt_of_not_ge h1
    by_cases h2 : T < lo
    · simp [h1,h2,not_le.mpr h2]
    · simp [h1,h2,le_of_not_gt h2,hh]

/-- Exact rational range-reduced endpoints, as used in ln_bounds. -/
noncomputable def rationalLogBounds (z : ℚ) (k : ℤ) (n : ℕ) : ℚ × ℚ :=
  let v := rationalSmallLog z n
  let a := rationalSmallLog 2 n
  if 0 ≤ k then (v.1 + (k : ℚ) * a.1, v.2 + (k : ℚ) * a.2)
  else (v.1 + (k : ℚ) * a.2, v.2 + (k : ℚ) * a.1)

theorem rational_log_bounds_sound (x z : ℚ) (k : ℤ) (n : ℕ) (hz : 1 ≤ z)
    (hx : x = (2 : ℚ)^k * z) :
    ((rationalLogBounds z k n).1 : ℝ) ≤ Real.log (x : ℝ) ∧
       Real.log (x : ℝ) ≤ ((rationalLogBounds z k n).2 : ℝ) := by
  have H := rational_small_log_sound z hz n
  have H2 := rational_small_log_sound 2 (by norm_num) n
  have hzR : (0 : ℝ) < (z : ℝ) := by
    exact_mod_cast (lt_of_lt_of_le (by norm_num : (0 : ℚ) < 1) hz)
  have hxR : (x : ℝ) = (2 : ℝ)^k * (z : ℝ) := by
    rw [hx, Rat.cast_mul, Rat.cast_zpow]
    norm_num
  have H2' : ((rationalSmallLog 2 n).1 : ℝ) ≤ Real.log 2 ∧
      Real.log 2 ≤ ((rationalSmallLog 2 n).2 : ℝ) := by exact_mod_cast H2
  have B := EPsiRealCheck.binary_log_interval (z : ℝ) hzR k _ _ _ _ H.1 H.2 H2'.1 H2'.2
  rw [← hxR] at B
  by_cases hk : 0 ≤ k
  · simp only [rationalLogBounds, ite_eq_left hk] at *
    push_cast
    constructor <;> linarith [B.1, B.2]
  · simp only [rationalLogBounds, ite_eq_right hk] at *
    push_cast
    constructor <;> linarith [B.1, B.2]

/-- The range-reduction corrective branch restores the desired interval. -/
theorem normalize_once (y : ℚ) (hy0 : (1:ℚ)/2 ≤ y) (hy1 : y < 2) :
    let z := if y < 1 then 2*y else y
    1 ≤ z ∧ z < 2 := by
  dsimp only
  by_cases h : y < 1
  · simp only [ite_eq_left h]
    constructor <;> linarith
  · simp only [ite_eq_right h]
    exact ⟨le_of_not_gt h,hy1⟩

/-- Decrementing k and doubling y preserves the original rational argument. -/
theorem normalize_once_value (k : ℤ) (y : ℚ) :
    (2:ℚ)^(k-1) * (2*y) = (2:ℚ)^k * y := by
  rw [zpow_sub₀ (by norm_num : (2:ℚ) ≠ 0), zpow_one]
  ring


/-- For a positive natural, the floor binary logarithm gives a normalized ratio. -/
theorem nat_log2_normalized (a : ℕ) (ha : a ≠ 0) :
    1 ≤ (a : ℚ) / (2 : ℚ)^a.log2 ∧ (a : ℚ) / (2 : ℚ)^a.log2 < 2 := by
  obtain ⟨hl,hu⟩ := (Nat.log2_eq_iff ha).mp (rfl : a.log2 = a.log2)
  have hp : (0 : ℚ) < (2 : ℚ)^a.log2 := by positivity
  have hlQ : (2 : ℚ)^a.log2 ≤ (a : ℚ) := by exact_mod_cast hl
  have huQ : (a : ℚ) < (2 : ℚ)^(a.log2+1) := by exact_mod_cast hu
  rw [pow_succ, mul_comm] at huQ
  exact ⟨(le_div_iff₀ hp).mpr (by simpa using hlQ),
    (div_lt_iff₀ hp).mpr huQ⟩

/-- The initial bit-length-difference normalization is always within the one-shift window. -/
theorem bitlength_initial_window (a b : ℕ) (ha : a ≠ 0) (hb : b ≠ 0) :
    let k : ℤ := (a.log2 : ℤ) - (b.log2 : ℤ)
    let y : ℚ := ((a : ℚ)/(b : ℚ)) / (2 : ℚ)^k
    (1:ℚ)/2 ≤ y ∧ y < 2 := by
  dsimp only
  have H := nat_log2_normalized a ha
  have J := nat_log2_normalized b hb
  have hbQ : (b : ℚ) ≠ 0 := by exact_mod_cast hb
  have hratio :
      ((a : ℚ)/(b : ℚ)) / (2 : ℚ)^((a.log2 : ℤ)-(b.log2 : ℤ)) =
      ((a : ℚ)/(2 : ℚ)^a.log2) / ((b : ℚ)/(2 : ℚ)^b.log2) := by
    rw [zpow_sub₀ (by norm_num : (2:ℚ) ≠ 0)]
    simp only [zpow_natCast]
    field_simp [hbQ, pow_ne_zero _ (by norm_num : (2:ℚ) ≠ 0)]
  rw [hratio]
  have hpos : 0 < (b : ℚ)/(2 : ℚ)^b.log2 := by linarith [J.1]
  exact ⟨(le_div_iff₀ hpos).mpr (by linarith [H.1,J.2]),
    (div_lt_iff₀ hpos).mpr (by linarith [H.2,J.1])⟩

/-- Binary reduction using the positive natural numerator/denominator representation. -/
theorem bitlength_reduction_exact (a b : ℕ) (ha : a ≠ 0) (hb : b ≠ 0) :
    let k₀ : ℤ := (a.log2 : ℤ) - (b.log2 : ℤ)
    let y : ℚ := ((a : ℚ)/(b : ℚ)) / (2 : ℚ)^k₀
    let k := if y < 1 then k₀-1 else k₀
    let z := if y < 1 then 2*y else y
    (1 ≤ z ∧ z < 2) ∧ ((a : ℚ)/(b : ℚ)) = (2 : ℚ)^k*z := by
  dsimp only
  let k₀ : ℤ := (a.log2 : ℤ) - (b.log2 : ℤ)
  let y : ℚ := ((a : ℚ)/(b : ℚ)) / (2 : ℚ)^k₀
  have H : (1:ℚ)/2 ≤ y ∧ y < 2 := bitlength_initial_window a b ha hb
  have hx : (2 : ℚ)^k₀*y = ((a : ℚ)/(b : ℚ)) := by
    dsimp [y]
    field_simp [zpow_ne_zero _ (by norm_num : (2:ℚ) ≠ 0)]
  change (1 ≤ (if y < 1 then 2*y else y) ∧ (if y < 1 then 2*y else y) < 2) ∧
    ((a : ℚ)/(b : ℚ)) = (2:ℚ)^(if y < 1 then k₀-1 else k₀)*(if y < 1 then 2*y else y)
  refine ⟨normalize_once y H.1 H.2,?_⟩
  by_cases h : y < 1
  · simp only [ite_eq_left h]
    rw [normalize_once_value, hx]
  · simp only [ite_eq_right h]
    exact hx.symm


/-- End-to-end mathematical model of ln_bounds for a positive numerator and denominator. -/
noncomputable def ratioBounds (a b n : ℕ) : ℚ × ℚ :=
  let k₀ : ℤ := (a.log2 : ℤ) - (b.log2 : ℤ)
  let y : ℚ := ((a : ℚ)/(b : ℚ)) / (2 : ℚ)^k₀
  let k := if y < 1 then k₀-1 else k₀
  let z := if y < 1 then 2*y else y
  rationalLogBounds z k n

theorem ratio_bounds_sound (a b n : ℕ) (ha : a ≠ 0) (hb : b ≠ 0) :
    ((ratioBounds a b n).1 : ℝ) ≤ Real.log ((a : ℝ)/(b : ℝ)) ∧
      Real.log ((a : ℝ)/(b : ℝ)) ≤ ((ratioBounds a b n).2 : ℝ) := by
  dsimp [ratioBounds]
  let k₀ : ℤ := (a.log2 : ℤ) - (b.log2 : ℤ)
  let y : ℚ := ((a : ℚ)/(b : ℚ)) / (2 : ℚ)^k₀
  let k := if y < 1 then k₀-1 else k₀
  let z := if y < 1 then 2*y else y
  have H : (1 ≤ z ∧ z < 2) ∧ ((a : ℚ)/(b : ℚ)) = (2 : ℚ)^k*z :=
    bitlength_reduction_exact a b ha hb
  have B := rational_log_bounds_sound ((a : ℚ)/(b : ℚ)) z k n H.1.1 H.2
  push_cast at B
  exact B


#print axioms log_loop_invariant
#print axioms rat_loop_cast
#print axioms rational_small_log_sound
#print axioms scale_interval_sound
#print axioms abs_interval_sound
#print axioms compare_le_true_sound
#print axioms compare_le_false_sound
#print axioms compare_le_unknown_exact
#print axioms rational_log_bounds_sound
#print axioms normalize_once
#print axioms normalize_once_value
#print axioms nat_log2_normalized
#print axioms bitlength_initial_window
#print axioms bitlength_reduction_exact
#print axioms ratio_bounds_sound

end EPsiIntervalBridge
