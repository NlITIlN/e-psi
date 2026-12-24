"""Append-only prospective handoff for 12 seen candidate records, not an authorization."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent
R=D if (D/'evidence').is_dir() else D.parent/'e-psi'
PINS={'evidence/v36_dev145_development_handoff_matrix.json':'bc2a33186044c012e37fcc0dc9f9d19f899424769d14abeb3c4914a49ad4c38a',
      'evidence/v36_dev166_development_inventory.json':'d6f1fcee71c961776aad714cd28eb2eef219f61f56434413f074dc315ea5ee51',
      'evidence/v36_dev138_reference_draft.json':'481123f4b54f2711cb7d88da9c7cbe034cc5a55eccf5d561396176c4c68bbd1a',
      'evidence/v36_dev157_aggregate_reference_receipt.json':'aa24738816d10e24d91196cd64b12667f056a3e025658c93264f21e2f4f9faba',
      'evidence/v36_dev168_european_reference_receipt.json':'df9fb76b534c670b4e1b19b7c0f22772c0bdf4eaab03f52b73a5e4d618f2dfba'}
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def read_pin(p):
    b=(R/p).read_bytes();req(sha(b)==PINS[p],'pin mismatch '+p);return json.loads(b)
def report():
    prior,inv,*refs=map(read_pin,PINS)
    req((inv['counts']['captured_candidate_records'],inv['counts']['scientific_admitted'])==(12,0),'inventory scope')
    req([r['reference_variant_count'] for r in refs]==[48,12,12],'reference scopes')
    scope=[s for r in refs for s in r['challenge_scopes']]
    prompt=[p for r in refs for p in r['local_prompt_only']]
    key=[k for r in refs for k in r['local_author_key']]
    req(len({s['challenge_id'] for s in scope})==24 and len({p['row_id'] for p in prompt})==72 and {p['row_id'] for p in prompt}=={k['row_id'] for k in key},'unique scope and rows')
    rows=[]
    for a in inv['candidates']:
        ch=[c for c in scope if c['root']==a['root']]
        req(len(ch)==2 and all(c['scope_sha256']==a['scope_sha256'] for c in ch),'challenge source scope')
        req(a['seen'] and a['exclude_future_calibration_holdout'] and not a['scientific_admission'],'exposure')
        cids={x['challenge_id'] for x in ch}
        k=[x for x in key if x['challenge_id'] in cids];p=[x for x in prompt if x['challenge_id'] in cids]
        req(len(k)==len(p)==6 and {x['row_id'] for x in k}=={x['row_id'] for x in p},'row binding')
        for s in ch:
            sb=dict(s);pin=sb.pop('reference_scope_sha256');req(sha(canonical(sb))==pin,'reference scope hash')
            original=s.get('original_sha256',s.get('source_document_sha256'))
            req(original==[x['sha256'] for x in a['originals']],'original hashes')
            req(all(x['reference_scope_sha256']==pin for x in k if x['challenge_id']==s['challenge_id']),'key scope hash')
            req(all(sha(x['dossier'].encode())==s['dossier_sha256'] for x in p if x['challenge_id']==s['challenge_id']),'dossier scope hash')
        state=dict(root=a['root'],source_scope_sha256=a['scope_sha256'],known_component=a['known_component'],
            original_hashes=[x['sha256'] for x in a['originals']],challenge_scope_hashes=[x['reference_scope_sha256'] for x in ch],draft_variants=6,
            permitted_now='local source-only author review and exact technical checks; no new model dispatch',
            seen=True,future_blind_holdout_eligible=False,future_calibration_eligible=False,partition='development_draft',
            material_specific_rights='observation_only_not_clearance',
            lineage_review='known_component_identity_only' if a['known_component'] is not None else 'unassigned_provisional',
            independence_verified=False,source_specific_independent_reference=False,human_reference=False,
            candidate_dispatch_authorized=False,scientific_admission=False,
            prospective_local_review_gate='obtain scope-bound material-use clearance and independently review exact dossier/claim; separate label and rationale review, preserve disagreement; record explicit bounded dispatch roster before any model calls',
            future_scientific_gate='do not reuse seen source for blind calibration/holdout; new eligible pre-frozen independent families and all required authenticated receipts')
        state['matrix_scope_sha256']=sha(canonical(state));rows.append(state)
    req(rows[:8]==prior['rows'] and len(rows)==12 and sum(x['draft_variants'] for x in rows)==72,'append-only matrix')
    out=dict(prior)
    out.update(schema='v36_dev171_development_handoff_matrix_v1',pins=PINS,inventory_sha256=PINS[list(PINS)[1]],reference_draft_sha256=PINS[list(PINS)[2]],rows=rows,known_components_represented=3,provisional_candidates=9,seen_candidate_records=12,source_draft_variants=72,reference_receipts=[PINS[x] for x in list(PINS)[2:]],discovery_excluded_count=8,
        proposed_external_review_scope='not approved: two European aggregate candidates only; 12 own-word dossiers/claims, single statement per independent fresh chat, public source citation, no raw files/code/passport/keys or balance disclosure; separate material-use assessment and owner approval required',
        actual_source_independent_review_completed=False)
    return out
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
