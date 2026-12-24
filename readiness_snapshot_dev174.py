"""Updated evidence snapshot, preserving all historical tri-state gate decisions."""
from pathlib import Path
import hashlib,json
from readiness_dev35 import check
import readiness_snapshot_dev115 as prior
R=Path(__file__).resolve().parent
PINS={
'evidence/v36_dev115_actual_readiness.json':'96cf9e16e1ad4af1102a978183b15924c739955b535d5c813ca2b3877dcca664',
'evidence/v36_dev117_isolated_replay_receipt.json':'523208702b8a50d5be5342f0e5320efc20efb09ee57e2a668a8d4579703b99f3',
'evidence/v36_dev144_formal_snapshot_scope.json':'f5fc8934c4fb70ae5a3685aba19067d28bad503bf12501e98e5d045a743e2ee2',
'evidence/v36_dev146_formal_source_semantics.json':'505909711d0f1b72fd11cfb5319dc28e9c7722f728b7e6e9b6ffde4ae881da37',
'evidence/v36_dev148_formal_evidence_refinement.json':'55c1e720089d77d64d132571cf684409c5d32c04bcfebbc6bd5455d53e1d97ba',
'evidence/v36_dev169_formal_aggregate_rounding.json':'34a59d8eab22a2b9bd78d61baa5733e757b68cf1714d627490e864c69eabd5bb',
'evidence/v36_dev170_integrated_regression.json':'f742cc6e9af33a131448c27d9ea3bcb7c618bffcd289424ea50a6d9cb16c60a0',
'evidence/v36_dev166_development_inventory.json':'d6f1fcee71c961776aad714cd28eb2eef219f61f56434413f074dc315ea5ee51',
'evidence/v36_dev171_development_handoff_matrix.json':'4a644a2ee2e9d80851158728dfd8a3768ff969f4403e6088ac2a9a9a6c722f0d',
'evidence/v36_dev173_review_attribution_preflight.json':'5e309c736183c4da17a69d1b3dfa271cb7525ddbE1c3197dcfc5260da417b674'.lower()}
def load(p):
    b=(R/p).read_bytes()
    if hashlib.sha256(b).hexdigest()!=PINS[p]:raise ValueError('pin mismatch '+p)
    return json.loads(b)
def report():
    p,isolated,f1,f2,f3,f4,reg,inv,hand,provider=map(load,PINS)
    assert p==prior.report()
    assert [f1['theorem_count'],f2['theorem_count'],f3['new_theorem_count'],f4['new_theorem_count']]==[8,16,11,10]
    assert all(f['final_exit']==0 and f['negative_exit']==1 for f in (f1,f2,f3,f4))
    res=reg['result'];assert (res['total'],res['passed'],res['skipped'],res['errors'],res['failures'])==(1241,1240,1,0,0)
    assert reg['finish']['fingerprint_equal'] and reg['finish']['exit_code']==0 and reg['finish']['before']['tracked_count']==1562
    c=inv['counts'];assert (c['seen_records'],c['captured_candidate_records'],c['verified_original_documents'],c['discovery_only_remaining_roots'])==(34,12,14,8)
    assert hand['source_draft_variants']==72 and hand['seen_candidate_records']==12 and hand['science_admitted_n']==0
    assert provider['actual_submissions']==0 and not provider['dispatch_authorized'] and not provider['source_material_use_verified'] and not provider['owner_approved_exact_scope']
    assert all(v['verified_no_training_for_exact_account'] is False for v in provider['provider_screen'].values())
    gates={k:dict(v) for k,v in p['gates'].items()}
    reasons={
       'runner_reproducible':'Dev116 seven-stage deterministic offline replay and Dev117 isolated same-host archive replay exist; historical runner and adopted fully wired successor remain unverified.',
       'technical_tests_complete':'1,240 passes and one historical skip on pinned Dev169; standalone proof supplements and later focused receipts do not establish completeness/production wiring.',
       'artifact_lock_verified':'Scoped immutable run: 1,562 tracked files same fingerprint; all source/reference/policy evidence separately pinned. Does not verify every external file or lawful corpus.',
       'independent_families_verified':'34 seen diagnostic records plus eight separate discovery roots; 12 captured candidates, no admitted independent scientific family.',
       'source_rights_reviewed':'Source-specific public policy observations and attribution plan; material-use clearance and actual provider no-training handling remain unverified.',
       'human_reference_established':'72 local author variants, not independent gold; no human participation and no source-specific independent review completed.',
       'partition_frozen_before_variants':'All 12 captured source candidates already seen; none eligible for future blind calibration or holdout.',
       'successor_trace_equivalence_reviewed':'Further exact arithmetic and 45 new standalone Lean named statements complement 410 integrated ledger; no independent source-equivalence review.'
    }
    for k,v in reasons.items():gates[k]['reason']=v
    states={k:v['status'] for k,v in gates.items()};assert states=={k:v['status'] for k,v in p['gates'].items()}
    readiness=check(states);assert readiness==p['readiness']
    count=dict(p['counts']);count.update(full_python_total=1241,full_python_passed=1240,full_python_skip=1,seen_records=34,captured_candidates=12,verified_originals=14,discovery_only_roots=8,author_variants=72,standalone_formal_new=45,standalone_formal_integrated=False)
    return dict(schema='v36_dev174_actual_readiness_v1',parent='18d3f8f337300e8fa47d11236f0708e6b7228b3d',scope='method-development/evaluation only; pinned technical results and unchanged scientific gates',pins=PINS,gates=gates,readiness=readiness,counts=count,science_approval=False,model_training=False,calibration_access=False,holdout_access=False,source_dispatch=False,
        next_decisions=['adopt or reject proposed named technical candidate scope; this does not certify trace equivalence','continue local-only source-bound review after precise material-use scope, or approve limited public-source external review only after source rights and account no-training conditions are verified','adopt fresh scientific target, sampling design, independent reference and partition protocol separately'])
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
