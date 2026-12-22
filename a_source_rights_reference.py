"""Conservative source policy ledger; never silently promote content to training."""
import json
from pathlib import Path
from collections import Counter
from intake_manifest_reference import a_roots
from eval_exclusion_reference import canonical_url
BASE=Path(__file__).parent
PATH="evidence/v36_a_provenance_rights_review_2026-12-23.json"
POTENTIAL={"official_general_reuse_with_conditions","cc_by_4_attribution_review"}
BLOCKED={"upstream_rights_review","noncommercial_or_specific_permission_review","explicit_ai_training_restriction"}
def load():
    return json.loads((BASE/PATH).read_text(encoding="utf-8-sig"))
def validate(d):
    expected={r["root"]:(canonical_url(r["source"]),r["authored_count"]) for r in a_roots()}
    seen={}
    for r in d["roots"]:
        root=r["root"]
        if root in seen or root not in expected or (canonical_url(r["source"]),r["authored_count"])!=expected[root]:raise ValueError("unexpected source lineage")
        if r["rights_status"] not in POTENTIAL|BLOCKED or not r["rights_evidence_url"].startswith("https://") or not r["upstream"] or not r["locator"]:raise ValueError("incomplete rights evidence")
        if r["train_admission"] is not False or r["eligible_for_new_training"] is not False or r["exclude_future_calibration_holdout"] is not True:raise ValueError("unauthorized admission")
        seen[root]=r
    if seen.keys()!=expected.keys() or d["scientific_independence_verified"] is not False or d["legal_clearance_claimed"] is not False:raise ValueError("unverified rights or independence")
    if seen["unesco_45com_inscriptions_2023"]["rights_status"]!="explicit_ai_training_restriction":raise ValueError("explicit restriction cannot be silently removed")
    return seen
def review(root,d=None):
    if d is None:d=load()
    records=validate(d)
    if root not in records:return dict(status="unreviewed",eligible_for_train=False,allow_new_annotation_for_train=False)
    r=records[root]
    return dict(status=r["rights_status"],eligible_for_train=False,allow_new_annotation_for_train=False,potential_rights_path=r["rights_status"] in POTENTIAL)
def summary(d):
    r=list(validate(d).values()); by=Counter()
    for x in r:by[x["rights_status"]]+=x["authored_count"]
    return dict(roots=len(r),cases=sum(by.values()),cases_by_rights=dict(by),potential_rights_path=sum(by[k] for k in POTENTIAL),rights_review_or_blocked=sum(by[k] for k in BLOCKED),train_admitted=0)



def review_methodology(root,d=None):
    """Evaluation-only project: separate source rights from prior numeric replay."""
    if d is None:d=load()
    records=validate(d)
    if root not in records:
        return dict(scope="unreviewed",historical_math_replay=False,external_source_reuse_review=True,model_training=False)
    r=records[root]
    return dict(scope="methodology_evaluation_only",historical_math_replay=True,external_source_reuse_review=r["rights_status"] in BLOCKED,attribution_conditions_review=True,model_training=False,scientific_admission=False)
