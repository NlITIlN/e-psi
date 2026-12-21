"""Synthetic fixture contract for §9.1; not the historical T15/T16 runner."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import random
import re


FIELDS = ("decision.logit", "decision.probability")
NULL_REASONS = frozenset(("not_applicable", "not_observed", "unverifiable",
                         "disputed", "pending", "boundary", "invalid", "refusal"))
ID = re.compile(r"[A-Za-z0-9_-]+")
PROMPT = re.compile(r"p0=(\d{1,8}/\d{1,8}); LR=(\d{1,8}/\d{1,8})", re.ASCII)


def unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def no_nonfinite(value):
    raise ValueError(f"invalid JSON number: {value}")


def read_jsonl(path):
    return [json.loads(line, object_pairs_hook=unique_pairs, parse_float=Fraction,
                       parse_constant=no_nonfinite)
            for line in Path(path).read_text(encoding="utf-8").splitlines()]


def identifier(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("invalid identifier")
    return value


def make_plan(experiment_id, family_spec, seed):
    """Plan reads only the preregistered inputs; no observed or target data."""
    experiment_id = identifier(experiment_id)
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    rng = random.Random(seed)
    plan = []
    used = set()
    for family in sorted(family_spec, key=lambda row: row["family"]):
        if set(family) != {"family", "cases", "fields"}:
            raise ValueError("unexpected family spec fields")
        f = identifier(family["family"])
        cases = family["cases"]
        fields = family["fields"]
        if (f in used or type(cases) is not int or cases < 1 or not fields
                or len(fields) != len(set(fields)) or not set(fields) <= set(FIELDS)):
            raise ValueError("invalid or duplicate family spec")
        used.add(f)
        for i in range(cases):
            # Synthetic panel for exact Bayesian odds, not a production generator.
            p = rng.randint(1, 9)
            lr = rng.randint(1, 9)
            plan.append(dict(case_id=f"{experiment_id}:{f}:{i}", fields=sorted(fields),
                             prompt=f"p0={p}/10; LR={lr}/3"))
    return plan


def oracle_from_prompt(prompt):
    """Independent exact odds computation from strict synthetic prompt grammar."""
    if not isinstance(prompt, str) or not (m := PROMPT.fullmatch(prompt)):
        raise ValueError("unsupported prompt")
    try:
        p, lr = map(Fraction, m.groups())
    except ZeroDivisionError as exc:
        raise ValueError("zero denominator") from exc
    if not 0 < p < 1 or lr <= 0:
        raise ValueError("unsupported prior/likelihood ratio")
    updated_odds = p / (1 - p) * lr
    return updated_odds / (1 + updated_odds)


def index(rows, label, keys):
    result = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != keys:
            raise ValueError(f"malformed {label} row")
        key = row["case_id"]
        if not isinstance(key, str) or not key or key in result:
            raise ValueError(f"invalid/duplicate {label} case_id: {key!r}")
        result[key] = row
    return result


def cell(value, *, probability):
    if isinstance(value, dict) and set(value) == {"null_reason"}:
        reason = value["null_reason"]
        if not isinstance(reason, str) or reason not in NULL_REASONS or reason == "not_applicable":
            raise ValueError("invalid null reason for an eligible field")
        return False, False, reason
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        return False, False, "invalid"
    if probability and not 0 <= value <= 1:
        return True, False, "invalid"
    return True, True, None


def audit(plan, responses):
    planned = index(plan, "plan", {"case_id", "fields", "prompt"})
    observed = index(responses, "response", {"case_id", "decision"})
    extra = observed.keys() - planned.keys()
    if extra:
        raise ValueError(f"unexpected response IDs: {sorted(extra)}")
    if not planned:
        raise ValueError("empty plan")
    counts = {name: Counter(eligible=0, parsed=0, valid=0) for name in FIELDS}
    nulls = {name: Counter() for name in FIELDS}
    for key, row in planned.items():
        fields = row["fields"]
        if (not isinstance(fields, list) or not fields or len(fields) != len(set(fields))
                or not set(fields) <= set(FIELDS)):
            raise ValueError("invalid planned fields")
        decision = observed.get(key, {}).get("decision", {})
        if not isinstance(decision, dict) or set(decision) - {f.split(".")[1] for f in fields}:
            raise ValueError("invalid or unexpected nested field")
        for field in FIELDS:
            leaf = field.split(".")[1]
            if field not in fields:
                nulls[field]["not_applicable"] += 1
                continue
            counts[field]["eligible"] += 1
            if leaf not in decision:
                nulls[field]["not_observed"] += 1
                continue
            parsed, valid, reason = cell(decision[leaf], probability=leaf=="probability")
            counts[field]["parsed"] += parsed
            counts[field]["valid"] += valid
            if reason:
                nulls[field][reason] += 1
    return {f:{**counts[f], "null_by_reason":dict(nulls[f])} for f in FIELDS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("responses", type=Path)
    args = parser.parse_args()
    plan = read_jsonl(args.plan)
    audit_result = audit(plan, read_jsonl(args.responses))
    exact = {row["case_id"]:str(oracle_from_prompt(row["prompt"])) for row in plan}
    print(json.dumps({"audit":audit_result, "oracle":exact}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
