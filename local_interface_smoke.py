"""Technical smoke collection only. This module never contacts a model."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import secrets


FIXTURE = Path(__file__).parent / "fixtures" / "local_interface_smoke_v1.json"
SCOPE = "technical_train_only"
PLAN_HASH = "297350b3c28024d2d0501b343795e28cbf7044dedaec15766a0c6188ac42f379"
HEX = re.compile(r"[0-9a-f]{32}", re.ASCII)


def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json_string(raw):
    def bad_constant(token):
        raise ValueError(f"non-JSON constant: {token}")
    return json.loads(raw, object_pairs_hook=reject_duplicates, parse_constant=bad_constant)


def load_fixture(path=FIXTURE):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PLAN_HASH:
        raise ValueError("fixture differs from the precommitted bytes")
    data = read_json_string(raw)
    if data["scope"] != SCOPE or data["human_ground_truth"] is not False or data["acceptance_claimed"] is not False:
        raise ValueError("invalid scope")
    return data


def prepare():
    data = load_fixture()
    run_id = secrets.token_hex(16)
    dispatch, lineage = [], {}
    for item in data["items"]:
        token = secrets.token_hex(16)
        while token == run_id or token in lineage:
            token = secrets.token_hex(16)
        lineage[token] = item["id"]
        dispatch.append({"run_id": run_id, "dispatch_id": token, "prompt": item["prompt"]})
    secrets.SystemRandom().shuffle(dispatch)
    return dispatch, {"run_id": run_id, "plan_sha256": PLAN_HASH, "scope": SCOPE, "lineage": lineage}


def _validate_plan(private_plan):
    if type(private_plan) is not dict or set(private_plan) != {"run_id", "plan_sha256", "scope", "lineage"}:
        raise ValueError("invalid private plan")
    if private_plan["scope"] != SCOPE or private_plan["plan_sha256"] != PLAN_HASH:
        raise ValueError("wrong fixture scope or digest")
    run_id, lineage = private_plan["run_id"], private_plan["lineage"]
    expected_ids = {row["id"] for row in load_fixture()["items"]}
    if type(run_id) is not str or not HEX.fullmatch(run_id) or type(lineage) is not dict:
        raise ValueError("invalid identity")
    if any(type(t) is not str or not HEX.fullmatch(t) or t == run_id for t in lineage) or any(
        type(item) is not str for item in lineage.values()
    ) or len(lineage) != len(expected_ids) or set(lineage.values()) != expected_ids:
        raise ValueError("invalid private lineage")
    return run_id, lineage


def verify_dispatch(private_plan, dispatch):
    """Ensure the export is bijective and still maps to the fixed prompt bytes."""
    run_id, lineage = _validate_plan(private_plan)
    expected = {item["id"]: item["prompt"] for item in load_fixture()["items"]}
    seen = set()
    for row in dispatch:
        if type(row) is not dict or set(row) != {"run_id", "dispatch_id", "prompt"}:
            raise ValueError("invalid dispatch fields")
        token = row["dispatch_id"]
        if row["run_id"] != run_id or type(token) is not str or token not in lineage or token in seen:
            raise ValueError("unknown or repeated dispatch identity")
        if row["prompt"] != expected[lineage[token]]:
            raise ValueError("prompt differs from frozen fixture")
        seen.add(token)
    if seen != lineage.keys():
        raise ValueError("missing dispatch entries")


def collect(private_plan, responses):
    """Join by run and dispatch ID, not response order; do not score text."""
    run_id, lineage = _validate_plan(private_plan)
    got = {}
    for row in responses:
        if type(row) is not dict or set(row) != {"run_id", "dispatch_id", "status", "raw_text"}:
            raise ValueError("invalid response fields")
        token, state, raw = row["dispatch_id"], row["status"], row["raw_text"]
        if row["run_id"] != run_id or type(token) is not str or token not in lineage or token in got:
            raise ValueError("wrong run, unknown or duplicate dispatch id")
        if type(state) is not str or state not in {"ok", "refusal", "timeout", "truncated", "error"}:
            raise ValueError("invalid observation state")
        if state in {"ok", "refusal"}:
            if type(raw) is not str or not raw.strip():
                raise ValueError("a returned answer or refusal needs text")
        elif raw is not None and type(raw) is not str:
            raise ValueError("raw text must be a string or null")
        if state == "timeout" and raw is not None:
            raise ValueError("timeout may not claim a returned text; use truncated for a partial response")
        got[token] = (state, raw)
    joined = []
    for token, item_id in sorted(lineage.items(), key=lambda pair: pair[1]):
        state, raw = got.get(token, ("not_observed", None))
        joined.append({"id": item_id, "status": state, "raw_text": raw})
    return {"scope": SCOPE, "acceptance_claimed": False, "human_ground_truth": False,
            "planned": len(joined), "received": len(got),
            "counts": dict(sorted(Counter(row["status"] for row in joined).items())),
            "rows": joined}


def _dump(path, thing):
    with path.open("x", encoding="utf-8") as file:
        json.dump(thing, file, ensure_ascii=False, indent=2, allow_nan=False)
        file.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("new_run_directory", type=Path)
    p = sub.add_parser("verify")
    p.add_argument("private_plan", type=Path)
    p.add_argument("public_dispatch", type=Path)
    p = sub.add_parser("collect")
    p.add_argument("private_plan", type=Path)
    p.add_argument("responses", type=Path, help="JSONL records from the independently run adapter")
    p.add_argument("new_report", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        public, private = prepare()
        args.new_run_directory.mkdir(mode=0o700)
        _dump(args.new_run_directory / "public_dispatch.json", public)
        _dump(args.new_run_directory / "private_plan.json", private)
    elif args.action == "verify":
        private = read_json_string(args.private_plan.read_text(encoding="utf-8"))
        public = read_json_string(args.public_dispatch.read_text(encoding="utf-8"))
        verify_dispatch(private, public)
    else:
        private = read_json_string(args.private_plan.read_text(encoding="utf-8"))
        # JSONL is LF-framed, not split on Unicode separators inside JSON strings.
        lines = args.responses.read_bytes().decode("utf-8").split("\n")
        if lines[-1] == "":
            lines.pop()
        _dump(args.new_report, collect(private, (read_json_string(line) for line in lines)))


if __name__ == "__main__":
    main()
