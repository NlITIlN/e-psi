import EPsiTailCoverage
open Finset
namespace EPsiBetaMass
variable {K : Type*} [Field K] [LinearOrder K] [IsStrictOrderedRing K]

def rising (a : K) : ℕ → K
  | 0 => 1
  | n+1 => a * rising (a+1) n

theorem rising_pos (a : K) (n : ℕ) (ha : 0<a) : 0<rising a n := by
  induction n generalizing a with
  | zero => norm_num [rising]
  | succ n ih => exact mul_pos ha (ih _ (by linarith))

omit [LinearOrder K] [IsStrictOrderedRing K] in
theorem rising_product (a : K) (n : ℕ) :
    rising a n = ∏ j ∈ range n, (a+j) := by
  induction n generalizing a with
  | zero => simp [rising]
  | succ n ih =>
    rw [rising,ih,prod_range_succ']
    simp only [Nat.cast_zero,add_zero,Nat.cast_add,Nat.cast_one]
    rw [mul_comm a]
    congr 1
    apply prod_congr rfl
    intro i _
    ring

def betaMass (n k : ℕ) (a b : K) : K :=
  (n.choose k : K)*rising a k*rising b (n-k)/rising (a+b) n

theorem beta_mass_nonnegative (n k : ℕ) (a b : K) (ha : 0<a) (hb : 0<b) :
    0≤betaMass n k a b := by
  unfold betaMass
  exact div_nonneg (mul_nonneg (mul_nonneg (by positivity) (rising_pos _ _ ha).le)
    (rising_pos _ _ hb).le) (rising_pos _ _ (by linarith)).le

theorem beta_mass_outside (n k : ℕ) (a b : K) (hk : n<k) : betaMass n k a b=0 := by
  simp [betaMass,Nat.choose_eq_zero_of_lt hk]

theorem beta_mass_base (k : ℕ) (a b : K) :
    betaMass 0 k a b=if k=0 then 1 else 0 := by
  cases k with
  | zero => simp [betaMass,rising]
  | succ k => rw [beta_mass_outside _ _ _ _ (by omega)]; simp

theorem beta_mass_succ_zero (n : ℕ) (a b : K) (ha : 0<a) (hb : 0<b) :
    betaMass (n+1) 0 a b = b/(a+b)*betaMass n 0 a (b+1) := by
  have H : a+(b+1)=a+b+1 := by ring
  have hd : a+b≠0 := by linarith
  have hr : rising (a+b+1) n≠0 := (rising_pos _ _ (by linarith)).ne'
  simp only [betaMass,Nat.choose_zero_right,Nat.cast_one,rising,Nat.sub_zero,one_mul,H]
  field_simp [hd,hr]

theorem beta_mass_succ (n k : ℕ) (a b : K) (ha : 0<a) (hb : 0<b) :
    betaMass (n+1) (k+1) a b =
      a/(a+b)*betaMass n k (a+1) b+b/(a+b)*betaMass n (k+1) a (b+1) := by
  have H : a+(b+1)=a+b+1 := by ring
  have hd : a+b≠0 := by linarith
  have hr : rising (a+b+1) n≠0 := (rising_pos _ _ (by linarith)).ne'
  unfold betaMass
  rw [Nat.choose_succ_succ,Nat.cast_add,Nat.succ_sub_succ_eq_sub,H,show a+1+b=a+b+1 by ring]
  simp only [rising]
  by_cases hk : k<n
  · have hh : n-k=(n-(k+1))+1 := by omega
    rw [hh,rising]
    field_simp [hd,hr]
  · have h0 : n<k+1 := by omega
    rw [Nat.choose_eq_zero_of_lt h0]
    simp
    field_simp [hd,hr]


def urnMass : ℕ → ℕ → K → K → K
  | 0,k,_,_=>if k=0 then 1 else 0
  | n+1,0,a,b=>b/(a+b)*urnMass n 0 a (b+1)
  | n+1,k+1,a,b=>a/(a+b)*urnMass n k (a+1) b+b/(a+b)*urnMass n (k+1) a (b+1)

theorem urn_mass_closed (n k : ℕ) (a b : K) (ha : 0<a) (hb : 0<b) :
    urnMass n k a b=betaMass n k a b := by
  induction n generalizing k a b with
  | zero=> exact (beta_mass_base k a b).symm
  | succ n ih =>
    cases k with
    | zero =>
      rw [urnMass,ih _ _ _ ha (by linarith),beta_mass_succ_zero _ _ _ ha hb]
    | succ k =>
      rw [urnMass,ih _ _ _ (by linarith) hb,ih _ _ _ ha (by linarith),beta_mass_succ _ _ _ _ ha hb]

theorem beta_mass_normalized (n : ℕ) (a b : K) (ha : 0<a) (hb : 0<b) :
    ∑ k ∈ range (n+1),betaMass n k a b=1 := by
  induction n generalizing a b with
  | zero => simp [beta_mass_base]
  | succ n ih =>
    have H1 := ih (a+1) b (by linarith) hb
    have H2 := ih a (b+1) ha (by linarith)
    have Hshift : (∑ k ∈ range (n+1), betaMass n (k+1) a (b+1))+betaMass n 0 a (b+1)=1 := by
      rw [← sum_range_succ' (fun k=>betaMass n k a (b+1)) (n+1),
        sum_range_succ (fun k=>betaMass n k a (b+1)) (n+1),
        H2,beta_mass_outside n (n+1) _ _ (by omega),add_zero]
    rw [sum_range_succ' (fun k=>betaMass (n+1) k a b) (n+1)]
    simp_rw [beta_mass_succ n _ a b ha hb]
    rw [sum_add_distrib,← mul_sum,← mul_sum,H1,beta_mass_succ_zero n a b ha hb]
    rw [add_assoc,← mul_add,Hshift]
    field_simp [show a+b≠0 by linarith]

theorem urn_mass_normalized (n : ℕ) (a b : K) (ha : 0<a) (hb : 0<b) :
    ∑ k ∈ range (n+1),urnMass n k a b=1 := by
  simp_rw [urn_mass_closed n _ a b ha hb]
  exact beta_mass_normalized n a b ha hb

omit [LinearOrder K] [IsStrictOrderedRing K] in
theorem beta_mass_product_formula (n k : ℕ) (a b : K) :
    betaMass n k a b =
      (n.choose k : K)*(∏ j ∈ range k,(a+j))*(∏ j ∈ range (n-k),(b+j))/(∏ j ∈ range n,(a+b+j)) := by
  simp only [betaMass,rising_product]


def loopNumerator (k : ℕ) (a b : K) (j : ℕ) : K :=
  if j<k then a+j else b+j-k

omit [LinearOrder K] [IsStrictOrderedRing K] in
theorem loop_numerator_product (n k : ℕ) (a b : K) (hk : k≤n) :
    ∏ j ∈ range n,loopNumerator k a b j = rising a k*rising b (n-k) := by
  calc
    _ = ∏ j ∈ range (k+(n-k)),loopNumerator k a b j := by rw [Nat.add_sub_of_le hk]
    _ = (∏ j ∈ range k,loopNumerator k a b j) *
        ∏ j ∈ range (n-k),loopNumerator k a b (k+j) := prod_range_add _ _ _
    _ = rising a k*rising b (n-k) := by
      rw [rising_product,rising_product]
      congr 1
      · apply prod_congr rfl
        intro j hj
        simp [loopNumerator,mem_range.mp hj]
      · apply prod_congr rfl
        intro j _
        have h : ¬k+j<k := by omega
        simp only [loopNumerator,ite_eq_right h,Nat.cast_add]
        ring

def loopMass (n k : ℕ) (a b : K) : K :=
  (n.choose k : K)*(∏ j ∈ range n,loopNumerator k a b j/(a+b+j))

theorem loop_mass_closed (n k : ℕ) (a b : K) (hk : k≤n) :
    loopMass n k a b=betaMass n k a b := by
  rw [loopMass,prod_div_distrib,loop_numerator_product n k a b hk,← rising_product]
  unfold betaMass
  ring

theorem loop_mass_urn (n k : ℕ) (a b : K) (hk : k≤n) (ha : 0<a) (hb : 0<b) :
    loopMass n k a b=urnMass n k a b := by
  rw [loop_mass_closed n k a b hk,urn_mass_closed n k a b ha hb]


def loopAcc (k : ℕ) (a b init : K) : ℕ → K
  | 0=>init
  | n+1=>loopAcc k a b init n*(loopNumerator k a b n/(a+b+n))

theorem loop_acc_invariant (n k : ℕ) (a b init : K) :
    loopAcc k a b init n = init*(∏ j ∈ range n,loopNumerator k a b j/(a+b+j)) := by
  induction n with
  | zero=>simp [loopAcc]
  | succ n ih =>
    rw [loopAcc,ih,prod_range_succ]
    ring

theorem actual_loop_matches_urn (n k : ℕ) (a b : K) (hk : k≤n) (ha : 0<a) (hb : 0<b) :
    loopAcc k a b (n.choose k : K) n=urnMass n k a b := by
  rw [loop_acc_invariant,← loopMass,loop_mass_urn n k a b hk ha hb]

theorem loop_mass_normalized (n : ℕ) (a b : K) (ha : 0<a) (hb : 0<b) :
    ∑ k ∈ range (n+1),loopAcc k a b (n.choose k : K) n=1 := by
  rw [← urn_mass_normalized n a b ha hb]
  apply sum_congr rfl
  intro k hk
  exact actual_loop_matches_urn n k a b (by have H:=mem_range.mp hk;omega) ha hb

#print axioms loop_acc_invariant
#print axioms actual_loop_matches_urn
#print axioms loop_mass_normalized
#print axioms loop_numerator_product
#print axioms loop_mass_closed
#print axioms loop_mass_urn
#print axioms urn_mass_closed
#print axioms beta_mass_normalized
#print axioms urn_mass_normalized
#print axioms beta_mass_product_formula
#print axioms rising_pos
#print axioms rising_product
#print axioms beta_mass_nonnegative
#print axioms beta_mass_outside
#print axioms beta_mass_base
#print axioms beta_mass_succ_zero
#print axioms beta_mass_succ
end EPsiBetaMass
