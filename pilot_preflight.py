"""Offline v3.6-P0.1 scoring preflight. No live holdout or historical replay."""
from dataclasses import dataclass
from hashlib import sha256
import json

from a_pilot_reference import CLASSES, REFUSAL, UNKNOWN, audit
from r13_calibration_contract import finite_threshold


@dataclass(frozen=True)
class ScoringManifest:
    """Scoring-side only: never send truth labels to the tested model."""
    n_families: int
    plan_sha256: str


def _validated_plan(rows, n_families):
    if type(n_families) is not int or n_families <= 0:
        raise ValueError("expected family count must be a positive integer")
    rows = tuple(tuple(row) for row in rows)
    cases, by_family = set(), {}
    for case, family, truth in rows:
        if type(case) is not str or not case or type(family) is not str or not family:
            raise ValueError("invalid case or family")
        labels = by_family.setdefault(family, set())
        if case in cases or truth not in CLASSES or truth in labels:
            raise ValueError("duplicate case/class or invalid truth")
        cases.add(case)
        labels.add(truth)
    if len(by_family) != n_families or any(labels != set(CLASSES) for labels in by_family.values()):
        raise ValueError("plan must contain exactly one case per class per frozen family")
    return tuple(sorted(rows))


def _digest(plan):
    return sha256(json.dumps(plan, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def freeze_plan(rows, *, n_families):
    return ScoringManifest(n_families, _digest(_validated_plan(rows, n_families)))


def final_scoring(manifest, plan, verdicts, *, finalized):
    """No interim metric. An explicit unknown still occupies its planned row."""
    if type(manifest) is not ScoringManifest or type(finalized) is not bool:
        raise ValueError("invalid manifest or completion flag")
    rows = _validated_plan(plan, manifest.n_families)
    if _digest(rows) != manifest.plan_sha256:
        raise ValueError("plan differs from frozen manifest")
    expected = {case for case, _, _ in rows}
    seen = {}
    for case, verdict in verdicts:
        if type(case) is not str or case not in expected or case in seen:
            raise ValueError("unexpected or repeated verdict identity")
        if type(verdict) is not str or verdict not in (*CLASSES, REFUSAL, UNKNOWN):
            raise ValueError("invalid verdict; explicitly distinguish unknowns from refusal")
        seen[case] = verdict
    if not finalized or seen.keys() != expected:
        return {"decision": "incomplete"}
    return audit(rows, seen.items())


def strict_r13_decisions(calibration_scores, rank, holdout_scores):
    """Only for the synthetic strict reference: blocked never yields false flags."""
    cal = finite_threshold(calibration_scores, rank)
    if cal is None:
        return {"status": "blocked", "alarms": None}
    threshold, _ = cal
    scores = tuple(holdout_scores)
    if not scores:
        return {"status": "incomplete", "alarms": None}
    # Reuse the exact input validation, including rejecting floats and NaN.
    finite_threshold(scores, 1)
    return {"status": "evaluated", "alarms": tuple(s == "early" or s > threshold for s in scores)}
