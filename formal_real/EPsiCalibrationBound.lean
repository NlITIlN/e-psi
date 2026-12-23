import EPsiNominal
namespace EPsiCalibrationBound

structure Profile where
  below : ℕ
  tied : ℕ
  higher : ℕ
  early : ℕ

def total (p : Profile) : ℕ := p.below+p.tied+p.higher+p.early
def finiteN (p : Profile) : ℕ := p.below+p.tied+p.higher
def above (p : Profile) : ℕ := p.higher+p.early

/-- Full multiset's kth score is finite, and p describes the counts around it. -/
def validRank (p : Profile) (k : ℕ) : Prop :=
  p.below<k ∧ k≤p.below+p.tied

def tieRisk (p : Profile) (k : ℕ) : ℚ :=
  ((p.below:ℚ)+p.tied-k)/p.tied

theorem rank_tied_pos (p : Profile) (k : ℕ) (h : validRank p k) : 0<p.tied := by
  obtain ⟨hl,hu⟩:=h
  omega

theorem rank_finite (p : Profile) (k : ℕ) (h : validRank p k) : k≤finiteN p := by
  unfold finiteN
  exact h.2.trans (Nat.le_add_right _ _)

theorem rank_total_pos (p : Profile) (k : ℕ) (h : validRank p k) : 0<total p := by
  obtain ⟨hl,hu⟩:=h
  unfold total
  omega

theorem tie_risk_range (p : Profile) (k : ℕ) (h : validRank p k) :
    0≤tieRisk p k ∧ tieRisk p k<1 := by
  have ht : 0<(p.tied:ℚ) := by exact_mod_cast rank_tied_pos p k h
  have hL : (p.below:ℚ)<k := by exact_mod_cast h.1
  have hU : (k:ℚ)≤p.below+p.tied := by exact_mod_cast h.2
  exact ⟨div_nonneg (by linarith) ht.le,(div_lt_one ht).mpr (by linarith)⟩

theorem tie_risk_zero_iff (p : Profile) (k : ℕ) (h : validRank p k) :
    tieRisk p k=0 ↔ k=p.below+p.tied := by
  have ht : (p.tied:ℚ)≠0 := by exact_mod_cast (rank_tied_pos p k h).ne'
  unfold tieRisk
  rw [div_eq_zero_iff,or_iff_left ht,sub_eq_zero,eq_comm]
  exact_mod_cast (Iff.rfl : k=p.below+p.tied ↔ k=p.below+p.tied)

/-- Deleting an above-score leaves the kth rank at the same finite anchor. -/
theorem deletion_above_rank (p : Profile) (k : ℕ) (h : validRank p k) :
    validRank {p with higher:=p.higher-1} k := h

theorem deletion_early_rank (p : Profile) (k : ℕ) (h : validRank p k) :
    validRank {p with early:=p.early-1} k := h

/-- If the test score equals the anchor, the same anchor survives iff k is before
the last position of its full tie block. -/
theorem deletion_equal_rank_iff (p : Profile) (k : ℕ) (h : validRank p k) :
    validRank {p with tied:=p.tied-1} k ↔ k<p.below+p.tied := by
  have ht := rank_tied_pos p k h
  unfold validRank at *
  simp only
  constructor
  · intro H; omega
  · intro H; omega

/-- No smaller threshold can occur after deleting a score at or below the anchor:
the number of remaining scores strictly below the full anchor is less than k. -/
theorem deletion_below_no_lower_rank (p : Profile) (k : ℕ) (h : validRank p k) :
    p.below-1<k ∧ p.below<k := by
  exact ⟨lt_of_le_of_lt (Nat.sub_le _ _) h.1,h.1⟩

/-- Tie probability used by the calibration after deleting an equal test score. -/
def equalDeletionGamma (p : Profile) (k : ℕ) : ℚ :=
  ((total p:ℚ)-k-above p)/(1+(p.tied-1:ℕ))

