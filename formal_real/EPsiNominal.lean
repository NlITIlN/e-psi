import EPsiBetaMass
open Finset
namespace EPsiNominal

def available (xs : List (Option ℕ)) : List ℕ := xs.filterMap id

def pairable (xs : List (List (Option ℕ))) : List (List ℕ) :=
  (xs.map available).filter (fun u=>decide (2≤u.length))

theorem pairable_minimum (xs : List (List (Option ℕ))) (u : List ℕ) (h : u∈pairable xs) :
    2≤u.length := by simpa [pairable] using (List.mem_filter.mp h).2

theorem absent_not_rating (xs : List (Option ℕ)) :
    available (none::xs)=available xs := rfl

theorem present_is_rating (x : ℕ) (xs : List (Option ℕ)) :
    available (some x::xs)=x::available xs := rfl

theorem histogram_nat_total (s : Finset ℕ) (xs : List ℕ) (h : ∀ x∈xs,x∈s) :
    ∑ i ∈ s,xs.count i=xs.length := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp_rw [List.count_cons,beq_iff_eq]
    rw [sum_add_distrib,ih (fun z hz=>h z (by simp [hz])),sum_ite_eq]
    simp [h x (by simp)]

theorem histogram_total (s : Finset ℕ) (xs : List ℕ) (h : ∀ x∈xs,x∈s) :
    ∑ i ∈ s,(xs.count i : ℚ) = (xs.length : ℚ) := by
  exact_mod_cast histogram_nat_total s xs h

def offDiag (s : Finset ℕ) (c : ℕ→ℚ) : ℚ :=
  ∑ i ∈ s,∑ j ∈ s, if i=j then 0 else c i*c j

theorem off_diag_formula (s : Finset ℕ) (c : ℕ→ℚ) :
    offDiag s c = (∑ i ∈ s,c i)^2-∑ i ∈ s,(c i)^2 := by
  have H (i : ℕ) (hi : i∈s) : (∑ j ∈ s, if i=j then 0 else c i*c j) =
      c i*(∑ j ∈ s,c j)-(c i)^2 := by
    calc
      _ = ∑ j ∈ s,(c i*c j - if i=j then c i*c j else 0) := by
        apply sum_congr rfl
        intro j _; split_ifs <;> ring
      _ = _ := by
        rw [sum_sub_distrib,← mul_sum,sum_ite_eq,ite_eq_left hi]
        ring
  unfold offDiag
  calc
    _ = ∑ i ∈ s,(c i*(∑ j ∈ s,c j)-(c i)^2) := sum_congr rfl H
    _ = _ := by rw [sum_sub_distrib,← sum_mul]; ring

theorem off_diag_nonnegative (s : Finset ℕ) (c : ℕ→ℚ) (hc : ∀ i∈s,0≤c i) :
    0≤offDiag s c := by
  apply sum_nonneg
  intro i hi
  apply sum_nonneg
  intro j hj
  split_ifs
  · exact le_refl _
  · exact mul_nonneg (hc i hi) (hc j hj)

def disagreement (s : Finset ℕ) (xs : List ℕ) : ℚ :=
  (xs.length : ℚ)^2 - ∑ i ∈ s,(xs.count i : ℚ)^2

theorem disagreement_exact (s : Finset ℕ) (xs : List ℕ) (h : ∀ x∈xs,x∈s) :
    disagreement s xs = offDiag s (fun i=>xs.count i) := by
  rw [off_diag_formula,histogram_total s xs h]
  rfl

theorem count_square_ge_count (x : ℕ) : (x:ℚ)≤(x:ℚ)^2 := by
  cases x with
  | zero => norm_num
  | succ x => push_cast; nlinarith [show (0:ℚ)≤x by positivity]

theorem disagreement_bounds (s : Finset ℕ) (xs : List ℕ) (h : ∀ x∈xs,x∈s) :
    0≤disagreement s xs ∧ disagreement s xs≤(xs.length:ℚ)*(xs.length-1) := by
  constructor
  · rw [disagreement_exact s xs h]
    exact off_diag_nonnegative _ _ (by intros;positivity)
  · have H := sum_le_sum (s:=s) (fun i _=>count_square_ge_count (xs.count i))
    rw [histogram_total s xs h] at H
    unfold disagreement
    nlinarith

theorem disagreement_perm (s : Finset ℕ) (xs ys : List ℕ) (h : xs.Perm ys) :
    disagreement s xs=disagreement s ys := by
  unfold disagreement
  rw [h.length_eq]
  simp_rw [h.count_eq]


