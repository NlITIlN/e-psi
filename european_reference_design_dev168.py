"""Source-bound local author draft; not independent labels or dispatch."""
from fractions import Fraction as F
import json
from aggregate_reference_design_dev157 import D,sha,canonical,require,KINDS,build as prior_build
from development_candidate_inventory_dev166 import report as inventory
from european_aggregate_intake_dev163 import audit
PINS={'evidence/v36_dev167_european_reference_prereg.json':'4faa0ac5f6917d64ea52761d369505acd565548178b983c91b4f85d6667e6c82','evidence/v36_dev166_development_inventory.json':'d6f1fcee71c961776aad714cd28eb2eef219f61f56434413f074dc315ea5ee51','evidence/v36_dev168_european_reference_challenges.json':'074107faefd2b210d834676472e628b4ab34729674a7f00785b00828687021b0','evidence/v36_dev157_aggregate_reference_receipt.json':'aa24738816d10e24d91196cd64b12667f056a3e025658c93264f21e2f4f9faba'}
def read(p):
    b=(D/p).read_bytes();require(sha(b)==PINS[p],'pin '+p);return json.loads(b)
def build():
    pp,ii,dd,pr=list(PINS);p=read(pp);i=read(ii);draft=read(dd);prev=read(pr)
    require(i==inventory() and prev==prior_build() and p['inventory_sha256']==PINS[ii],'prior replay')
    rows=i['candidates'][-2:];require([x['root'] for x in rows]==[x['root'] for x in p['source_records']],'source roster')
    exp=[]
    for r,x in zip(rows,p['source_records'],strict=True):
        require(x['scope_sha256']==r['scope_sha256'] and x['original_sha256']==[z['sha256'] for z in r['originals']],'scope pin')
        exp.extend((r,c,k) for c,k in zip(x['challenge_ids'],x['constructs'],strict=True))
    require([x['id'] for x in draft]==[c for r,c,k in exp] and len(draft)==4,'challenge roster')
    a=audit();d=a['dft'];e=a['eurostat'];parts=list(map(F,['262.4','58.8','16.3','2.0','3.0']))
    require(sum(parts)==F('342.5') and d['motor_total_billion']=='342.6' and d['pedal_cycles_billion']=='3.7','DfT displayed numbers')
    motor_worlds=[]
    for total in (F('342.60'),F('342.61')):
        w=[x+(total-sum(parts))/5 for x in parts]
        require(sum(w)==total and abs(total-F('342.6'))<F('.05') and all(abs(x-y)<F('.05') for x,y in zip(parts,w,strict=True)),'DfT latent witness')
        motor_worlds.append(dict(total=str(total),components=list(map(str,w))))
    geography=[dict(england=F('292.6'),scotland=s,wales=F('50')-s) for s in (F('30'),F('35'))]
    require(all(sum(w.values())==F('342.6') for w in geography),'GB distinct scope witnesses')
    ratios=[]
    for generated in (F('516.6'),F('516.7')):
        recycled=F('248.4');rate=100*recycled/generated
        require(F('516.5')<=generated<F('517.5') and F('247.5')<=recycled<F('248.5') and F('48.05')<=rate<F('48.15'),'2024 latent witness')
        ratios.append(dict(generated=str(generated),recycled=str(recycled),percent=str(rate)))
    require(F(24800,517)!=F('48.1') and e['rounding_compatibility']['2024']['displayed_ratio_percent']==str(F(24800,517)),'displayed ratio')
    c=e['conditional_2014_check'];lower=F(2075,48);upper=F(861,20)
    require(F(c['strict_lower_recycling_percent'])==lower and F(c['reported_percent_upper'])==upper and lower>upper and c['incompatible_under_assumptions'] and not c['actual_source_error_proven'],'conditional only')
    prompt=[];key=[];scopes=[]
    for (r,c,k),q in zip(exp,draft,strict=True):
        require(set(q)=={'id','dossier',*KINDS,'rationales'} and len(q['rationales'])==3 and len(set(q[x] for x in KINDS))==3,'draft schema')
        scope=dict(root=r['root'],scope_sha256=r['scope_sha256'],original_sha256=[x['sha256'] for x in r['originals']],challenge_id=c,construct=k,dossier_sha256=sha(q['dossier'].encode()))
        scope['reference_scope_sha256']=sha(canonical(scope));scopes.append(scope)
        for kind,why in zip(KINDS,q['rationales'],strict=True):
            rid=sha(canonical([c,q[kind]]))[:20];prompt.append(dict(row_id=rid,challenge_id=c,dossier=q['dossier'],statement=q[kind]));key.append(dict(row_id=rid,challenge_id=c,expected_author_label=kind,rationale=why,reference_scope_sha256=scope['reference_scope_sha256']))
    require(len({x['row_id'] for x in prompt})==len(prompt)==len(key)==12,'unique opaque ids')
    prompt.sort(key=lambda x:x['row_id']);key.sort(key=lambda x:x['row_id'])
    return dict(schema='v36_dev168_european_author_draft_v1',pins=PINS,scope='already-seen source-bound author draft, not independent gold or approved dispatch',candidate_count=2,challenge_count=4,reference_variant_count=12,challenge_scopes=scopes,local_prompt_only=prompt,local_author_key=key,logical_prompt_sha256=sha(canonical(prompt)),logical_key_sha256=sha(canonical(key)),hypothetical_motor_worlds=motor_worlds,hypothetical_geography_worlds=[{k:str(v) for k,v in w.items()} for w in geography],hypothetical_2024_ratio_worlds=ratios,conditional_2014_bounds=[str(lower),str(upper)],human_reference=False,independent_semantic_review=False,independence_verified=False,legal_clearance=False,candidate_dispatch_authorized=False,scientific_admission=False,model_training=False,calibration_access=False,holdout_access=False,new_model_calls=0)
if __name__=='__main__':print(json.dumps(build(),sort_keys=True,indent=2))