theorem equal_deletion_gamma_exact (p : Profile) (k : ℕ) (h : validRank p k) :
    equalDeletionGamma p k=tieRisk p k := by
  have ht := rank_tied_pos p k h
  have H : 1+(p.tied-1)=p.tied := by omega
  have Hq : (1:ℚ)+((p.tied-1:ℕ):ℚ)=p.tied := by exact_mod_cast H
  unfold equalDeletionGamma tieRisk total above
  push_cast
  rw [Hq]
  congr 1
  ring

/-- Conditional on the fixed multiset and a uniform held-out index, the joint
open-and-adverse numerator is one per above score and gamma per tied score.
At the last tie rank gamma is zero; blocked finite deletions contribute zero. -/
def jointNumerator (p : Profile) (k : ℕ) : ℚ :=
  (above p:ℚ)+(p.tied:ℚ)*(if k<p.below+p.tied then tieRisk p k else 0)

def openNumerator (p : Profile) (k : ℕ) : ℚ :=
  if k<finiteN p then total p else p.early

theorem joint_numerator_exact (p : Profile) (k : ℕ) (h : validRank p k) :
    jointNumerator p k=(total p:ℚ)-k := by
  have ht : (p.tied:ℚ)≠0 := by exact_mod_cast (rank_tied_pos p k h).ne'
  by_cases hk : k<p.below+p.tied
  · unfold jointNumerator tieRisk total above
    rw [ite_eq_left hk]
    push_cast
    field_simp [ht]
    ring
  · have hh : k=p.below+p.tied := by have H:=h.2;omega
    unfold jointNumerator total above
    rw [ite_eq_right hk,hh]
    push_cast
    ring

theorem joint_le_open (p : Profile) (k : ℕ) (h : validRank p k) :
    0≤jointNumerator p k ∧ jointNumerator p k≤openNumerator p k ∧ openNumerator p k≤total p := by
  rw [joint_numerator_exact p k h]
  have H := rank_finite p k h
  unfold openNumerator
  by_cases hk : k<finiteN p
  · rw [ite_eq_left hk]
    have hkN : k≤total p := by unfold total finiteN at *;omega
    have Hq : (k:ℚ)≤total p := by exact_mod_cast hkN
    have Hk : (0:ℚ)≤k := by positivity
    exact ⟨sub_nonneg.mpr Hq,sub_le_self _ Hk,le_refl _⟩
  · rw [ite_eq_right hk]
    have he : k=finiteN p := by omega
    rw [he]
    unfold total finiteN
    push_cast
    have He : (0:ℚ)≤p.early := by positivity
    have Hf : (0:ℚ)≤p.below+p.tied+p.higher := by positivity
    constructor
    · linarith
    · constructor <;> linarith

def jointRisk (p : Profile) (k : ℕ) : ℚ :=
  jointNumerator p k / total p

theorem marginal_budget_exact (p : Profile) (k : ℕ) (h : validRank p k) :
    jointRisk p k=((total p:ℚ)-k)/total p := by
  rw [jointRisk,joint_numerator_exact p k h]

theorem marginal_q_bound (p : Profile) (k : ℕ) (q : ℚ) (h : validRank p k)
    (hr : (total p:ℚ)*(1-q)≤k) : jointRisk p k≤q := by
  have hp : 0<(total p:ℚ) := by exact_mod_cast rank_total_pos p k h
  rw [marginal_budget_exact p k h]
  apply (div_le_iff₀ hp).mpr
  linarith

/-- When exactly k finite scores exist, only early holdouts open, and all
that opens is adverse. The marginal budget is not conditional risk. -/
theorem boundary_conditional_one (p : Profile) (k : ℕ) (h : validRank p k)
    (he : k=finiteN p) (hpos : 0<p.early) :
    jointNumerator p k/openNumerator p k=1 := by
  rw [joint_numerator_exact p k h,openNumerator,he,ite_eq_right (lt_irrefl _)]
  unfold total finiteN
  push_cast
  have hp : (p.early:ℚ)≠0 := by exact_mod_cast hpos.ne'
  field_simp [hp]
  ring


open Finset

