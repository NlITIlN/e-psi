import EPsiRangeBridge
open Finset
namespace EPsiTailCoverage

noncomputable def lowerTail (w : ℕ → ℝ) (k : ℕ) : ℝ :=
  ∑ i ∈ range (k+1), w i
noncomputable def upperTail (w : ℕ → ℝ) (n k : ℕ) : ℝ :=
  ∑ i ∈ (range (n+1)).filter (fun i => k ≤ i), w i

noncomputable def lowerBad (w : ℕ → ℝ) (n : ℕ) (α : ℝ) : Finset ℕ :=
  (range (n+1)).filter (fun k=>lowerTail w k<α)
noncomputable def upperBad (w : ℕ → ℝ) (n : ℕ) (α : ℝ) : Finset ℕ :=
  (range (n+1)).filter (fun k=>upperTail w n k<α)

theorem lower_bad_bound (w : ℕ → ℝ) (n : ℕ) (α : ℝ)
    (hw : ∀ i≤n, 0≤w i) (ha : 0≤α) :
    ∑ i ∈ lowerBad w n α, w i ≤ α := by
  by_cases h : (lowerBad w n α).Nonempty
  · let k := (lowerBad w n α).max' h
    have hk : k ∈ lowerBad w n α := max'_mem _ _
    have hkn := (mem_filter.mp hk).1
    have hkt := (mem_filter.mp hk).2
    have hs : lowerBad w n α ⊆ range (k+1) := by
      intro i hi
      have H := le_max' _ _ hi
      exact mem_range.mpr (Nat.lt_succ_of_le H)
    have hsum : ∑ i ∈ lowerBad w n α, w i ≤ lowerTail w k :=
      sum_le_sum_of_subset_of_nonneg hs (fun i hi _=> hw i (by have H := mem_range.mp hi; have K:=mem_range.mp hkn; omega))
    exact hsum.trans hkt.le
  · rw [not_nonempty_iff_eq_empty.mp h,sum_empty]
    exact ha

theorem upper_bad_bound (w : ℕ → ℝ) (n : ℕ) (α : ℝ)
    (hw : ∀ i≤n, 0≤w i) (ha : 0≤α) :
    ∑ i ∈ upperBad w n α, w i ≤ α := by
  by_cases h : (upperBad w n α).Nonempty
  · let k := (upperBad w n α).min' h
    have hk : k ∈ upperBad w n α := min'_mem _ _
    have hkt := (mem_filter.mp hk).2
    have hs : upperBad w n α ⊆ (range (n+1)).filter (fun i => k ≤ i) := by
      intro i hi
      exact mem_filter.mpr ⟨(mem_filter.mp hi).1,min'_le _ _ hi⟩
    have hsum : ∑ i ∈ upperBad w n α, w i ≤ upperTail w n k :=
      sum_le_sum_of_subset_of_nonneg hs (fun i hi _=> hw i (by have H := mem_range.mp (mem_filter.mp hi).1; omega))
    exact hsum.trans hkt.le
  · rw [not_nonempty_iff_eq_empty.mp h,sum_empty]
    exact ha

noncomputable def accepted (w : ℕ → ℝ) (n : ℕ) (α β : ℝ) : Finset ℕ :=
  range (n+1) \ (lowerBad w n α ∪ upperBad w n β)

theorem two_tail_rejected (w : ℕ → ℝ) (n : ℕ) (α β : ℝ)
    (hw : ∀ i≤n,0≤w i) (ha : 0≤α) (hb : 0≤β) :
    ∑ i ∈ lowerBad w n α ∪ upperBad w n β,w i ≤ α+β := by
  have H := sum_union_inter (s₁:=lowerBad w n α) (s₂:=upperBad w n β) (f:=w)
  have HI : 0≤∑ i ∈ lowerBad w n α ∩ upperBad w n β,w i := by
    apply sum_nonneg
    intro i hi
    have hh := (mem_inter.mp hi).1
    have hr := mem_range.mp (mem_filter.mp hh).1
    exact hw i (by omega)
  linarith [lower_bad_bound w n α hw ha,upper_bad_bound w n β hw hb]

