import Mathlib.Data.Finset.Card
import Mathlib.Order.Interval.Finset.Nat

namespace EPsiSnapshotScope
open Finset

theorem snapshot_upper {α : Type*} [DecidableEq α] (a b c : Finset α) :
    (a ∪ b ∪ c).card ≤ a.card + b.card + c.card := by
  calc
    (a ∪ b ∪ c).card ≤ (a ∪ b).card + c.card := card_union_le (a ∪ b) c
    _ ≤ (a.card + b.card) + c.card := Nat.add_le_add_right (card_union_le a b) _

theorem snapshot_lower {α : Type*} [DecidableEq α] (a b c : Finset α) :
    a.card ≤ (a ∪ b ∪ c).card ∧
    b.card ≤ (a ∪ b ∪ c).card ∧
    c.card ≤ (a ∪ b ∪ c).card := by
  constructor
  · apply card_le_card
    exact subset_trans subset_union_left subset_union_left
  constructor
  · apply card_le_card
    exact subset_trans subset_union_right subset_union_left
  · exact card_le_card subset_union_right

theorem period_extend {α : Type*} [DecidableEq α] (observed transient : Finset α)
    (h : Disjoint observed transient) :
    (observed ∪ transient).card = observed.card + transient.card := by
  exact card_union_of_disjoint h

theorem arbitrary_transient (observed : Finset ℕ) (m : ℕ) :
    ∃ transient : Finset ℕ, Disjoint observed transient ∧ transient.card = m := by
  let k := observed.sup id + 1
  refine ⟨Ico k (k+m), ?_, ?_⟩
  · rw [disjoint_left]
    intro x hx ht
    have h1 : x ≤ observed.sup id := le_sup (f := id) hx
    have h2 := (mem_Ico.mp ht).1
    dsimp [k] at h2
    omega
  · simp [Nat.card_Ico]

theorem period_no_finite_cap (observed : Finset ℕ) (cap : ℕ) :
    ∃ period : Finset ℕ, observed ⊆ period ∧ cap < period.card := by
  obtain ⟨t, hd, hc⟩ := arbitrary_transient observed (cap+1)
  refine ⟨observed ∪ t, subset_union_left, ?_⟩
  rw [period_extend observed t hd, hc]
  omega

theorem snapshot_155 :
    let a := Icc 1 90
    let b := Icc 1 85
    let c := Icc 54 155
    a.card = 90 ∧ b.card = 85 ∧ c.card = 102 ∧ (a ∪ b ∪ c).card = 155 := by
  dsimp
  have hu : (Icc 1 90 ∪ Icc 1 85 ∪ Icc 54 155 : Finset ℕ) = Icc 1 155 := by
    ext x
    simp only [mem_union, mem_Icc]
    omega
  rw [hu]
  simp [Nat.card_Icc]

theorem snapshot_277 :
    let a := Icc 1 90
    let b := Icc 91 175
    let c := Icc 176 277
    a.card = 90 ∧ b.card = 85 ∧ c.card = 102 ∧ (a ∪ b ∪ c).card = 277 := by
  dsimp
  have hu : (Icc 1 90 ∪ Icc 91 175 ∪ Icc 176 277 : Finset ℕ) = Icc 1 277 := by
    ext x
    simp only [mem_union, mem_Icc]
    omega
  rw [hu]
  simp [Nat.card_Icc]

theorem snapshot_102 :
    let a := Icc 1 90
    let b := Icc 1 85
    let c := Icc 1 102
    a.card = 90 ∧ b.card = 85 ∧ c.card = 102 ∧ (a ∪ b ∪ c).card = 102 := by
  dsimp
  have hu : (Icc 1 90 ∪ Icc 1 85 ∪ Icc 1 102 : Finset ℕ) = Icc 1 102 := by
    ext x
    simp only [mem_union, mem_Icc]
    omega
  rw [hu]
  simp [Nat.card_Icc]

#print axioms snapshot_upper
#print axioms snapshot_lower
#print axioms period_extend
#print axioms arbitrary_transient
#print axioms period_no_finite_cap
#print axioms snapshot_155
#print axioms snapshot_277
#print axioms snapshot_102
end EPsiSnapshotScope
