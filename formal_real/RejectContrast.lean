import EPsiContrastBridge
open EPsiContrastBridge

-- A false flag must dominate even an unresolved flag.
example : safeGate false [some true, none, some false, some true] = some false := by decide

theorem deliberately_false_safe : safeGate false [some true, none, some false, some true] = some true := by
  simp [safeGate, combineFlags]