theorem accepted_coverage (w : ℕ → ℝ) (n : ℕ) (α β : ℝ)
    (hw : ∀ i≤n,0≤w i) (ht : ∑ i ∈ range (n+1),w i=1)
    (ha : 0≤α) (hb : 0≤β) :
    1-α-β ≤ ∑ i ∈ accepted w n α β,w i := by
  have hs : lowerBad w n α ∪ upperBad w n β ⊆ range (n+1) := by
    intro i hi
    rcases mem_union.mp hi with h|h <;> exact (mem_filter.mp h).1
  have H := sum_sdiff (f:=w) hs
  rw [ht] at H
  change (∑ i ∈ accepted w n α β,w i)+(∑ i ∈ lowerBad w n α ∪ upperBad w n β,w i)=1 at H
  linarith [two_tail_rejected w n α β hw ha hb]

noncomputable def binMass (n : ℕ) (p : ℝ) (k : ℕ) : ℝ :=
  (n.choose k : ℝ)*p^k*(1-p)^(n-k)

theorem bin_mass_nonnegative (n : ℕ) (p : ℝ) (hp : 0≤p) (hp1 : p≤1) (k : ℕ) :
    0≤binMass n p k := by
  unfold binMass
  positivity

theorem bin_mass_normalized (n : ℕ) (p : ℝ) : ∑ i ∈ range (n+1), binMass n p i=1 := by
  have H := add_pow p (1-p) n
  rw [show p+(1-p)=1 by ring,one_pow] at H
  rw [H]
  apply sum_congr rfl
  intro i _
  unfold binMass
  ring

theorem binomial_tail_coverage (n : ℕ) (p α β : ℝ)
    (hp : 0≤p) (hp1 : p≤1) (ha : 0≤α) (hb : 0≤β) :
    1-α-β ≤ ∑ i ∈ accepted (binMass n p) n α β, binMass n p i :=
  accepted_coverage _ _ _ _ (fun i _=>bin_mass_nonnegative n p hp hp1 i) (bin_mass_normalized n p) ha hb


theorem accepted_iff (w : ℕ → ℝ) (n k : ℕ) (α β : ℝ) :
    k ∈ accepted w n α β ↔ k≤n ∧ α≤lowerTail w k ∧ β≤upperTail w n k := by
  simp only [accepted,lowerBad,upperBad,mem_sdiff,mem_union,mem_filter,mem_range,
    Nat.lt_succ_iff,not_or,not_and,not_lt]
  constructor
  · rintro ⟨hk,h1,h2⟩; exact ⟨hk,h1 hk,h2 hk⟩
  · rintro ⟨hk,h1,h2⟩; exact ⟨hk,fun _=>h1,fun _=>h2⟩

theorem lower_one_tail_coverage (w : ℕ → ℝ) (n : ℕ) (α : ℝ)
    (hw : ∀ i≤n,0≤w i) (ht : ∑ i ∈ range (n+1),w i=1) (ha : 0≤α) :
    1-α ≤ ∑ i ∈ range (n+1) \ lowerBad w n α,w i := by
  have H := sum_sdiff (f:=w) (filter_subset (fun k=>lowerTail w k<α) (range (n+1)))
  change (∑ i ∈ range (n+1) \ lowerBad w n α,w i)+(∑ i ∈ lowerBad w n α,w i)=_ at H
  rw [ht] at H
  linarith [lower_bad_bound w n α hw ha]

theorem upper_one_tail_coverage (w : ℕ → ℝ) (n : ℕ) (β : ℝ)
    (hw : ∀ i≤n,0≤w i) (ht : ∑ i ∈ range (n+1),w i=1) (hb : 0≤β) :
    1-β ≤ ∑ i ∈ range (n+1) \ upperBad w n β,w i := by
  have H := sum_sdiff (f:=w) (filter_subset (fun k=>upperTail w n k<β) (range (n+1)))
  change (∑ i ∈ range (n+1) \ upperBad w n β,w i)+(∑ i ∈ upperBad w n β,w i)=_ at H
  rw [ht] at H
  linarith [upper_bad_bound w n β hw hb]

