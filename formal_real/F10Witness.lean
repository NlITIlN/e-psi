import EPsiContrastBridge
open EPsiContrastBridge

example : safeGate false [some true, some true, some true, some true] = some true := by decide
example : safeGate false [some true, none, some true, some true] = none := by decide
example : safeGate false [some true, none, some false, some true] = some false := by decide
example : safeGate true [some true, some true, some true, some true] = some false := by decide
example : safeGate false [some true, some false, some true, some true] = some false := by decide
example : safeGate false [none, none, none, none] = none := by decide