import EPsi.Bounds
set_option warningAsError true
namespace EPsi

def finiteScores : List (Option Rat) → List Rat
  | [] => []
  | none::xs => finiteScores xs
  | some x::xs => x::finiteScores xs

def earlyCount : List (Option Rat) → Nat
  | [] => 0
  | none::xs => 1+earlyCount xs
  | some _::xs => earlyCount xs

theorem finiteEarlyPartition (xs : List (Option Rat)) :
    (finiteScores xs).length+earlyCount xs=xs.length := by
  induction xs with
  | nil => rfl
  | cons x rest ih =>
    cases x <;> simp only [finiteScores,earlyCount,List.length_cons] <;> omega

-- Sorting finite numerical scores changes no cardinality. Index k is 1-based.
def finiteRank (xs : List (Option Rat)) (k : Nat) : Option Rat :=
  if k=0 then none else ((finiteScores xs).mergeSort (fun a b => decide (a≤b)))[k-1]?

theorem finiteRankNoneIff (xs : List (Option Rat)) (k : Nat) (hk : 0<k) :
    finiteRank xs k=none ↔ (finiteScores xs).length<k := by
  simp only [finiteRank,Nat.ne_of_gt hk,ite_false,List.getElem?_eq_none_iff,List.length_mergeSort]
  omega

theorem finiteRankExistsIff (xs : List (Option Rat)) (k : Nat) (hk : 0<k) :
    finiteRank xs k≠none ↔ earlyCount xs+k≤xs.length := by
  have hp := finiteEarlyPartition xs
  have h := finiteRankNoneIff xs k hk
  rw [ne_eq,h]
  omega

theorem finiteRankSpecIff (xs : List (Option Rat)) (k : Nat) (hk : 0<k) (hk2 : k≤xs.length) :
    finiteRank xs k≠none ↔ earlyCount xs≤xs.length-k := by
  rw [finiteRankExistsIff xs k hk]
  omega

-- Gamma numerator is nonnegative, at most denominator, when the kth score
-- actually belongs to the tie block. g=above, t=tied, rank is 1-based.
theorem tieGammaNumerator (n k g t : Nat)
    (h1 : k+g≤n) (h2 : n<k+g+t) :
    0<n+1-k-g ∧ n+1-k-g≤1+t := by omega

theorem tieGammaBounds (n k g t : Nat) (h1 : k+g≤n) (h2 : n<k+g+t) :
    (0:Rat) ≤ ((n+1-k-g : Nat):Rat)/((1+t : Nat):Rat) ∧
      (((n+1-k-g : Nat):Rat)/((1+t : Nat):Rat))≤1 := by
  have h := tieGammaNumerator n k g t h1 h2
  have hden : (0:Rat)<((1+t : Nat):Rat) := by
    exact_mod_cast (show 0<1+t by omega)
  apply ratRatioBounds
  · exact_mod_cast (show 0≤n+1-k-g by omega)
  · exact_mod_cast h.2
  · exact hden

#print axioms finiteEarlyPartition
#print axioms finiteRankNoneIff
#print axioms finiteRankExistsIff
#print axioms finiteRankSpecIff
#print axioms tieGammaNumerator
#print axioms tieGammaBounds

-- At a valid finite kth tie, 0<gamma<1 (not merely closed unit interval).
theorem tieGammaStrict (n k g t : Nat) (h1 : k+g≤n) (h2 : n<k+g+t) :
    let gamma := (((n+1-k-g : Nat):Rat)/((1+t : Nat):Rat))
    0<gamma ∧ gamma<1 := by
  have hn : (0:Rat)<((n+1-k-g : Nat):Rat) := by exact_mod_cast (show 0<n+1-k-g by omega)
  have hd : (0:Rat)<((1+t : Nat):Rat) := by exact_mod_cast (show 0<1+t by omega)
  have hlt : (((n+1-k-g : Nat):Rat))<((1+t : Nat):Rat) := by exact_mod_cast (show n+1-k-g<1+t by omega)
  constructor
  · rw [Rat.div_def]
    exact Rat.mul_pos hn (Rat.inv_pos.mpr hd)
  · apply (Rat.div_lt_iff hd).mpr
    simpa [Rat.one_mul] using hlt

#print axioms tieGammaStrict