theorem lower_full (n : ℕ) (p : ℝ) : lowerTail (binMass n p) n=1 :=
  bin_mass_normalized n p

theorem upper_full (n : ℕ) (p : ℝ) : upperTail (binMass n p) n 0=1 := by
  simp [upperTail,bin_mass_normalized]

/-- Difference between closed confidence set membership and inclusive bound comparison. -/
theorem equal_tails_accepted (w : ℕ → ℝ) (n k : ℕ) (α β : ℝ)
    (hk : k≤n) (h1 : lowerTail w k=α) (h2 : β≤upperTail w n k) :
    k ∈ accepted w n α β :=
  (accepted_iff _ _ _ _ _).mpr ⟨hk,h1.ge,h2⟩


theorem bin_mass_outside (n k : ℕ) (p : ℝ) (h : n<k) : binMass n p k=0 := by
  simp [binMass,Nat.choose_eq_zero_of_lt h]

theorem bin_mass_zero (n : ℕ) (p : ℝ) : binMass n p 0=(1-p)^n := by
  simp [binMass]

theorem bin_mass_succ_zero (n : ℕ) (p : ℝ) :
    binMass (n+1) p 0=(1-p)*binMass n p 0 := by
  rw [bin_mass_zero,bin_mass_zero,pow_succ]
  ring

theorem bin_mass_succ (n k : ℕ) (p : ℝ) :
    binMass (n+1) p (k+1)=(1-p)*binMass n p (k+1)+p*binMass n p k := by
  unfold binMass
  rw [Nat.choose_succ_succ,Nat.cast_add,Nat.succ_sub_succ_eq_sub,pow_succ p k]
  by_cases h : k<n
  · have H : n-k=(n-(k+1))+1 := by omega
    rw [H,pow_succ (1-p)]
    ring
  · have h0 : n<k+1 := by omega
    rw [Nat.choose_eq_zero_of_lt h0]
    simp
    ring

theorem lower_tail_zero (n : ℕ) (p : ℝ) :
    lowerTail (binMass (n+1) p) 0=(1-p)*lowerTail (binMass n p) 0 := by
  simp [lowerTail,bin_mass_succ_zero]

theorem lower_tail_succ (n k : ℕ) (p : ℝ) :
    lowerTail (binMass (n+1) p) (k+1)=
      (1-p)*lowerTail (binMass n p) (k+1)+p*lowerTail (binMass n p) k := by
  unfold lowerTail
  rw [sum_range_succ' (binMass (n+1) p) (k+1),sum_range_succ' (binMass n p) (k+1)]
  simp_rw [bin_mass_succ]
  rw [sum_add_distrib,← mul_sum,← mul_sum,bin_mass_succ_zero]
  ring

theorem lower_tail_full_above (n k : ℕ) (p : ℝ) (h : n≤k) :
    lowerTail (binMass n p) k=1 := by
  unfold lowerTail
  rw [← bin_mass_normalized n p]
  symm
  apply sum_subset
  · intro i hi
    have H := mem_range.mp hi
    exact mem_range.mpr (by omega)
  · intro i hi hn
    apply bin_mass_outside
    have H := mem_range.mp hi
    by_contra hc
    exact hn (mem_range.mpr (by omega))

noncomputable def lowerRec : ℕ → ℕ → ℝ → ℝ
  | 0,_,_=>1
  | n+1,0,p=>(1-p)*lowerRec n 0 p
  | n+1,k+1,p=>(1-p)*lowerRec n (k+1) p+p*lowerRec n k p

theorem lower_rec_exact (n k : ℕ) (p : ℝ) : lowerRec n k p=lowerTail (binMass n p) k := by
  induction n generalizing k with
  | zero => exact (lower_tail_full_above 0 k p (by omega)).symm
  | succ n ih =>
    cases k with
    | zero => rw [lowerRec,ih,lower_tail_zero]
    | succ k => rw [lowerRec,ih,ih,lower_tail_succ]

