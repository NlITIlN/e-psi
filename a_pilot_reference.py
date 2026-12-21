"""Synthetic Task A pilot contract v3.6-P0.1. Not a historical/production runner."""
from fractions import Fraction as F
from collections import Counter, defaultdict
from r13_exact_reference import cp_accepts, fpr_missing_verdict_sensitivity

CLASSES = ("A00", "A10", "A01", "A11")
REFUSAL = "refusal"
UNKNOWN = "unknown"
TAIL = F(1, 20)
SCALE = 10**6


def conservative_lower(n, observed_correct, *, tail=TAIL / 4):
    """Greatest grid point not above the exact one-sided CP lower endpoint."""
    lo, hi = 0, SCALE + 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if cp_accepts(n, observed_correct, F(mid, SCALE), bound="lower", tail=tail):
            lo = mid
        else:
            hi = mid
    return F(lo, SCALE)


def audit(plan, outcomes):
    """Evaluate planned families once; plan is a frozen *scoring* manifest.

    Rows are (case_id, family_id, truth) and (case_id, verdict), respectively.
    Truth None blocks evaluation. Absent/unknown verdict is never a measured zero.
    The caller must enforce blind independent family selection and one look.
    """
    lookup, groups = {}, defaultdict(list)
    for case, family, truth in plan:
        if not isinstance(case, str) or not case or not isinstance(family, str) or not family:
            raise ValueError("case and family must be nonempty strings")
        if case in lookup or truth not in (*CLASSES, None):
            raise ValueError("duplicate case or invalid truth")
        lookup[case] = truth
        groups[family].append(truth)
    predictions = {}
    for case, verdict in outcomes:
        if case not in lookup or case in predictions or verdict not in (*CLASSES, REFUSAL, UNKNOWN):
            raise ValueError("unexpected/duplicate case or invalid verdict")
        predictions[case] = verdict
    if not groups or any(x is None for x in lookup.values()):
        return {"decision": "insufficient_design_or_truth"}
    if any(Counter(labels) != Counter(CLASSES) for labels in groups.values()):
        raise ValueError("each family must contribute exactly one case per true class")
    counts = {t: dict.fromkeys((*CLASSES, REFUSAL, UNKNOWN), 0) for t in CLASSES}
    for case, truth in lookup.items():
        counts[truth][predictions.get(case, UNKNOWN)] += 1
    n = len(groups)
    correct = [counts[t][t] for t in CLASSES]
    lows = [conservative_lower(n, x) for x in correct]
    # Explicit refusal is non-action in this research-only triage policy.
    negatives = counts["A00"]
    false_flags = sum(negatives[t] for t in CLASSES[1:])
    fpr = fpr_missing_verdict_sensitivity(n, false_flags, negatives[UNKNOWN], F(1, 10))
    ba4_lower = sum(lows, F(0)) / 4
    return {
        "decision": ("synthetic_criteria_met" if ba4_lower >= F(4, 5) and fpr == "robust_pass"
                     else "synthetic_criteria_not_met"),
        "support": dict.fromkeys(CLASSES, n),
        "matrix": counts,
        "ba4_point_conservative": F(sum(correct), 4*n),
        "ba4_lower": ba4_lower,
        "per_class_lower": dict(zip(CLASSES, lows, strict=True)),
        "fpr_sensitivity": fpr,
        "fpr_possible_counts": (false_flags, false_flags + negatives[UNKNOWN]),
        "coverage": F(sum(sum(counts[t][p] for p in CLASSES) for t in CLASSES), 4*n),
    }
