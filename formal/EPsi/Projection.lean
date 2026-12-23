import EPsi.Bounds
set_option warningAsError true
namespace EPsi

-- Vectorized Frobenius inner product. Pairing enforces shared finite shape.
abbrev DH := Rat × Rat
def dotDH : List DH → Rat
  | [] => 0
  | (d,h)::xs => d*h + dotDH xs
def normH : List DH → Rat
  | [] => 0
  | (_,h)::xs => h*h + normH xs
def residualDot (a : Rat) : List DH → Rat
  | [] => 0
  | (d,h)::xs => (d-a*h)*h + residualDot a xs
def residualSSE (a : Rat) : List DH → Rat
  | [] => 0
  | (d,h)::xs => (d-a*h)*(d-a*h) + residualSSE a xs

theorem ratSquareNonnegative (x : Rat) : 0≤x*x := by
  by_cases h : 0≤x
  · exact Rat.mul_nonneg h h
  · have hh : 0≤-x := by grind
    have hh2 := Rat.mul_nonneg hh hh
    simpa only [Rat.neg_mul,Rat.mul_neg,Rat.neg_neg] using hh2

theorem normHNonnegative (xs : List DH) : 0≤normH xs := by
  induction xs with
  | nil => decide
  | cons x rest ih =>
    rcases x with ⟨d,h⟩
    simp only [normH]
    exact Rat.add_nonneg (ratSquareNonnegative h) ih

theorem residualDotIdentity (xs : List DH) (a : Rat) :
    residualDot a xs = dotDH xs - a*normH xs := by
  induction xs with
  | nil => simp [residualDot,dotDH,normH,Rat.mul_zero,Rat.sub_self]
  | cons x rest ih =>
    rcases x with ⟨d,h⟩
    simp only [residualDot,dotDH,normH,ih]
    grind

def olsCoefficient (xs : List DH) : Option Rat :=
  if normH xs=0 then none else some (dotDH xs/normH xs)

theorem olsDegenerate (xs : List DH) (h : normH xs=0) : olsCoefficient xs=none := by
  simp [olsCoefficient,h]

theorem olsOrthogonal (xs : List DH) (h : 0<normH xs) :
    ∃ a : Rat, olsCoefficient xs=some a ∧ residualDot a xs=0 := by
  refine ⟨dotDH xs/normH xs,?_,?_⟩
  · simp [olsCoefficient,Rat.ne_of_gt h]
  · rw [residualDotIdentity,Rat.div_mul_cancel (Rat.ne_of_gt h),Rat.sub_self]

-- Change in SSE around any coefficient, including the OLS projection.
theorem sseShift (xs : List DH) (a t : Rat) :
    residualSSE (a+t) xs = residualSSE a xs - 2*t*residualDot a xs + t*t*normH xs := by
  induction xs with
  | nil => simp [residualSSE,residualDot,normH,Rat.mul_zero,Rat.sub_self,Rat.zero_add]
  | cons x rest ih =>
    rcases x with ⟨d,h⟩
    simp only [residualSSE,residualDot,normH,ih]
    grind

theorem olsMinimizes (xs : List DH) (a : Rat) (h : residualDot a xs=0) (t : Rat) :
    residualSSE a xs ≤ residualSSE (a+t) xs := by
  rw [sseShift,h,Rat.mul_zero]
  have hnon := Rat.mul_nonneg (ratSquareNonnegative t) (normHNonnegative xs)
  grind

theorem antisymmetry (eij eji : Rat) : eij-eji = -(eji-eij) := by
  rw [Rat.neg_sub]

theorem antisymmetryDiagonal (eii : Rat) : eii-eii=0 := Rat.sub_self

#print axioms ratSquareNonnegative
#print axioms normHNonnegative
#print axioms residualDotIdentity
#print axioms olsDegenerate
#print axioms olsOrthogonal
#print axioms sseShift
#print axioms olsMinimizes
#print axioms antisymmetry
#print axioms antisymmetryDiagonal

-- A nonzero H and nonzero offset force a strictly worse fit.
theorem ratSquarePositive (x : Rat) (h : x≠0) : 0<x*x := by
  by_cases hp : 0<x
  · exact Rat.mul_pos hp hp
  · have hn : 0< -x := by grind
    have hh := Rat.mul_pos hn hn
    simpa only [Rat.neg_mul,Rat.mul_neg,Rat.neg_neg] using hh

theorem olsUniqueMin (xs : List DH) (a t : Rat) (h : residualDot a xs=0)
    (hn : 0<normH xs) (ht : t≠0) : residualSSE a xs < residualSSE (a+t) xs := by
  rw [sseShift,h,Rat.mul_zero]
  have hp := Rat.mul_pos (ratSquarePositive t ht) hn
  grind

-- Stochasticity of the radial matrix b+a(I-b). Off-diagonal (1-a)*b.
theorem radialOffDiagonalNonnegative (a b : Rat) (ha : a≤1) (hb : 0≤b) : 0≤(1-a)*b := by
  have h : 0≤1-a := by grind
  exact Rat.mul_nonneg h hb

theorem radialDiagonalBound (a b : Rat) (hb : b<1) :
    0≤b+a*(1-b) ↔ -b/(1-b)≤a := by
  have h : 0<1-b := by grind
  constructor
  · intro hx
    apply Rat.le_of_mul_le_mul_right _ h
    rw [Rat.div_mul_cancel (Rat.ne_of_gt h)]
    grind
  · intro hx
    have hx2 := Rat.mul_le_mul_of_nonneg_right hx (Rat.le_of_lt h)
    rw [Rat.div_mul_cancel (Rat.ne_of_gt h)] at hx2
    grind