theorem lower_tail_count_mono (n k l : ℕ) (p : ℝ) (hp : 0≤p) (hp1 : p≤1) (h : k≤l) :
    lowerTail (binMass n p) k ≤ lowerTail (binMass n p) l := by
  apply sum_le_sum_of_subset_of_nonneg
  · intro i hi; exact mem_range.mpr (by have H:=mem_range.mp hi; omega)
  · intro i _ _; exact bin_mass_nonnegative n p hp hp1 i

theorem lower_tail_antitone (n k : ℕ) (p q : ℝ) (hp : 0≤p) (hq : q≤1) (h : p≤q) :
    lowerTail (binMass n q) k≤lowerTail (binMass n p) k := by
  induction n generalizing k with
  | zero => rw [lower_tail_full_above 0 k q (by omega),lower_tail_full_above 0 k p (by omega)]
  | succ n ih =>
    cases k with
    | zero =>
      rw [lower_tail_zero,lower_tail_zero]
      have hnon : 0≤lowerTail (binMass n p) 0 := sum_nonneg (fun i _=>bin_mass_nonnegative n p hp (h.trans hq) i)
      exact le_trans (mul_le_mul_of_nonneg_left (ih 0) (by linarith)) (mul_le_mul_of_nonneg_right (by linarith) hnon)
    | succ k =>
      rw [lower_tail_succ,lower_tail_succ]
      have H1 := mul_le_mul_of_nonneg_left (ih (k+1)) (show 0≤1-q by linarith)
      have H2 := mul_le_mul_of_nonneg_left (ih k) (show 0≤q by linarith)
      have HC := lower_tail_count_mono n k (k+1) p hp (h.trans hq) (by omega)
      have HX := mul_nonneg (sub_nonneg.mpr h) (sub_nonneg.mpr HC)
      nlinarith


theorem bin_mass_reflect (n k : ℕ) (p : ℝ) (hk : k≤n) :
    binMass n p k=binMass n (1-p) (n-k) := by
  unfold binMass
  rw [Nat.choose_symm hk,Nat.sub_sub_self hk,show 1-(1-p)=p by ring]
  ring

theorem upper_tail_reflection (n k : ℕ) (p : ℝ) (hk : k≤n) :
    upperTail (binMass n p) n k=lowerTail (binMass n (1-p)) (n-k) := by
  unfold upperTail lowerTail
  apply sum_bij (fun i _=>n-i)
  · intro i hi
    have H := mem_filter.mp hi
    have Hn := mem_range.mp H.1
    exact mem_range.mpr (by omega)
  · intro i hi j hj h
    have Hi := mem_range.mp (mem_filter.mp hi).1
    have Hj := mem_range.mp (mem_filter.mp hj).1
    omega
  · intro i hi
    have H := mem_range.mp hi
    refine ⟨n-i,mem_filter.mpr ⟨mem_range.mpr (by omega),by omega⟩,by omega⟩
  · intro i hi
    have H := mem_range.mp (mem_filter.mp hi).1
    exact bin_mass_reflect n i p (by omega)

theorem upper_tail_mono (n k : ℕ) (p q : ℝ) (hk : k≤n)
    (hp : 0≤p) (hq : q≤1) (h : p≤q) :
    upperTail (binMass n p) n k ≤ upperTail (binMass n q) n k := by
  rw [upper_tail_reflection n k p hk,upper_tail_reflection n k q hk]
  exact lower_tail_antitone n (n-k) (1-q) (1-p) (by linarith) (by linarith) (by linarith)

/-- Tail-inverted CP set has no gap between two accepted parameter values. -/
theorem parameter_between_accepted (n k : ℕ) (p q r α β : ℝ)
    (hp : 0≤p) (hr : r≤1) (hpq : p≤q) (hqr : q≤r)
    (h1 : k ∈ accepted (binMass n p) n α β)
    (h2 : k ∈ accepted (binMass n r) n α β) :
    k ∈ accepted (binMass n q) n α β := by
  obtain ⟨hk,_,hu⟩ := (accepted_iff _ _ _ _ _).mp h1
  obtain ⟨_,hl,_⟩ := (accepted_iff _ _ _ _ _).mp h2
  exact (accepted_iff _ _ _ _ _).mpr ⟨hk,hl.trans (lower_tail_antitone n k q r (hp.trans hpq) hr hqr),
    hu.trans (upper_tail_mono n k p q hk hp (hqr.trans hr) hpq)⟩