/-- Sorted full-multiset index, including early values at the high end. -/
def adverseAt (p : Profile) (k i : ℕ) : ℚ :=
  if i<p.below then 0
  else if i<p.below+p.tied then (if k<p.below+p.tied then tieRisk p k else 0)
  else 1

def openAt (p : Profile) (k i : ℕ) : ℚ :=
  if k<finiteN p then 1 else if finiteN p ≤ i then 1 else 0

theorem adverse_at_range (p : Profile) (k i : ℕ) (h : validRank p k) :
    0≤adverseAt p k i ∧ adverseAt p k i≤1 := by
  unfold adverseAt
  split_ifs <;> try norm_num
  have H := tie_risk_range p k h
  exact ⟨H.1,H.2.le⟩

theorem sorted_joint_sum (p : Profile) (k : ℕ) :
    ∑ i ∈ range (total p),adverseAt p k i=jointNumerator p k := by
  have H : total p=p.below+p.tied+above p := by unfold total above;omega
  rw [H,sum_range_add (adverseAt p k) (p.below+p.tied) (above p),
    sum_range_add (adverseAt p k) p.below p.tied]
  have H1 : ∑ i ∈ range p.below,adverseAt p k i=0 := by
    apply sum_eq_zero
    intro i hi
    simp [adverseAt,mem_range.mp hi]
  have H2 : ∑ i ∈ range p.tied,adverseAt p k (p.below+i) =
      (p.tied:ℚ)*(if k<p.below+p.tied then tieRisk p k else 0) := by
    calc
      _ = ∑ i ∈ range p.tied,(if k<p.below+p.tied then tieRisk p k else 0) := by
        apply sum_congr rfl
        intro i hi
        have hi' := mem_range.mp hi
        simp [adverseAt,show ¬p.below+i<p.below by omega,show p.below+i<p.below+p.tied by omega]
      _ = _ := by simp
  have H3 : ∑ i ∈ range (above p),adverseAt p k (p.below+p.tied+i)=(above p:ℚ) := by
    calc
      _ = ∑ i ∈ range (above p),(1:ℚ) := by
        apply sum_congr rfl
        intro i _
        simp [adverseAt,show ¬p.below+p.tied+i<p.below by omega,show ¬p.below+p.tied+i<p.below+p.tied by omega]
      _ = _ := by simp
  rw [H1,H2,H3]
  unfold jointNumerator
  ring

theorem sorted_open_sum (p : Profile) (k : ℕ) :
    ∑ i ∈ range (total p),openAt p k i=openNumerator p k := by
  by_cases hk : k<finiteN p
  · simp [openAt,openNumerator,hk]
  · have H : total p=finiteN p+p.early := rfl
    rw [H,sum_range_add (openAt p k) (finiteN p) p.early]
    have H1 : ∑ i ∈ range (finiteN p),openAt p k i=0 := by
      apply sum_eq_zero
      intro i hi
      simp [openAt,hk,show ¬ (finiteN p ≤ i) by have H:=mem_range.mp hi;omega]
    have H2 : ∑ i ∈ range p.early,openAt p k (finiteN p+i)=(p.early:ℚ) := by
      calc
        _ = ∑ i ∈ range p.early,(1:ℚ) := by
          apply sum_congr rfl
          intro i _
          simp [openAt,hk]
        _ = _ := by simp
    rw [H1,H2]
    simp [openNumerator,hk]

theorem uniform_index_marginal_bound (p : Profile) (k : ℕ) (q : ℚ) (h : validRank p k)
    (hr : (total p:ℚ)*(1-q)≤k) :
    (∑ i ∈ range (total p),adverseAt p k i)/(total p:ℚ)≤q := by
  rw [sorted_joint_sum,← jointRisk]
  exact marginal_q_bound p k q h hr

theorem blocked_all_removals (f k : ℕ) (h : f<k) : f-1<k ∧ f<k :=
  ⟨lt_of_le_of_lt (Nat.sub_le _ _) h,h⟩

