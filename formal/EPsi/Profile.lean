import EPsi.Bounds
import EPsi.Dynamics
import EPsi.Projection
set_option warningAsError true
namespace EPsi

-- Algebra on supplied finite logit coordinates. This does not prove real log.
structure BranchLogits where
  tp : Rat
  tm : Rat
  fp : Rat
  fm : Rat
  wp : Rat
  wm : Rat
  c : Rat
  deriving DecidableEq

structure UpdateProfile where
  gt : Rat
  bt : Rat
  gf : Rat
  bf : Rat
  sw : Rat
  bw : Rat
  dc : Rat
  deriving DecidableEq

def profile (p0 : Rat) (x : BranchLogits) : UpdateProfile :=
  ⟨(x.tp-x.tm)/2,(x.tp+x.tm)/2-x.c,
   (x.fp-x.fm)/2,(x.fp+x.fm)/2-x.c,
   (x.wp-x.wm)/2,(x.wp+x.wm)/2-x.c,x.c-p0⟩

def unprofile (p0 : Rat) (x : UpdateProfile) : BranchLogits :=
  let c := p0+x.dc
  ⟨c+x.bt+x.gt,c+x.bt-x.gt,c+x.bf+x.gf,c+x.bf-x.gf,
   c+x.bw+x.sw,c+x.bw-x.sw,c⟩

theorem profileInverse (p0 : Rat) (x : BranchLogits) :
    unprofile p0 (profile p0 x)=x := by
  cases x
  simp [profile,unprofile]
  grind

theorem profileReverseInverse (p0 : Rat) (x : UpdateProfile) :
    profile p0 (unprofile p0 x)=x := by
  cases x
  simp [profile,unprofile]
  grind

theorem profileInjective (p0 : Rat) (x y : BranchLogits)
    (h : profile p0 x=profile p0 y) : x=y := by
  rw [←profileInverse p0 x,←profileInverse p0 y,h]

-- Four observed branches cannot identify bT and bF separately.
theorem fourBranchControlShift (tp tm fp fm c z : Rat) :
    (tp+tm)/2-(c+z)=((tp+tm)/2-c)-z ∧
    (fp+fm)/2-(c+z)=((fp+fm)/2-c)-z ∧
    (((tp+tm)/2-(c+z))-((fp+fm)/2-(c+z))) =
      (((tp+tm)/2-c)-((fp+fm)/2-c)) := by grind

theorem fourBranchNonIdentification :
    ∃ x y : BranchLogits, x.tp=y.tp ∧ x.tm=y.tm ∧ x.fp=y.fp ∧ x.fm=y.fm ∧
      (profile 0 x).bt≠(profile 0 y).bt ∧ (profile 0 x).bf≠(profile 0 y).bf ∧
      (profile 0 x).bt-(profile 0 x).bf=(profile 0 y).bt-(profile 0 y).bf := by
  refine ⟨⟨1,2,3,4,0,0,0⟩,⟨1,2,3,4,0,0,1⟩,?_⟩
  decide +kernel

-- Equal-cost independent unit-variance scenario, not an empirical optimum.
def repeatObjective (m : Rat) : Rat := (6+m)*(1/2+1/m)

theorem repeatObjectiveGap (m : Rat) (hm : 0<m) :
    (repeatObjective m-15/2)*(2*m)=(m-3)*(m-4) := by
  unfold repeatObjective
  have h := Rat.div_mul_cancel (a:=(1:Rat)) (Rat.ne_of_gt hm)
  grind

theorem repeatObjectiveMin (m : Nat) (hm : 0<m) :
    (15/2:Rat)≤repeatObjective m := by
  have hpos : (0:Rat)<(m:Rat) := by exact_mod_cast hm
  have h2 : (0:Rat)<2*(m:Rat) := by grind
  have h := repeatObjectiveGap m hpos
  have hn : (0:Rat)≤((m:Rat)-3)*((m:Rat)-4) := by
    by_cases h : m≤3
    · have h3 : (m:Rat)≤3 := by exact_mod_cast h
      have hh := Rat.mul_nonneg (show 0≤3-(m:Rat) by grind) (show 0≤4-(m:Rat) by grind)
      grind
    · have h4 : (4:Rat)≤(m:Rat) := by exact_mod_cast (show 4≤m by omega)
      exact Rat.mul_nonneg (by grind) (by grind)
  have hh : (15/2:Rat)*(2*(m:Rat))≤repeatObjective m*(2*(m:Rat)) := by grind
  exact Rat.le_of_mul_le_mul_right hh h2

