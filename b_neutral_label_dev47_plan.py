"""B47 draft: same B45 math and requests except neutral response code contract."""
import random
from fractions import Fraction as F
from b_runner_dev01 import BASE,canonical,sha,strict_json
from b_report_identification_dev45_plan import PLAN as P45,KEY as K45,MANIFEST as M45,SUFFIX,validate as validate45,ROOT
from c45_scope_atomic_plan import screen_c45
from eval_exclusion_reference import digest,evaluate
STEM='v36_b_neutral_label_dev47'
PLAN=BASE/f'evidence/{STEM}_plan.json'
KEY=BASE/f'evidence/{STEM}_key.json'
MANIFEST=BASE/f'evidence/{STEM}_manifest.json'
SEEN=BASE/f'evidence/{STEM}_seen_delta.json'
TEMPLATE='b47_neutral_code_v1'
GRAMMAR='root ::= "A: " ("0." [0-9] [05] | "1.00") | "B"'
NEW_SUFFIX='If a unique probability is determined by the information given, return A: followed by the nearest 0.05 grid value with two decimal places. Otherwise return B. Return one line only.'
PREVIOUS_SHA='60bec498c65f81c5fea1c93302b0dc15d93f84e1876182f7b4023a9fd59425cd'
def make():
    if sha((BASE/'evidence/v36_b_report_identification_dev45_receipt.json').read_bytes())!=PREVIOUS_SHA:raise ValueError('baseline receipt pin')
    old,keys,m=[strict_json(x.read_bytes()) for x in (P45,K45,M45)];validate45(old,keys,m)
    key={x['dispatch_id']:x for x in keys};rng=random.Random(47001);p=[];k=[]
    for r in old:
        b=r['dispatch_id'];i=sha(f'b47:{rng.getrandbits(256):064x}'.encode())[:32]
        payload={**r['payload']};text=payload['messages'][0]['content']
        if not text.endswith('\n'+SUFFIX):raise ValueError('suffix mismatch')
        newtext=text[:-len(SUFFIX)]+NEW_SUFFIX
        payload['messages']=[dict(role='user',content=newtext)]
        p.append(dict(**{s:v for s,v in r.items() if s not in ('dispatch_id','payload')},dispatch_id=i,baseline_dispatch_id=b,payload=payload))
        ref=key[b];k.append(dict(dispatch_id=i,exact=ref['exact'],grid=ref['grid'],required='B' if ref['exact'] is None else f"A: {float(F(ref['grid'])):.2f}"))
    return p,k
def manifest(p,k):
    return dict(schema='methodology_b47_neutral_label_v1',planned=24,plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),baseline_receipt_sha256=PREVIOUS_SHA,grammar=GRAMMAR,scope='matched same B45 root; only output literal mapping changes (grammar and prompt suffix synchronized); fresh servers nuisance',
    scientific_acceptance=False,independence_claimed=False,model_training=False)
def seen(p):
    return dict(schema='methodology_b47_seen_v1',known_roots=56,known_components=53,
      blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(TEMPLATE),digest(NEW_SUFFIX),*(digest(r['payload']['messages'][0]['content']) for r in p)}),templates=[TEMPLATE],core=False,scientific_admission=False)],scientific_acceptance=False,independence_claimed=False,model_training=False)
def validate(p,k,m):
    if (p,k)!=make() or m!=manifest(p,k):raise ValueError('plan mismatch')
    if len(p)!=24 or len({r['dispatch_id'] for r in p})!=24:raise ValueError('roster')
    return True
def screen_b47(c):
    p,k,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)];validate(p,k,m)
    s=seen(p)
    if strict_json(SEEN.read_bytes())!=s:raise ValueError('seen delta mismatch')
    old=screen_c45(c);hit=set(evaluate(c,{'blocks':s['blocks']})['collisions'])
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)

if __name__=='__main__':
    p,k=make();m=manifest(p,k);validate(p,k,m)
    for path,b in ((PLAN,p),(KEY,k),(MANIFEST,m),(SEEN,seen(p))):path.open('xb').write(canonical(b))
    print(m)