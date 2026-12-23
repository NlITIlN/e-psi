import EPsiIntervalBridge

namespace EPsiContrastBridge
open EPsiIntervalBridge

structure Term where
  base : ℝ
  weight : ℝ
  exponent : ℤ

noncomputable def oddsProduct (ts : List Term) : ℝ :=
  (ts.map (fun q => q.base ^ q.exponent)).prod

noncomputable def weightedLog (ts : List Term) : ℝ :=
  (ts.map (fun q => q.weight * Real.log q.base)).sum

theorem odds_product_positive (ts : List Term)
    (h : ∀ q ∈ ts, 0 < q.base) : 0 < oddsProduct ts := by
  induction ts with
  | nil => simp [oddsProduct]
  | cons q qs ih =>
    have hq := h q (by simp)
    have hqs : ∀ p ∈ qs, 0 < p.base := fun p hp => h p (by simp [hp])
    simp only [oddsProduct, List.map_cons, List.prod_cons]
    exact mul_pos (zpow_pos hq _) (ih hqs)

theorem weighted_log_product (ts : List Term) (s : ℝ)
    (h : ∀ q ∈ ts, 0 < q.base ∧ (q.exponent : ℝ)=s*q.weight) :
    Real.log (oddsProduct ts) = s * weightedLog ts := by
  induction ts with
  | nil => simp [oddsProduct,weightedLog]
  | cons q qs ih =>
    have hq := h q (by simp)
    have hqs : ∀ p ∈ qs, 0 < p.base ∧ (p.exponent : ℝ)=s*p.weight := fun p hp => h p (by simp [hp])
    have hP : 0 < oddsProduct qs := odds_product_positive qs (fun p hp => (hqs p hp).1)
    change Real.log (q.base^q.exponent * oddsProduct qs) =
      s * (q.weight * Real.log q.base + weightedLog qs)
    rw [Real.log_mul (zpow_ne_zero _ hq.1.ne') hP.ne', Real.log_zpow, hq.2, ih hqs]
    ring

theorem weighted_residual_ratio (obs target : List Term) (s : ℝ) (hs : 0 < s)
    (ho : ∀ q ∈ obs, 0 < q.base ∧ (q.exponent : ℝ)=s*q.weight)
    (ht : ∀ q ∈ target, 0 < q.base ∧ (q.exponent : ℝ)=s*q.weight) :
    Real.log (oddsProduct obs / oddsProduct target) / s = weightedLog obs - weightedLog target := by
  have hp := odds_product_positive obs (fun q hq=>(ho q hq).1)
  have hq := odds_product_positive target (fun q hq=>(ht q hq).1)
  rw [Real.log_div hp.ne' hq.ne', weighted_log_product obs s ho, weighted_log_product target s ht]
  field_simp [hs.ne']

theorem residual_halfwidth (lo hi target s : ℝ) (hl : 0 < lo) (hh : 0 < hi)
    (ht : 0 < target) (hs : 0 < s) :
    (Real.log (hi/target)/s - Real.log (lo/target)/s)/2 = Real.log (hi/lo)/(2*s) := by
  rw [Real.log_div hh.ne' ht.ne', Real.log_div hl.ne' ht.ne',Real.log_div hh.ne' hl.ne']
  field_simp [hs.ne']; ring

theorem residual_closed_contains (lo hi target s : ℝ) (hl : 0 < lo) (hh : 0 < hi)
    (ht : 0 < target) (hs : 0 < s) :
    (lo ≤ target ∧ target ≤ hi) ↔
      (Real.log (lo/target)/s ≤ 0 ∧ 0 ≤ Real.log (hi/target)/s) := by
  rw [Real.log_div hl.ne' ht.ne', Real.log_div hh.ne' ht.ne']
  rw [div_le_iff₀ hs, le_div_iff₀ hs]
  simp only [zero_mul, sub_nonpos, sub_nonneg]
  rw [Real.log_le_log_iff hl ht, Real.log_le_log_iff ht hh]

theorem residual_strict_contains (lo hi target s : ℝ) (hl : 0 < lo) (hh : 0 < hi)
    (ht : 0 < target) (hs : 0 < s) :
    (lo < target ∧ target < hi) ↔
      (Real.log (lo/target)/s < 0 ∧ 0 < Real.log (hi/target)/s) := by
  rw [Real.log_div hl.ne' ht.ne', Real.log_div hh.ne' ht.ne']
  rw [div_lt_iff₀ hs, lt_div_iff₀ hs]
  simp only [zero_mul, sub_neg, sub_pos]
  rw [Real.log_lt_log_iff hl ht, Real.log_lt_log_iff ht hh]

/-- Attainability is inherited from the endpoint flags, not forced by a closed hull. -/
theorem residual_attainable_contains (lo hi target s : ℝ) (lc uc : Bool)
    (hl : 0 < lo) (hh : 0 < hi) (ht : 0 < target) (hs : 0 < s) :
    ((lo < target ∨ (target = lo ∧ lc = true)) ∧ (target < hi ∨ (target = hi ∧ uc = true))) ↔
    ((Real.log (lo/target)/s < 0 ∨ (Real.log (lo/target)/s = 0 ∧ lc = true)) ∧
     (0 < Real.log (hi/target)/s ∨ (Real.log (hi/target)/s = 0 ∧ uc = true))) := by
  rw [Real.log_div hl.ne' ht.ne', Real.log_div hh.ne' ht.ne']
  have hle : (Real.log lo - Real.log target)/s = 0 ↔ target = lo := by
    rw [div_eq_zero_iff, or_iff_left hs.ne',sub_eq_zero]
    constructor
    · intro h
      exact (Real.strictMonoOn_log.injOn (by exact hl) (by exact ht) h).symm
    · intro h
      rw [h]
  have hue : (Real.log hi - Real.log target)/s = 0 ↔ target = hi := by
    rw [div_eq_zero_iff, or_iff_left hs.ne',sub_eq_zero]
    constructor
    · intro h
      exact (Real.strictMonoOn_log.injOn (by exact hh) (by exact ht) h).symm
    · intro h
      rw [h]
  rw [div_lt_iff₀ hs, lt_div_iff₀ hs]
  simp only [zero_mul, sub_neg, sub_pos, hle, hue]
  rw [Real.log_lt_log_iff hl ht, Real.log_lt_log_iff ht hh]

/-- The conservative conjunction used by SAFE. -/
def combineFlags (flags : List (Option Bool)) : Option Bool :=
  if some false ∈ flags then some false else if none ∈ flags then none else some true

theorem combine_true_iff (flags : List (Option Bool)) :
    combineFlags flags = some true ↔ ∀ f ∈ flags, f = some true := by
  unfold combineFlags
  by_cases hf : some false ∈ flags
  · simp [hf]
    exact ⟨some false,hf,by decide⟩
  · simp [hf]
    by_cases hn : none ∈ flags
    · simp [hn]
      exact ⟨none,hn,by decide⟩
    · simp [hn]
      intro f hm
      cases f with
      | none => exact (hn hm).elim
      | some b =>
        cases b
        · exact (hf hm).elim
        · rfl

theorem combine_false_iff (flags : List (Option Bool)) :
    combineFlags flags = some false ↔ some false ∈ flags := by
  unfold combineFlags
  by_cases hf : some false ∈ flags <;> simp [hf]
theorem combine_unknown_iff (flags : List (Option Bool)) :
    combineFlags flags = none ↔ some false ∉ flags ∧ none ∈ flags := by
  unfold combineFlags
  by_cases hf : some false ∈ flags <;> simp [hf]
/-- All metrics with a certified true flag satisfy the threshold. -/
theorem safe_true_sound (v : ℕ → ℝ) (lo hi : ℕ → ℝ) (T : ℝ) (n : ℕ)
    (h : ∀ i < n, lo i ≤ v i ∧ v i ≤ hi i)
    (hs : combineFlags (List.ofFn (fun i : Fin n => compareLE (lo i) (hi i) T)) = some true) :
    ∀ i < n, v i ≤ T := by
  intro i hi'
  have H := (combine_true_iff _).mp hs
  have hm : compareLE (lo i) (hi i) T ∈ List.ofFn (fun j : Fin n => compareLE (lo j) (hi j) T) := by
    rw [List.mem_ofFn]
    exact ⟨⟨i,hi'⟩,rfl⟩
  exact compare_le_true_sound (lo i) (hi i) (v i) T (h i hi').2 (H _ hm)

/-- A false conjunction gives an actual metric above the threshold, if its enclosure is sound. -/
theorem safe_false_sound (v lo hi : ℕ → ℝ) (T : ℝ) (n : ℕ)
    (h : ∀ i < n, lo i ≤ v i ∧ v i ≤ hi i)
    (hs : combineFlags (List.ofFn (fun i : Fin n => compareLE (lo i) (hi i) T)) = some false) :
    ∃ i < n, T < v i := by
  have H := (combine_false_iff _).mp hs
  rw [List.mem_ofFn] at H
  obtain ⟨i,hi'⟩ := H
  exact ⟨i.val,i.isLt,compare_le_false_sound (lo i) (hi i) (v i) T (h i i.isLt).1 hi'⟩

/-- Distinguish the intentionally failing boundary gate from a numeric verdict. -/
def safeGate (boundary : Bool) (flags : List (Option Bool)) : Option Bool :=
  if boundary then some false else combineFlags flags

theorem boundary_gate_false (flags : List (Option Bool)) :
    safeGate true flags = some false := by simp [safeGate]

theorem safe_gate_true_iff (boundary : Bool) (flags : List (Option Bool)) :
    safeGate boundary flags = some true ↔ boundary = false ∧ ∀ f ∈ flags, f = some true := by
  cases boundary <;> simp [safeGate,combine_true_iff]

theorem safe_gate_false_cases (boundary : Bool) (flags : List (Option Bool)) :
    safeGate boundary flags = some false ↔ boundary = true ∨ some false ∈ flags := by
  cases boundary <;> simp [safeGate,combine_false_iff]

theorem safe_gate_unknown_iff (boundary : Bool) (flags : List (Option Bool)) :
    safeGate boundary flags = none ↔ boundary = false ∧ some false ∉ flags ∧ none ∈ flags := by
  cases boundary <;> simp [safeGate,combine_unknown_iff]


#print axioms odds_product_positive
#print axioms weighted_log_product
#print axioms weighted_residual_ratio
#print axioms residual_halfwidth
#print axioms residual_closed_contains
#print axioms residual_strict_contains
#print axioms residual_attainable_contains
#print axioms combine_true_iff
#print axioms combine_false_iff
#print axioms combine_unknown_iff
#print axioms safe_true_sound
#print axioms safe_false_sound
#print axioms boundary_gate_false
#print axioms safe_gate_true_iff
#print axioms safe_gate_false_cases
#print axioms safe_gate_unknown_iff
end EPsiContrastBridge