theorem repeatObjectiveThreeFour :
    repeatObjective 3=15/2 ∧ repeatObjective 4=15/2 := by decide +kernel

-- Mean-level covariance block: A=(1+5tau)/6, C=control mean variance.
-- Positive C permits square completion without any division by zero.
def meanQuad (a c d x y : Rat) : Rat := a*x*x+2*d*x*y+c*y*y

theorem meanQuadSquare (a c d x y : Rat) (_hc : 0<c) :
    c*meanQuad a c d x y = (c*y+d*x)*(c*y+d*x)+(a*c-d*d)*x*x := by
  unfold meanQuad
  grind

theorem meanQuadNonnegative (a c d : Rat) (hc : 0<c) (hdet : d*d≤a*c) (x y : Rat) :
    0≤meanQuad a c d x y := by
  have h := meanQuadSquare a c d x y hc
  have h1 := Rat.mul_nonneg (show 0≤a*c-d*d by grind) (ratSquareNonnegative x)
  have h2 := ratSquareNonnegative (c*y+d*x)
  have hh : (0:Rat)*c≤meanQuad a c d x y*c := by grind
  exact Rat.le_of_mul_le_mul_right hh hc

theorem meanQuadDetNecessary (a c d : Rat) (hc : 0<c)
    (h : ∀ x y, 0≤meanQuad a c d x y) : d*d≤a*c := by
  have h0 := h c (-d)
  unfold meanQuad at h0
  have hh : (d*d)*c≤(a*c)*c := by grind
  exact Rat.le_of_mul_le_mul_right hh hc

theorem meanQuadPSD (a c d : Rat) (hc : 0<c) :
    (∀ x y, 0≤meanQuad a c d x y) ↔ d*d≤a*c := by
  exact ⟨meanQuadDetNecessary a c d hc,meanQuadNonnegative a c d hc⟩

theorem controlMeanPositive (rho m : Rat) (hr : 0≤rho) (hr1 : rho≤1) (hm : 0<m) :
    0<rho+(1-rho)/m := by
  have he : (rho+(1-rho)/m)*m=rho*m+1-rho := by
    have := Rat.div_mul_cancel (a:=1-rho) (Rat.ne_of_gt hm)
    grind
  have hh : 0≤rho*m := Rat.mul_nonneg hr (by grind)
  by_cases h : rho=1
  · rw [h]; grind
  · have hh2 : (0:Rat)<rho*m+1-rho := by grind
    have hp : (0:Rat)*m<(rho+(1-rho)/m)*m := by grind
    exact Rat.lt_of_mul_lt_mul_right hp (by grind)

theorem meanBlockPSDCondition (tau c delta : Rat) (hc : 0<c) :
    (∀ x y, 0≤meanQuad ((1+5*tau)/6) c delta x y) ↔
      6*delta*delta≤(1+5*tau)*c := by
  rw [meanQuadPSD _ _ _ hc]
  grind

def biasVariance (tau c delta : Rat) : Rat := (1+tau)/2+c-2*delta
def biasCovariance (tau c delta : Rat) : Rat := tau+c-2*delta

theorem biasMomentsBounds (tau c delta : Rat) (ht : tau≤1) (hc : 0<c)
    (hdet : 6*delta*delta≤(1+5*tau)*c) :
    0≤biasVariance tau c delta ∧
    -(biasVariance tau c delta)≤biasCovariance tau c delta ∧
    biasCovariance tau c delta≤biasVariance tau c delta := by
  have h := (meanBlockPSDCondition tau c delta hc).mpr hdet 1 (-1)
  unfold meanQuad at h
  unfold biasVariance biasCovariance
  grind

theorem commonControlCorrelationExample :
    biasCovariance 0 (1/3) 0 / biasVariance 0 (1/3) 0 = 2/5 := by decide +kernel

-- Nominal alpha is not constrained to [0,1]. Expected disagreement zero
-- is undefined rather than automatically perfect agreement.
def agreementAlpha (obs exp : Rat) : Option Rat :=
  if exp=0 then none else some (1-obs/exp)

theorem agreementUndefined (obs : Rat) : agreementAlpha obs 0=none := by
  simp [agreementAlpha]

