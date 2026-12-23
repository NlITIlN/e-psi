"""B42 exploratory matched one-factor diagnostics, not model training."""
from fractions import Fraction as F
from collections import Counter
import random
from b_runner_dev01 import BASE,MODELS,canonical,sha,strict_json
from b_seed_covariance_dev39_plan import load as prior,ROOT,SEEDS,TEMPERATURE
from b_new_structure_dispatch_dev07 import render
from eval_exclusion_reference import digest,evaluate
from a015_gap_atomic_candidate import screen_a015
ARMS=('T+','T-','C1')
CONDS=('grid','stats')
GRAMMARS={'grid':'root ::= "Probability: " ("0." [0-9] [05] | "1.00")',
          'stats':'root ::= "Probability: " ("0." [0-9] [0-9] | "1.00")'}
ADDITION=(' Derived likelihoods for the report procedure only: P(X at least 3/4 | H)=7/16; P(X at least 3/4 | not H)=1/16; '
          'P(X less than 3/4 | H)=9/16; P(X less than 3/4 | not H)=15/16. These are not observations.')
PLAN=BASE/'evidence/v36_b_factor_dev42_plan_2026-12-23.json'
KEY=BASE/'evidence/v36_b_factor_dev42_key_2026-12-23.json'
MANIFEST=BASE/'evidence/v36_b_factor_dev42_manifest_2026-12-23.json'
SEEN=BASE/'evidence/v36_b_factor_dev42_seen_delta_2026-12-23.json'
TEMPLATE='b42_triangle_sufficient_statistics_prompt_v1'
def make():
    old,keys,_=prior();lookup={(r['model'],r['seed'],r['arm']):r for r in old};ks={r['dispatch_id']:r for r in keys}
    rng=random.Random(42001);rows=[];out=[]
    for cond in CONDS:
        for model in MODELS:
            order=[(r["seed"],r["arm"]) for r in old if r["model"]==model and r["arm"] in ARMS]
            for seed,a in order:
                oldr=lookup[model,seed,a];p={**oldr['payload']}
                if cond=='stats':
                    source,body,suffix=p['messages'][0]['content'].split('\n')
                    p['messages']=[dict(role='user',content='\n'.join((source+ADDITION,body,suffix)))]
                ident=sha(f'b42:{rng.getrandbits(256):064x}'.encode())[:32]
                rows.append(dict(condition=cond,model=model,seed=seed,arm=a,root=ROOT,dispatch_id=ident,
                                 baseline_dispatch_id=oldr['dispatch_id'],payload=p))
                k=ks[oldr['dispatch_id']];out.append(dict(dispatch_id=ident,grid=k['grid'],exact=k['exact'],lr=k['lr']))
    return rows,out
def manifest(p,k):
    return dict(schema='methodology_b42_matched_factor_v1',planned=72,conditions=list(CONDS),arms=list(ARMS),
        grammar=GRAMMARS,plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),
        baseline_receipt_sha256='6c07dd201876b6bc7997c79ec925da182247a70e5fb2700954f4c86d73d8d9be',
        reason='exploratory targeted true-arm and C1 failures observed in B39, not main B score',
        order='within model/condition retain relative order from B39, nonselected arms skipped',
        scoring='technical/format/grid/oracle/boundary separate; matched numeric absolute errors to rounded oracle and exact latent target, no imputation',
        scientific_acceptance=False,model_training=False,original_policy_changed=False,independence_claimed=False)
def seen(p):
    hs=sorted({digest(r['payload']['messages'][0]['content']) for r in p if r['condition']=='stats'})
    if len(hs)!=3:raise ValueError('new prompt census')
    return dict(schema='methodology_b42_seen_prompt_delta_v1',root=ROOT,template=TEMPLATE,new_prompt_sha256=hs,
        known_roots=50,known_components=49,scientific_acceptance=False,model_training=False)
def validate(p,k,m):
    a,b=make()
    if p!=a or k!=b or m!=manifest(p,k):raise ValueError('plan mismatch')
    if len(p)!=72 or len({r['dispatch_id'] for r in p})!=72:raise ValueError('roster')
    return True
def load():
    p,k,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MANIFEST)];validate(p,k,m)
    if strict_json(SEEN.read_bytes())!=seen(p):raise ValueError('seen delta mismatch')
    return p,k,m
def screen(c):
    p,_,_=load();old=screen_a015(c);s=seen(p)
    b=dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=s['new_prompt_sha256'],templates=[TEMPLATE])
    direct=set(old['direct_collisions'])|set(evaluate(c,{'blocks':[b]})['collisions']);linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    p,k=make();m=manifest(p,k);s=seen(p);validate(p,k,m)
    for path,b in ((PLAN,p),(KEY,k),(MANIFEST,m),(SEEN,s)):path.open('xb').write(canonical(b))
    print(m)