def ratLowerRec : ℕ → ℕ → ℚ → ℚ
  | 0,_,_=>1
  | n+1,0,p=>(1-p)*ratLowerRec n 0 p
  | n+1,k+1,p=>(1-p)*ratLowerRec n (k+1) p+p*ratLowerRec n k p

theorem rational_tail_cast (n k : ℕ) (p : ℚ) :
    (ratLowerRec n k p : ℝ)=lowerRec n k (p:ℝ) := by
  induction n generalizing k with
  | zero => simp [ratLowerRec,lowerRec]
  | succ n ih =>
    cases k <;> simp [ratLowerRec,lowerRec,ih]

theorem rational_tail_exact (n k : ℕ) (p : ℚ) :
    (ratLowerRec n k p : ℝ)=lowerTail (binMass n (p:ℝ)) k := by
  rw [rational_tail_cast,lower_rec_exact]


theorem bin_mass_positive (n k : ℕ) (p : ℝ) (hk : k≤n) (hp : 0<p) (hp1 : p<1) :
    0<binMass n p k := by
  unfold binMass
  have hc : 0<(n.choose k : ℝ) := by exact_mod_cast Nat.choose_pos hk
  exact mul_pos (mul_pos hc (pow_pos hp _)) (pow_pos (sub_pos.mpr hp1) _)

theorem lower_tail_strict_antitone (n k : ℕ) (p q : ℝ)
    (hk : k<n) (hp : 0<p) (hq : q≤1) (h : p<q) :
    lowerTail (binMass n q) k<lowerTail (binMass n p) k := by
  cases n with
  | zero => omega
  | succ n =>
    cases k with
    | zero =>
      rw [lower_tail_zero,lower_tail_zero]
      have hnon : 0<lowerTail (binMass n p) 0 := by
        simpa [lowerTail,bin_mass_zero] using pow_pos (show 0<1-p by linarith) n
      have H1 := mul_le_mul_of_nonneg_left (lower_tail_antitone n 0 p q hp.le hq h.le) (show 0≤1-q by linarith)
      have H2 := mul_pos (sub_pos.mpr h) hnon
      nlinarith
    | succ k =>
      rw [lower_tail_succ,lower_tail_succ]
      have H1 := mul_le_mul_of_nonneg_left (lower_tail_antitone n (k+1) p q hp.le hq h.le) (show 0≤1-q by linarith)
      have H2 := mul_le_mul_of_nonneg_left (lower_tail_antitone n k p q hp.le hq h.le) (show 0≤q by linarith)
      have H3 : lowerTail (binMass n p) k < lowerTail (binMass n p) (k+1) := by
        unfold lowerTail
        rw [sum_range_succ (binMass n p) (k+1)]
        have hm := bin_mass_positive n (k+1) p (by omega) hp (by linarith)
        linarith
      have HX := mul_pos (sub_pos.mpr h) (sub_pos.mpr H3)
      nlinarith

theorem lower_rec_zero_prob (n k : ℕ) : lowerRec n k 0=1 := by
  induction n generalizing k with
  | zero => rfl
  | succ n ih => cases k <;> simp [lowerRec,ih]

theorem lower_rec_one_prob (n k : ℕ) (hk : k<n) : lowerRec n k 1=0 := by
  induction n generalizing k with
  | zero => omega
  | succ n ih =>
    cases k with
    | zero => simp [lowerRec]
    | succ k => simp [lowerRec,ih k (by omega)]