-- The tie randomization identity is a conditional count identity only.
-- A marginal probabilistic guarantee additionally needs exchangeability.
theorem tieGammaMass (n k g t : Nat) (h1 : k+g≤n) :
    (g:Rat) + ((1+t : Nat):Rat) * (((n+1-k-g : Nat):Rat)/((1+t : Nat):Rat))
      = ((n+1-k : Nat):Rat) := by
  have hd : (0:Rat)<((1+t : Nat):Rat) := by
    exact_mod_cast (show 0<1+t by omega)
  have he : g+(n+1-k-g)=n+1-k := by omega
  have hr : (g:Rat)+((n+1-k-g : Nat):Rat)=((n+1-k : Nat):Rat) := by exact_mod_cast he
  rw [Rat.mul_comm ((1+t : Nat):Rat), Rat.div_mul_cancel (Rat.ne_of_gt hd)]
  exact hr

def ppvDen (p s f : Rat) : Rat := p*s+(1-p)*f
def ppv (p s f : Rat) : Option Rat :=
  if ppvDen p s f=0 then none else some (p*s/ppvDen p s f)

theorem ppvDenNonnegative (p s f : Rat) (hp : 0≤p) (hp1 : p≤1)
    (hs : 0≤s) (hf : 0≤f) : 0≤ppvDen p s f := by
  unfold ppvDen
  have h1 := Rat.mul_nonneg hp hs
  have h2 := Rat.mul_nonneg (show 0≤1-p by grind) hf
  grind

theorem ppvDenZeroIff (p s f : Rat) (hp : 0≤p) (hp1 : p≤1)
    (hs : 0≤s) (hf : 0≤f) :
    ppvDen p s f=0 ↔ p*s=0 ∧ (1-p)*f=0 := by
  unfold ppvDen
  have h1 := Rat.mul_nonneg hp hs
  have h2 := Rat.mul_nonneg (show 0≤1-p by grind) hf
  grind

theorem ppvUndefinedIff (p s f : Rat) : ppv p s f=none ↔ ppvDen p s f=0 := by
  unfold ppv
  split <;> simp_all

theorem ppvRange (p s f : Rat) (hp : 0≤p) (hp1 : p≤1)
    (hs : 0≤s) (hf : 0≤f) (hd : 0<ppvDen p s f) :
    0≤p*s/ppvDen p s f ∧ p*s/ppvDen p s f≤1 := by
  apply ratRatioBounds
  · exact Rat.mul_nonneg hp hs
  · unfold ppvDen
    have := Rat.mul_nonneg (show 0≤1-p by grind) hf
    grind
  · exact hd

theorem ppvRareExample : ppv (1/100) (4/5) (1/10)=some (8/107) := by decide +kernel

-- Inclusive lower binomial tail on the Bernoulli recursion. Here k is a
-- natural count cutoff, so the negative cutoff is represented separately.
def binLower : Nat → Nat → Rat → Rat
  | 0, _, _ => 1
  | n+1, 0, p => (1-p)*binLower n 0 p
  | n+1, k+1, p => (1-p)*binLower n (k+1) p+p*binLower n k p

theorem binLowerRange (n k : Nat) (p : Rat) (h0 : 0≤p) (h1 : p≤1) :
    0≤binLower n k p ∧ binLower n k p≤1 := by
  induction n generalizing k with
  | zero => simp [binLower] <;> decide
  | succ n ih =>
    have hq : 0≤1-p := by grind
    cases k with
    | zero =>
      simp only [binLower]
      have h := ih 0
      constructor
      · exact Rat.mul_nonneg hq h.1
      · have hb := Rat.mul_le_mul_of_nonneg_left h.2 hq
        grind
    | succ k =>
      simp only [binLower]
      have h := ih (k+1)
      have ht := ih k
      have ha := Rat.mul_nonneg hq h.1
      have hb := Rat.mul_nonneg h0 ht.1
      have hc := Rat.mul_le_mul_of_nonneg_left h.2 hq
      have he := Rat.mul_le_mul_of_nonneg_left ht.2 h0
      grind

theorem binLowerFull (n k : Nat) (p : Rat) (hk : n≤k) :
    binLower n k p=1 := by
  induction n generalizing k with
  | zero => rfl
  | succ n ih =>
    cases k with
    | zero => omega
    | succ k =>
      simp only [binLower,ih k (by omega),ih (k+1) (by omega)]
      grind

theorem binLowerMonoCount (n k : Nat) (p : Rat) (h0 : 0≤p) (h1 : p≤1) :
    binLower n k p≤binLower n (k+1) p := by
  induction n generalizing k with
  | zero => simp [binLower] <;> decide
  | succ n ih =>
    have hq : 0≤1-p := by grind
    cases k with
    | zero =>
      simp only [binLower]
      have ha := Rat.mul_le_mul_of_nonneg_left (ih 0) hq
      have hb := Rat.mul_nonneg h0 (binLowerRange n 0 p h0 h1).1
      grind
    | succ k =>
      simp only [binLower]
      have ha := Rat.mul_le_mul_of_nonneg_left (ih (k+1)) hq
      have hb := Rat.mul_le_mul_of_nonneg_left (ih k) h0
      grind