theorem adverse_pointwise_le_open (p : Profile) (k i : ℕ) (h : validRank p k) :
    adverseAt p k i≤openAt p k i := by
  by_cases hk : k<finiteN p
  · simp only [openAt,ite_eq_left hk]
    exact (adverse_at_range p k i h).2
  · have hf := rank_finite p k h
    have hu := h.2
    have he : k=finiteN p := by omega
    have he' : k=p.below+p.tied := by unfold finiteN at he;omega
    have hh : finiteN p=p.below+p.tied := by omega
    simp only [openAt,adverseAt,he',hh,lt_irrefl,ite_false]
    by_cases hI : i<p.below
    · simp [hI,show ¬ (p.below+p.tied ≤ i) by omega]
    · simp only [ite_eq_right hI]
      by_cases hT : i<p.below+p.tied
      · simp [hT,show ¬ (p.below+p.tied ≤ i) by omega]
      · simp [hT,show p.below+p.tied ≤ i by omega]


def marginalRank (N : ℕ) (q : ℚ) : ℕ := Nat.ceil ((N:ℚ)*(1-q))

theorem marginal_rank_pos (N : ℕ) (q : ℚ) (hN : 0<N) (hq : q<1) :
    0<marginalRank N q := by
  apply Nat.ceil_pos.mpr
  exact mul_pos (by exact_mod_cast hN) (sub_pos.mpr hq)

theorem marginal_rank_le_total (N : ℕ) (q : ℚ) (hq : 0≤q) :
    marginalRank N q≤N := by
  apply Nat.ceil_le.mpr
  have H := mul_nonneg (show (0:ℚ)≤N by positivity) hq
  nlinarith

theorem ceil_marginal_bound (p : Profile) (q : ℚ)
    (h : validRank p (marginalRank (total p) q)) :
    (∑ i ∈ range (total p),adverseAt p (marginalRank (total p) q) i)/(total p:ℚ)≤q :=
  uniform_index_marginal_bound _ _ _ h (Nat.le_ceil _)

def adverseAtUnsmoothed (p : Profile) (i : ℕ) : ℚ :=
  if i<p.below+p.tied then 0 else 1

theorem unsmoothed_le_smoothed (p : Profile) (k i : ℕ) (h : validRank p k) :
    adverseAtUnsmoothed p i≤adverseAt p k i := by
  unfold adverseAtUnsmoothed
  by_cases hi : i<p.below+p.tied
  · rw [ite_eq_left hi]; exact (adverse_at_range p k i h).1
  · rw [ite_eq_right hi]
    have hb : ¬ i<p.below := by omega
    simp [adverseAt,hi,hb]

theorem ceil_unsmoothed_bound (p : Profile) (q : ℚ)
    (h : validRank p (marginalRank (total p) q)) :
    (∑ i ∈ range (total p),adverseAtUnsmoothed p i)/(total p:ℚ)≤q := by
  have H : ∑ i ∈ range (total p),adverseAtUnsmoothed p i ≤
      ∑ i ∈ range (total p),adverseAt p (marginalRank (total p) q) i :=
    sum_le_sum (fun i _=>unsmoothed_le_smoothed _ _ i h)
  exact (div_le_div_of_nonneg_right H (by positivity)).trans (ceil_marginal_bound p q h)

#print axioms marginal_rank_pos
#print axioms marginal_rank_le_total
#print axioms ceil_marginal_bound
#print axioms unsmoothed_le_smoothed
#print axioms ceil_unsmoothed_bound
#print axioms adverse_at_range
#print axioms sorted_joint_sum
#print axioms sorted_open_sum
#print axioms uniform_index_marginal_bound
#print axioms blocked_all_removals
#print axioms adverse_pointwise_le_open
#print axioms rank_tied_pos
#print axioms rank_finite
#print axioms rank_total_pos
#print axioms tie_risk_range
#print axioms tie_risk_zero_iff
#print axioms deletion_above_rank
#print axioms deletion_early_rank
#print axioms deletion_equal_rank_iff
#print axioms deletion_below_no_lower_rank
#print axioms equal_deletion_gamma_exact
#print axioms joint_numerator_exact
#print axioms joint_le_open
#print axioms marginal_budget_exact
#print axioms marginal_q_bound
#print axioms boundary_conditional_one
end EPsiCalibrationBound