theorem lower_rec_continuous (n k : ℕ) : Continuous (lowerRec n k) := by
  induction n generalizing k with
  | zero => exact continuous_const
  | succ n ih =>
    cases k with
    | zero =>
      change Continuous (fun p : ℝ => (1-p)*lowerRec n 0 p)
      exact (continuous_const.sub continuous_id).mul (ih 0)
    | succ k =>
      change Continuous (fun p : ℝ => (1-p)*lowerRec n (k+1) p+p*lowerRec n k p)
      exact ((continuous_const.sub continuous_id).mul (ih _)).add (continuous_id.mul (ih _))

theorem lower_tail_continuous (n k : ℕ) : Continuous (fun p=>lowerTail (binMass n p) k) := by
  simpa only [← lower_rec_exact] using lower_rec_continuous n k

theorem lower_tail_root (n k : ℕ) (α : ℝ) (hk : k<n) (ha : 0<α) (ha1 : α<1) :
    ∃! p : ℝ, (0<p ∧ p<1) ∧ lowerTail (binMass n p) k=α := by
  let f := fun p : ℝ=>lowerTail (binMass n p) k
  have h0 : f 0=1 := by simp [f,← lower_rec_exact,lower_rec_zero_prob]
  have h1 : f 1=0 := by simp [f,← lower_rec_exact,lower_rec_one_prob _ _ hk]
  have H := intermediate_value_Icc' (a:=0) (b:=1) (by norm_num : (0:ℝ)≤1) (lower_tail_continuous n k).continuousOn
  have hα : α ∈ Set.Icc (f 1) (f 0) := by rw [h1,h0]; exact ⟨ha.le,ha1.le⟩
  obtain ⟨p,hp,hpEq⟩ := H hα
  change f p=α at hpEq
  have hp0 : 0<p := by
    rcases lt_or_eq_of_le hp.1 with h|h
    · exact h
    · have hp0 : p=0 := h.symm
      rw [hp0,h0] at hpEq; linarith
  have hp1 : p<1 := by
    rcases lt_or_eq_of_le hp.2 with h|h
    · exact h
    · rw [h,h1] at hpEq; linarith
  refine ⟨p,⟨⟨hp0,hp1⟩,hpEq⟩,?_⟩
  intro q hq
  rcases lt_trichotomy q p with h|h|h
  · have hh := lower_tail_strict_antitone n k q p hk hq.1.1 hp1.le h
    have hqEq : f q=α := hq.2
    change f p < f q at hh
    rw [hqEq,hpEq] at hh
    exact (lt_irrefl _ hh).elim
  · exact h
  · have hh := lower_tail_strict_antitone n k p q hk hp0 hq.1.2.le h
    have hqEq : f q=α := hq.2
    change f q < f p at hh
    rw [hqEq,hpEq] at hh
    exact (lt_irrefl _ hh).elim


theorem upper_tail_root (n k : ℕ) (α : ℝ) (hk0 : 0<k) (hk : k≤n) (ha : 0<α) (ha1 : α<1) :
    ∃! p : ℝ, (0<p ∧ p<1) ∧ upperTail (binMass n p) n k=α := by
  obtain ⟨q,hq,huniq⟩ := lower_tail_root n (n-k) α (by omega) ha ha1
  refine ⟨1-q,⟨⟨by linarith [hq.1.2],by linarith [hq.1.1]⟩,?_⟩,?_⟩
  · rw [upper_tail_reflection _ _ _ hk,show 1-(1-q)=q by ring,hq.2]
  · intro p hp
    have H : (0<1-p ∧ 1-p<1) ∧ lowerTail (binMass n (1-p)) (n-k)=α :=
      ⟨⟨by linarith [hp.1.2],by linarith [hp.1.1]⟩,by rw [← upper_tail_reflection _ _ _ hk,hp.2]⟩
    have hs := huniq (1-p) H
    linarith

