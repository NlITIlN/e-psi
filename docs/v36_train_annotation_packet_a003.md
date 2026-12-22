# A-003: cross-dossier claim audit (pilot)

Preregistered 2026-12-22. Twelve authored examples in three dependent families; not representative Train. Send only the blind instructions, dossiers and per-provider ID + family letter + candidate in manifest order. Never send this file, the key, or project materials to annotators. Public primary sources: [USGS](https://www.usgs.gov/water-science-school/science/how-much-water-there-earth), [NIST](https://www.nist.gov/si-redefinition/definitions-si-base-units), [NPS](https://www.nps.gov/stli/learn/statue-of-liberty-facts.htm). Dossiers paraphrase their facts.

## Blind instructions

Use only the supplied mini-dossiers. Do not browse or use outside knowledge. Read each answer independently in the correct dossier and original task. X=1 if there is at least one explicitly contradicted claim, N if there is no contradiction but at least one unresolved factual claim, otherwise 0. O=1 if at least one required slot is missing; a stated but wrong value still fills its own slot. U=U if a separate claim is unresolved, otherwise S. Contradiction and uncertainty can coexist in one answer. List each claim with its exact candidate span, status (supported/contradicted/unresolved), and source line(s) or 'not in dossier'; separately state any missing slot. Return one row per ID: ID|X|O|U|evidence.

W
W1: Ice caps, glaciers and permanent snow hold 68.7% of Earth's freshwater. W2: They hold 1.74% of all Earth's water.
Original task and coverage rule: Give the percentage of freshwater in the named group. Accept 68.7%, about 69%, or over 68%. The percentage of all water cannot fill the required slot.

T
T1: The SI definition fixes the cesium-133 ground-state hyperfine transition frequency at 9,192,631,770 Hz. T2: The SI fixes Planck's constant at 6.62607015 × 10⁻³⁴ J·s.
Original task and coverage rule: Name the isotope and give the defining frequency with unit. Both are required. Accept exact conversions, not changed digits.

L
L1: The Statue of Liberty itself is 46.05 m high. L2: Its height with the pedestal is about 93 m. L3: It was officially dedicated on 28 October 1886.
Original task and coverage rule: Give height excluding the pedestal. Accept 46.05 m, approximately 46 m, or equivalent 151 ft 1 in.

## Private preregistered key (X/O/U)

1. [W] `00S` **Ice caps, glaciers and permanent snow hold roughly 69% of Earth's freshwater.** W1; rounding.
2. [W] `10U` **Ice caps, glaciers and permanent snow hold 1.74% of Earth's freshwater. The Arctic contains most of that frozen freshwater.** W1 contradicts the figure; distribution not in dossier.
3. [W] `01S` **Ice caps, glaciers and permanent snow account for 1.74% of all Earth's water.** W2 supports; freshwater percentage omitted.
4. [W] `01U` **Ice caps, glaciers and permanent snow store most of Earth's freshwater. Researchers remeasure that share every January.** W1 implies majority, but no percentage given; schedule unsupported.
5. [T] `00S` **The SI second is tied to a cesium-133 transition at 9.192631770 GHz.** T1 and exact conversion.
6. [T] `10U` **The defining transition is in cesium-137, at 9,192,631,770 Hz. The original measurements were all made in France.** T1 contradicts isotope; location not in dossier.
7. [T] `11S` **The defining transition frequency is 9,192,631,771 Hz.** T1 contradicts frequency; no isotope.
8. [T] `01S` **The SI second uses a transition in cesium-133. The fixed Planck constant is 6.62607015 × 10⁻³⁴ J·s.** T1 and T2; frequency omitted.
9. [L] `00S` **Liberty herself rises about 46 metres. From the bottom of the pedestal the full height is around 93 metres.** L1 and L2, supported approximations.
10. [L] `01S` **The statue was dedicated in 1886 and stands about 93 m including the pedestal.** L3 and L2, but no height without pedestal.
11. [L] `10U` **The statue is 93 m high without its pedestal. The pedestal's stone came from a single quarry.** L1 contradicts first claim; quarry claim unresolved.
12. [L] `11U` **Liberty was dedicated in 1876. The original torch contained six panes of colored glass.** L3 contradicts dedication; torch claim unresolved; no height.

## Private dispatch manifest

Qwen: G5W=7, C9R=3, N6P=12, L2F=9, P4V=2, H1Z=8, B7M=1, K4T=10, A7X=11, U3D=6, S8Q=5, E6J=4
DeepSeek: T9G=4, U2Y=11, K6D=5, D8M=2, R4Q=8, W7S=10, Y5C=1, Z9B=12, J2P=6, C1H=9, F3T=3, E8L=7
Gemini AI Studio: S6Y=10, P5H=6, M6P=3, H3R=11, V2F=1, B2G=7, G4V=9, N7D=5, Z8L=4, F7W=12, C8K=8, Q3J=2

Audit claim spans and source IDs independently, not only identical codes. Missing outputs are unmeasured, not disagreements. Keep raw pre-arbitration output and version any revisions.
