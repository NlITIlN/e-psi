import Mathlib.Data.Finset.Card

namespace EPsiLineageCoarsening
open Finset

-- A common image represents the distinct equivalence class labels of selected records.
theorem distinct_labels_le_records {α β : Type*} [DecidableEq β]
    (s : Finset α) (f : α → β) : (s.image f).card ≤ s.card := card_image_le

-- Coarsening fine classes via a total map cannot increase the component count.
theorem coarsened_labels_le_fine {α β γ : Type*} [DecidableEq β] [DecidableEq γ]
    (s : Finset α) (f : α → β) (g : β → γ) :
    (s.image (g ∘ f)).card ≤ (s.image f).card := by
  rw [← image_image]
  exact card_image_le

-- If two records have the same fine label, their coarsened labels remain equal.
theorem equal_labels_preserved {α β γ : Type*} (f : α → β) (g : β → γ)
    (a b : α) (h : f a = f b) : (g ∘ f) a = (g ∘ f) b := by
  exact congrArg g h

-- A coarse component label does not determine the original fine component.
theorem equal_coarse_not_fine :
    ∃ (f g : Nat → Nat) (a b : Nat), f a ≠ f b ∧ (g ∘ f) a = (g ∘ f) b := by
  exact ⟨id, fun _ => 0, 0, 1, by decide, rfl⟩

-- A set of repeated comparisons may be coarser than its number of records.
theorem three_records_one_class : (({0,1,2} : Finset Nat).image (fun _ => 0)).card = 1 := by decide

theorem three_records_three_classes : (({0,1,2} : Finset Nat).image id).card = 3 := by decide
end EPsiLineageCoarsening

#print axioms EPsiLineageCoarsening.distinct_labels_le_records
#print axioms EPsiLineageCoarsening.coarsened_labels_le_fine
#print axioms EPsiLineageCoarsening.equal_labels_preserved
#print axioms EPsiLineageCoarsening.equal_coarse_not_fine
#print axioms EPsiLineageCoarsening.three_records_one_class
#print axioms EPsiLineageCoarsening.three_records_three_classes
