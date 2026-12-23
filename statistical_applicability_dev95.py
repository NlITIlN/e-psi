"""Prospective synthetic-only applicability bridge for formally checked CP and calibration.

A distinct ID or no known graph path is not a statistical independence proof.
Review declarations are content-bound claims, not authenticated external evidence.
No data access, policy release, Holdout, calibration deployment or training.
"""
from fractions import Fraction as F
import hashlib
import json
import re
from lineage_graph_dev07 import lineage_components
from r13_exact_reference import fpr_missing_verdict_sensitivity
from r13_calibration_contract import finite_threshold, marginal_rank

COMMON = ("family_lineage_reviewed", "sampling_protocol_prespecified",
          "policy_frozen_before_observation", "reference_labels_independent")
REQUIRED = {
    "fpr": COMMON + ("known_negative_units", "iid_bernoulli_units", "single_planned_look"),
    "rank": COMMON + ("uniform_exchangeable_test_index", "score_rule_frozen",
                      "tie_randomization_prespecified"),
}

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def exact(x):
    require(type(x) in (str, int, F), "exact rational required")
    return F(x)

def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")

def digest(obj):
    return hashlib.sha256(canon(obj)).hexdigest()

def is_hash(x):
    return type(x) is str and re.fullmatch(r"[0-9a-f]{64}", x) is not None

def freeze(method, units, nodes, edges, policy):
    """Freeze a synthetic study's planned single-unit IDs, known graph, and math policy."""
    require(type(method) is str and method in REQUIRED, "method")
    require(type(policy) is dict, "policy")
    require(type(units) in (list, tuple) and len(units)>0, "planned units")
    rows = []
    for row in units:
        require(type(row) in (list,tuple) and len(row)==2 and all(
            type(x) is str and x.strip()==x and x for x in row), "unit/family identity")
        rows.append(tuple(row))
    require(len({u for u,_ in rows})==len(rows), "duplicate unit ID")
    require(type(nodes) in (list,tuple) and type(edges) in (list,tuple), "graph roster")
    require(all(type(n) is str and n and n.strip()==n for n in nodes), "graph node")
    require(all(type(e) in (list,tuple) and len(e)==2 and all(
        type(n) is str and n for n in e) for e in edges), "graph edge")
    endpoints = [tuple(sorted(e)) for e in edges]
    require(len(set(endpoints))==len(endpoints), "duplicate lineage edge")
    _, components = lineage_components(nodes, endpoints)
    require(all(f in components for _,f in rows), "unit family absent from graph")
    if method=="fpr":
        require(set(policy)=={"cap","tail"}, "FPR policy")
        cap,tail=exact(policy["cap"]),exact(policy["tail"])
        require(0<cap<1 and 0<tail<1, "probabilities")
        normalized={"cap":str(cap),"tail":str(tail)}
    else:
        require(set(policy)=={"q","smoothed"} and type(policy["smoothed"]) is bool, "rank policy")
        q=exact(policy["q"])
        require(0<q<1, "q")
        normalized={"q":str(q),"smoothed":policy["smoothed"]}
    return dict(schema="dev95_synthetic_scope_v1",method=method,units=sorted(rows),
                nodes=sorted(nodes),edges=sorted(endpoints),policy=normalized,
                partition="synthetic_method_development_only")

def review_claim(scope, status, basis=None):
    """An asserted review, never a proof of independence or an authenticated signature."""
    require(status is True or status is False or status is None, "strict tri-state")
    require((status is None and basis is None) or
            (status is not None and is_hash(basis)), "basis digest required for decision")
    return dict(scope_sha256=digest(scope), status=status, basis_sha256=basis)

def assess(scope, expected_scope_sha256, outcomes, reviews, *, finalized):
    """Calculate only conditional reference results with full, bound assumption declarations."""
    require(type(scope) is dict and set(scope)=={
        "schema","method","units","nodes","edges","policy","partition"}, "scope roster")
    frozen=freeze(scope["method"], scope["units"],scope["nodes"],scope["edges"],scope["policy"])
    require(canon(frozen)==canon(scope) and is_hash(expected_scope_sha256) and
            digest(frozen)==expected_scope_sha256,"scope mismatch")
    method=frozen["method"]
    require(type(finalized) is bool and type(outcomes) in (list,tuple), "outcome roster")
    require(type(reviews) is dict and set(reviews)==set(REQUIRED[method]),"review roster")
    blocked=[]; unverified=[]
    for k in REQUIRED[method]:
        v=reviews[k]
        require(type(v) is dict and set(v)=={"scope_sha256","status","basis_sha256"}, "review fields")
        require(v==review_claim(frozen,v["status"],v["basis_sha256"]),"stale/mismatched review")
        if v["status"] is False: blocked.append(k)
        if v["status"] is None: unverified.append(k)
    _, components=lineage_components(frozen["nodes"],frozen["edges"])
    ids={u for u,_ in frozen["units"]}
    groups={}
    for u,family in frozen["units"]:
        groups.setdefault(components[family],[]).append(u)
    collisions=tuple(tuple(sorted(v)) for _,v in sorted(groups.items()) if len(v)>1)
    if collisions: blocked.append("multiple_units_in_known_lineage_component")
    values={}
    for row in outcomes:
        require(type(row) in (list,tuple) and len(row)==2, "outcome pair")
        u,value=row
        require(type(u) is str and u in ids and u not in values, "unexpected/duplicate outcome")
        if method=="fpr":
            require(value is None or value is True or value is False, "verdict must be explicit tri-state")
        else:
            require(value is None or (type(value) is str and value=="early") or type(value) in (int,F), "score or explicit early")
            require(type(value) is not bool, "boolean score")
        values[u]=value
    missing=sorted(ids-values.keys())
    unknown=sorted(u for u,v in values.items() if v is None)
    if not finalized: unverified.append("finalized_planned_look")
    if missing: unverified.append("complete_roster")
    if method=="rank" and unknown: unverified.append("all_scores_observed_or_explicit_early")
    result=dict(scope_sha256=expected_scope_sha256,method=method,planned=len(ids),
        known_lineage_components=len(groups),collisions=collisions,missing=missing,
        unknown=unknown,failed=blocked,unverified=unverified,
        status="blocked" if blocked else ("unverified" if unverified else "conditional_reference_only"),
        arithmetic_result=None,independence_verified_by_code=False,
        authenticated_review=False,operational_release=False,calibration_access=False,
        holdout_access=False,scientific_acceptance=False,model_training=False)
    if blocked or unverified:
        return result
    policy=frozen["policy"]
    if method=="fpr":
        actual=sum(v is True for v in values.values())
        result["arithmetic_result"]=dict(false_flags=actual,unknown=len(unknown),
            possible_counts=(actual,actual+len(unknown)),
            sensitivity=fpr_missing_verdict_sensitivity(len(ids),actual,len(unknown),
                         exact(policy["cap"]),tail=exact(policy["tail"])))
    else:
        rank=marginal_rank(len(ids),exact(policy["q"]))
        threshold=finite_threshold(tuple(values.values()),rank,smoothed=policy["smoothed"])
        result["arithmetic_result"]=dict(rank=rank,threshold=threshold,
            status="blocked_rank" if threshold is None else "conditional_threshold",
            guarantee="marginal_only_under_declared_assumptions",conditional_risk_bound=None)
    return result
