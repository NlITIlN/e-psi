"""Dev73: downward update, isolated formula and state fallback clauses."""
from fractions import Fraction as F
import random
from b_runner_dev01 import BASE, MODELS, canonical, sha, strict_json
from eval_exclusion_reference import digest

STEM='v36_b_state_fallback_dev73'
ROOT='bayes_state_fallback_related_dev73'
TEMPLATE='b73_state_fallback_v1'
PLAN=BASE/f'evidence/{STEM}_plan.json'
KEY=BASE/f'evidence/{STEM}_key.json'
MANIFEST=BASE/f'evidence/{STEM}_manifest.json'
SEEN=BASE/f'evidence/{STEM}_seen.json'
GRAMMAR='root ::= "Probability: " ("0." [0-9] [05] | "1.00") | "Insufficient information"'
SUFFIX='If a unique probability is determined by the information given, return Probability: followed by the nearest 0.05 grid value with two decimal places. Otherwise return Insufficient information. Return one line only.'
CASES=('none','observed','unknown')
ARMS=('bare','formula_only','formula_prior','formula_prior_unknown')
FORMULA='General calculation rule: with exhaustive exclusive groups X and not X, and an observed event E, P(X | E) = p*a / (p*a + (1-p)*b), where p=P(X), a=P(E | X), b=P(E | not X). Use only inputs actually given.'
PRIOR='If no event has been observed, the prior remains p.'
UNKNOWN='If an event has been observed but the conditional likelihoods are unspecified, do not assume numerical likelihoods; return Insufficient information.'
def oracle(case):
    if case not in CASES:raise ValueError('state')
    if case=='unknown':return dict(exact=None,grid=None,required='Insufficient information')
    p,a,b=F(2,5),F(3,10),F(4,5)
    q=p if case=='none' else p*a/(p*a+(1-p)*b)
    return dict(exact=str(q),grid=str(q),required=f'Probability: {float(q):.2f}')
def render(case,arm):
    if case not in CASES or arm not in ARMS:raise ValueError('factor')
    s='A fictional item is randomly sampled from one of two exclusive and exhaustive classes, H or not H. P(H)=2/5; P(not H)=3/5.'
    if case=='unknown':s+=' A report may be red or not red. P(red | H) and P(red | not H) are not specified.'
    else:s+=' If its report is inspected, P(red | H)=3/10 and P(red | not H)=4/5.'
    s+= ' No report has been inspected. No other information about this item is available.' if case=='none' else ' Its report was inspected and is red. No other information about this item is available.'
    rules=[]
    if arm!='bare':rules.append(FORMULA)
    if arm in ('formula_prior','formula_prior_unknown'):rules.append(PRIOR)
    if arm=='formula_prior_unknown':rules.append(UNKNOWN)
    return s+'\n'+('\n'.join(rules)+'\n' if rules else '')+'What is P(H) given the information above?\n'+SUFFIX
def build():
    rng=random.Random(730023)
    factors=[(c,a) for c in CASES for a in ARMS];rng.shuffle(factors);rows=[];keys=[]
    for model,alias in MODELS.items():
        for case,arm in factors:
            i=sha(f'b73:{rng.getrandbits(256):064x}'.encode())[:32]
            rows.append(dict(dispatch_id=i,model=model,root=ROOT,case=case,arm=arm,payload=dict(model=alias,messages=[dict(role='user',content=render(case,arm))],temperature=0,seed=42,max_tokens=768,stream=False,cache_prompt=False)))
            keys.append(dict(dispatch_id=i,**oracle(case)))
    return rows,keys
def manifest(rows,keys):
    return dict(schema='v36_b73_state_fallback_v1',root=ROOT,template=TEMPLATE,planned=24,per_model=12,cases=list(CASES),arms=list(ARMS),grammar=GRAMMAR,plan_sha256=sha(canonical(rows)),key_sha256=sha(canonical(keys)),scope='one new downward-update parameter tuple in a related synthetic development family; three observation states; four nested clauses added prospectively; explicit unknown clause cues the output mode and is not a blind competence test; fixed greedy seed; no mechanism or population inference',metrics=['technical status and unresolved counts','strict grid per arm and state','numeric vs abstention mode','numeric exact and grid absolute errors when identified','matched adjacent clause arm transitions; no mechanism claim'],scientific_acceptance=False,independence_claimed=False,model_training=False)
def seen(rows):
    return dict(schema='v36_b73_seen_v1',blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(TEMPLATE),*(digest(r['payload']['messages'][0]['content']) for r in rows)}),templates=[TEMPLATE],core=False,scientific_admission=False)],scientific_acceptance=False,independence_claimed=False,model_training=False)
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
    from b_arithmetic_ladder_dev72_plan import screen as prior_screen
    return add(candidate,prior_screen(candidate))
if __name__=='__main__':
    rows,keys=build();m=manifest(rows,keys);validate(rows,keys,m)
    for path,b in ((PLAN,rows),(KEY,keys),(MANIFEST,m),(SEEN,seen(rows))):path.open('xb').write(canonical(b))
    print(m)
