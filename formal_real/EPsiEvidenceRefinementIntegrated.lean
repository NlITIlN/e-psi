import EPsiSourceSemantics

namespace EPsiEvidenceRefinement
open EPsiSourceSemantics

def Refines {α : Type*} (V W : α → Prop) : Prop := ∀ w, V w → W w

theorem support_refines {α : Type*} (V W P : α → Prop)
    (h : Refines V W) (hs : Supported W P) : Supported V P := by
  intro w hv
  exact hs w (h w hv)

theorem contradiction_refines {α : Type*} (V W P : α → Prop)
    (h : Refines V W) (hc : Contradicted W P) : Contradicted V P := by
  intro w hv
  exact hc w (h w hv)

theorem uncertainty_widens {α : Type*} (V W P : α → Prop)
    (h : Refines V W) (hu : Unsupported V P) : Unsupported W P := by
  obtain ⟨⟨a,ha,hpa⟩,⟨b,hb,hpb⟩⟩ := hu
  exact ⟨⟨a,h a ha,hpa⟩,⟨b,h b hb,hpb⟩⟩

theorem empty_refines {α : Type*} (V W : α → Prop)
    (h : Refines V W) (he : ¬∃ w, W w) : ¬∃ w, V w := by
  rintro ⟨w,hv⟩
  exact he ⟨w,h w hv⟩

theorem classified_support_refines {α : Type*} (V W P : α → Prop)
    (h : Refines V W) (hv : ∃ w, V w)
    (hs : classify W P = some Label.supported) : classify V P = some Label.supported := by
  obtain ⟨w,hw⟩ := hv
  have hwne : ∃ x, W x := ⟨w,h w hw⟩
  exact (classify_supported_iff V P ⟨w,hw⟩).2
    (support_refines V W P h ((classify_supported_iff W P hwne).1 hs))

theorem classified_contradiction_refines {α : Type*} (V W P : α → Prop)
    (h : Refines V W) (hv : ∃ w, V w)
    (hc : classify W P = some Label.contradicted) : classify V P = some Label.contradicted := by
  obtain ⟨w,hw⟩ := hv
  have hwne : ∃ x, W x := ⟨w,h w hw⟩
  exact (classify_contradicted_iff V P ⟨w,hw⟩).2
    (contradiction_refines V W P h ((classify_contradicted_iff W P hwne).1 hc))

theorem classified_unknown_widens {α : Type*} (V W P : α → Prop)
    (h : Refines V W) (hv : ∃ w, V w)
    (hu : classify V P = some Label.unsupported) : classify W P = some Label.unsupported := by
  obtain ⟨w,hw⟩ := hv
  have hwne : ∃ x, W x := ⟨w,h w hw⟩
  exact (classify_unsupported_iff W P hwne).2
    (uncertainty_widens V W P h ((classify_unsupported_iff V P ⟨w,hw⟩).1 hu))

theorem classified_invalid_refines {α : Type*} (V W P : α → Prop)
    (h : Refines V W) (he : classify W P = none) : classify V P = none := by
  exact (classify_none_iff V P).2 (empty_refines V W h ((classify_none_iff W P).1 he))

def both (_ : Bool) : Prop := True
def onlyTrue (b : Bool) : Prop := b = true
def onlyFalse (b : Bool) : Prop := b = false
def noWorld (_ : Bool) : Prop := False

theorem both_unknown : classify both onlyTrue = some Label.unsupported := by
  apply (classify_unsupported_iff both onlyTrue ⟨true,True.intro⟩).2
  exact ⟨⟨true,True.intro,rfl⟩,⟨false,True.intro,by intro h; change false = true at h; contradiction⟩⟩

theorem refinement_can_resolve_either :
    Refines onlyTrue both ∧ Refines onlyFalse both ∧
    classify onlyTrue onlyTrue = some Label.supported ∧
    classify onlyFalse onlyTrue = some Label.contradicted := by
  refine ⟨fun _ _ => True.intro,fun _ _ => True.intro,?_,?_⟩
  · exact (classify_supported_iff onlyTrue onlyTrue ⟨true,rfl⟩).2 (fun _ h => h)
  · apply (classify_contradicted_iff onlyFalse onlyTrue ⟨false,rfl⟩).2
    intro b hb ht
    rw [hb] at ht
    contradiction

theorem refinement_can_become_invalid :
    Refines noWorld onlyTrue ∧ classify noWorld onlyTrue = none := by
  exact ⟨fun _ h => False.elim h, (classify_none_iff noWorld onlyTrue).2 (fun ⟨_,h⟩ => h)⟩

#print axioms support_refines
#print axioms contradiction_refines
#print axioms uncertainty_widens
#print axioms empty_refines
#print axioms classified_support_refines
#print axioms classified_contradiction_refines
#print axioms classified_unknown_widens
#print axioms classified_invalid_refines
#print axioms both_unknown
#print axioms refinement_can_resolve_either
#print axioms refinement_can_become_invalid
end EPsiEvidenceRefinement