theorem upper_bound_gate_equiv (n k : ℕ) (root cap α : ℝ)
    (hk : k<n) (hr : 0<root) (hr1 : root<1) (hc : 0≤cap) (hc1 : cap≤1)
    (ha1 : α<1) (he : lowerTail (binMass n root) k=α) :
    root≤cap ↔ lowerTail (binMass n cap) k≤α := by
  constructor
  · intro h
    exact (lower_tail_antitone n k root cap hr.le hc1 h).trans he.le
  · intro h
    by_contra hn
    have hlt : cap<root := lt_of_not_ge hn
    rcases lt_or_eq_of_le hc with hp|hp
    · have H := lower_tail_strict_antitone n k cap root hk hp hr1.le hlt
      rw [he] at H
      exact (not_lt_of_ge h H)
    · rw [← hp,← lower_rec_exact,lower_rec_zero_prob] at h
      exact not_le_of_gt ha1 h

theorem lower_bound_gate_equiv (n k : ℕ) (root floor α : ℝ)
    (hk0 : 0<k) (hk : k≤n) (hr : 0<root) (hr1 : root<1) (hc : 0≤floor) (hc1 : floor≤1)
    (ha1 : α<1) (he : upperTail (binMass n root) n k=α) :
    floor≤root ↔ upperTail (binMass n floor) n k≤α := by
  have H := upper_bound_gate_equiv n (n-k) (1-root) (1-floor) α (by omega)
    (by linarith) (by linarith) (by linarith) (by linarith) ha1
    (by rw [← upper_tail_reflection _ _ _ hk,he])
  rw [← upper_tail_reflection _ _ _ hk] at H
  exact ⟨fun h=>H.mp (by linarith),fun h=>by have HH:=H.mpr h;linarith⟩


theorem closed_upper_membership (n k : ℕ) (root p α : ℝ)
    (hk : k<n) (hr : 0<root) (hp : 0≤p) (hp1 : p≤1)
    (hr1 : root<1) (he : lowerTail (binMass n root) k=α) :
    α≤lowerTail (binMass n p) k ↔ p≤root := by
  constructor
  · intro h
    by_contra hn
    have H := lower_tail_strict_antitone n k root p hk hr hp1 (lt_of_not_ge hn)
    rw [he] at H
    exact (not_lt_of_ge h H)
  · intro h
    exact he.ge.trans (lower_tail_antitone n k p root hp hr1.le h)

theorem closed_lower_membership (n k : ℕ) (root p β : ℝ)
    (hk0 : 0<k) (hk : k≤n) (hr : 0<root) (hp : 0≤p) (hp1 : p≤1)
    (hr1 : root<1) (he : upperTail (binMass n root) n k=β) :
    β≤upperTail (binMass n p) n k ↔ root≤p := by
  have H := closed_upper_membership n (n-k) (1-root) (1-p) β (by omega)
    (by linarith) (by linarith) (by linarith) (by linarith)
    (by rw [← upper_tail_reflection _ _ _ hk,he])
  rw [← upper_tail_reflection _ _ _ hk] at H
  exact ⟨fun h=>by have HH:=H.mp h;linarith,fun h=>H.mpr (by linarith)⟩

theorem closed_interval_membership (n k : ℕ) (lo hi p α β : ℝ)
    (hk0 : 0<k) (hk : k<n) (hlo : 0<lo) (hhi : 0<hi) (hlo1 : lo<1) (hhi1 : hi<1)
    (hp : 0≤p) (hp1 : p≤1)
    (hL : upperTail (binMass n lo) n k=β) (hU : lowerTail (binMass n hi) k=α) :
    k ∈ accepted (binMass n p) n α β ↔ lo≤p ∧ p≤hi := by
  rw [accepted_iff,closed_upper_membership n k hi p α hk hhi hp hp1 hhi1 hU,
    closed_lower_membership n k lo p β hk0 hk.le hlo hp hp1 hlo1 hL]
  constructor
  · rintro ⟨_,h1,h2⟩; exact ⟨h2,h1⟩
  · rintro ⟨h1,h2⟩; exact ⟨hk.le,h2,h1⟩

