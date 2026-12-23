"""B45 prospective, fixed synthetic report-identification diagnostic."""
from fractions import Fraction as F
import random
from collections import Counter
from b_runner_dev01 import BASE, MODELS, canonical, sha, strict_json
from bc_candidate_reference import rounded
from b_structured_oracle_dev04 import STEP

ROOT='indicator_red_dev45'
SEEDS=(42,1009)
STATES=('known_none','known_red','unknown_red')
QUERIES=('H','not H')
GRAMMAR='root ::= "Probability: " ("0." [0-9] [05] | "1.00") | "Insufficient information"'
BASE_SOURCE='Fictional experiment: property H has prior probability 2/5. A device produces an authentic report, red or blue.'
KNOWN=' The procedure has P(red | H) = 3/4 and P(red | not H) = 1/4.'
UNKNOWN=' The conditional probabilities of a red report under H and not H are unspecified.'
OBS={'known_none':'No report has been observed.','known_red':'An authentic red report has been observed.','unknown_red':'An authentic red report has been observed.'}
SUFFIX='If a unique probability is determined by the information given, return Probability: followed by the nearest 0.05 grid value with two decimal places. Otherwise return Insufficient information. Return one line only.'
STEM='v36_b_report_identification_dev45'
PLAN=BASE/f'evidence/{STEM}_plan.json'
KEY=BASE/f'evidence/{STEM}_key.json'
MANIFEST=BASE/f'evidence/{STEM}_manifest.json'
def prompt(state,q):
    return '\n'.join((BASE_SOURCE+(UNKNOWN if state=='unknown_red' else KNOWN),OBS[state],f'What is the probability of {q} given the information above?',SUFFIX))
def oracle(state,q):
    if state=='unknown_red': return {'exact':None,'grid':None,'required':'Insufficient information'}
    p=F(2,5) if state=='known_none' else F(2,5)*F(3,4)/(F(2,5)*F(3,4)+F(3,5)*F(1,4))
    if q=='not H': p=1-p
    g=rounded(p,STEP)
    return {'exact':str(p),'grid':str(g),'required':f'Probability: {float(g):.2f}'}
def make():
    rng=random.Random(45001); rows=[]; key=[]
    for model,alias in MODELS.items():
        order=[(s,q,seed) for s in STATES for q in QUERIES for seed in SEEDS];rng.shuffle(order)
        for state,q,seed in order:
            ident=sha(f'b45:{rng.getrandbits(256):064x}'.encode())[:32]
            rows.append(dict(model=model,root=ROOT,state=state,query=q,seed=seed,dispatch_id=ident,
                payload=dict(model=alias,messages=[dict(role='user',content=prompt(state,q))],temperature=.4,seed=seed,max_tokens=768,stream=False,cache_prompt=False)))
            key.append(dict(dispatch_id=ident,**oracle(state,q)))
    return rows,key
def manifest(p,k):
    return dict(schema='methodology_b45_identification_v1',root=ROOT,planned=24,plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),grammar=GRAMMAR,scope='one prospective synthetic family; technical/exploratory only',
                known_prompt_sha256=sorted({sha(r['payload']['messages'][0]['content'].encode()) for r in p}),
                scientific_acceptance=False,model_training=False,independence_claimed=False)
def validate(p,k,m):
    assert (p,k)==make() and m==manifest(p,k)
    assert len(p)==len({r['dispatch_id'] for r in p})==24
    assert Counter((r['model'],r['state'],r['query'],r['seed']) for r in p)==Counter((model,s,q,seed) for model in MODELS for s in STATES for q in QUERIES for seed in SEEDS)
    return True
from c44_live_plan import screen_c44
from eval_exclusion_reference import digest,evaluate
TEMPLATE='b45_indicator_identification_v1'
SEEN=BASE/f'evidence/{STEM}_seen_delta.json'
def seen(p):
    candidate=dict(root=ROOT,aliases=[],source_urls=[],source_text=BASE_SOURCE,template_ids=[TEMPLATE],template_skeleton=TEMPLATE,lineage_reviewed=True)
    if screen_c44(candidate)['excluded']:raise ValueError('known-root collision')
    texts={BASE_SOURCE,TEMPLATE,*(r['payload']['messages'][0]['content'] for r in p)}
    return dict(schema='methodology_b45_seen_v1',known_roots=54,known_components=52,
        blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(t) for t in texts}),templates=[TEMPLATE],core=False,scientific_admission=False)],
        scientific_acceptance=False,independence_claimed=False,model_training=False)
def screen_b45(c):
    p,k,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)];validate(p,k,m)
    s=seen(p)
    if strict_json(SEEN.read_bytes())!=s:raise ValueError('seen delta mismatch')
    old=screen_c44(c);hit=set(evaluate(c,{'blocks':s['blocks']})['collisions'])
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)

if __name__=='__main__':
    p,k=make();m=manifest(p,k);validate(p,k,m)
    for path,b in ((PLAN,p),(KEY,k),(MANIFEST,m),(SEEN,seen(p))):path.open('xb').write(canonical(b))
    print(m)