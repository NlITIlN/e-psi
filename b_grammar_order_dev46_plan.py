"""Prospective B46 exact B45 payload replay with only grammar alternative order reversed."""
import random,re
from b_runner_dev01 import BASE,MODELS,canonical,sha,strict_json
from b_report_identification_dev45_plan import PLAN as P45,KEY as K45,MANIFEST as M45,GRAMMAR as G45,validate as validate45
PREVIOUS=BASE/'evidence/v36_b_report_identification_dev45_receipt.json'
PREVIOUS_SHA='60bec498c65f81c5fea1c93302b0dc15d93f84e1876182f7b4023a9fd59425cd'
GRAMMAR='root ::= "Insufficient information" | "Probability: " ("0." [0-9] [05] | "1.00")'
STEM='v36_b_grammar_order_dev46'
PLAN=BASE/f'evidence/{STEM}_plan.json'
KEY=BASE/f'evidence/{STEM}_key.json'
MANIFEST=BASE/f'evidence/{STEM}_manifest.json'
def make():
    p,k,m=[strict_json(x.read_bytes()) for x in (P45,K45,M45)];validate45(p,k,m)
    if sha(PREVIOUS.read_bytes())!=PREVIOUS_SHA:raise ValueError('baseline receipt pin')
    key={x['dispatch_id']:x for x in k}
    rng=random.Random(46001);rows=[];keys=[]
    for r in p:
        i=sha(f'b46:{rng.getrandbits(256):064x}'.encode())[:32]
        old=r['dispatch_id'];rows.append(dict(**{s:v for s,v in r.items() if s!='dispatch_id'},dispatch_id=i,baseline_dispatch_id=old))
        keys.append(dict(**{s:v for s,v in key[old].items() if s!='dispatch_id'},dispatch_id=i))
    return rows,keys
def manifest(p,k):
    return dict(schema='methodology_b46_grammar_order_v1',planned=24,plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),baseline_receipt_sha256=PREVIOUS_SHA,grammar=GRAMMAR,baseline_grammar=G45,
        scope='paired seen-root replay; grammar alternatives only reversed, identical accepted strings. New server starts are nuisance; order within each model unchanged.',
        new_prompt_sha256=[],scientific_acceptance=False,independence_claimed=False,model_training=False)
def validate(p,k,m):
    if (p,k)!=make() or m!=manifest(p,k):raise ValueError('plan mismatch')
    if len(p)!=24 or len({x['dispatch_id'] for x in p})!=24:raise ValueError('roster')
    return True
if __name__=='__main__':
    p,k=make();m=manifest(p,k);validate(p,k,m)
    for path,b in ((PLAN,p),(KEY,k),(MANIFEST,m)):path.open('xb').write(canonical(b))
    print(m)