#print axioms tieGammaMass
#print axioms ppvDenNonnegative
#print axioms ppvDenZeroIff
#print axioms ppvUndefinedIff
#print axioms ppvRange
#print axioms ppvRareExample
#print axioms binLowerRange
#print axioms binLowerFull
#print axioms binLowerMonoCount


theorem sortedFiniteLength (xs : List (Option Rat)) :
    ((finiteScores xs).mergeSort (fun a b => decide (a≤b))).length=(finiteScores xs).length := by
  exact List.length_mergeSort _

theorem sortedFinitePerm (xs : List (Option Rat)) :
    ((finiteScores xs).mergeSort (fun a b => decide (a≤b))).Perm (finiteScores xs) :=
  List.mergeSort_perm _ _

theorem sortedFiniteOrder (xs : List (Option Rat)) :
    List.Pairwise (fun a b => decide (a≤b)=true) ((finiteScores xs).mergeSort (fun a b => decide (a≤b))) := by
  apply List.pairwise_mergeSort
  · intro a b c hab hbc
    simp only [decide_eq_true_eq] at *
    grind
  · intro a b
    simp only [Bool.or_eq_true, decide_eq_true_eq]
    grind

theorem binLowerAntiProbability (n k : Nat) (p q : Rat)
    (hp : 0≤p) (hpq : p≤q) (hq : q≤1) :
    binLower n k q≤binLower n k p := by
  induction n generalizing k with
  | zero => simp [binLower]
  | succ n ih =>
    have hq0 : 0≤q := by grind
    have hp1 : p≤1 := by grind
    have hw : 0≤1-q := by grind
    cases k with
    | zero =>
      simp only [binLower]
      have h := Rat.mul_le_mul_of_nonneg_left (ih 0) hw
      have hb := Rat.mul_le_mul_of_nonneg_right (show 1-q≤1-p by grind) (binLowerRange n 0 p hp hp1).1
      grind
    | succ k =>
      simp only [binLower]
      have h := Rat.mul_le_mul_of_nonneg_left (ih (k+1)) hw
      have hb := Rat.mul_le_mul_of_nonneg_left (ih k) hq0
      have hm := binLowerMonoCount n k p hp hp1
      have hd := Rat.mul_nonneg (show 0≤q-p by grind) (show 0≤binLower n (k+1) p-binLower n k p by grind)
      have hr : (1-q)*binLower n (k+1) p+q*binLower n k p≤(1-p)*binLower n (k+1) p+p*binLower n k p := by grind
      grind

-- Threshold comparison for the upper CP bound using inclusive lower tail.
-- The inversion/coverage claim requires a separate sampling theorem.
def upperAccept (n k : Nat) (limit tail : Rat) : Prop :=
  limit=1 ∨ (k<n ∧ binLower n k limit≤tail)

theorem upperAcceptWeakerCount (n k : Nat) (limit tail : Rat)
    (h0 : 0≤limit) (h1 : limit≤1) :
    upperAccept n (k+1) limit tail → upperAccept n k limit tail := by
  unfold upperAccept
  intro h
  rcases h with h | h
  · exact Or.inl h
  · right
    have hm := binLowerMonoCount n k limit h0 h1
    constructor
    · omega
    · grind

theorem upperAcceptWeakerLimit (n k : Nat) (p q tail : Rat)
    (hp : 0≤p) (hpq : p≤q) (hq : q≤1) :
    upperAccept n k p tail → upperAccept n k q tail := by
  unfold upperAccept
  intro h
  rcases h with h | h
  · left; grind
  · right
    exact ⟨h.1, by have := binLowerAntiProbability n k p q hp hpq hq; grind⟩

#print axioms sortedFiniteLength
#print axioms sortedFinitePerm
#print axioms sortedFiniteOrder
#print axioms binLowerAntiProbability
#print axioms upperAcceptWeakerCount
#print axioms upperAcceptWeakerLimit


-- The complementary upper tail is the lower tail of failures.
def binUpper (n k : Nat) (p : Rat) : Rat := binLower n (n-k) (1-p)

def lowerAccept (n k : Nat) (limit tail : Rat) : Prop :=
  limit=0 ∨ (0<k ∧ binUpper n k limit≤tail)

theorem lowerAcceptReflection (n k : Nat) (limit tail : Rat) (hk : k≤n) :
    lowerAccept n k limit tail ↔ upperAccept n (n-k) (1-limit) tail := by
  unfold lowerAccept upperAccept binUpper
  have hn : (0<k ↔ n-k<n) := by omega
  rw [←hn]
  grind