theorem agreementUpper (obs exp : Rat) (ho : 0≤obs) (he : 0<exp) :
    1-obs/exp≤1 := by
  have h : 0≤obs/exp := by
    rw [Rat.div_def]
    exact Rat.mul_nonneg ho (Rat.le_of_lt (Rat.inv_pos.mpr he))
  grind

theorem agreementPerfect (exp : Rat) (he : 0<exp) : agreementAlpha 0 exp=some 1 := by
  unfold agreementAlpha
  simp only [Rat.ne_of_gt he,ite_false,Option.some.injEq]
  rw [Rat.div_def]
  grind

theorem agreementNegativeExample : agreementAlpha 1 (2/3)=some (-1/2) := by decide +kernel

#print axioms profileInverse
#print axioms profileReverseInverse
#print axioms profileInjective
#print axioms fourBranchControlShift
#print axioms fourBranchNonIdentification
#print axioms repeatObjectiveGap
#print axioms repeatObjectiveMin
#print axioms repeatObjectiveThreeFour
#print axioms meanQuadSquare
#print axioms meanQuadNonnegative
#print axioms meanQuadDetNecessary
#print axioms meanQuadPSD
#print axioms controlMeanPositive
#print axioms meanBlockPSDCondition
#print axioms biasMomentsBounds
#print axioms commonControlCorrelationExample
#print axioms agreementUndefined
#print axioms agreementUpper
#print axioms agreementPerfect
#print axioms agreementNegativeExample

theorem repeatObjectiveOnlyMinima (m : Nat) (hm : 0<m) :
    repeatObjective m=15/2 ↔ m=3 ∨ m=4 := by
  constructor
  · intro he
    have hp : (0:Rat)<(m:Rat) := by exact_mod_cast hm
    have hh := repeatObjectiveGap m hp
    rw [he] at hh
    by_cases h3 : m=3
    · exact Or.inl h3
    · right
      have h3r : (m:Rat)≠3 := by exact_mod_cast h3
      have h4r : (m:Rat)=4 := by grind
      exact_mod_cast h4r
  · intro h
    rcases h with h | h <;> subst m <;> decide +kernel

-- Exact block covariance decomposition. Arbitrary finite rational vectors.
def sumProfile : List Rat → Rat
  | [] => 0
  | x::xs => x+sumProfile xs

def squaresProfile : List Rat → Rat
  | [] => 0
  | x::xs => x*x+squaresProfile xs

def centeredSquaresProfile (u : Rat) : List Rat → Rat
  | [] => 0
  | x::xs => (x-u)*(x-u)+centeredSquaresProfile u xs

theorem centeredSquaresNonnegative (u : Rat) (xs : List Rat) :
    0≤centeredSquaresProfile u xs := by
  induction xs with
  | nil => simp [centeredSquaresProfile]
  | cons x xs ih =>
    simp only [centeredSquaresProfile]
    have := ratSquareNonnegative (x-u)
    grind

theorem centeredSquaresIdentity (u : Rat) (xs : List Rat) :
    centeredSquaresProfile u xs=squaresProfile xs-2*u*sumProfile xs+(xs.length:Rat)*u*u := by
  induction xs with
  | nil => simp [centeredSquaresProfile,squaresProfile,sumProfile]; grind
  | cons x xs ih =>
    simp only [centeredSquaresProfile,squaresProfile,sumProfile,List.length_cons,ih]
    have hlen : (((xs.length+1):Nat):Rat)=(xs.length:Rat)+1 := by exact_mod_cast (show xs.length+1=xs.length+1 by rfl)
    rw [hlen]
    grind

theorem meanCenteredIdentity (xs : List Rat) (hn : 0<xs.length) :
    centeredSquaresProfile (sumProfile xs/(xs.length:Rat)) xs =
      squaresProfile xs - (sumProfile xs*sumProfile xs)/(xs.length:Rat) := by
  rw [centeredSquaresIdentity]
  have hpos : (0:Rat)<(xs.length:Rat) := by exact_mod_cast hn
  have hnz := Rat.ne_of_gt hpos
  have h1 := Rat.div_mul_cancel (a:=sumProfile xs) hnz
  have h2 := Rat.div_mul_cancel (a:=sumProfile xs*sumProfile xs) hnz
  have h : (squaresProfile xs-2*(sumProfile xs/(xs.length:Rat))*sumProfile xs+(xs.length:Rat)*(sumProfile xs/(xs.length:Rat))*(sumProfile xs/(xs.length:Rat)))*(xs.length:Rat)
       = (squaresProfile xs-(sumProfile xs*sumProfile xs)/(xs.length:Rat))*(xs.length:Rat) := by grind
  grind

