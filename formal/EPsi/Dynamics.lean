import EPsi.Bounds
set_option warningAsError true
namespace EPsi

def ratAbs (x : Rat) : Rat := if 0≤x then x else -x

theorem ratAbsNonneg (x : Rat) : 0 ≤ ratAbs x := by
  unfold ratAbs
  split <;> grind

theorem ratAbsDominates (x : Rat) : x ≤ ratAbs x ∧ -x ≤ ratAbs x := by
  unfold ratAbs
  split <;> grind

theorem ratAbsTriangle (a b : Rat) : ratAbs (a+b) ≤ ratAbs a + ratAbs b := by
  obtain ⟨ha,han⟩ := ratAbsDominates a
  obtain ⟨hb,hbn⟩ := ratAbsDominates b
  unfold ratAbs
  split <;> grind

theorem ratAbsDifferenceBound (p q : Rat) (hp : 0≤p) (hq : 0≤q) :
    ratAbs (p-q) ≤ p+q := by
  unfold ratAbs
  split <;> grind

structure ProbPair where
  p : Rat
  q : Rat
  hp : 0≤p
  hq : 0≤q

def pairLeft : List ProbPair → Rat
  | [] => 0
  | x::xs => x.p + pairLeft xs
def pairRight : List ProbPair → Rat
  | [] => 0
  | x::xs => x.q + pairRight xs
def absDiffSum : List ProbPair → Rat
  | [] => 0
  | x::xs => ratAbs (x.p-x.q) + absDiffSum xs

theorem absDiffSumBounds (xs : List ProbPair) :
    0 ≤ absDiffSum xs ∧ absDiffSum xs ≤ pairLeft xs + pairRight xs := by
  induction xs with
  | nil => decide +kernel
  | cons x rest ih =>
    simp only [absDiffSum,pairLeft,pairRight]
    have a := ratAbsNonneg (x.p-x.q)
    have b := ratAbsDifferenceBound x.p x.q x.hp x.hq
    grind

theorem totalVariationBounds (xs : List ProbPair) (hp : pairLeft xs=1) (hq : pairRight xs=1) :
    0 ≤ absDiffSum xs / 2 ∧ absDiffSum xs / 2 ≤ 1 := by
  have h := absDiffSumBounds xs
  grind

-- Scalar component triangle on adjacent contrasts; extends by summation.
theorem contrastTriangle (a b c : Rat) :
    ratAbs (c-a) ≤ ratAbs (b-a) + ratAbs (c-b) := by
  have h := ratAbsTriangle (b-a) (c-b)
  have he : b-a+(c-b)=c-a := by grind
  rwa [he] at h

-- Convergence score exists only for positive baseline; no finite universal lower bound.
def convergenceScore (d0 dt : Rat) : Option Rat :=
  if d0=0 then none else some (1-dt/d0)

theorem convergenceZeroUndefined (dt : Rat) : convergenceScore 0 dt=none := by
  simp [convergenceScore]

theorem convergenceUpper (d0 dt : Rat) (h0 : 0<d0) (ht : 0≤dt) :
    ∃ c : Rat, convergenceScore d0 dt=some c ∧ c≤1 := by
  refine ⟨1-dt/d0, ?_, ?_⟩
  · simp [convergenceScore,Rat.ne_of_gt h0]
  · have h := ratDivMonotone 0 dt d0 ht h0
    rw [Rat.div_def 0 d0,Rat.zero_mul] at h
    grind

#print axioms ratAbsNonneg
#print axioms ratAbsDominates
#print axioms ratAbsTriangle
#print axioms ratAbsDifferenceBound
#print axioms absDiffSumBounds
#print axioms totalVariationBounds
#print axioms contrastTriangle
#print axioms convergenceZeroUndefined
#print axioms convergenceUpper

-- AUC score transformation on pre-oriented AUC values.
def aucPenalty (a : Rat) : Rat := if 0≤2*a-1 then 2*a-1 else 0

theorem aucPenaltyMonotone (a b : Rat) (h : a≤b) : aucPenalty a≤aucPenalty b := by
  unfold aucPenalty
  split <;> split <;> grind

theorem aucPenaltyBounds (a : Rat) (h : 0≤a ∧ a≤1) : 0≤aucPenalty a ∧ aucPenalty a≤1 := by
  unfold aucPenalty
  split <;> grind

def ratMax (a b : Rat) : Rat := if a≤b then b else a

theorem ratMaxMonotone (a b c d : Rat) (hab : a≤b) (hcd : c≤d) : ratMax a c≤ratMax b d := by
  unfold ratMax
  split <;> split <;> grind