theorem lowerAcceptStrongerCount (n k : Nat) (limit tail : Rat)
    (hk : k<n) (h0 : 0≤limit) (h1 : limit≤1) :
    lowerAccept n k limit tail → lowerAccept n (k+1) limit tail := by
  rw [lowerAcceptReflection n k limit tail (by omega), lowerAcceptReflection n (k+1) limit tail (by omega)]
  have he : n-k=n-(k+1)+1 := by omega
  rw [he]
  apply upperAcceptWeakerCount
  · grind
  · grind

theorem lowerAcceptWeakerLimit (n k : Nat) (p q tail : Rat)
    (hk : k≤n) (hp : 0≤p) (hpq : p≤q) (hq : q≤1) :
    lowerAccept n k q tail → lowerAccept n k p tail := by
  rw [lowerAcceptReflection n k q tail hk, lowerAcceptReflection n k p tail hk]
  apply upperAcceptWeakerLimit <;> grind

theorem upperAcceptCountMono (n x y : Nat) (limit tail : Rat) (hxy : x≤y)
    (h0 : 0≤limit) (h1 : limit≤1) :
    upperAccept n y limit tail → upperAccept n x limit tail := by
  induction y with
  | zero =>
    have : x=0 := by omega
    subst x
    exact id
  | succ y ih =>
    by_cases h : x=y+1
    · subst x; exact id
    · intro hy
      exact ih (by omega) (upperAcceptWeakerCount n y limit tail h0 h1 hy)

-- Worst-case missing verdicts must include every unresolved potential error.
theorem upperAcceptMissingRobust (n x missing resolved : Nat) (limit tail : Rat)
    (hr : resolved≤missing) (h0 : 0≤limit) (h1 : limit≤1) :
    upperAccept n (x+missing) limit tail → upperAccept n (x+resolved) limit tail := by
  apply upperAcceptCountMono n (x+resolved) (x+missing) limit tail (by omega) h0 h1

-- The two-score exact example: opening probability and joint adverse mass
-- differ from conditional adverse risk. It is not a general sampling proof.
theorem conditionalRiskExample :
    (1/2:Rat)*(1/2) = 1/4 ∧ (1/4:Rat)/(1/2)=1/2 ∧ (1/4:Rat)<1/2 := by decide +kernel

#print axioms lowerAcceptReflection
#print axioms lowerAcceptStrongerCount
#print axioms lowerAcceptWeakerLimit
#print axioms upperAcceptCountMono
#print axioms upperAcceptMissingRobust
#print axioms conditionalRiskExample


-- Pólya urn one-step transition weights, for positive beta shape parameters.
theorem urnStepNormalized (a b : Rat) (ha : 0<a) (hb : 0<b) :
    a/(a+b)+b/(a+b)=1 := by
  have hd : 0<a+b := by grind
  have h : (a/(a+b)+b/(a+b))*(a+b)=a+b := by
    have h1 := Rat.div_mul_cancel (a:=a) (Rat.ne_of_gt hd)
    have h2 := Rat.div_mul_cancel (a:=b) (Rat.ne_of_gt hd)
    grind
  have hx : (a/(a+b)+b/(a+b))*(a+b)=1*(a+b) := by grind
  grind

theorem urnStepBounds (a b : Rat) (ha : 0<a) (hb : 0<b) :
    (0≤a/(a+b) ∧ a/(a+b)≤1) ∧ (0≤b/(a+b) ∧ b/(a+b)≤1) := by
  have hd : 0<a+b := by grind
  exact ⟨ratRatioBounds a (a+b) (by grind) (by grind) hd,
         ratRatioBounds b (a+b) (by grind) (by grind) hd⟩

-- Total mass of all length-n Bernoulli paths with beta posterior updates.
-- This proves normalization of the recursive urn distribution, not equality
-- of grouped path masses to a particular closed-form PMF implementation.
def urnTotal : Nat → Rat → Rat → Rat
  | 0, _, _ => 1
  | n+1,a,b => a/(a+b)*urnTotal n (a+1) b+b/(a+b)*urnTotal n a (b+1)

theorem urnTotalNormalized (n : Nat) (a b : Rat) (ha : 0<a) (hb : 0<b) :
    urnTotal n a b=1 := by
  induction n generalizing a b with
  | zero => rfl
  | succ n ih =>
    simp only [urnTotal,ih (a+1) b (by grind) hb,ih a (b+1) ha (by grind),Rat.mul_one]
    exact urnStepNormalized a b ha hb

#print axioms urnStepNormalized
#print axioms urnStepBounds
#print axioms urnTotalNormalized

end EPsi
