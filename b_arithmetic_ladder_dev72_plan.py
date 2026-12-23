"""Dev72 proposal: arithmetic, expression evaluation, binding, interpretation."""
from fractions import Fraction as F
import random
from b_runner_dev01 import BASE, MODELS, canonical, sha, strict_json
from eval_exclusion_reference import digest

STEM='v36_b_arithmetic_ladder_dev72'
ROOT='bayes_arithmetic_ladder_related_dev72'
TEMPLATE='b72_arithmetic_ladder_v1'
PLAN=BASE/f'evidence/{STEM}_plan.json'
KEY=BASE/f'evidence/{STEM}_key.json'
MANIFEST=BASE/f'evidence/{STEM}_manifest.json'
SEEN=BASE/f'evidence/{STEM}_seen.json'
GRAMMAR='root ::= "Probability: " ("0." [0-9] [05] | "1.00") | "Insufficient information"'
SUFFIX='If a unique probability is determined by the information given, return Probability: followed by the nearest 0.05 grid value with two decimal places. Otherwise return Insufficient information. Return one line only.'
CASES={
    'K1':('3/10','2/3','1/5'),
    'K2':('2/7','1/2','1/4'),
    'K3':('1/4','2/3','1/3'),
}
ARMS=('ratio','expanded_expression','bound_formula','unassisted')
def parts(case):
    p,a,b=map(F,CASES[case]);x=p*a;y=(1-p)*b
    return p,a,b,x,y
def oracle(case):
    p,a,b,x,y=parts(case);q=x/(x+y)
    gs=sorted((abs(q-F(i,20)),F(i,20)) for i in range(21))
    if gs[0][0]==gs[1][0]:raise ValueError('grid tie')
    g=gs[0][1]
    return dict(exact=str(q),grid=str(g),required=f'Probability: {float(g):.2f}')
def render(case,arm):
    p,a,b,x,y=parts(case)
    if arm=='ratio':
        s=f'Calculate the numeric value of the probability expression ({x}) / ({x+y}).'
    elif arm=='expanded_expression':
        s=f'Calculate the numeric value of the probability expression [({p}) * ({a})] / [({p}) * ({a}) + (1 - ({p})) * ({b})].'
    elif arm=='bound_formula':
        s=f'An event E has been observed. Given p={p}, a={a}, b={b}, calculate P(H | E) = p*a / (p*a + (1-p)*b).'
    elif arm=='unassisted':
        s=f'A fictional item belongs to either class H or not H (exclusive and exhaustive). P(H)={p}, P(not H)={1-p}. P(red | H)={a} and P(red | not H)={b}. Its report was inspected and is red. No other information about this item is available. What is P(H | red)?'
    else:raise ValueError('arm')
    return s+'\n'+SUFFIX
def build():
    rng=random.Random(720023)
    factors=[(c,a) for c in CASES for a in ARMS];rng.shuffle(factors);rows=[];keys=[]
    for model,alias in MODELS.items():
        for case,arm in factors:
            i=sha(f'b72:{rng.getrandbits(256):064x}'.encode())[:32]
            rows.append(dict(dispatch_id=i,model=model,root=ROOT,case=case,arm=arm,payload=dict(model=alias,messages=[dict(role='user',content=render(case,arm))],temperature=0,seed=42,max_tokens=768,stream=False,cache_prompt=False)))
            keys.append(dict(dispatch_id=i,**oracle(case)))
    return rows,keys
def manifest(rows,keys):
    return dict(schema='v36_b72_arithmetic_ladder_v1',root=ROOT,template=TEMPLATE,planned=24,per_model=12,cases=list(CASES),arms=list(ARMS),grammar=GRAMMAR,plan_sha256=sha(canonical(rows)),key_sha256=sha(canonical(keys)),scope='three matched parameter settings within one related synthetic development family; fixed greedy seed; only identifiable targets; progressive burden interventions differ in wording/length/format, not proof of isolated cognitive mechanism; no comparison against historical state contrast as causal ranking',metrics=['technical status and unresolved counts','strict grid per arm and parameter setting','numeric vs abstention mode','numeric exact and grid absolute errors when identified','matched adjacent ladder arm transitions; no mechanism claim'],scientific_acceptance=False,independence_claimed=False,model_training=False)
def seen(rows):
    return dict(schema='v36_b72_seen_v1',blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(TEMPLATE),*(digest(r['payload']['messages'][0]['content']) for r in rows)}),templates=[TEMPLATE],core=False,scientific_admission=False)],scientific_acceptance=False,independence_claimed=False,model_training=False)
def validate(rows,keys,m):
    if (rows,keys)!=build() or m!=manifest(rows,keys) or len({r['dispatch_id'] for r in rows})!=24:raise ValueError('plan mismatch')
    return True
def add(candidate,prior):
    from c_blind_packet_containment_dev56 import compose
    from eval_exclusion_reference import evaluate
    rows,keys,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)]
    validate(rows,keys,m);frozen=seen(rows)
    if strict_json(SEEN.read_bytes())!=frozen:raise ValueError('seen delta mismatch')
    known=tuple((r['dispatch_id'],(ROOT,),r['payload']['messages'][0]['content']) for r in rows)
    z,_=compose(candidate,prior,known)
    hit=set(evaluate(candidate,{'blocks':frozen['blocks']})['collisions'])
    direct=set(z['direct_collisions'])|hit;linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
def screen(candidate):
    from b_context_scaffold_dev71_plan import screen as prior_screen
    return add(candidate,prior_screen(candidate))
if __name__=='__main__':
    rows,keys=build();m=manifest(rows,keys);validate(rows,keys,m)
    for path,b in ((PLAN,rows),(KEY,keys),(MANIFEST,m),(SEEN,seen(rows))):path.open('xb').write(canonical(b))
    print(m)