def maxPenalty : List Rat → Rat
  | [] => 0
  | x::xs => ratMax (aucPenalty x) (maxPenalty xs)

def panelScore (xs : List Rat) := 1-maxPenalty xs

-- Componentwise order encoded by paired list, so no silent zip truncation.
structure OrderedAUC where
  low : Rat
  actual : Rat
  high : Rat
  hl : low≤actual
  hh : actual≤high

theorem maxPenaltyInterval (xs : List OrderedAUC) :
    maxPenalty (xs.map (·.low)) ≤ maxPenalty (xs.map (·.actual)) ∧
    maxPenalty (xs.map (·.actual)) ≤ maxPenalty (xs.map (·.high)) := by
  induction xs with
  | nil => decide +kernel
  | cons x rest ih =>
    simp only [List.map_cons,maxPenalty]
    exact ⟨ratMaxMonotone _ _ _ _ (aucPenaltyMonotone _ _ x.hl) ih.1,
      ratMaxMonotone _ _ _ _ (aucPenaltyMonotone _ _ x.hh) ih.2⟩

-- Mathematical max-fold bound only; public score on empty panel stays undefined.
theorem panelInterval (xs : List OrderedAUC) (_h : xs≠[]) :
    panelScore (xs.map (·.high)) ≤ panelScore (xs.map (·.actual)) ∧
    panelScore (xs.map (·.actual)) ≤ panelScore (xs.map (·.low)) := by
  have h := maxPenaltyInterval xs
  unfold panelScore
  grind

-- Arbitrary finite paths: scalar component net displacement bounded by sum of steps.
def scalarPathCost (prev : Rat) : List Rat → Rat
  | [] => 0
  | next::xs => ratAbs (next-prev)+scalarPathCost next xs

def pathEnd (prev : Rat) : List Rat → Rat
  | [] => prev
  | next::xs => pathEnd next xs

theorem scalarPathNetBound (xs : List Rat) (start : Rat) :
    ratAbs (pathEnd start xs-start) ≤ scalarPathCost start xs := by
  induction xs generalizing start with
  | nil => unfold pathEnd scalarPathCost ratAbs; split <;> grind
  | cons next rest ih =>
    simp only [pathEnd,scalarPathCost]
    have h := contrastTriangle start next (pathEnd next rest)
    have hnext := ih next
    grind

#print axioms aucPenaltyMonotone
#print axioms aucPenaltyBounds
#print axioms ratMaxMonotone
#print axioms maxPenaltyInterval
#print axioms panelInterval
#print axioms scalarPathNetBound


-- Finite weighted combination, each weight nonnegative, totals explicitly carried.
structure WeightedTotal where
  w : Rat
  total : Rat
  hw : 0≤w
  htotal : total=1

def mixtureWeight : List WeightedTotal → Rat
  | [] => 0
  | x::xs => x.w+mixtureWeight xs
def mixtureMass : List WeightedTotal → Rat
  | [] => 0
  | x::xs => x.w*x.total+mixtureMass xs

theorem mixtureMassPreserved (xs : List WeightedTotal) : mixtureMass xs=mixtureWeight xs := by
  induction xs with
  | nil => rfl
  | cons x rest ih => simp only [mixtureMass,mixtureWeight,x.htotal,Rat.mul_one,ih]

theorem mixtureNormalized (xs : List WeightedTotal) (h : mixtureWeight xs=1) : mixtureMass xs=1 := by
  rw [mixtureMassPreserved,h]

-- A missing distribution with positive weight makes the fixed-weight mixture undefined.
structure OptionalStratum where
  weight : Rat
  distribution : Option (List Rat)

def missingPositive : List OptionalStratum → Prop
  | [] => False
  | x::xs => (0<x.weight ∧ x.distribution=none) ∨ missingPositive xs

def mixtureDefined (xs : List OptionalStratum) : Prop := ¬ missingPositive xs

theorem missingPositiveBlocks (x : OptionalStratum) (xs : List OptionalStratum)
    (h : 0<x.weight) (hm : x.distribution=none) : ¬mixtureDefined (x::xs) := by
  intro hdef
  exact hdef (Or.inl ⟨h,hm⟩)

theorem zeroWeightMissingNeutral (x : OptionalStratum) (xs : List OptionalStratum)
    (hz : x.weight=0) : mixtureDefined (x::xs) ↔ mixtureDefined xs := by
  unfold mixtureDefined
  change ¬((0<x.weight ∧ x.distribution=none) ∨ missingPositive xs) ↔ ¬ missingPositive xs
  simp [hz]

#print axioms mixtureMassPreserved
#print axioms mixtureNormalized
#print axioms missingPositiveBlocks
#print axioms zeroWeightMissingNeutral


