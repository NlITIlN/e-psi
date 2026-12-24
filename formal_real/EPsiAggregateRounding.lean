import Mathlib.Data.Rat.Lemmas
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith

namespace EPsiAggregateRounding

theorem generated_bounds (g24 delta g14 : ℚ)
    (hglo : 1033/2 ≤ g24) (hghi : g24 < 1035/2)
    (hdlo : 75/2 ≤ delta) (hdhi : delta < 77/2)
    (heq : g14 = g24 - delta) : 478 < g14 ∧ g14 < 480 := by
  constructor <;> linarith

theorem lower_rate (g r : ℚ) (hg : 0 < g) (hhi : g < 480)
    (hr : 415/2 ≤ r) : 2075/48 < 100*r/g := by
  apply (lt_div_iff₀ hg).2
  linarith

theorem display_incompatible (g r : ℚ) (hg : 0 < g) (hhi : g < 480)
    (hr : 415/2 ≤ r) (hreported : 100*r/g < 861/20) : False := by
  have h := lower_rate g r hg hhi hr
  linarith

theorem joint_2014_incompatible (g24 delta g14 r14 : ℚ)
    (hglo : 1033/2 ≤ g24) (hghi : g24 < 1035/2)
    (hdlo : 75/2 ≤ delta) (hdhi : delta < 77/2)
    (heq : g14 = g24-delta) (hr : 415/2 ≤ r14)
    (hreported : 100*r14/g14 < 861/20) : False := by
  obtain ⟨hl,hh⟩ := generated_bounds g24 delta g14 hglo hghi hdlo hdhi heq
  exact display_incompatible g14 r14 (by linarith) hh hr hreported

def RoundsTenth (x d : ℚ) : Prop := d-1/20 ≤ x ∧ x < d+1/20
def RoundsUnit (x d : ℚ) : Prop := d-1/2 ≤ x ∧ x < d+1/2

theorem motor_witness1 :
    (26242/100 : ℚ) + 5882/100 + 1632/100 + 202/100 + 302/100 = 3426/10 ∧
    RoundsTenth (26242/100) (2624/10) ∧ RoundsTenth (5882/100) (588/10) ∧
    RoundsTenth (1632/100) (163/10) ∧ RoundsTenth (202/100) 2 ∧
    RoundsTenth (302/100) 3 ∧ RoundsTenth (3426/10) (3426/10) := by
  norm_num [RoundsTenth]

theorem motor_witness2 :
    (262422/1000 : ℚ) + 58822/1000 + 16322/1000 + 2022/1000 + 3022/1000 = 34261/100 ∧
    RoundsTenth (262422/1000) (2624/10) ∧ RoundsTenth (58822/1000) (588/10) ∧
    RoundsTenth (16322/1000) (163/10) ∧ RoundsTenth (2022/1000) 2 ∧
    RoundsTenth (3022/1000) 3 ∧ RoundsTenth (34261/100) (3426/10) := by
  norm_num [RoundsTenth]

theorem recycling_2024_witness1 :
    RoundsUnit (5166/10) 517 ∧ RoundsUnit (2484/10) 248 ∧
    RoundsTenth (100*(2484/10)/(5166/10)) (481/10) := by
  norm_num [RoundsUnit,RoundsTenth]

theorem recycling_2024_witness2 :
    RoundsUnit (5167/10) 517 ∧ RoundsUnit (2484/10) 248 ∧
    RoundsTenth (100*(2484/10)/(5167/10)) (481/10) := by
  norm_num [RoundsUnit,RoundsTenth]

theorem recycling_2023_witness :
    RoundsUnit (5114/10) 511 ∧ RoundsUnit (2456/10) 246 ∧
    RoundsTenth (100*(2456/10)/(5114/10)) 48 := by
  norm_num [RoundsUnit,RoundsTenth]

theorem displayed_ratio_not_reported : (24800/517 : ℚ) ≠ 481/10 := by norm_num

end EPsiAggregateRounding
#print axioms EPsiAggregateRounding.generated_bounds
#print axioms EPsiAggregateRounding.lower_rate
#print axioms EPsiAggregateRounding.display_incompatible
#print axioms EPsiAggregateRounding.joint_2014_incompatible
#print axioms EPsiAggregateRounding.motor_witness1
#print axioms EPsiAggregateRounding.motor_witness2
#print axioms EPsiAggregateRounding.recycling_2024_witness1
#print axioms EPsiAggregateRounding.recycling_2024_witness2
#print axioms EPsiAggregateRounding.recycling_2023_witness
#print axioms EPsiAggregateRounding.displayed_ratio_not_reported
