"""Local author draft only, no dispatch or independent reference claim."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib
from development_candidate_inventory_dev155 import report as inventory
from aggregate_source_intake_dev152 import audit
D=Path(__file__).resolve().parent
PINS={'evidence/v36_dev156_aggregate_reference_prereg.json':'4c6b80ac19066c022d43befce51ebd132d529754a7e48cc52f173609f3097117','evidence/v36_dev155_development_inventory.json':'8b4366db828d70327853766669455e381a8eb40f63e3495f18a80c53f01c413a','evidence/v36_dev157_aggregate_reference_challenges.json':'4cdd40bf41072ad53658ebb59efba54592ee5e0bc7f37311ddc46fbe8719835b'}
KINDS=('faithful','contradiction','unsupported')
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def read(p):
    b=(D/p).read_bytes();require(sha(b)==PINS[p],'pin '+p);return json.loads(b)
def build():
    pp,ii,dd=list(PINS);p=read(pp);i=read(ii);draft=read(dd)
    require(i==inventory() and p['inventory_sha256']==PINS[ii],'inventory replay')
    rows=i['candidates'][-2:];require([x['root'] for x in rows]==[x['root'] for x in p['source_records']],'candidate scope')
    exp=[]
    for r,x in zip(rows,p['source_records'],strict=True):
        require(x['scope_sha256']==r['scope_sha256'] and x['original_sha256']==[z['sha256'] for z in r['originals']],'scope pin')
        exp.extend((r,c,k) for c,k in zip(x['challenge_ids'],x['constructs'],strict=True))
    require([x['id'] for x in draft]==[c for r,c,k in exp] and len(draft)==4,'challenge roster')
    source=audit();n=source['ncua']['selected_pdf_rows_2024Q4_2025Q3_2025Q4_pct_abs'];b=source['blm']
    require(F(n['Number of members'][2])-F(n['Number of members'][0])==F('2.4') and F(n['Number of members'][2])-F(n['Number of members'][1])==F('-.1'),'membership signs')
    require(F(n['Total assets'][2])-F(n['Total assets'][0])==F('125.7') and n['Total assets'][4]=='126','rounding displayed')
    worlds=[(F('2307.4'),F('2433.1')),(F('2307.41'),F('2433.12'))];deltas=[]
    for a,z in worlds:
        require(abs(a-F('2307.4'))<F('.05') and abs(z-F('2433.1'))<F('.05') and abs(z-a-126)<F('.5') and abs(100*(z-a)/a-F('5.4'))<F('.05'),'possible nearest display world');deltas.append(str(z-a))
    require(deltas[0]!=deltas[1],'unrounded difference nonidentification')
    require(b['placements_minus_removals']==227 and b['trained2020_missing']==[None]*3 and b['fy2025_flows']['Animals Trained']==(346,21,367),'BLM source')
    # Hypothetical distinct-event worlds, not inferred real counts: same gross flow totals, different overlap.
    flow_witness=[{'removed':7853,'placed':8080,'overlap':k,'removed_not_placed':7853-k,'placed_not_removed':8080-k} for k in (4000,7853)]
    require(all(x['removed_not_placed']>=0 and x['placed_not_removed']>=0 for x in flow_witness),'cohort witness')
    prompt=[];key=[];scopes=[]
    for (r,c,k),q in zip(exp,draft,strict=True):
        require(set(q)=={'id','dossier',*KINDS,'rationales'} and len(q['rationales'])==3 and len(set(q[x] for x in KINDS))==3,'draft schema')
        scope=dict(root=r['root'],scope_sha256=r['scope_sha256'],original_sha256=[x['sha256'] for x in r['originals']],challenge_id=c,construct=k,dossier_sha256=sha(q['dossier'].encode()))
        scope['reference_scope_sha256']=sha(canonical(scope));scopes.append(scope)
        for kind,why in zip(KINDS,q['rationales'],strict=True):
            rid=sha(canonical([c,q[kind]]))[:20];prompt.append(dict(row_id=rid,challenge_id=c,dossier=q['dossier'],statement=q[kind]));key.append(dict(row_id=rid,challenge_id=c,expected_author_label=kind,rationale=why,reference_scope_sha256=scope['reference_scope_sha256']))
    require(len({x['row_id'] for x in prompt})==len(prompt)==len(key)==12,'unique opaque ids');prompt.sort(key=lambda x:x['row_id']);key.sort(key=lambda x:x['row_id'])
    return dict(schema='v36_dev157_aggregate_author_draft_v1',pins=PINS,scope='already-seen source-bound author draft, not independent gold or approved dispatch',candidate_count=2,challenge_count=4,reference_variant_count=12,challenge_scopes=scopes,local_prompt_only=prompt,local_author_key=key,logical_prompt_sha256=sha(canonical(prompt)),logical_key_sha256=sha(canonical(key)),hypothetical_rounding_deltas=deltas,hypothetical_flow_overlap_witnesses=flow_witness,human_reference=False,independent_semantic_review=False,independence_verified=False,legal_clearance=False,candidate_dispatch_authorized=False,scientific_admission=False,model_training=False,calibration_access=False,holdout_access=False,new_model_calls=0)
if __name__=='__main__':print(json.dumps(build(),sort_keys=True,indent=2))