-- Summing component-wise net bounds gives the L1 trajectory bound.
-- The list is a fixed taxonomy; common horizon is an explicit separate condition.
structure ScalarTrace where
  start : Rat
  steps : List Rat

def traceNetSum : List ScalarTrace → Rat
  | [] => 0
  | t::ts => ratAbs (pathEnd t.start t.steps-t.start)+traceNetSum ts
def traceCostSum : List ScalarTrace → Rat
  | [] => 0
  | t::ts => scalarPathCost t.start t.steps+traceCostSum ts

theorem vectorPathNetBound (ts : List ScalarTrace) : traceNetSum ts/2≤traceCostSum ts/2 := by
  have h : traceNetSum ts≤traceCostSum ts := by
    induction ts with
    | nil => decide
    | cons t rest ih =>
      simp only [traceNetSum,traceCostSum]
      have ht := scalarPathNetBound t.steps t.start
      grind
  exact ratDivMonotone _ _ _ h (by decide)

-- If model and control each have normalized distributions, two turns' contrast
-- difference is bounded by the sum of their two inter-turn L1 changes.
-- Each component inequality, then aggregate by finite summation.
theorem contrastChangeBound (p1 p2 q1 q2 : Rat) :
    ratAbs ((p2-q2)-(p1-q1)) ≤ ratAbs (p2-p1)+ratAbs (q1-q2) := by
  have h := ratAbsTriangle (p2-p1) (q1-q2)
  have he : (p2-p1)+(q1-q2)=(p2-q2)-(p1-q1) := by grind
  rwa [he] at h

-- Convergence can fall below any finite requested bound even if dt≤1.
theorem convergenceUnboundedBelow (bound : Rat) :
    ∃ d0 dt c : Rat, 0<d0 ∧ d0≤1 ∧ 0≤dt ∧ dt≤1 ∧
      convergenceScore d0 dt=some c ∧ c<bound := by
  let k := ratAbs bound+2
  have hk : 1<k := by
    have h := ratAbsNonneg bound
    unfold k
    grind
  have hkp : 0<k := by grind
  have hd : 0<1/k := by
    rw [Rat.div_def,Rat.one_mul]
    exact Rat.inv_pos.mpr hkp
  have hdl : 1/k≤1 := (ratRatioBounds 1 k (by decide) (Rat.le_of_lt hk) hkp).2
  have hdiv : 1/(1/k)=k := by
    simp only [Rat.div_def,Rat.one_mul,Rat.inv_inv]
  refine ⟨1/k,1,1-k,hd,hdl,by decide,by decide,?_,?_⟩
  · simp [convergenceScore,Rat.ne_of_gt hd,hdiv]
  · have hh := ratAbsDominates bound
    unfold k
    grind

#print axioms vectorPathNetBound
#print axioms contrastChangeBound
#print axioms convergenceUnboundedBelow


-- First useful logical turn, 1-based; [] contributes the no-success sentinel.
def firstUseful : List Bool → Nat
  | [] => 1
  | true::_ => 1
  | false::xs => 1+firstUseful xs

def firstUsefulSupport : List (Option Bool) → List Nat
  | [] => [1]
  | some true::_ => [1]
  | some false::xs => (firstUsefulSupport xs).map (1+·)
  | none::xs => 1::(firstUsefulSupport xs).map (1+·)

-- A completion preserves observed booleans; unknown can resolve either way.
inductive TurnCompletion : List (Option Bool) → List Bool → Prop where
  | nil : TurnCompletion [] []
  | known (b : Bool) {xs ys} : TurnCompletion xs ys → TurnCompletion (some b::xs) (b::ys)
  | unknown (b : Bool) {xs ys} : TurnCompletion xs ys → TurnCompletion (none::xs) (b::ys)

theorem turnCompletionExists (xs : List (Option Bool)) : ∃ ys, TurnCompletion xs ys := by
  induction xs with
  | nil => exact ⟨[],.nil⟩
  | cons x rest ih =>
    obtain ⟨ys,hy⟩ := ih
    cases x with
    | none => exact ⟨false::ys,.unknown false hy⟩
    | some b => exact ⟨b::ys,.known b hy⟩

theorem firstUsefulCompletedInSupport {xs ys} (h : TurnCompletion xs ys) :
    firstUseful ys ∈ firstUsefulSupport xs := by
  induction h with
  | nil => simp [firstUseful,firstUsefulSupport]
  | known b h ih =>
    cases b <;> simp [firstUseful,firstUsefulSupport,List.mem_map,ih]
  | unknown b h ih =>
    cases b <;> simp [firstUseful,firstUsefulSupport,List.mem_map,ih]

