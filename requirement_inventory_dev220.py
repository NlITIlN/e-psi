"""Append-only evidence inventory, not independent review or scientific gate update."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent
def read(f):return json.loads((BASE/f).read_bytes())
def digest(f):return hashlib.sha256((BASE/f).read_bytes()).hexdigest()
PRIOR="evidence/v36_dev114_prospective_trace.json"
HIST="evidence/v36_historical_traceability_dev13_2026-12-23.json"
GATE="evidence/v36_dev174_actual_readiness.json"
FORM="evidence/v37_dev191_integrated_formal_receipt.json"
REPLAY="evidence/v37_dev218_actual_cli_receipt.json"
REG="evidence/v37_dev219_integrated_regression.json"
# The delta rows point to actual artifacts; remaining scientific premises and
# historical requirements are not closed by this bookkeeping.
DELTA=[
("P0-R01-SCOPE",["evidence/v37_dev198_fictional_reference_protocol.json"],"Prospective independent reference role rehearsal, no actual human reference or source population.","target_domain_and_claims"),
("P0-R02-DATA",["evidence/v36_dev180_graph_coarsening_reference.json","evidence/v37_dev196_fictional_frame_draw.json","evidence/v37_dev206_actual_composed_source_screen.json"],"Unknown lineage blocked; no confirmed newly independent family, material-level rights and actual sampling mechanism unresolved.","source_rights_and_lineage"),
("P0-R03-MASS",["evidence/v36_dev147_finite_world_bridge.json","evidence/v36_dev149_evidence_refinement_bridge.json"],"Symbolic finite structure only; actual independent semantic obligation identities, weights and primary denominators not established.","semantic_obligation_reference"),
("P0-R04-OBLIGATION",["evidence/v37_dev198_fictional_reference_protocol.json"],"Role/adjudication rehearsal, not real applicability/triggering; future semantic protocol needed.","semantic_obligation_reference"),
("P0-R05-UPDATE",[],"No new source-backed coverage of prior model-under-test gate; arithmetic diagnostics distinguish implementation from model capability, no size-based causal conclusion.","prospective_B_domain_and_eligibility"),
("P0-R06-FACTOR",[],"No new joint actual repeat/covariance design, paired family observations or causal mechanism guarantee.","paired_repeat_design"),
("P0-R07-TASK-A",["evidence/v36_dev181_macro_ba_all_correct_reference.json","evidence/v36_dev187_macro_ba_dependence_envelope.json","evidence/v37_dev198_fictional_reference_protocol.json"],"Alternate all-success bounds are restricted; four-class weighting, source-eligible independent families and human reference require adoption.","A_primary_estimand_and_reference"),
("P0-R08-C",["evidence/v37_dev198_fictional_reference_protocol.json"],"No actual C conditions, independent reference or sampling; prior synthetic DiD and FPR/TPR controls retained.","C_primary_design_and_reference"),
("P0-R09-STATIC",["evidence/v37_dev207_static_adapter.json","evidence/v37_dev208_independent_static_reference.json"],"Frozen synthetic axis/stratum/weight plan and independent exact projection; actual production axes, population and observations not adopted.","actual_static_plan"),
("P0-R10-FRICTION",[],"Owner choice fixed prescheduled vs sequential, usefulness definition and cutoff remains explicit; do not infer missing semantics.","primary_usefulness_schedule_cutoff"),
("P0-R11-DYNAMICS-PANEL",["evidence/v37_dev211_independent_longitudinal_reference.json","evidence/v37_dev212_panel_guard.json","evidence/v37_dev215_neutral_review_checks.json"],"Synthetic fixed-cohort support and exact fixed-truth panel coverage; actual longitudinal identities, sampling and joint confidence validity unresolved.","actual_longitudinal_and_panel_design"),
("P0-R12-OUTPUT",["evidence/v37_dev216_episode_projection.json","evidence/v37_dev217_episode_projection_reference.json"],"Separate fictional technical card views and exact provenance; independent semantic evidence and real reporting protocol, no operational route/logistic fitting.","semantic_reference_and_reporting"),
("P0-R13-RELEASE",["evidence/v36_dev150_weighted_stratified_frame.json","evidence/v36_dev187_macro_ba_dependence_envelope.json","evidence/v37_dev196_fictional_frame_draw.json","evidence/v37_dev197_formal_finite_draw_counts.json"],"Design arithmetic only; target risk, actual sample frame and coverage conditions, calibration protocol not adopted.","statistical_target_and_release_protocol"),
("P0-R14-REPLAY",[REPLAY,REG],"Ten named technical stages and actual full pinned suite; 12 original IDs still unmapped; independent source-equivalence review and explicit replacement adoption not completed.","historical_artifact_or_successor_review")
]
def build():
    prior=read(PRIOR);hist=read(HIST);gate=read(GATE);formal=read(FORM);r=read(REPLAY);reg=read(REG)
    rows=[]
    assert [x["requirement"] for x in prior["rows"]]==[x[0] for x in DELTA]
    assert hist["unmapped_base_ids"]==prior["historical_unmapped_ids"]==r["result"]["historical_unmapped_ids"]
    assert len(hist["unmapped_base_ids"])==12 and not hist["historical_T01_T22_recovered"]
    assert r["exit"]==0 and len(r["result"]["stages"])==10 and not r["result"]["successor_adopted"]
    assert reg["finish"]["fingerprint_equal"] and reg["finish"]["exit_code"]==0 and reg["result"]["passed"]==1433
    assert reg["result"]["total"]==1434 and reg["result"]["skipped"]==1
    assert formal["counts"]["distinct_total"]==477
    supplemental=read("evidence/v37_dev197_formal_finite_draw_counts.json")
    assert len(supplemental["theorems"])==5 and supplemental["positive_exit"]==0 and supplemental["negative_exit"]==1
    for old,(rid,paths,remaining,next_scope) in zip(prior["rows"],DELTA,strict=True):
        rows.append(dict(requirement=rid,source_section=old["source_section"],prior_boundary=old["technical_boundary"],prior_remaining=old["remaining"],
            additional_evidence={f:digest(f) for f in paths},remaining_now=remaining,next_scope=next_scope,
            source_equivalence="unverified",scientific_status="not_admitted",historical_ids_closed=0))
    pins={f:digest(f) for f in [PRIOR,HIST,GATE,FORM,REPLAY,REG,"evidence/v37_dev197_formal_finite_draw_counts.json","docs/E_Psi_Spec_v3_7_RU.md","docs/E_Psi_Spec_v3_5_RU_repaired.md"]}
    # Preserve actual old tri-state gate; no state promoted based solely on new checks.
    status={k:v["status"] for k,v in gate["gates"].items()}
    assert (sum(v is True for v in status.values()),sum(v is False for v in status.values()),sum(v is None for v in status.values()))==(2,8,5)
    return dict(schema="dev220_requirement_inventory_v1",scope="method-development/evaluation",pins=pins,rows=rows,historical_unmapped_ids=hist["unmapped_base_ids"],historical_ids_closed=0,
        regression=reg["result"],replay_stages=r["result"]["stages"],formal_integrated_count=formal["counts"]["distinct_total"],formal_separate_count=len(supplemental["theorems"]),prior_gate_status=status,
        scientific_actual_n=0,source_equivalence_reviewed=False,successor_adopted=False,scientific_acceptance=False,operational_release=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=="__main__":
    d=build();p=BASE/"evidence/v37_dev220_requirement_inventory.json"
    with p.open("x",encoding="utf-8",newline="\n") as f:json.dump(d,f,ensure_ascii=False,sort_keys=True,indent=2);f.write("\n")
    print(digest(p.relative_to(BASE)))