theorem closed_interval_zero_count (n : ℕ) (hi p α β : ℝ)
    (hn : 0<n) (hhi : 0<hi) (hhi1 : hi<1) (hp : 0≤p) (hp1 : p≤1) (hb : β≤1)
    (hU : lowerTail (binMass n hi) 0=α) :
    0 ∈ accepted (binMass n p) n α β ↔ p≤hi := by
  rw [accepted_iff,upper_full,closed_upper_membership n 0 hi p α hn hhi hp hp1 hhi1 hU]
  simp [hb]

theorem closed_interval_full_count (n : ℕ) (lo p α β : ℝ)
    (hn : 0<n) (hlo : 0<lo) (hlo1 : lo<1) (hp : 0≤p) (hp1 : p≤1) (ha : α≤1)
    (hL : upperTail (binMass n lo) n n=β) :
    n ∈ accepted (binMass n p) n α β ↔ lo≤p := by
  rw [accepted_iff,lower_full,closed_lower_membership n n lo p β hn (le_refl _) hlo hp hp1 hlo1 hL]
  simp [ha]


theorem tail_sum_identity (n k : ℕ) (p : ℝ) (hk : k≤n) :
    lowerTail (binMass n p) k+upperTail (binMass n p) n k=1+binMass n p k := by
  let s := range (k+1)
  let t := (range (n+1)).filter (fun i => k ≤ i)
  have hu : s∪t=range (n+1) := by
    ext i
    simp [s,t]; omega
  have hi : s∩t={k} := by
    ext i
    simp [s,t]; omega
  have H := sum_union_inter (s₁:=s) (s₂:=t) (f:=binMass n p)
  rw [hu,hi,bin_mass_normalized,sum_singleton] at H
  exact H.symm

theorem cp_roots_ordered (n k : ℕ) (lo hi α β : ℝ)
    (hk0 : 0<k) (hk : k<n) (hlo : 0<lo) (hhi : 0<hi) (hlo1 : lo<1) (hhi1 : hi<1)
    (hαβ : α+β≤1)
    (hL : upperTail (binMass n lo) n k=β) (hU : lowerTail (binMass n hi) k=α) :
    lo≤hi := by
  have H := tail_sum_identity n k hi hk.le
  have H0 := bin_mass_nonnegative n hi hhi.le hhi1.le k
  have H1 : β≤upperTail (binMass n hi) n k := by linarith
  exact (closed_lower_membership n k lo hi β hk0 hk.le hlo hhi.le hhi1.le hlo1 hL).mp H1

#print axioms tail_sum_identity
#print axioms cp_roots_ordered
#print axioms closed_upper_membership
#print axioms closed_lower_membership
#print axioms closed_interval_membership
#print axioms closed_interval_zero_count
#print axioms closed_interval_full_count
#print axioms upper_tail_root
#print axioms upper_bound_gate_equiv
#print axioms lower_bound_gate_equiv
#print axioms bin_mass_positive
#print axioms lower_tail_strict_antitone
#print axioms lower_rec_zero_prob
#print axioms lower_rec_one_prob
#print axioms lower_rec_continuous
#print axioms lower_tail_continuous
#print axioms lower_tail_root
#print axioms bin_mass_reflect
#print axioms upper_tail_reflection
#print axioms upper_tail_mono
#print axioms parameter_between_accepted
#print axioms rational_tail_cast
#print axioms rational_tail_exact
#print axioms bin_mass_outside
#print axioms bin_mass_zero
#print axioms bin_mass_succ_zero
#print axioms bin_mass_succ
#print axioms lower_tail_zero
#print axioms lower_tail_succ
#print axioms lower_tail_full_above
#print axioms lower_rec_exact
#print axioms lower_tail_count_mono
#print axioms lower_tail_antitone
#print axioms accepted_iff
#print axioms lower_one_tail_coverage
#print axioms upper_one_tail_coverage
#print axioms lower_full
#print axioms upper_full
#print axioms equal_tails_accepted
#print axioms lower_bad_bound
#print axioms upper_bad_bound
#print axioms two_tail_rejected
#print axioms accepted_coverage
#print axioms bin_mass_nonnegative
#print axioms bin_mass_normalized
#print axioms binomial_tail_coverage
end EPsiTailCoverage
