"""Dev71: one paired fictional family, no scientific admission or training."""
from fractions import Fraction as F
import random
from b_runner_dev01 import BASE, MODELS, canonical, sha, strict_json
from eval_exclusion_reference import digest

ROOT='toy_crate_abstract_matched_dev71'
STEM='v36_b_context_scaffold_dev71'
PLAN=BASE/f'evidence/{STEM}_plan.json'
KEY=BASE/f'evidence/{STEM}_key.json'
MANIFEST=BASE/f'evidence/{STEM}_manifest.json'
SEEN=BASE/f'evidence/{STEM}_seen.json'
TEMPLATE='b71_context_scaffold_factorial_v1'
GRAMMAR='root ::= "Probability: " ("0." [0-9] [05] | "1.00") | "Insufficient information"'
STATES=('none','observed','unknown')
CONTEXTS=('familiar','abstract')
SCAFFOLDS=('unassisted','formula')
SUFFIX='If a unique probability is determined by the information given, return Probability: followed by the nearest 0.05 grid value with two decimal places. Otherwise return Insufficient information. Return one line only.'
FORMULA='General calculation rule: with exhaustive exclusive groups X and not X, and an observed event E, P(X | E) = p*a / (p*a + (1-p)*b), where p=P(X), a=P(E | X), b=P(E | not X). If no event has been observed, the prior remains p. Use only inputs actually given.'

def render(context,scaffold,state):
    if context not in CONTEXTS or scaffold not in SCAFFOLDS or state not in STATES:raise ValueError('factor')
    if context=='familiar':
        s='A toy is randomly picked from one of two crates, A or B. The chance it came from crate A is 1/5; from B it is 4/5.'
        if state!='unknown':s+=' If its sticker is inspected, the chance of a red sticker is 3/4 for toys from A and 1/2 for toys from B.'
        else:s+=' A sticker may be red or not red. The chances of a red sticker for toys from each crate are not specified.'
        s+= {'none':' No sticker has been inspected. No other information about this toy is available.','observed':' Its sticker was inspected and is red. No other information about this toy is available.','unknown':' Its sticker was inspected and is red. No other information about this toy is available.'}[state]
        query='What is the chance that this toy came from crate A given the information above?'
    else:
        s='A fictional item is randomly sampled from one of two exclusive and exhaustive classes, H or not H. P(H)=1/5; P(not H)=4/5.'
        if state!='unknown':s+=' If its report is inspected, P(red | H)=3/4 and P(red | not H)=1/2.'
        else:s+=' A report may be red or not red. P(red | H) and P(red | not H) are not specified.'
        s+= {'none':' No report has been inspected. No other information about this item is available.','observed':' Its report was inspected and is red. No other information about this item is available.','unknown':' Its report was inspected and is red. No other information about this item is available.'}[state]
        query='What is P(H) given the information above?'
    return s+'\n'+(FORMULA+'\n' if scaffold=='formula' else '')+query+'\n'+SUFFIX

def oracle(state):
    if state=='unknown':return dict(exact=None,grid=None,required='Insufficient information')
    p=F(1,5)
    if state=='observed':p=(p*F(3,4))/(p*F(3,4)+(1-p)*F(1,2))
    if state not in STATES:raise ValueError('state')
    dist=sorted((abs(p-F(i,20)),F(i,20)) for i in range(21))
    if dist[0][0]==dist[1][0]:raise ValueError('tie')
    g=dist[0][1]
    return dict(exact=str(p),grid=str(g),required=f'Probability: {float(g):.2f}')

def build():
    rng=random.Random(710023)
    factors=[(c,k,s) for c in CONTEXTS for k in SCAFFOLDS for s in STATES]
    rng.shuffle(factors);rows=[];keys=[]
    for model,alias in MODELS.items():
        for context,scaffold,state in factors:
            i=sha(f'b71:{rng.getrandbits(256):064x}'.encode())[:32]
            rows.append(dict(dispatch_id=i,model=model,root=ROOT,context=context,scaffold=scaffold,state=state,payload=dict(model=alias,messages=[dict(role='user',content=render(context,scaffold,state))],temperature=0,seed=42,max_tokens=768,stream=False,cache_prompt=False)))
            keys.append(dict(dispatch_id=i,**oracle(state)))
    return rows,keys

def manifest(rows,keys):
    return dict(schema='v36_b71_context_scaffold_v1',root=ROOT,template=TEMPLATE,planned=24,per_model=12,contexts=list(CONTEXTS),scaffolds=list(SCAFFOLDS),states=list(STATES),grammar=GRAMMAR,plan_sha256=sha(canonical(rows)),key_sha256=sha(canonical(keys)),scope='one correlated fictional family; matched contexts vary wording, scaffold is explicit rule, one fixed seed; fresh development diagnostic, not comparable to historical B45 as a causal size ranking',metrics=['technical status and unresolved counts','strict response per cell','matched familiar-minus-abstract contrast within scaffold/state','formula-minus-unassisted contrast within context/state','identification mode and grid error separately'],scientific_acceptance=False,independence_claimed=False,model_training=False)

def seen(rows):
    return dict(schema='v36_b71_seen_v1',blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(TEMPLATE),*(digest(r['payload']['messages'][0]['content']) for r in rows)}),templates=[TEMPLATE],core=False,scientific_admission=False)],scientific_acceptance=False,independence_claimed=False,model_training=False)

def validate(rows,keys,m):
    if (rows,keys)!=build() or m!=manifest(rows,keys) or len({r['dispatch_id'] for r in rows})!=24:raise ValueError('plan mismatch')
    return True

def screen(candidate):
    from full_solver_seen_dev69 import screen as prior_screen
    from c_blind_packet_containment_dev56 import compose
    from eval_exclusion_reference import evaluate
    rows,keys,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)]
    validate(rows,keys,m)
    frozen=seen(rows)
    if strict_json(SEEN.read_bytes())!=frozen:raise ValueError('seen delta mismatch')
    known=tuple((r['dispatch_id'],(ROOT,),r['payload']['messages'][0]['content']) for r in rows)
    z,_=compose(candidate,prior_screen(candidate),known)
    hit=set(evaluate(candidate,{'blocks':frozen['blocks']})['collisions'])
    direct=set(z['direct_collisions'])|hit;linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    rows,keys=build();m=manifest(rows,keys);validate(rows,keys,m)
    for path,b in ((PLAN,rows),(KEY,keys),(MANIFEST,m),(SEEN,seen(rows))):path.open('xb').write(canonical(b))
    print(m)