theorem list_sum_group (s : Finset ℕ) (xs : List ℕ) (f : ℕ→ℚ) (h : ∀ x∈xs,x∈s) :
    (xs.map f).sum=∑ i ∈ s,(xs.count i : ℚ)*f i := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons,List.sum_cons,List.count_cons,beq_iff_eq,Nat.cast_add]
    simp_rw [add_mul]
    rw [sum_add_distrib,← ih (fun z hz=>h z (by simp [hz]))]
    have H : (∑ i ∈ s,((if x=i then 1 else 0 : ℕ) : ℚ)*f i)=f x := by
      calc
        _ = ∑ i ∈ s,if x=i then f i else 0 := by
          apply sum_congr rfl
          intro i _
          split_ifs <;> simp
        _ = _ := by rw [sum_ite_eq,ite_eq_left (h x (by simp))]
    rw [H]
    ring

def orderedPairs (xs : List ℕ) : ℚ :=
  (xs.map (fun x=>(xs.map (fun y=> if x=y then 0 else (1:ℚ))).sum)).sum

theorem ordered_pairs_exact (s : Finset ℕ) (xs : List ℕ) (h : ∀ x∈xs,x∈s) :
    orderedPairs xs=disagreement s xs := by
  rw [disagreement_exact s xs h]
  unfold orderedPairs offDiag
  rw [list_sum_group s xs _ h]
  apply sum_congr rfl
  intro i _
  rw [list_sum_group s xs _ h,mul_sum]
  apply sum_congr rfl
  intro j _
  split_ifs <;> simp

def countRatings (units : List (List ℕ)) : ℕ :=
  (units.map List.length).sum

theorem count_ratings_flatten (units : List (List ℕ)) :
    countRatings units=units.flatten.length := by
  induction units with
  | nil => rfl
  | cons u us ih => simp [countRatings]

def observedNumerator (s : Finset ℕ) (units : List (List ℕ)) : ℚ :=
  (units.map (fun u=>disagreement s u/((u.length:ℚ)-1))).sum

theorem unit_weight_bound (s : Finset ℕ) (u : List ℕ) (h : ∀ x∈u,x∈s) (hm : 2≤u.length) :
    0≤disagreement s u/((u.length:ℚ)-1) ∧ disagreement s u/((u.length:ℚ)-1)≤u.length := by
  have H := disagreement_bounds s u h
  have P0 : (1:ℚ)<u.length := by exact_mod_cast (show 1<u.length by omega)
  have P : 0<(u.length:ℚ)-1 := by linarith
  exact ⟨div_nonneg H.1 P.le,(div_le_iff₀ P).mpr H.2⟩

theorem observed_num_bounds (s : Finset ℕ) (units : List (List ℕ))
    (h : ∀ u∈units, 2≤u.length ∧ ∀ x∈u,x∈s) :
    0≤observedNumerator s units ∧ observedNumerator s units≤countRatings units := by
  induction units with
  | nil => simp [observedNumerator,countRatings]
  | cons u us ih =>
    have H := h u (by simp)
    have H1 := unit_weight_bound s u H.2 H.1
    have H2 := ih (fun v hv=>h v (by simp [hv]))
    unfold observedNumerator countRatings at *
    simp only [List.map_cons,List.sum_cons,Nat.cast_add]
    constructor <;> linarith

def obsDis (s : Finset ℕ) (units : List (List ℕ)) : Option ℚ :=
  if countRatings units=0 then none else some (observedNumerator s units/countRatings units)

def expDis (s : Finset ℕ) (units : List (List ℕ)) : Option ℚ :=
  if countRatings units≤1 then none
  else some (disagreement s units.flatten/((countRatings units:ℚ)*((countRatings units:ℚ)-1)))

