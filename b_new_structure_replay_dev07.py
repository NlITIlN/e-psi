"""Replay the preserved new B HTTP bytes, without local server files."""
import base64
from collections import Counter
from b_runner_dev01 import BASE,sha,strict_json,from_http
from b_new_structure_dispatch_dev07 import load
from b_new_structure_receipt_dev07 import scoring_row,summarize,PLAN_PIN,ORACLE_PIN
PATH=BASE/"evidence/v36_b_new_structure_dev07_receipt_2026-12-23.json"
PIN="1deb5c0edc804e004b74e339375b6f2d00e09f6290503fda872eb704d9f8a87b"
def replay():
    raw=PATH.read_bytes()
    if sha(raw)!=PIN:raise ValueError("receipt digest")
    d=strict_json(raw);plan,keys,m=load();roster={r["dispatch_id"]:r for r in plan};obs={}
    if d["plan_sha256"]!=PLAN_PIN or d["oracle_sha256"]!=ORACLE_PIN:raise ValueError("prereg")
    for run in d["runs"]:
        for row in run["rows"]:
            ident=row["dispatch_id"];p=roster[ident]
            if ident in obs or row["request"]!=p["payload"]:raise ValueError("dispatch")
            wire=base64.b64decode(row["raw_http"]["base64"],validate=True)
            if sha(wire)!=row["raw_http"]["sha256"]:raise ValueError("HTTP digest")
            actual=from_http(dict(case_id=ident,payload=p["payload"]),wire)
            if actual!=row["parsed"] or row["observation"]["details"]["technical_flags"]!=[]:raise ValueError("parsed mismatch")
            if row["observation"]["details"]["usage"]["prompt_tokens_details"]["cached_tokens"]!=0:raise ValueError("cache")
            obs[ident]=actual
    if set(obs)!=set(roster):raise ValueError("roster")
    km={r["dispatch_id"]:r for r in keys}
    ledger=[scoring_row(r,km[r["dispatch_id"]],obs.get(r["dispatch_id"])) for r in plan]
    blocks=summarize(ledger)
    totals={k:sum(b["counts"][k] for b in blocks) for k in blocks[0]["counts"]}
    if ledger!=d["ledger"] or blocks!=d["blocks"] or totals!=d["totals"]:raise ValueError("replay discrepancy")
    if any(d[k] is not False for k in ("scientific_acceptance","independent_samples","model_training")):raise ValueError("scope")
    return d