theorem radialDiagonalCertain (a : Rat) : (1:Rat)+a*(1-1)=1 := by grind

#print axioms ratSquarePositive
#print axioms olsUniqueMin
#print axioms radialOffDiagonalNonnegative
#print axioms radialDiagonalBound
#print axioms radialDiagonalCertain


-- For a row H=e_i-b, its diagonal coefficient is the maximum: off diagonal ≤0,
-- diagonal ≥0. P's nonnegative row weights sum to the same mass as e_i.
structure RadialEntry (m : Rat) where
  p : Rat
  b : Rat
  i : Bool
  hp : 0≤p
  hb : 0≤b ∧ b≤1
  hmax : (if i then 1 else 0)-b≤m
  hdiag : i=true → (1:Rat)-b=m

def indicator (i : Bool) : Rat := if i then 1 else 0

def radialH {m : Rat} (x : RadialEntry m) := indicator x.i-x.b

def rowP {m : Rat} : List (RadialEntry m) → Rat
  | [] => 0
  | x::xs => x.p+rowP xs

def rowI {m : Rat} : List (RadialEntry m) → Rat
  | [] => 0
  | x::xs => indicator x.i+rowI xs

def rowDH {m : Rat} (xs : List (RadialEntry m)) : List DH :=
  xs.map (fun x => (x.p-x.b,radialH x))

theorem radialEntryUpper (m : Rat) (x : RadialEntry m) :
    (x.p-x.b)*radialH x - radialH x*radialH x ≤ (x.p-indicator x.i)*m := by
  cases h : x.i with
  | false =>
    have he : radialH x ≤ m := x.hmax
    have hs : indicator x.i = 0 := by simp [indicator,h]
    have hm := Rat.mul_le_mul_of_nonneg_right he x.hp
    unfold radialH at hm ⊢
    rw [hs] at hm ⊢
    grind
  | true =>
    have he := x.hdiag h
    have hs : indicator x.i = 1 := by simp [indicator,h]
    unfold radialH
    rw [hs,he]
    have hq : x.p-x.b-m = x.p-1 := by grind
    have eq : (x.p-x.b)*m-m*m=(x.p-x.b-m)*m := by grind
    rw [eq,hq]
    simp [indicator]

theorem radialRowUpper (m : Rat) (xs : List (RadialEntry m)) :
    dotDH (rowDH xs)-normH (rowDH xs) ≤ (rowP xs-rowI xs)*m := by
  induction xs with
  | nil => simp [rowDH,dotDH,normH,rowP,rowI,Rat.sub_self,Rat.zero_mul]
  | cons x rest ih =>
    simp only [rowDH,List.map_cons,dotDH,normH,rowP,rowI] at ih ⊢
    have h := radialEntryUpper m x
    grind

theorem radialProbabilityRow (m : Rat) (xs : List (RadialEntry m))
    (hp : rowP xs=1) (hi : rowI xs=1) : dotDH (rowDH xs) ≤ normH (rowDH xs) := by
  have h := radialRowUpper m xs
  rw [hp,hi] at h
  grind

theorem dotAppend (a b : List DH) : dotDH (a++b)=dotDH a+dotDH b := by
  induction a with
  | nil => simp [dotDH,Rat.zero_add]
  | cons x rest ih =>
    rcases x with ⟨d,h⟩
    simp only [List.cons_append,dotDH,ih]
    grind

theorem normAppend (a b : List DH) : normH (a++b)=normH a+normH b := by
  induction a with
  | nil => simp [normH,Rat.zero_add]
  | cons x rest ih =>
    rcases x with ⟨d,h⟩
    simp only [List.cons_append,normH,ih]
    grind

theorem dotNormAppend (a b : List DH) (ha : dotDH a≤normH a) (hb : dotDH b≤normH b) :
    dotDH (a++b)≤normH (a++b) := by
  rw [dotAppend,normAppend]
  grind

theorem olsUpper (xs : List DH) (h : dotDH xs≤normH xs) (hn : 0<normH xs) :
    ∃ a : Rat, olsCoefficient xs=some a ∧ a≤1 := by
  refine ⟨dotDH xs/normH xs,?_,?_⟩
  · simp [olsCoefficient,Rat.ne_of_gt hn]
  · have hh := ratDivMonotone (dotDH xs) (normH xs) (normH xs) h hn
    rw [Rat.div_def (normH xs) (normH xs),Rat.mul_inv_cancel _ (Rat.ne_of_gt hn)] at hh
    exact hh

#print axioms radialEntryUpper
#print axioms radialRowUpper
#print axioms radialProbabilityRow
#print axioms dotAppend
#print axioms normAppend
#print axioms dotNormAppend
#print axioms olsUpper


-- A concrete row-stochastic P with b=(4/5,1/5), P=[[0,1],[1,0]].
-- Unconstrained optimum differs from lower-bounded stochastic radial projection.
def olsClipExample : List DH := [(-4/5,1/5),(4/5,-1/5),(1/5,-4/5),(-1/5,4/5)]

theorem olsClipExampleExact : olsCoefficient olsClipExample=some (-8/17) := by decide +kernel

theorem olsClipExampleBelowBound : (-8/17:Rat)< -1/4 := by decide +kernel

theorem olsClipExampleResidualChanges :
    residualSSE (-8/17) olsClipExample=18/17 ∧
    residualSSE (-1/4) olsClipExample=9/8 ∧
    residualDot (-8/17) olsClipExample=0 ∧
    residualDot (-1/4) olsClipExample= -3/10 := by decide +kernel

#print axioms olsClipExampleExact
#print axioms olsClipExampleBelowBound
#print axioms olsClipExampleResidualChanges

end EPsi