theorem observed_defined_bounds (s : Finset ℕ) (units : List (List ℕ))
    (h : ∀ u∈units,2≤u.length ∧ ∀ x∈u,x∈s) (hn : 0<countRatings units) :
    ∃ d : ℚ,obsDis s units=some d ∧ 0≤d ∧ d≤1 := by
  have H := observed_num_bounds s units h
  have P : 0<(countRatings units:ℚ) := by exact_mod_cast hn
  refine ⟨observedNumerator s units/countRatings units,by simp [obsDis,hn.ne'],div_nonneg H.1 P.le,?_⟩
  exact (div_le_one P).mpr H.2

theorem expected_defined_bounds (s : Finset ℕ) (units : List (List ℕ))
    (h : ∀ x∈units.flatten,x∈s) (hn : 1<countRatings units) :
    ∃ d : ℚ,expDis s units=some d ∧ 0≤d ∧ d≤1 := by
  have H := disagreement_bounds s units.flatten h
  rw [← count_ratings_flatten] at H
  have P : 0<(countRatings units:ℚ) := by exact_mod_cast (show 0<countRatings units by omega)
  have P0 : (1:ℚ)<countRatings units := by exact_mod_cast hn
  have P1 : 0<(countRatings units:ℚ)-1 := by linarith
  have PP := mul_pos P P1
  refine ⟨_,by simp [expDis,not_le_of_gt hn],div_nonneg H.1 PP.le,(div_le_one PP).mpr H.2⟩


theorem disagreement_zero_iff (s : Finset ℕ) (xs : List ℕ) (h : ∀ x∈xs,x∈s) :
    disagreement s xs=0 ↔ ∀ x∈xs,∀ y∈xs,x=y := by
  rw [disagreement_exact s xs h]
  constructor
  · intro hz x hx y hy
    by_contra hn
    have hc (i : ℕ) : 0≤(xs.count i:ℚ) := by positivity
    have hx0 : 0<(xs.count x:ℚ) := by exact_mod_cast List.count_pos_iff.mpr hx
    have hy0 : 0<(xs.count y:ℚ) := by exact_mod_cast List.count_pos_iff.mpr hy
    have H1 : (if x=y then 0 else (xs.count x:ℚ)*xs.count y) ≤
        ∑ j ∈ s, if x=j then 0 else (xs.count x:ℚ)*xs.count j := by
      apply single_le_sum (fun j _=>by split_ifs; exact le_refl _; exact mul_nonneg (hc x) (hc j)) (h y hy)
    have H2 : (∑ j ∈ s,if x=j then 0 else (xs.count x:ℚ)*xs.count j)≤offDiag s (fun i=>xs.count i) := by
      apply single_le_sum _ (h x hx)
      intro i _
      apply sum_nonneg
      intro j _
      split_ifs
      · exact le_refl _
      · exact mul_nonneg (hc i) (hc j)
    rw [ite_eq_right hn] at H1
    have Hpos := mul_pos hx0 hy0
    linarith
  · intro ha
    unfold offDiag
    apply sum_eq_zero
    intro i _
    apply sum_eq_zero
    intro j _
    by_cases hij : i=j
    · simp [hij]
    · rw [ite_eq_right hij]
      by_cases hi : xs.count i=0
      · simp [hi]
      · by_cases hj : xs.count j=0
        · simp [hj]
        · exfalso
          exact hij (ha i (List.count_pos_iff.mp (Nat.pos_of_ne_zero hi)) j
            (List.count_pos_iff.mp (Nat.pos_of_ne_zero hj)))

def nominalAlpha (s : Finset ℕ) (units : List (List ℕ)) : Option ℚ :=
  match obsDis s units,expDis s units with
  | some o,some e => if e=0 then none else some (1-o/e)
  | _,_ => none

theorem nominal_alpha_undefined (s : Finset ℕ) (units : List (List ℕ)) :
    nominalAlpha s units=none ↔ countRatings units≤1 ∨ disagreement s units.flatten=0 := by
  by_cases hn : countRatings units≤1
  · simp [nominalAlpha,expDis,hn]
  · have hpos : 0<countRatings units := by omega
    have hp : (1:ℚ)<countRatings units := by exact_mod_cast (show 1<countRatings units by omega)
    have hd : (countRatings units:ℚ)*((countRatings units:ℚ)-1)≠0 := by positivity
    simp [nominalAlpha,obsDis,expDis,hn,hpos.ne',div_eq_zero_iff,hd]

theorem nominal_alpha_upper (s : Finset ℕ) (units : List (List ℕ)) (v : ℚ)
    (h : ∀ u∈units, 2≤u.length ∧ ∀ x∈u,x∈s) (hv : nominalAlpha s units=some v) :
    v≤1 := by
  have hn : 1<countRatings units := by
    by_contra hn
    have he := (nominal_alpha_undefined s units).mpr (Or.inl (by omega))
    rw [he] at hv; contradiction
  have hf : ∀ x∈units.flatten,x∈s := by
    intro x hx
    obtain ⟨u,hu,hx⟩ := List.mem_flatten.mp hx
    exact (h u hu).2 x hx
  obtain ⟨o,ho,ho0,_⟩ := observed_defined_bounds s units h (by omega)
  obtain ⟨e,he,he0,_⟩ := expected_defined_bounds s units hf hn
  unfold nominalAlpha at hv
  rw [ho,he] at hv
  by_cases hz : e=0
  · simp [hz] at hv
  · simp [hz] at hv
    have hd := div_nonneg ho0 he0
    linarith

theorem nominal_alpha_no_variation (s : Finset ℕ) (units : List (List ℕ))
    (h : ∀ x∈units.flatten,x∈s) (hu : ∀ x∈units.flatten,∀ y∈units.flatten,x=y) :
    nominalAlpha s units=none :=
  (nominal_alpha_undefined _ _).mpr (Or.inr ((disagreement_zero_iff s _ h).mpr hu))

theorem nominal_alpha_units_perm (s : Finset ℕ) (us vs : List (List ℕ)) (h : us.Perm vs) :
    nominalAlpha s us=nominalAlpha s vs := by
  have HC : countRatings us=countRatings vs := by
    unfold countRatings
    exact (h.map List.length).sum_eq
  have HO : observedNumerator s us=observedNumerator s vs := by
    unfold observedNumerator
    exact (h.map _).sum_eq
  have HE := disagreement_perm s _ _ h.flatten
  simp [nominalAlpha,obsDis,expDis,HC,HO,HE]


theorem observed_formula_pairs (s : Finset ℕ) (units : List (List ℕ))
    (h : ∀ u∈units,∀ x∈u,x∈s) :
    observedNumerator s units = (units.map (fun u=>orderedPairs u/((u.length:ℚ)-1))).sum := by
  induction units with
  | nil => rfl
  | cons u us ih =>
    change disagreement s u/((u.length:ℚ)-1)+observedNumerator s us =
      orderedPairs u/((u.length:ℚ)-1)+(us.map (fun v=>orderedPairs v/((v.length:ℚ)-1))).sum
    rw [ordered_pairs_exact s u (h u (by simp)),ih (fun v hv=>h v (by simp [hv]))]

theorem expected_formula_pairs (s : Finset ℕ) (units : List (List ℕ)) (h : ∀ x∈units.flatten,x∈s)
    (hn : 1<countRatings units) :
    expDis s units=some (orderedPairs units.flatten/((countRatings units:ℚ)*((countRatings units:ℚ)-1))) := by
  simp [expDis,not_le_of_gt hn,ordered_pairs_exact s _ h]

def rawAlpha (xs : List (List (Option ℕ))) : Option ℚ :=
  nominalAlpha (pairable xs).flatten.toFinset (pairable xs)

theorem raw_alpha_undefined (xs : List (List (Option ℕ))) :
    rawAlpha xs=none ↔ countRatings (pairable xs)≤1 ∨
      ∀ x∈(pairable xs).flatten,∀ y∈(pairable xs).flatten,x=y := by
  unfold rawAlpha
  rw [nominal_alpha_undefined,disagreement_zero_iff]
  exact fun x hx=>List.mem_toFinset.mpr hx

theorem raw_alpha_upper (xs : List (List (Option ℕ))) (v : ℚ) (h : rawAlpha xs=some v) :
    v≤1 := by
  apply nominal_alpha_upper _ _ _ _ h
  intro u hu
  refine ⟨pairable_minimum _ _ hu,?_⟩
  intro x hx
  exact List.mem_toFinset.mpr (List.mem_flatten.mpr ⟨u,hu,hx⟩)

theorem pairable_count_not_one (xs : List (List (Option ℕ))) :
    countRatings (pairable xs)≠1 := by
  cases h : pairable xs with
  | nil => simp [countRatings]
  | cons u us =>
    have H := pairable_minimum xs u (by rw [h];simp)
    simp only [countRatings,List.map_cons,List.sum_cons]
    omega

#print axioms observed_formula_pairs
#print axioms expected_formula_pairs
#print axioms raw_alpha_undefined
#print axioms raw_alpha_upper
#print axioms pairable_count_not_one
#print axioms disagreement_zero_iff
#print axioms nominal_alpha_undefined
#print axioms nominal_alpha_upper
#print axioms nominal_alpha_no_variation
#print axioms nominal_alpha_units_perm
#print axioms list_sum_group
#print axioms ordered_pairs_exact
#print axioms count_ratings_flatten
#print axioms unit_weight_bound
#print axioms observed_num_bounds
#print axioms observed_defined_bounds
#print axioms expected_defined_bounds
#print axioms pairable_minimum
#print axioms absent_not_rating
#print axioms present_is_rating
#print axioms histogram_nat_total
#print axioms histogram_total
#print axioms off_diag_formula
#print axioms off_diag_nonnegative
#print axioms disagreement_exact
#print axioms count_square_ge_count
#print axioms disagreement_bounds
#print axioms disagreement_perm
end EPsiNominal
