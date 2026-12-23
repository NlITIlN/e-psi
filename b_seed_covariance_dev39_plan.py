"""Technical seed-paired B pilot: one already-seen synthetic root; no scientific estimate."""
from collections import Counter
import random
from fractions import Fraction as F
from b_runner_dev01 import BASE,MODELS,B_ARMS,canonical,sha,strict_json
from b_new_structure_dispatch_dev07 import render
from b_new_structure_dev07 import candidate_triangle
from bc_candidate_reference import rounded
from b_structured_oracle_dev04 import STEP
ROOT='triangle_density_v1'
SEEDS=(1009,2027,3011,4001,5003,6011)
TEMPERATURE=.4
ORDER_SEED=38101
PLAN=BASE/'evidence/v36_b_seed_covariance_dev39_plan_2026-12-23.json'
KEY=BASE/'evidence/v36_b_seed_covariance_dev39_key_2026-12-23.json'
MANIFEST=BASE/'evidence/v36_b_seed_covariance_dev39_manifest_2026-12-23.json'
def make():
    rng=random.Random(ORDER_SEED);rows=[]
    for model,alias in MODELS.items():
        order=[(seed,arm) for seed in SEEDS for arm in B_ARMS];rng.shuffle(order)
        for seed,arm in order:
            ident=sha(f'b-seed-cov-dev39:{rng.getrandbits(256):064x}'.encode())[:32]
            rows.append(dict(model=model,root=ROOT,seed=seed,arm=arm,dispatch_id=ident,
                payload=dict(model=alias,messages=[dict(role='user',content=render(ROOT,arm))],
                             temperature=TEMPERATURE,seed=seed,max_tokens=768,stream=False,cache_prompt=False)))
    return rows
def keys(rows):
    oracle=candidate_triangle();out=[]
    for r in rows:
        a=r['arm'];p=F(oracle[a]['exact']) if a in ('T+','T-') else F(oracle['T+']['p0'])
        lr=F(oracle[a]['lr']) if a in ('T+','T-') else F(1)
        out.append(dict(dispatch_id=r['dispatch_id'],exact=str(p),grid=str(rounded(p,STEP)),lr=str(lr)))
    return out
def manifest(plan,oracle):
    return dict(schema='methodology_b_seed_covariance_dev39_v1',root=ROOT,planned=108,seeds=list(SEEDS),
        plan_sha256=sha(canonical(plan)),oracle_sha256=sha(canonical(oracle)),temperature=TEMPERATURE,
        scope='seed-paired fixed seen root diagnostic; finite listed seed roster, not random representative sample',
        grammar='root ::= "Probability: " ("0." [0-9] [0-9] | "1.00")',
        random_population_covariance_claimed=False,independence_claimed=False,scientific_acceptance=False,
        model_training=False,original_policy_changed=False)
def validate(plan,key,m):
    if plan!=make() or key!=keys(plan) or m!=manifest(plan,key):raise ValueError('frozen plan mismatch')
    if len(plan)!=108 or len({r['dispatch_id'] for r in plan})!=108:raise ValueError('ID roster')
    if Counter((r['model'],r['seed'],r['arm']) for r in plan)!=Counter((m,s,a) for m in MODELS for s in SEEDS for a in B_ARMS):raise ValueError('factor roster')
    return True
def load():
    p,k,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)];validate(p,k,m);return p,k,m
if __name__=='__main__':
    p=make();k=keys(p);m=manifest(p,k);validate(p,k,m)
    for path,b in ((PLAN,p),(KEY,k),(MANIFEST,m)):path.open('xb').write(canonical(b))
    print(m)