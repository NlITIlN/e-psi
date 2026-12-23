"""B48 draft: same B47 math and requests except reversed letter-to-mode contract."""
import random
from fractions import Fraction as F
from b_runner_dev01 import BASE,canonical,sha,strict_json
from b_neutral_label_dev47_plan import PLAN as P47,KEY as K47,MANIFEST as M47,NEW_SUFFIX as SUFFIX,validate as validate47,ROOT
from c46_scope_context_plan import screen_c46
from eval_exclusion_reference import digest,evaluate
STEM='v36_b_swapped_label_dev48'
PLAN=BASE/f'evidence/{STEM}_plan.json'
KEY=BASE/f'evidence/{STEM}_key.json'
MANIFEST=BASE/f'evidence/{STEM}_manifest.json'
SEEN=BASE/f'evidence/{STEM}_seen_delta.json'
TEMPLATE='b48_swapped_code_v1'
GRAMMAR='root ::= "B: " ("0." [0-9] [05] | "1.00") | "A"'
NEW_SUFFIX='If a unique probability is determined by the information given, return B: followed by the nearest 0.05 grid value with two decimal places. Otherwise return A. Return one line only.'
PREVIOUS_SHA='874c4ef8f05c6972a2cabd05fdc619e9b7fbace1dc7e1265dc5249c0b2bd85e8'
def make():
    if sha((BASE/'evidence/v36_b_neutral_label_dev47_receipt.json').read_bytes())!=PREVIOUS_SHA:raise ValueError('baseline receipt pin')
    old,keys,m=[strict_json(x.read_bytes()) for x in (P47,K47,M47)];validate47(old,keys,m)
    key={x['dispatch_id']:x for x in keys};rng=random.Random(48001);p=[];k=[]
    for r in old:
        b=r['dispatch_id'];i=sha(f'b48:{rng.getrandbits(256):064x}'.encode())[:32]
        payload={**r['payload']};text=payload['messages'][0]['content']
        if not text.endswith('\n'+SUFFIX):raise ValueError('suffix mismatch')
        newtext=text[:-len(SUFFIX)]+NEW_SUFFIX
        payload['messages']=[dict(role='user',content=newtext)]
        p.append(dict(**{s:v for s,v in r.items() if s not in ('dispatch_id','payload','baseline_dispatch_id')},dispatch_id=i,baseline_dispatch_id=b,payload=payload))
        ref=key[b];k.append(dict(dispatch_id=i,exact=ref['exact'],grid=ref['grid'],required='A' if ref['exact'] is None else f"B: {float(F(ref['grid'])):.2f}"))
    return p,k
def manifest(p,k):
    return dict(schema='methodology_b48_swapped_label_v1',planned=24,plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),baseline_receipt_sha256=PREVIOUS_SHA,grammar=GRAMMAR,scope='matched same B47 root; only letter-to-mode mapping changes (grammar and prompt suffix synchronized); fresh servers nuisance',
    scientific_acceptance=False,independence_claimed=False,model_training=False)
def seen(p):
    return dict(schema='methodology_b48_seen_v1',
      blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(TEMPLATE),digest(NEW_SUFFIX),*(digest(r['payload']['messages'][0]['content']) for r in p)}),templates=[TEMPLATE],core=False,scientific_admission=False)],scientific_acceptance=False,independence_claimed=False,model_training=False)
def validate(p,k,m):
    if (p,k)!=make() or m!=manifest(p,k):raise ValueError('plan mismatch')
    if len(p)!=24 or len({r['dispatch_id'] for r in p})!=24:raise ValueError('roster')
    return True
def screen_b48(c):
    p,k,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)];validate(p,k,m)
    s=seen(p)
    if strict_json(SEEN.read_bytes())!=s:raise ValueError('seen delta mismatch')
    old=screen_c46(c);hit=set(evaluate(c,{'blocks':s['blocks']})['collisions'])
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)

if __name__=='__main__':
    p,k=make();m=manifest(p,k);validate(p,k,m)
    for path,b in ((PLAN,p),(KEY,k),(MANIFEST,m),(SEEN,seen(p))):path.open('xb').write(canonical(b))
    print(m)