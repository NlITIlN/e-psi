import Mathlib.Data.Finset.Card
theorem false_component_count : (({0,1,2} : Finset Nat).image (fun _ => 0)).card = 3 := by decide
