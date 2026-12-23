import EPsiScaleBridge
namespace EPsiRangeBridge

structure Band where
  lo : ℝ
  hi : ℝ
  closed : Bool

def valid (b : Band) : Prop :=
  b.lo < b.hi ∨ (b.lo=b.hi ∧ b.closed=true)

def contains (b : Band) (x : ℝ) : Prop :=
  (b.lo < x ∨ (b.lo=x ∧ b.closed=true)) ∧
  (x < b.hi ∨ (x=b.hi ∧ b.closed=true))

def addBand (a b : Band) : Band :=
  ⟨a.lo+b.lo,a.hi+b.hi,a.closed && b.closed⟩

theorem valid_order (b : Band) (h : valid b) : b.lo ≤ b.hi := by
  rcases h with h | ⟨h,_⟩
  · exact h.le
  · exact h.le

theorem contains_bounds (b : Band) (x : ℝ) (h : contains b x) :
    b.lo ≤ x ∧ x ≤ b.hi := by
  rcases h with ⟨h1,h2⟩
  exact ⟨h1.elim le_of_lt (fun h => h.1.le),h2.elim le_of_lt (fun h=>h.1.le)⟩

theorem lower_self_iff (b : Band) (h : valid b) :
    contains b b.lo ↔ b.closed = true := by
  have H := valid_order b h
  simp only [contains, lt_irrefl, true_and, false_or]
  constructor
  · exact fun h => h.1
  · intro hc
    exact ⟨hc, (lt_or_eq_of_le H).elim Or.inl (fun h=>Or.inr ⟨h,hc⟩)⟩

theorem upper_self_iff (b : Band) (h : valid b) :
    contains b b.hi ↔ b.closed = true := by
  have H := valid_order b h
  simp only [contains, lt_irrefl, true_and, false_or]
  constructor
  · exact fun h => h.2
  · intro hc
    exact ⟨(lt_or_eq_of_le H).elim Or.inl (fun h=>Or.inr ⟨h,hc⟩),hc⟩

theorem valid_add (a b : Band) (ha : valid a) (hb : valid b) :
    valid (addBand a b) := by
  rcases ha with ha | ⟨ha,hac⟩ <;> rcases hb with hb | ⟨hb,hbc⟩
  · left; change a.lo+b.lo < a.hi+b.hi; linarith
  · left; change a.lo+b.lo < a.hi+b.hi; linarith
  · left; change a.lo+b.lo < a.hi+b.hi; linarith
  · right; simp [addBand,ha,hb,hac,hbc]

/-- Every convex interior point of a valid band is attainable, including a closed singleton. -/
theorem interpolate_mem (b : Band) (hb : valid b) (t : ℝ) (ht : 0 < t) (ht1 : t < 1) :
    contains b (b.lo+t*(b.hi-b.lo)) := by
  rcases hb with h | ⟨h,hc⟩
  · have hp := mul_pos ht (sub_pos.mpr h)
    have hq := mul_pos (sub_pos.mpr ht1) (sub_pos.mpr h)
    exact ⟨Or.inl (by linarith),Or.inl (by nlinarith)⟩
  · simpa [h] using (lower_self_iff b (Or.inr ⟨h,hc⟩)).mpr hc