def equicorrelationQuad (tau rho delta : Rat) (tx cx : List Rat) : Rat :=
    (1-tau)*squaresProfile tx+tau*(sumProfile tx)*(sumProfile tx)
    +(1-rho)*squaresProfile cx+rho*(sumProfile cx)*(sumProfile cx)
    +2*delta*(sumProfile tx)*(sumProfile cx)

theorem blockQuadDecomposition (tau rho delta : Rat) (tx cx : List Rat)
    (ht : tx.length=6) (hc : 0<cx.length) :
    equicorrelationQuad tau rho delta tx cx =
      (1-tau)*centeredSquaresProfile (sumProfile tx/6) tx+
      (1-rho)*centeredSquaresProfile (sumProfile cx/(cx.length:Rat)) cx+
      meanQuad ((1+5*tau)/6) (rho+(1-rho)/(cx.length:Rat)) delta (sumProfile tx) (sumProfile cx) := by
  have htpos : 0<tx.length := by omega
  have h := meanCenteredIdentity tx htpos
  rw [ht] at h
  have h6 : ((6:Nat):Rat)=6 := by decide
  rw [h6] at h
  have h' := meanCenteredIdentity cx hc
  rw [h,h']
  unfold equicorrelationQuad meanQuad
  have hpos : (0:Rat)<(cx.length:Rat) := by exact_mod_cast hc
  have h1 := Rat.div_mul_cancel (a:=sumProfile cx*sumProfile cx) (Rat.ne_of_gt hpos)
  have h2 := Rat.div_mul_cancel (a:=1-rho) (Rat.ne_of_gt hpos)
  grind

theorem blockQuadPSD (tau rho delta : Rat) (tx cx : List Rat) (ht : tx.length=6)
    (hc : 0<cx.length) (ht1 : tau≤1) (hr : 0≤rho) (hr1 : rho≤1)
    (hdet : 6*delta*delta≤(1+5*tau)*(rho+(1-rho)/(cx.length:Rat))) :
    0≤equicorrelationQuad tau rho delta tx cx := by
  rw [blockQuadDecomposition tau rho delta tx cx ht hc]
  have hpos : (0:Rat)<(cx.length:Rat) := by exact_mod_cast hc
  have ha := Rat.mul_nonneg (show 0≤1-tau by grind) (centeredSquaresNonnegative (sumProfile tx/6) tx)
  have hb := Rat.mul_nonneg (show 0≤1-rho by grind) (centeredSquaresNonnegative (sumProfile cx/(cx.length:Rat)) cx)
  have hh := (meanBlockPSDCondition tau _ delta (controlMeanPositive rho _ hr hr1 hpos)).mpr hdet (sumProfile tx) (sumProfile cx)
  grind

#print axioms repeatObjectiveOnlyMinima
#print axioms centeredSquaresNonnegative
#print axioms centeredSquaresIdentity
#print axioms meanCenteredIdentity
#print axioms blockQuadDecomposition
#print axioms blockQuadPSD


theorem sumProfileReplicate (n : Nat) (x : Rat) :
    sumProfile (List.replicate n x)=(n:Rat)*x := by
  induction n with
  | zero => simp [sumProfile]
  | succ n ih =>
    simp only [List.replicate_succ,sumProfile,ih]
    have hn : (((n+1):Nat):Rat)=(n:Rat)+1 := by exact_mod_cast (show n+1=n+1 by rfl)
    rw [hn]
    grind

theorem centeredProfileReplicate (n : Nat) (x : Rat) :
    centeredSquaresProfile x (List.replicate n x)=0 := by
  induction n with
  | zero => simp [centeredSquaresProfile]
  | succ n ih =>
    simp only [List.replicate_succ,centeredSquaresProfile,ih]
    grind

theorem blockQuadNecessity (tau rho delta : Rat) (m : Nat) (hm : 0<m)
    (hr : 0≤rho) (hr1 : rho≤1)
    (h : ∀ tx cx : List Rat, tx.length=6 → cx.length=m →
      0≤equicorrelationQuad tau rho delta tx cx) :
      6*delta*delta≤(1+5*tau)*(rho+(1-rho)/(m:Rat)) := by
  have hmpos : (0:Rat)<(m:Rat) := by exact_mod_cast hm
  have hc := controlMeanPositive rho (m:Rat) hr hr1 hmpos
  apply (meanBlockPSDCondition tau _ delta hc).mp
  intro x y
  let tx := List.replicate 6 (x/6)
  let cx := List.replicate m (y/(m:Rat))
  have htlen : tx.length=6 := by simp [tx]
  have hclen : cx.length=m := by simp [cx]
  have hsx : sumProfile tx=x := by
    unfold tx
    rw [sumProfileReplicate]
    have : ((6:Nat):Rat)=6 := by decide
    rw [this,Rat.mul_comm 6]
    exact Rat.div_mul_cancel (a:=x) (by decide)
  have hsy : sumProfile cx=y := by
    unfold cx
    rw [sumProfileReplicate,Rat.mul_comm (m:Rat)]
    exact Rat.div_mul_cancel (a:=y) (Rat.ne_of_gt hmpos)
  have hb := h tx cx htlen hclen
  rw [blockQuadDecomposition tau rho delta tx cx htlen (by omega),hclen,hsx,hsy] at hb
  have htx : centeredSquaresProfile (x/6) tx=0 := centeredProfileReplicate 6 (x/6)
  have hcx : centeredSquaresProfile (y/(m:Rat)) cx=0 := centeredProfileReplicate m (y/(m:Rat))
  rw [htx,hcx] at hb
  grind

theorem blockQuadPSDExactly (tau rho delta : Rat) (m : Nat) (hm : 0<m)
    (ht1 : tau≤1) (hr : 0≤rho) (hr1 : rho≤1) :
    (∀ tx cx : List Rat, tx.length=6 → cx.length=m →
      0≤equicorrelationQuad tau rho delta tx cx) ↔
      6*delta*delta≤(1+5*tau)*(rho+(1-rho)/(m:Rat)) := by
  constructor
  · exact blockQuadNecessity tau rho delta m hm hr hr1
  · intro h tx cx ht hc
    apply blockQuadPSD tau rho delta tx cx ht (by omega) ht1 hr hr1
    rw [hc]
    exact h

#print axioms sumProfileReplicate
#print axioms centeredProfileReplicate
#print axioms blockQuadNecessity
#print axioms blockQuadPSDExactly


-- Discrete balanced accuracy bound and attainable Bayes rule. The input
-- is a fully specified pair of population mass vectors on a common support.
def classifiedMass (xs : List ProbPair) (rule : ProbPair → Bool) : Rat :=
  match xs with
  | [] => 0
  | p::rest => (if rule p then p.q else p.p)+classifiedMass rest rule

def bayesRule (p : ProbPair) : Bool := decide (p.p≤p.q)

theorem classifiedMassBound (xs : List ProbPair) (r : ProbPair → Bool) :
    2*classifiedMass xs r≤pairLeft xs+pairRight xs+absDiffSum xs := by
  induction xs with
  | nil => simp [classifiedMass,pairLeft,pairRight,absDiffSum] <;> grind
  | cons p xs ih =>
    simp only [classifiedMass,pairLeft,pairRight,absDiffSum]
    have h := ratAbsDominates (p.p-p.q)
    split <;> grind

theorem bayesMassExact (xs : List ProbPair) :
    2*classifiedMass xs bayesRule=pairLeft xs+pairRight xs+absDiffSum xs := by
  induction xs with
  | nil => simp [classifiedMass,pairLeft,pairRight,absDiffSum] <;> grind
  | cons p xs ih =>
    simp only [classifiedMass,pairLeft,pairRight,absDiffSum,bayesRule,ratAbs,decide_eq_true_eq]
    split <;> split <;> grind

theorem balancedAccuracyBound (xs : List ProbPair) (r : ProbPair → Bool)
    (hp : pairLeft xs=1) (hq : pairRight xs=1) :
    classifiedMass xs r/2≤(1+absDiffSum xs/2)/2 := by
  have h := classifiedMassBound xs r
  grind

theorem balancedAccuracyAttained (xs : List ProbPair)
    (hp : pairLeft xs=1) (hq : pairRight xs=1) :
    classifiedMass xs bayesRule/2=(1+absDiffSum xs/2)/2 := by
  have h := bayesMassExact xs
  grind

#print axioms classifiedMassBound
#print axioms bayesMassExact
#print axioms balancedAccuracyBound
#print axioms balancedAccuracyAttained

end EPsi
