import Mathlib.Data.Finset.Card

namespace EPsiSourceSemantics

def Supported {α : Type*} (W P : α → Prop) : Prop :=
  ∀ w, W w → P w

def Contradicted {α : Type*} (W P : α → Prop) : Prop :=
  ∀ w, W w → ¬P w

def Unsupported {α : Type*} (W P : α → Prop) : Prop :=
  (∃ w, W w ∧ P w) ∧ (∃ w, W w ∧ ¬P w)

theorem supported_contradicted_exclusive {α : Type*} (W P : α → Prop)
    (hne : ∃ w, W w) : ¬(Supported W P ∧ Contradicted W P) := by
  rintro ⟨hs,hc⟩
  obtain ⟨w,hw⟩ := hne
  exact hc w hw (hs w hw)

theorem supported_unsupported_exclusive {α : Type*} (W P : α → Prop) :
    ¬(Supported W P ∧ Unsupported W P) := by
  rintro ⟨hs,_,w,hw,hn⟩
  exact hn (hs w hw)

theorem contradicted_unsupported_exclusive {α : Type*} (W P : α → Prop) :
    ¬(Contradicted W P ∧ Unsupported W P) := by
  rintro ⟨hc,⟨w,hw,hp⟩,_⟩
  exact hc w hw hp

theorem unsupported_iff_neither {α : Type*} (W P : α → Prop) :
    Unsupported W P ↔ ¬Supported W P ∧ ¬Contradicted W P := by
  classical
  constructor
  · intro hu
    exact ⟨fun hs => supported_unsupported_exclusive W P ⟨hs,hu⟩,
      fun hc => contradicted_unsupported_exclusive W P ⟨hc,hu⟩⟩
  · rintro ⟨hs,hc⟩
    constructor
    · by_contra hn
      apply hc
      intro w hw hp
      exact hn ⟨w,hw,hp⟩
    · by_contra hn
      apply hs
      intro w hw
      by_contra hp
      exact hn ⟨w,hw,hp⟩

theorem label_cover {α : Type*} (W P : α → Prop) :
    Supported W P ∨ Contradicted W P ∨ Unsupported W P := by
  classical
  by_cases hs : Supported W P
  · exact Or.inl hs
  · by_cases hc : Contradicted W P
    · exact Or.inr (Or.inl hc)
    · exact Or.inr (Or.inr ((unsupported_iff_neither W P).2 ⟨hs,hc⟩))

theorem empty_vacuity {α : Type*} (W P : α → Prop) (h : ¬∃ w, W w) :
    Supported W P ∧ Contradicted W P := by
  constructor
  · intro w hw
    exact False.elim (h ⟨w,hw⟩)
  · intro w hw
    exact False.elim (h ⟨w,hw⟩)

inductive Label where
  | supported | contradicted | unsupported
  deriving DecidableEq, Repr

noncomputable def classify {α : Type*} (W P : α → Prop) : Option Label := by
  classical
  exact if ∃ w, W w then
    if Supported W P then some Label.supported
    else if Contradicted W P then some Label.contradicted
    else some Label.unsupported
  else none

theorem classify_none_iff {α : Type*} (W P : α → Prop) :
    classify W P = none ↔ ¬∃ w, W w := by
  classical
  by_cases h : ∃ w, W w
  · by_cases hs : Supported W P <;> by_cases hc : Contradicted W P <;>
      simp [classify,h,hs,hc]
  · simp [classify,h]

theorem classify_supported_iff {α : Type*} (W P : α → Prop) (h : ∃ w, W w) :
    classify W P = some Label.supported ↔ Supported W P := by
  classical
  by_cases hs : Supported W P <;> by_cases hc : Contradicted W P <;> simp [classify,h,hs,hc]

theorem classify_contradicted_iff {α : Type*} (W P : α → Prop) (h : ∃ w, W w) :
    classify W P = some Label.contradicted ↔ Contradicted W P := by
  classical
  by_cases hs : Supported W P
  · have hc : ¬Contradicted W P := fun hc => supported_contradicted_exclusive W P h ⟨hs,hc⟩
    simp [classify,h,hs,hc]
  · by_cases hc : Contradicted W P <;> simp [classify,h,hs,hc]

theorem classify_unsupported_iff {α : Type*} (W P : α → Prop) (h : ∃ w, W w) :
    classify W P = some Label.unsupported ↔ Unsupported W P := by
  classical
  rw [unsupported_iff_neither]
  by_cases hs : Supported W P <;> by_cases hc : Contradicted W P <;> simp [classify,h,hs,hc]

-- Synthetic conflicting editions. First and second are distinct reports;
-- latent value is deliberately not identified by the report statements.
def indexedReports (w : ℕ × ℕ × ℕ) : Prop := w.1 = 205 ∧ w.2.1 = 208

theorem indexed_consistent : ∃ w, indexedReports w := by
  exact ⟨(205,208,0),rfl,rfl⟩

theorem first_report_supported : Supported indexedReports (fun w => w.1 = 205) := by
  intro w hw
  exact hw.1

theorem first_report_208_contradicted : Contradicted indexedReports (fun w => w.1 = 208) := by
  intro w hw hp
  have ha := hw.1
  omega

theorem latent_208_unsupported : Unsupported indexedReports (fun w => w.2.2 = 208) := by
  exact ⟨⟨(205,208,208),⟨rfl,rfl⟩,rfl⟩,⟨(205,208,205),⟨rfl,rfl⟩,by decide⟩⟩

def collapsedReports (w : ℕ) : Prop := w = 205 ∧ w = 208

theorem collapsed_inconsistent : ¬∃ w, collapsedReports w := by
  rintro ⟨w,h1,h2⟩
  omega

theorem collapsed_guard : classify collapsedReports (fun w => w = 208) = none :=
  (classify_none_iff _ _).2 collapsed_inconsistent

#print axioms supported_contradicted_exclusive
#print axioms supported_unsupported_exclusive
#print axioms contradicted_unsupported_exclusive
#print axioms unsupported_iff_neither
#print axioms label_cover
#print axioms empty_vacuity
#print axioms classify_none_iff
#print axioms classify_supported_iff
#print axioms classify_contradicted_iff
#print axioms classify_unsupported_iff
#print axioms indexed_consistent
#print axioms first_report_supported
#print axioms first_report_208_contradicted
#print axioms latent_208_unsupported
#print axioms collapsed_inconsistent
#print axioms collapsed_guard

end EPsiSourceSemantics

-- Deliberately false claim: an inconsistent collapsed dossier supports a definite label.
example : EPsiSourceSemantics.classify EPsiSourceSemantics.collapsedReports (fun w => w = 208) =
    some EPsiSourceSemantics.Label.supported := by
  rw [EPsiSourceSemantics.collapsed_guard]