theorem add_contains (a b : Band) (ha : valid a) (hb : valid b) (x y : ℝ)
    (hx : contains a x) (hy : contains b y) : contains (addBand a b) (x+y) := by
  obtain ⟨hxl,hxu⟩ := contains_bounds a x hx
  obtain ⟨hyl,hyu⟩ := contains_bounds b y hy
  have hl : a.lo+b.lo ≤ x+y := by linarith
  have hu : x+y ≤ a.hi+b.hi := by linarith
  constructor
  · rcases lt_or_eq_of_le hl with h | h
    · exact Or.inl h
    · have hxa : x=a.lo := by linarith
      have hyb : y=b.lo := by linarith
      have hac := (lower_self_iff a ha).mp (hxa ▸ hx)
      have hbc := (lower_self_iff b hb).mp (hyb ▸ hy)
      exact Or.inr ⟨h,by simp [addBand,hac,hbc]⟩
  · rcases lt_or_eq_of_le hu with h | h
    · exact Or.inl h
    · have hxa : x=a.hi := by linarith
      have hyb : y=b.hi := by linarith
      have hac := (upper_self_iff a ha).mp (hxa ▸ hx)
      have hbc := (upper_self_iff b hb).mp (hyb ▸ hy)
      exact Or.inr ⟨h,by simp [addBand,hac,hbc]⟩

theorem add_contains_iff (a b : Band) (ha : valid a) (hb : valid b) (z : ℝ) :
    contains (addBand a b) z ↔ ∃ x y : ℝ, contains a x ∧ contains b y ∧ x+y=z := by
  constructor
  · intro hz
    obtain ⟨hl,hu⟩ := contains_bounds (addBand a b) z hz
    change a.lo+b.lo ≤ z at hl
    change z ≤ a.hi+b.hi at hu
    by_cases hL : z=a.lo+b.lo
    · have hc : (addBand a b).closed=true :=
        (lower_self_iff _ (valid_add a b ha hb)).mp (by simpa [hL,addBand] using hz)
      have hcc : a.closed=true ∧ b.closed=true := by simpa [addBand] using hc
      exact ⟨a.lo,b.lo,(lower_self_iff _ ha).mpr hcc.1,(lower_self_iff _ hb).mpr hcc.2,hL.symm⟩
    by_cases hU : z=a.hi+b.hi
    · have hc : (addBand a b).closed=true :=
        (upper_self_iff _ (valid_add a b ha hb)).mp (by simpa [hU,addBand] using hz)
      have hcc : a.closed=true ∧ b.closed=true := by simpa [addBand] using hc
      exact ⟨a.hi,b.hi,(upper_self_iff _ ha).mpr hcc.1,(upper_self_iff _ hb).mpr hcc.2,hU.symm⟩
    have H1 : a.lo+b.lo<z := lt_of_le_of_ne hl (Ne.symm hL)
    have H2 : z<a.hi+b.hi := lt_of_le_of_ne hu hU
    let d := a.hi+b.hi-(a.lo+b.lo)
    have hd : 0<d := by dsimp [d]; linarith
    let t := (z-(a.lo+b.lo))/d
    have ht : 0<t := div_pos (by linarith) hd
    have ht1 : t<1 := (div_lt_one hd).mpr (by dsimp [d]; linarith)
    refine ⟨a.lo+t*(a.hi-a.lo), b.lo+t*(b.hi-b.lo), interpolate_mem a ha t ht ht1,
      interpolate_mem b hb t ht ht1, ?_⟩
    have htd : t*d=z-(a.lo+b.lo) := div_mul_cancel₀ _ hd.ne'
    dsimp [d] at htd
    linarith
  · rintro ⟨x,y,hx,hy,rfl⟩
    exact add_contains a b ha hb x y hx hy


def zeroBand : Band := ⟨0,0,true⟩
def sumBands : List Band → Band
  | [] => zeroBand
  | b::bs => addBand b (sumBands bs)

def possibleSum : List Band → ℝ → Prop
  | [], z => z=0
  | b::bs, z => ∃ x y, contains b x ∧ possibleSum bs y ∧ x+y=z

theorem sum_valid (bs : List Band) (h : ∀ b ∈ bs, valid b) : valid (sumBands bs) := by
  induction bs with
  | nil => right; exact ⟨rfl,rfl⟩
  | cons b bs ih =>
    exact valid_add _ _ (h b (by simp)) (ih (fun q hq=>h q (by simp [hq])))

