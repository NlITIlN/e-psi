"""Integrated readiness evidence snapshot for Dev115; does not approve any route."""
from pathlib import Path
import hashlib,json
from readiness_dev35 import check,TECH,SCI,HIST,SUCCESSOR
R=Path(__file__).resolve().parent
PINS={
'evidence/v36_dev114_prospective_trace.json':'9fb020ae70b8b1ca5d6049e93252a4eb9ccd55722c181ce3a355b3aa9bf20d21',
'evidence/v36_dev113_integrated_regression.json':'338470047f123bdb1b9826b71fd49dc47fc3b0601fe9c871ad2727f3c665fdda',
'evidence/v36_dev104_source_eligibility_manifest.json':'ca5846ae58dd88ed4b3683fb7a3c4fe2a3a951ae91ad65d060617b0af5af8cff',
'evidence/v36_dev105_source_screen_reference.json':'025055b455e66dcdeac6ce09319886eac5cea95d69c40df476f896a6b19bbdcb',
'evidence/v36_historical_traceability_dev13_2026-12-23.json':'2cbdc6e9a865568475d101b1be9b12b0bd1c9fefb6df309620b766aca0d3beb2',
'evidence/v36_dev110_fixed_power_plan.json':'acf905e72d4663e7d2744aadada2c04c35c654e99385f68667a8afe22eaf4ea4',
'evidence/v36_dev112_team_review_receipt.json':'bccc46731b59352b22ee0601cf578519699a89d9644a742d84ab0aa08d65cbab',
'evidence/v36_dev99_joint_friction_candidate.json':'4d31f3af56daafafb53971a6fa4b7549ff71dc19699d6963669586acfade1410',
'evidence/v36_dev100_schedule_candidate.json':'63a6067d84153c092982208a705ac4dad852576059536a0996267a011046cb03',
}
def load_pins():
    out={}
    for p,s in PINS.items():
        b=(R/p).read_bytes()
        if hashlib.sha256(b).hexdigest()!=s:raise ValueError('pinned evidence changed: '+p)
        out[p]=json.loads(b)
    return out
# Explicitly distinguish unverified (None) from known not satisfied (False).
E={
'source_requirements_covered':(None,'14 rows mapped to evidence; a section tag does not establish source-equivalence or complete implemented semantics.'),
'runner_reproducible':(None,'Exact references and pinned suite replayed; full historical executable absent and no single adopted successor end-to-end runner validated.'),
'technical_tests_complete':(None,'1071 pass, one historical skip; independent coverage of all obligations and production wiring not established.'),
'artifact_lock_verified':(True,'Scoped pinned evidence, 22 formal source files and observed tested revision; not a lawful corpus or all untracked files.'),
'independent_families_verified':(False,'26 seen records, scientific admitted n=0, no verified independent cohort.'),
'source_rights_reviewed':(False,'Material-specific intended-cohort rights clearance incomplete; earlier source-policy reads do not meet the gate.'),
'human_reference_established':(False,'Human participation deferred; machine reviews are not independent human gold.'),
'method_preregistered':(False,'Synthetic pilots preregistered; no adopted full scientific target/unit/sampling and reference protocol.'),
'partition_frozen_before_variants':(False,'No admitted scientific cohort or frozen actual partition; technical fixtures and seen-exclusion ledger separate.'),
'calibration_protocol_fixed':(None,'Exact threshold/tie and applicability mathematics exist; actual policy and cases not adopted or frozen.'),
'holdout_access_not_used':(True,'Recorded project work did not access a Holdout; no actual Holdout exists in this snapshot. No claim about provider pretraining.'),
'historical_runner_recovered':(False,'12 base T IDs remain unmapped in Dev13; original full historical runner not recovered.'),
'historical_runner_passed':(None,'No whole historical executable to test; named self-tests and successor references do not establish original suite pass.'),
'successor_explicitly_adopted':(False,'Dev114 is proposed section crosswalk, not owner adoption of a named, versioned technical replacement.'),
'successor_trace_equivalence_reviewed':(False,'Independent source-equivalence review not completed; three synthetic mathematical reviews do not establish source equivalence.'),
}
def report():
    pins=load_pins()
    cross=pins['evidence/v36_dev114_prospective_trace.json']; full=pins['evidence/v36_dev113_integrated_regression.json']; sources=pins['evidence/v36_dev104_source_eligibility_manifest.json']
    hist=pins['evidence/v36_historical_traceability_dev13_2026-12-23.json']
    assert len(cross['rows'])==14 and cross['formal']['unique_theorems']==410
    assert (full['passed'],full['skipped'],full['exit_code'])==(1071,1,0)
    assert len(sources['rows'])==26 and sources['scientific_admitted_n']==0 and sources['nominal_n'] is None
    assert not sources['human_reference'] and not sources['legal_clearance'] and not sources['independence_verified']
    assert len(hist['unmapped_base_ids'])==12 and not hist['historical_T01_T22_recovered']
    assert not any(cross[k] for k in ('successor_adopted','independent_trace_review_complete','scientific_acceptance','calibration_access','holdout_access'))
    for p,d in pins.items():
        assert not any(d.get(k,False) for k in ('scientific_acceptance','scientific_admission','model_training','calibration_access','holdout_access')),p
    evidence={k:v[0] for k,v in E.items()}
    assert set(evidence)==set(TECH+SCI+HIST+SUCCESSOR)
    return dict(schema='v36_dev115_actual_readiness_v1',scope='method-development/evaluation partition only; evidence-backed current readiness decision, not an adoption or approval',parent='0e95f8b8683df92c51261b4e674c26a11cda25c3',pins=PINS,gates={k:dict(status=v[0],reason=v[1]) for k,v in E.items()},readiness=check(evidence),counts=dict(formal_unique=410,formal_memberships=592,full_python_total=1072,full_python_passed=1071,full_python_skip=1,seen_records=26,scientific_admitted=0,historical_unmapped=12),science_approval=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(report(),indent=2,sort_keys=True))
