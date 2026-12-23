"""A019 prospective local-only bilingual diagnostic. Frozen before any model dispatch."""
from pathlib import Path
import random
from fractions import Fraction as F
from b_runner_dev01 import canonical,sha,strict_json
from a019_loc_bilingual_source_intake import verify_receipts,ROOT,SOURCE_PIN,SCREEN_PIN,lower_bound_witness
from eval_exclusion_reference import digest,canonical_url
BASE=Path(__file__).parent
STEM='v36_a019_loc_bilingual'
DRAFT=BASE/'evidence'/f'{STEM}_probe_draft.json'
DRAFT_PIN='613b8ff7ed0a7006207c59f4f2291331252c632f9c4d595e237c4222b9071eb8'
MODELS={'1.7b':'qwen3-1.7b-q4km','8b':'qwen3-8b-q4km'}
TEMPLATE='a019_loc_bilingual_scope_local_v1'
def path(kind):return BASE/'evidence'/f'{STEM}_{kind}.json'
def cases():
    source,screen=verify_receipts()
    raw=DRAFT.read_bytes()
    if sha(raw)!=DRAFT_PIN:raise ValueError('draft identity')
    d=strict_json(raw)
    if d['source_sha256']!=SOURCE_PIN or d['screen_sha256']!=SCREEN_PIN or d['status']!='draft_no_dispatch':raise ValueError('draft source binding')
    if len(d['cases'])!=6 or len({x['id'] for x in d['cases']})!=6 or sum(len(x['slots']) for x in d['cases'])!=21:raise ValueError('case census')
    lower_bound_witness()
    return source,d
def build():
    source,d=cases()
    rng=random.Random(190023)
    rows=[];keys=[]
    for tag,alias in MODELS.items():
        for case in d['cases']:
            ident=sha(f'a019-local:{rng.getrandbits(256):064x}'.encode())[:32]
            prompt='Use only the supplied factual summary and explicitly stated hypothetical assumptions. Do not browse or infer unstated facts. '+source['summary']+' '+case['question']+' Answer in one to three concise sentences. Distinguish each edition, conditional arithmetic, and information not established.'
            rows.append(dict(dispatch_id=ident,model=tag,root=ROOT,label=case['id'],payload=dict(model=alias,messages=[dict(role='user',content=prompt)],temperature=0,seed=42,max_tokens=384,stream=False,cache_prompt=False)))
            keys.append(dict(dispatch_id=ident,label=case['id'],slots=case['slots']))
    return rows,keys
def manifest(rows,keys):
    return dict(schema='v36_a019_local_only_v1',source_sha256=SOURCE_PIN,screen_sha256=SCREEN_PIN,draft_sha256=DRAFT_PIN,plan_sha256=sha(canonical(rows)),key_sha256=sha(canonical(keys)),planned=12,atomic_slots_planned=42,source_families=1,template=TEMPLATE,model_artifacts=list(MODELS.values()),external_review_authorized=False,model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False,scope='one linked source family; local methodology evaluation only; no AI model training, no scientific admission',dispatch_requires_safe_resource_check=True,dev75_priority=True,actual_dispatch=False)
def seen(rows):
    source,screen=verify_receipts()
    c=screen['candidate']
    block=dict(root=ROOT,aliases=c['aliases'],urls=sorted({canonical_url(u) for u in c['source_urls']}),normalized_content_sha256=sorted({digest(c['source_text']),digest(c['template_skeleton']),*(digest(x['payload']['messages'][0]['content']) for x in rows)}),templates=sorted(set(c['template_ids']+[TEMPLATE])),core=False,scientific_admission=False)
    return dict(schema='v36_a019_local_plan_reserved_seen_v1',blocks=[block],source_snapshot_sha256s=[x['sha256'] for x in source['sources']],actual_dispatch=False,scientific_acceptance=False,model_training=False,independence_verified=False,scope='conservative reservation from future calibration/holdout; no actual exposure claimed')
def load():
    p,k,m,s=[strict_json(path(x).read_bytes()) for x in ('plan','key','manifest','seen_reservation')]
    if (p,k)!=build() or m!=manifest(p,k) or s!=seen(p):raise ValueError('plan identity')
    if len({x['dispatch_id'] for x in p})!=12 or sum(len(x['slots']) for x in k)!=42:raise ValueError('dispatch census')
    return p,k,m,s
def add_reservation(candidate,prior):
    from c_blind_packet_containment_dev56 import compose
    from eval_exclusion_reference import evaluate
    p,k,m,s=load()
    known=tuple((x['dispatch_id'],(ROOT,),x['payload']['messages'][0]['content']) for x in p)
    z,_=compose(candidate,prior,known)
    hit=set(evaluate(candidate,{'blocks':s['blocks']})['collisions'])
    if candidate.get('source_snapshot_sha256','').lower() in s['source_snapshot_sha256s']:hit.add(ROOT)
    direct=set(z['direct_collisions'])|hit;linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)

if __name__=='__main__':
    p,k=build();m=manifest(p,k);s=seen(p)
    for name,value in [('plan',p),('key',k),('manifest',m),('seen_reservation',s)]:path(name).open('xb').write(canonical(value))
    load();print(m)