theorem sum_contains_iff (bs : List Band) (h : ∀ b ∈ bs, valid b) (z : ℝ) :
    contains (sumBands bs) z ↔ possibleSum bs z := by
  induction bs generalizing z with
  | nil =>
    simp [sumBands,zeroBand,contains,possibleSum]
    constructor
    · rintro ⟨h1,h2⟩
      rcases h1 with h1 | h1 <;> rcases h2 with h2 | h2 <;> linarith
    · intro hz; simp [hz]
  | cons b bs ih =>
    have hbs : ∀ q ∈ bs, valid q := fun q hq=>h q (by simp [hq])
    change contains (addBand b (sumBands bs)) z ↔
      ∃ x y, contains b x ∧ possibleSum bs y ∧ x+y=z
    rw [add_contains_iff b _ (h b (by simp)) (sum_valid _ hbs)]
    simp_rw [ih hbs]

theorem sum_closed_iff (bs : List Band) :
    (sumBands bs).closed = true ↔ ∀ b ∈ bs, b.closed=true := by
  induction bs with
  | nil => simp [sumBands,zeroBand]
  | cons b bs ih => simp [sumBands,addBand,ih,List.mem_cons]

theorem sum_lower_attainable (bs : List Band) (h : ∀ b ∈ bs, valid b) :
    possibleSum bs (sumBands bs).lo ↔ ∀ b ∈ bs, b.closed=true := by
  rw [← sum_contains_iff bs h,lower_self_iff _ (sum_valid _ h),sum_closed_iff]

theorem sum_upper_attainable (bs : List Band) (h : ∀ b ∈ bs, valid b) :
    possibleSum bs (sumBands bs).hi ↔ ∀ b ∈ bs, b.closed=true := by
  rw [← sum_contains_iff bs h,upper_self_iff _ (sum_valid _ h),sum_closed_iff]

noncomputable def logOdds (p : ℝ) : ℝ := Real.log (p/(1-p))
noncomputable def sigmoid (z : ℝ) : ℝ := Real.exp z/(1+Real.exp z)

theorem sigmoid_interior (z : ℝ) : 0 < sigmoid z ∧ sigmoid z < 1 := by
  have he := Real.exp_pos z
  have hd : 0<1+Real.exp z := by linarith
  exact ⟨div_pos he hd,(div_lt_one hd).mpr (by linarith)⟩

theorem log_odds_monotone (p q : ℝ) (hp : 0<p) (hq : q<1) (h : p<q) :
    logOdds p < logOdds q := by
  have hq0 : 0<q := by linarith
  have hd1 : 0<1-p := by linarith
  have hd2 : 0<1-q := by linarith
  apply (Real.log_lt_log_iff (div_pos hp hd1) (div_pos hq0 hd2)).mpr
  apply (div_lt_div_iff₀ hd1 hd2).mpr
  nlinarith

