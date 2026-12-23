"""B49 prospective mathematical prior contrast; original B45 response contract."""
import random
from fractions import Fraction as F
from b_runner_dev01 import BASE,canonical,sha,strict_json
from b_report_identification_dev45_plan import PLAN as P45,KEY as K45,MANIFEST as M45,SUFFIX,GRAMMAR,BASE_SOURCE,validate as validate45,ROOT
from b_swapped_label_dev48_plan import screen_b48
from eval_exclusion_reference import digest,evaluate
STEM='v36_b_prior_value_dev49'
PLAN=BASE/f'evidence/{STEM}_plan.json';KEY=BASE/f'evidence/{STEM}_key.json';MANIFEST=BASE/f'evidence/{STEM}_manifest.json';SEEN=BASE/f'evidence/{STEM}_seen_delta.json'
TEMPLATE='b49_prior_value_v1'
PREVIOUS_SHA='60bec498c65f81c5fea1c93302b0dc15d93f84e1876182f7b4023a9fd59425cd'
NEW_SOURCE=BASE_SOURCE.replace('prior probability 2/5','prior probability 3/5')
PRIOR=F(3,5)
def oracle(state,q):
    if state=='unknown_red':return dict(exact=None,grid=None,required='Insufficient information')
    p=PRIOR if state=='known_none' else PRIOR*F(3,4)/(PRIOR*F(3,4)+(1-PRIOR)*F(1,4))
    if q=='not H':p=1-p
    # All resulting grid positions are unique nearest; reject any tie.
    distances=[(abs(p-F(i,20)),F(i,20)) for i in range(21)]
    best=sorted(distances)
    if best[0][0]==best[1][0]:raise ValueError('grid tie')
    g=best[0][1]
    return dict(exact=str(p),grid=str(g),required=f'Probability: {float(g):.2f}')
def make():
    if sha((BASE/'evidence/v36_b_report_identification_dev45_receipt.json').read_bytes())!=PREVIOUS_SHA:raise ValueError('baseline receipt pin')
    old,keys,m=[strict_json(x.read_bytes()) for x in (P45,K45,M45)];validate45(old,keys,m)
    oldkeys={r['dispatch_id']:r for r in keys};rng=random.Random(49001);p=[];k=[]
    for r in old:
        b=r['dispatch_id'];i=sha(f'b49:{rng.getrandbits(256):064x}'.encode())[:32]
        payload={**r['payload']};text=payload['messages'][0]['content']
        if not text.startswith(BASE_SOURCE):raise ValueError('source prefix')
        payload['messages']=[dict(role='user',content=NEW_SOURCE+text[len(BASE_SOURCE):])]
        p.append(dict(**{s:v for s,v in r.items() if s not in ('dispatch_id','payload')},dispatch_id=i,baseline_dispatch_id=b,payload=payload))
        k.append(dict(dispatch_id=i,**oracle(r['state'],r['query'])))
        if (oldkeys[b]['exact'] is None)!=(k[-1]['exact'] is None):raise ValueError('identification changed')
    return p,k
def manifest(p,k):
    return dict(schema='methodology_b49_prior_value_v1',planned=24,plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),baseline_receipt_sha256=PREVIOUS_SHA,grammar=GRAMMAR,scope='matched same B45 family; only mathematical prior 2/5 to 3/5 changes; separate old/new references; fresh servers nuisance',old_prior='2/5',new_prior='3/5',scientific_acceptance=False,independence_claimed=False,model_training=False)
def seen(p):
    return dict(schema='methodology_b49_seen_v1',blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(TEMPLATE),digest(NEW_SOURCE),*(digest(r['payload']['messages'][0]['content']) for r in p)}),templates=[TEMPLATE],core=False,scientific_admission=False)],scientific_acceptance=False,independence_claimed=False,model_training=False)
def validate(p,k,m):
    if (p,k)!=make() or m!=manifest(p,k):raise ValueError('plan mismatch')
    if len(p)!=24 or len({r['dispatch_id'] for r in p})!=24:raise ValueError('roster')
    return True
def screen_b49(c):
    p,k,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)];validate(p,k,m);s=seen(p)
    if strict_json(SEEN.read_bytes())!=s:raise ValueError('seen delta mismatch')
    old=screen_b48(c);hit=set(evaluate(c,{'blocks':s['blocks']})['collisions'])
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    p,k=make();m=manifest(p,k);validate(p,k,m)
    for path,b in ((PLAN,p),(KEY,k),(MANIFEST,m),(SEEN,seen(p))):path.open('xb').write(canonical(b))
    print(m)