theorem supportFirstUsefulAttainable (xs : List (Option Bool)) (k : Nat)
    (h : k ∈ firstUsefulSupport xs) : ∃ ys, TurnCompletion xs ys ∧ firstUseful ys=k := by
  induction xs generalizing k with
  | nil =>
    simp [firstUsefulSupport] at h
    exact ⟨[],.nil,h.symm⟩
  | cons x rest ih =>
    cases x with
    | none =>
      simp only [firstUsefulSupport,List.mem_cons,List.mem_map] at h
      rcases h with hk | ⟨j,hj,hk⟩
      · obtain ⟨ys,hy⟩ := turnCompletionExists rest
        exact ⟨true::ys,.unknown true hy,by simpa [firstUseful] using hk.symm⟩
      · obtain ⟨ys,hy,hv⟩ := ih j hj
        exact ⟨false::ys,.unknown false hy,by simp [firstUseful,hv,hk]⟩
    | some b =>
      cases b with
      | true =>
        simp [firstUsefulSupport] at h
        obtain ⟨ys,hy⟩ := turnCompletionExists rest
        exact ⟨true::ys,.known true hy,by simpa [firstUseful] using h.symm⟩
      | false =>
        simp only [firstUsefulSupport,List.mem_map] at h
        obtain ⟨j,hj,hk⟩ := h
        obtain ⟨ys,hy,hv⟩ := ih j hj
        exact ⟨false::ys,.known false hy,by simp [firstUseful,hv,hk]⟩

theorem firstUsefulSupportExact (xs : List (Option Bool)) (k : Nat) :
    k ∈ firstUsefulSupport xs ↔ ∃ ys, TurnCompletion xs ys ∧ firstUseful ys=k := by
  constructor
  · exact supportFirstUsefulAttainable xs k
  · intro ⟨ys,h,hk⟩
    rw [←hk]
    exact firstUsefulCompletedInSupport h

#print axioms turnCompletionExists
#print axioms firstUsefulCompletedInSupport
#print axioms supportFirstUsefulAttainable
#print axioms firstUsefulSupportExact


structure ContrastQuad where
  p1 : Rat
  p2 : Rat
  q1 : Rat
  q2 : Rat
  h1 : 0≤p1
  h2 : 0≤p2
  h3 : 0≤q1
  h4 : 0≤q2

def quadMass : List ContrastQuad → Rat
  | [] => 0
  | x::xs => x.p1+x.p2+x.q1+x.q2+quadMass xs

def deltaChangeSum : List ContrastQuad → Rat
  | [] => 0
  | x::xs => ratAbs ((x.p2-x.q2)-(x.p1-x.q1))+deltaChangeSum xs

theorem deltaChangeMassBound (xs : List ContrastQuad) : 0≤deltaChangeSum xs ∧ deltaChangeSum xs≤quadMass xs := by
  induction xs with
  | nil => decide
  | cons x rest ih =>
    simp only [deltaChangeSum,quadMass]
    have h := contrastChangeBound x.p1 x.p2 x.q1 x.q2
    have hp := ratAbsDifferenceBound x.p2 x.p1 x.h2 x.h1
    have hq := ratAbsDifferenceBound x.q1 x.q2 x.h3 x.h4
    have hn := ratAbsNonneg ((x.p2-x.q2)-(x.p1-x.q1))
    grind

-- All four fixed-taxonomy distributions have unit mass, so total=4.
theorem deltaChangeTwoBound (xs : List ContrastQuad) (h : quadMass xs=4) :
    0≤deltaChangeSum xs/2 ∧ deltaChangeSum xs/2≤2 := by
  have h2 := deltaChangeMassBound xs
  grind

-- For option incidence, denominator zero is undefined, never a zero rate.
def optionDeviation (q count total : Rat) : Option Rat :=
  if total=0 then none else some (q-count/total)

theorem optionDeviationUndefined (q count : Rat) : optionDeviation q count 0=none := by
  simp [optionDeviation]

theorem optionDeviationRange (q count total : Rat) (hq : 0≤q ∧ q≤1)
    (hc : 0≤count ∧ count≤total) (ht : 0<total) :
    ∃ dev : Rat, optionDeviation q count total=some dev ∧ -1≤dev ∧ dev≤1 := by
  have hh := ratRatioBounds count total hc.1 hc.2 ht
  refine ⟨q-count/total,?_,?_⟩
  · simp [optionDeviation,Rat.ne_of_gt ht]
  · grind

#print axioms deltaChangeMassBound
#print axioms deltaChangeTwoBound
#print axioms optionDeviationUndefined
#print axioms optionDeviationRange

end EPsi