import EPsiContrastBridge
namespace EPsiScaleBridge
open EPsiContrastBridge

def commonScale : List ℚ → ℕ
  | [] => 1
  | q :: qs => Nat.lcm q.den (commonScale qs)

theorem scale_pos (qs : List ℚ) : 0 < commonScale qs := by
  induction qs with
  | nil => decide
  | cons q qs ih => exact Nat.lcm_pos q.den_pos ih

theorem scale_dvd_iff (qs : List ℚ) (s : ℕ) :
    commonScale qs ∣ s ↔ ∀ q ∈ qs, q.den ∣ s := by
  induction qs with
  | nil => simp [commonScale]
  | cons q qs ih =>
    simp [commonScale, Nat.lcm_dvd_iff, ih, List.mem_cons]

theorem den_dvd_scale (qs : List ℚ) (q : ℚ) (h : q ∈ qs) :
    q.den ∣ commonScale qs :=
  (scale_dvd_iff qs _).mp (dvd_refl _) q h

theorem scale_minimal (qs : List ℚ) (s : ℕ) (hs : 0 < s)
    (h : ∀ q ∈ qs, q.den ∣ s) : commonScale qs ≤ s :=
  Nat.le_of_dvd hs ((scale_dvd_iff qs s).mpr h)

def scaledExponent (s : ℕ) (q : ℚ) : ℤ :=
  q.num * (s / q.den : ℕ)

theorem exponent_exact (s : ℕ) (q : ℚ) (h : q.den ∣ s) :
    (scaledExponent s q : ℝ) = (s : ℝ) * (q : ℝ) := by
  have hd : (q.den : ℝ) ≠ 0 := by exact_mod_cast q.den_nz
  have hx : ((s/q.den : ℕ) : ℝ) * (q.den : ℝ) = (s : ℝ) := by
    exact_mod_cast Nat.div_mul_cancel h
  have hquot := (eq_div_iff hd).2 hx
  unfold scaledExponent
  rw [Int.cast_mul, Int.cast_natCast, Rat.cast_def, hquot]
  ring

theorem scale_exponent_exact (qs : List ℚ) (q : ℚ) (h : q ∈ qs) :
    (scaledExponent (commonScale qs) q : ℝ) = (commonScale qs : ℝ)* (q : ℝ) :=
  exponent_exact _ _ (den_dvd_scale qs q h)

theorem scale_filter_zero (qs : List ℚ) :
    commonScale (qs.filter (fun q => q ≠ 0)) = commonScale qs := by
  apply Nat.dvd_antisymm
  · apply (scale_dvd_iff _ _).mpr
    intro q hq
    exact den_dvd_scale qs q (List.mem_filter.mp hq).1
  · apply (scale_dvd_iff _ _).mpr
    intro q hq
    by_cases h : q = 0
    · simp [h]
    · apply den_dvd_scale
      simp [hq,h]

noncomputable def makeTerm (s : ℕ) (v : ℝ × ℚ) : Term :=
  ⟨v.1, (v.2 : ℝ), scaledExponent s v.2⟩

noncomputable def liftTerms (s : ℕ) (xs : List (ℝ × ℚ)) : List Term :=
  xs.map (makeTerm s)

def bothScale (xs ys : List (ℝ × ℚ)) : ℕ :=
  commonScale ((xs ++ ys).map Prod.snd)

theorem both_scale_pos (xs ys : List (ℝ × ℚ)) : 0 < bothScale xs ys :=
  scale_pos _

theorem lift_terms_valid (xs : List (ℝ × ℚ)) (s : ℕ)
    (hx : ∀ v ∈ xs, v.2.den ∣ s ∧ 0 < v.1) :
    ∀ q ∈ liftTerms s xs, 0 < q.base ∧ (q.exponent : ℝ) = (s : ℝ) * q.weight := by
  intro q hq
  obtain ⟨v,hv,rfl⟩ := List.mem_map.mp hq
  exact ⟨(hx v hv).2, exponent_exact s v.2 (hx v hv).1⟩

theorem both_scale_valid (xs ys : List (ℝ × ℚ))
    (h : ∀ v ∈ xs ++ ys, 0 < v.1) :
    (∀ q ∈ liftTerms (bothScale xs ys) xs, 0 < q.base ∧ (q.exponent : ℝ) = (bothScale xs ys : ℝ)*q.weight) ∧
    (∀ q ∈ liftTerms (bothScale xs ys) ys, 0 < q.base ∧ (q.exponent : ℝ) = (bothScale xs ys : ℝ)*q.weight) := by
  have H (v : ℝ × ℚ) (hv : v ∈ xs ++ ys) : v.2.den ∣ bothScale xs ys ∧ 0 < v.1 :=
    ⟨den_dvd_scale _ _ (List.mem_map.mpr ⟨v,hv,rfl⟩), h v hv⟩
  exact ⟨lift_terms_valid xs _ (fun v hv => H v (List.mem_append.mpr (Or.inl hv))),
    lift_terms_valid ys _ (fun v hv => H v (List.mem_append.mpr (Or.inr hv)))⟩

theorem constructed_residual (xs ys : List (ℝ × ℚ))
    (h : ∀ v ∈ xs ++ ys, 0 < v.1) :
    let s := bothScale xs ys
    Real.log (oddsProduct (liftTerms s xs) / oddsProduct (liftTerms s ys)) / s =
      weightedLog (liftTerms s xs) - weightedLog (liftTerms s ys) := by
  exact weighted_residual_ratio _ _ _ (by exact_mod_cast both_scale_pos xs ys)
    (both_scale_valid xs ys h).1 (both_scale_valid xs ys h).2


theorem exponent_rat_exact (s : ℕ) (q : ℚ) (h : q.den ∣ s) :
    (scaledExponent s q : ℚ) = (s : ℚ) * q := by
  exact_mod_cast exponent_exact s q h

theorem lift_weighted_log (s : ℕ) (xs : List (ℝ × ℚ)) :
    weightedLog (liftTerms s xs) = (xs.map (fun v => (v.2 : ℝ)*Real.log v.1)).sum := by
  induction xs with
  | nil => rfl
  | cons v xs ih =>
    change (v.2 : ℝ)*Real.log v.1 + weightedLog (liftTerms s xs) =
      (v.2 : ℝ)*Real.log v.1 + (xs.map (fun v => (v.2 : ℝ)*Real.log v.1)).sum
    rw [ih]

theorem constructed_raw_residual (xs ys : List (ℝ × ℚ))
    (h : ∀ v ∈ xs ++ ys, 0 < v.1) :
    let s := bothScale xs ys
    Real.log (oddsProduct (liftTerms s xs) / oddsProduct (liftTerms s ys)) / s =
      (xs.map (fun v => (v.2 : ℝ)*Real.log v.1)).sum -
      (ys.map (fun v => (v.2 : ℝ)*Real.log v.1)).sum := by
  dsimp only
  rw [constructed_residual xs ys h, lift_weighted_log, lift_weighted_log]

#print axioms exponent_rat_exact
#print axioms lift_weighted_log
#print axioms constructed_raw_residual
#print axioms scale_pos
#print axioms scale_dvd_iff
#print axioms den_dvd_scale
#print axioms scale_minimal
#print axioms exponent_exact
#print axioms scale_exponent_exact
#print axioms scale_filter_zero
#print axioms both_scale_pos
#print axioms lift_terms_valid
#print axioms both_scale_valid
#print axioms constructed_residual
end EPsiScaleBridge