theorem sigmoid_logodds (z : ℝ) : logOdds (sigmoid z)=z := by
  have he : 0<Real.exp z := Real.exp_pos z
  have hd : (1+Real.exp z) ≠ 0 := by linarith
  have H : sigmoid z/(1-sigmoid z)=Real.exp z := by
    unfold sigmoid
    field_simp [hd,he.ne']
    ring
  rw [logOdds,H,Real.log_exp]

theorem log_odds_inverse (p : ℝ) (hp : 0<p) (hp1 : p<1) : sigmoid (logOdds p)=p := by
  have h := sigmoid_interior (logOdds p)
  by_contra hn
  rcases lt_or_gt_of_ne hn with hl | hl
  · have H := log_odds_monotone _ _ h.1 hp1 hl
    rw [sigmoid_logodds] at H
    exact (lt_irrefl _ H)
  · have H := log_odds_monotone _ _ hp h.2 hl
    rw [sigmoid_logodds] at H
    exact (lt_irrefl _ H)


theorem log_odds_lt_iff (p q : ℝ) (hp : 0<p) (hp1 : p<1) (hq : 0<q) (hq1 : q<1) :
    logOdds p < logOdds q ↔ p<q := by
  constructor
  · intro h
    rcases lt_trichotomy p q with h' | h' | h'
    · exact h'
    · rw [h'] at h; exact (lt_irrefl _ h).elim
    · exact (not_lt_of_ge (log_odds_monotone q p hq hp1 h').le h).elim
  · exact log_odds_monotone p q hp hq1

theorem log_odds_eq_iff (p q : ℝ) (hp : 0<p) (hp1 : p<1) (hq : 0<q) (hq1 : q<1) :
    logOdds p = logOdds q ↔ p=q := by
  constructor
  · intro h
    rw [← log_odds_inverse p hp hp1, ← log_odds_inverse q hq hq1,h]
  · intro h; rw [h]

noncomputable def logBand (b : Band) : Band :=
  ⟨logOdds b.lo,logOdds b.hi,b.closed⟩

theorem log_band_valid (b : Band) (h : valid b) (hl : 0<b.lo) (hu : b.hi<1) :
    valid (logBand b) := by
  rcases h with h | ⟨h,hc⟩
  · exact Or.inl (log_odds_monotone _ _ hl hu h)
  · exact Or.inr ⟨congrArg logOdds h,hc⟩

theorem log_band_contains (b : Band) (h : valid b) (hl : 0<b.lo) (hu : b.hi<1) (p : ℝ)
    (hp : 0<p) (hp1 : p<1) :
    contains (logBand b) (logOdds p) ↔ contains b p := by
  have H := valid_order b h
  have hlo : b.lo<1 := by linarith
  have hhi : 0<b.hi := by linarith
  simp only [contains,logBand]
  rw [log_odds_lt_iff _ _ hl hlo hp hp1,log_odds_eq_iff _ _ hl hlo hp hp1,
    log_odds_lt_iff _ _ hp hp1 hhi hu,log_odds_eq_iff _ _ hp hp1 hhi hu]

theorem log_band_image (b : Band) (h : valid b) (hl : 0<b.lo) (hu : b.hi<1) (z : ℝ) :
    contains (logBand b) z ↔ ∃ p : ℝ, contains b p ∧ logOdds p=z := by
  constructor
  · intro hz
    obtain ⟨hp,hp1⟩ := sigmoid_interior z
    refine ⟨sigmoid z, (log_band_contains b h hl hu _ hp hp1).mp ?_, sigmoid_logodds z⟩
    rwa [sigmoid_logodds]
  · rintro ⟨p,hp,rfl⟩
    obtain ⟨hb1,hb2⟩ := contains_bounds b p hp
    exact (log_band_contains b h hl hu p (by linarith) (by linarith)).mpr hp

noncomputable def scaleBand (w : ℝ) (b : Band) : Band :=
  if 0<w then ⟨w*b.lo,w*b.hi,b.closed⟩
  else if w<0 then ⟨w*b.hi,w*b.lo,b.closed⟩ else zeroBand

theorem scale_band_valid (w : ℝ) (b : Band) (h : valid b) : valid (scaleBand w b) := by
  rcases lt_trichotomy 0 w with hw | hw | hw
  · rw [scaleBand,ite_eq_left hw]
    rcases h with h | ⟨h,hc⟩
    · exact Or.inl (mul_lt_mul_of_pos_left h hw)
    · exact Or.inr ⟨congrArg (fun x=>w*x) h,hc⟩
  · subst w; simp [scaleBand,valid,zeroBand]
  · rw [scaleBand,ite_eq_right (not_lt_of_ge hw.le),ite_eq_left hw]
    rcases h with h | ⟨h,hc⟩
    · exact Or.inl (mul_lt_mul_of_neg_left h hw)
    · exact Or.inr ⟨congrArg (fun x=>w*x) h.symm,hc⟩

theorem scale_band_nonzero_mem (w : ℝ) (b : Band) (x : ℝ) (hw : w≠0) :
    contains (scaleBand w b) (w*x) ↔ contains b x := by
  rcases lt_or_gt_of_ne hw with h | h
  · simp only [scaleBand,ite_eq_right (not_lt_of_ge h.le),ite_eq_left h,contains,
      mul_lt_mul_left_of_neg h,mul_eq_mul_left_iff,hw,or_false]
    constructor <;> rintro ⟨h1,h2⟩ <;>
      exact ⟨h2.elim Or.inl (fun h=>Or.inr ⟨h.1.symm,h.2⟩),h1.elim Or.inl (fun h=>Or.inr ⟨h.1.symm,h.2⟩)⟩
  · simp only [scaleBand,ite_eq_left h,contains,mul_lt_mul_iff_right₀ h,mul_eq_mul_left_iff,hw,or_false]

theorem scale_band_image (w : ℝ) (b : Band) (hb : valid b) (z : ℝ) :
    contains (scaleBand w b) z ↔ ∃ x : ℝ, contains b x ∧ w*x=z := by
  by_cases hw : w=0
  · subst w
    have hm := interpolate_mem b hb (1/2) (by norm_num) (by norm_num)
    simp only [scaleBand,lt_irrefl,ite_false,zero_mul]
    constructor
    · intro hz
      obtain ⟨h1,h2⟩ := contains_bounds zeroBand z hz
      have h : z=0 := by simpa [zeroBand] using le_antisymm h2 h1
      exact ⟨b.lo+1/2*(b.hi-b.lo),hm,h.symm⟩
    · rintro ⟨x,_,rfl⟩
      simp [zeroBand,contains]
  · constructor
    · intro hz
      have he : w*(z/w)=z := mul_div_cancel₀ _ hw
      exact ⟨z/w,(scale_band_nonzero_mem w b _ hw).mp (by rwa [he]),he⟩
    · rintro ⟨x,hx,rfl⟩
      exact (scale_band_nonzero_mem w b _ hw).mpr hx


structure WeightedCell where
  band : Band
  weight : ℝ

def admissible (c : WeightedCell) : Prop :=
  valid c.band ∧ 0<c.band.lo ∧ c.band.hi<1

noncomputable def cellBand (c : WeightedCell) : Band :=
  scaleBand c.weight (logBand c.band)

theorem cell_band_valid (c : WeightedCell) (h : admissible c) : valid (cellBand c) :=
  scale_band_valid _ _ (log_band_valid _ h.1 h.2.1 h.2.2)

theorem cell_band_image (c : WeightedCell) (h : admissible c) (z : ℝ) :
    contains (cellBand c) z ↔ ∃ p : ℝ, contains c.band p ∧ c.weight*logOdds p=z := by
  rw [cellBand,scale_band_image _ _ (log_band_valid _ h.1 h.2.1 h.2.2)]
  constructor
  · rintro ⟨x,hx,he⟩
    obtain ⟨p,hp,rfl⟩ := (log_band_image _ h.1 h.2.1 h.2.2 _).mp hx
    exact ⟨p,hp,he⟩
  · rintro ⟨p,hp,he⟩
    exact ⟨logOdds p,(log_band_image _ h.1 h.2.1 h.2.2 _).mpr ⟨p,hp,rfl⟩,he⟩

noncomputable def weightedBand (cs : List WeightedCell) : Band :=
  sumBands (cs.map cellBand)

noncomputable def possibleWeighted : List WeightedCell → ℝ → Prop
  | [],z => z=0
  | c::cs,z => ∃ p y : ℝ, contains c.band p ∧ possibleWeighted cs y ∧ c.weight*logOdds p+y=z

theorem weighted_band_valid (cs : List WeightedCell) (h : ∀ c ∈ cs, admissible c) :
    valid (weightedBand cs) := by
  apply sum_valid
  intro b hb
  obtain ⟨c,hc,rfl⟩ := List.mem_map.mp hb
  exact cell_band_valid c (h c hc)

theorem weighted_band_image (cs : List WeightedCell) (h : ∀ c ∈ cs, admissible c) (z : ℝ) :
    contains (weightedBand cs) z ↔ possibleWeighted cs z := by
  induction cs generalizing z with
  | nil => exact sum_contains_iff [] (by simp) z
  | cons c cs ih =>
    have hc := h c (by simp)
    have hcs : ∀ q ∈ cs, admissible q := fun q hq=>h q (by simp [hq])
    change contains (addBand (cellBand c) (weightedBand cs)) z ↔
      ∃ p y, contains c.band p ∧ possibleWeighted cs y ∧ c.weight*logOdds p+y=z
    rw [add_contains_iff _ _ (cell_band_valid _ hc) (weighted_band_valid _ hcs)]
    simp_rw [ih hcs,cell_band_image c hc]
    constructor
    · rintro ⟨x,y,⟨p,hp,rfl⟩,hy,hz⟩
      exact ⟨p,y,hp,hy,hz⟩
    · rintro ⟨p,y,hp,hy,hz⟩
      exact ⟨c.weight*logOdds p,y,⟨p,hp,rfl⟩,hy,hz⟩

theorem cell_closed_iff (c : WeightedCell) :
    (cellBand c).closed=true ↔ c.weight=0 ∨ c.band.closed=true := by
  rcases lt_trichotomy 0 c.weight with hw | hw | hw
  · simp [cellBand,scaleBand,logBand,hw,hw.ne']
  · simp [cellBand,scaleBand,zeroBand,hw]
  · simp [cellBand,scaleBand,logBand,hw,not_lt_of_ge hw.le,hw.ne]

theorem weighted_closed_iff (cs : List WeightedCell) :
    (weightedBand cs).closed=true ↔ ∀ c ∈ cs, c.weight=0 ∨ c.band.closed=true := by
  rw [weightedBand,sum_closed_iff]
  constructor
  · intro h c hc
    exact (cell_closed_iff c).mp (h _ (List.mem_map.mpr ⟨c,hc,rfl⟩))
  · intro h b hb
    obtain ⟨c,hc,rfl⟩ := List.mem_map.mp hb
    exact (cell_closed_iff c).mpr (h c hc)

theorem weighted_lower_attainable (cs : List WeightedCell) (h : ∀ c ∈ cs, admissible c) :
    possibleWeighted cs (weightedBand cs).lo ↔ ∀ c ∈ cs, c.weight=0 ∨ c.band.closed=true := by
  rw [← weighted_band_image cs h,lower_self_iff _ (weighted_band_valid _ h),weighted_closed_iff]

theorem weighted_upper_attainable (cs : List WeightedCell) (h : ∀ c ∈ cs, admissible c) :
    possibleWeighted cs (weightedBand cs).hi ↔ ∀ c ∈ cs, c.weight=0 ∨ c.band.closed=true := by
  rw [← weighted_band_image cs h,upper_self_iff _ (weighted_band_valid _ h),weighted_closed_iff]


noncomputable def lowerP (c : WeightedCell) : ℝ :=
  if c.weight<0 then c.band.hi else c.band.lo
noncomputable def upperP (c : WeightedCell) : ℝ :=
  if c.weight<0 then c.band.lo else c.band.hi

theorem cell_lower_expr (c : WeightedCell) :
    (cellBand c).lo=c.weight*logOdds (lowerP c) := by
  rcases lt_trichotomy 0 c.weight with hw | hw | hw
  · simp [cellBand,scaleBand,logBand,lowerP,hw,not_lt_of_ge hw.le]
  · simp [cellBand,scaleBand,zeroBand,lowerP,hw.symm]
  · simp [cellBand,scaleBand,logBand,lowerP,hw,not_lt_of_ge hw.le]

theorem cell_upper_expr (c : WeightedCell) :
    (cellBand c).hi=c.weight*logOdds (upperP c) := by
  rcases lt_trichotomy 0 c.weight with hw | hw | hw
  · simp [cellBand,scaleBand,logBand,upperP,hw,not_lt_of_ge hw.le]
  · simp [cellBand,scaleBand,zeroBand,upperP,hw.symm]
  · simp [cellBand,scaleBand,logBand,upperP,hw,not_lt_of_ge hw.le]

theorem weighted_lower_expr (cs : List WeightedCell) :
    (weightedBand cs).lo = (cs.map (fun c=>c.weight*logOdds (lowerP c))).sum := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    change (cellBand c).lo+(weightedBand cs).lo = c.weight*logOdds (lowerP c) +
      (cs.map (fun c=>c.weight*logOdds (lowerP c))).sum
    rw [cell_lower_expr,ih]

theorem weighted_upper_expr (cs : List WeightedCell) :
    (weightedBand cs).hi = (cs.map (fun c=>c.weight*logOdds (upperP c))).sum := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    change (cellBand c).hi+(weightedBand cs).hi = c.weight*logOdds (upperP c) +
      (cs.map (fun c=>c.weight*logOdds (upperP c))).sum
    rw [cell_upper_expr,ih]

noncomputable def roundingBand (k : ℕ) (s : ℝ) : Band :=
  ⟨k*s-s/2, k*s+s/2, decide (k%2=0)⟩

theorem rounding_band_valid (k : ℕ) (s : ℝ) (hs : 0<s) : valid (roundingBand k s) :=
  Or.inl (by change (k:ℝ)*s-s/2 < (k:ℝ)*s+s/2; linarith)

theorem rounding_band_even (k : ℕ) (s x : ℝ) (h : k%2=0) :
    contains (roundingBand k s) x ↔ (k:ℝ)*s-s/2 ≤ x ∧ x ≤ (k:ℝ)*s+s/2 := by
  simp only [contains,roundingBand,h,decide_true, and_true]
  rw [← le_iff_lt_or_eq, ← le_iff_lt_or_eq]

theorem rounding_band_odd (k : ℕ) (s x : ℝ) (h : k%2≠0) :
    contains (roundingBand k s) x ↔ (k:ℝ)*s-s/2 < x ∧ x < (k:ℝ)*s+s/2 := by
  simp [contains,roundingBand,h]

#print axioms cell_lower_expr
#print axioms cell_upper_expr
#print axioms weighted_lower_expr
#print axioms weighted_upper_expr
#print axioms rounding_band_valid
#print axioms rounding_band_even
#print axioms rounding_band_odd
#print axioms cell_band_valid
#print axioms cell_band_image
#print axioms weighted_band_valid
#print axioms weighted_band_image
#print axioms cell_closed_iff
#print axioms weighted_closed_iff
#print axioms weighted_lower_attainable
#print axioms weighted_upper_attainable
#print axioms log_odds_lt_iff
#print axioms log_odds_eq_iff
#print axioms log_band_valid
#print axioms log_band_contains
#print axioms log_band_image
#print axioms scale_band_valid
#print axioms scale_band_nonzero_mem
#print axioms scale_band_image
#print axioms sum_valid
#print axioms sum_contains_iff
#print axioms sum_closed_iff
#print axioms sum_lower_attainable
#print axioms sum_upper_attainable
#print axioms sigmoid_interior
#print axioms log_odds_monotone
#print axioms sigmoid_logodds
#print axioms log_odds_inverse
#print axioms valid_order
#print axioms contains_bounds
#print axioms lower_self_iff
#print axioms upper_self_iff
#print axioms valid_add
#print axioms interpolate_mem
#print axioms add_contains
#print axioms add_contains_iff
end EPsiRangeBridge
