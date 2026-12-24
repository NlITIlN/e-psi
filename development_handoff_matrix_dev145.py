"""Dev145 prospective source-bound evidence handoff matrix; not a clearance or dispatch API."""
from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent
R=D if (D/'evidence').is_dir() else D.parent/'e-psi'
INV='evidence/v36_dev136_development_inventory.json'
INVPIN='03f6dae31c96bfbea1f666b815be30daf9f76e0ccddb4cdebe8860b23b7bc779'
REF='evidence/v36_dev138_reference_draft.json'
REFPIN='481123f4b54f2711cb7d88da9c7cbe034cc5a55eccf5d561396176c4c68bbd1a'
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def read_pin(name,pin):
    b=(R/name).read_bytes();req(sha(b)==pin,'pin mismatch '+name);return json.loads(b)
GATES=('material_specific_rights','lineage_review','independent_sampling_design','human_reference_protocol','method_preregistration','partition_frozen_before_variants','calibration_protocol_fixed')
def report():
    i=read_pin(INV,INVPIN);r=read_pin(REF,REFPIN)
    req((i['counts']['captured_candidate_records'],i['counts']['scientific_admitted'])==(8,0),'inventory scope')
    req((r['candidate_count'],r['challenge_count'],r['reference_variant_count'])==(8,16,48),'reference design')
    rows=[]
    for a in i['candidates']:
        root=a['root'];ch=[c for c in r['challenge_scopes'] if c['root']==root]
        req(len(ch)==2 and all(c['scope_sha256']==a['scope_sha256'] for c in ch),'challenge source scope')
        req(a['seen'] and a['exclude_future_calibration_holdout'] and not a['scientific_admission'],'exposure')
        cids={x['challenge_id'] for x in ch}
        key=[k for k in r['local_author_key'] if k['challenge_id'] in cids]
        req(len(key)==6,'variants')
        state=dict(root=root,source_scope_sha256=a['scope_sha256'],known_component=a['known_component'],
            original_hashes=[x['sha256'] for x in a['originals']],
            challenge_scope_hashes=[x['reference_scope_sha256'] for x in ch],draft_variants=6,
            permitted_now='local source-only author review and exact technical checks; no new model dispatch',
            seen=True,future_blind_holdout_eligible=False,future_calibration_eligible=False,partition='development_draft',
            material_specific_rights='observation_only_not_clearance',
            lineage_review='known_component_identity_only' if a['known_component'] is not None else 'unassigned_provisional',
            independence_verified=False,source_specific_independent_reference=False,human_reference=False,
            candidate_dispatch_authorized=False,scientific_admission=False,
            prospective_local_review_gate='obtain scope-bound material-use clearance and independently review exact dossier/claim; separate label and rationale review, preserve disagreement; record explicit bounded dispatch roster before any model calls',
            future_scientific_gate='do not reuse seen source for blind calibration/holdout; new eligible pre-frozen independent families and all required authenticated receipts')
        state['matrix_scope_sha256']=sha(canonical(state));rows.append(state)
    req(len(rows)==8 and sum(x['draft_variants'] for x in rows)==48,'matrix count')
    return dict(schema='v36_dev145_development_handoff_matrix_v1',inventory_sha256=INVPIN,reference_draft_sha256=REFPIN,
        scope='prospective source-bound handoff checklist only. No legal advice, grant, admission or dispatch. Human reference deferred by owner; do not recruit.',
        rows=rows,required_future_scientific_gates=list(GATES),
        known_components_represented=3,provisional_candidates=5,seen_candidate_records=8,source_draft_variants=48,
        local_author_review_completed=True,actual_source_independent_review_completed=False,
        permissible_next_without_new_scope_approval='continue source-only technical checks, synthetic generic reviewer calibration, mathematical formalization and source review preparation',
        future_blind_holdout_eligible_n=0,future_calibration_eligible_n=0,science_admitted_n=0,
        local_model_dispatch_authorized_n=0,model_training=False,scientific_acceptance=False,independence_verified=False,legal_clearance=False,human_reference=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
