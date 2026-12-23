"""Dev76: bounded local diagnostic of atomic/composed rational calculations after Dev75.
No model admission, training, or retrospective rescoring.
"""
from fractions import Fraction as F
import random
from b_runner_dev01 import BASE,canonical,sha,strict_json
from eval_exclusion_reference import digest
from b_minimum_gate_14b_dev75_plan import ARTIFACTS,MODELS,RUNTIME,GUARDS
STEM='v36_b_rational_stages_dev76'
ROOT='b76_rational_stages_related'
TEMPLATE='b76_rational_stages_v1'
PARENT_ACTUAL=BASE/'evidence/v36_b_minimum_gate_14b_dev75_actual.json'
PARENT_ACTUAL_SHA='fb6ad85645d0dc7565167baf331acbf6f69a3213b6109b854965f50b948a4faf'
GRAMMAR='root ::= "Fraction: " [0-9]+ "/" [1-9] [0-9]* | "Insufficient information"'
SUFFIX='Return one line only: Fraction: numerator/denominator, with nonnegative integer numerator and positive integer denominator. An equivalent unreduced fraction is allowed. If the requested value is not uniquely determined, return Insufficient information.'
# Distinct inputs chosen by the author, not the peer-exposed examples; one related synthetic family.
CASES={'U':('2/7','3/4','1/6'),'D':('3/5','1/4','2/3')}
ARMS=('bind_a','bind_b','complement','product_u','product_v_oracle_q','upstream_composed','sum_oracle_masses','division_oracle_total','normalize_oracle_masses','whole_expression','context_exact','context_none','context_unknown','round_oracle','context_round')
RULE='If an event has been observed and its likelihoods are known with positive evidence probability, use p*a/(p*a+(1-p)*b), where p=P(H), a=P(E|H), b=P(E|not H). If no report has been inspected, use the prior p. If a report was inspected and is E but both likelihoods are unspecified, the posterior is not determined. Interpret only the information given.'
def path(kind):return BASE/'evidence'/f'{STEM}_{kind}.json'
def ratio(x):return f'{x.numerator}/{x.denominator}'
def parts(case):
    p,a,b=map(F,CASES[case]);q=1-p;u=p*a;v=q*b;s=u+v;r=u/s
    return p,a,b,q,u,v,s,r
def grid(x):
    k,rem=divmod(x.numerator*20,x.denominator)
    if 2*rem>x.denominator or (2*rem==x.denominator and k%2):k+=1
    return F(k,20)
def source(case,state):
    p,a,b,*_=parts(case)
    out=f'A fictional item was randomly sampled from exclusive and exhaustive classes H and not H. P(H)={p}. '
    if state=='unknown':out+='Both P(E|H) and P(E|not H) are unspecified. '
    else:out+=f'If inspected, a report has P(E|H)={a} and P(E|not H)={b}. '
    out+= 'No report has been inspected. No other information about this item is available.' if state=='none' else 'The report was inspected and is E. No other information about this item is available.'
    return out
def render(case,arm):
    p,a,b,q,u,v,s,r=parts(case)
    # No oracle values appended to the full prompt. Oracle-input arms replace upstream inputs.
    observed=source(case,'observed')
    atomic={
        'bind_a':(observed+' What value is stated for P(E|H)?',a),
        'bind_b':(observed+' What value is stated for P(E|not H)?',b),
        'complement':(f'Calculate 1-({p}).',q),
        'product_u':(f'Calculate ({p})*({a}).',u),
        'product_v_oracle_q':(f'Calculate ({q})*({b}).',v),
        'upstream_composed':(f'Calculate (1-({p}))*({b}).',v),
        'sum_oracle_masses':(f'Calculate ({u})+({v}).',s),
        'division_oracle_total':(f'Calculate ({u})/({s}).',r),
        'normalize_oracle_masses':(f'Calculate ({u})/(({u})+({v})).',r),
        'whole_expression':(f'Calculate (({p})*({a}))/((({p})*({a}))+(1-({p}))*({b})).',r),
        'context_exact':(observed+' '+RULE+' What is P(H) given this information?',r),
        'context_none':(source(case,'none')+' '+RULE+' What is P(H) given this information?',p),
        'context_unknown':(source(case,'unknown')+' '+RULE+' What is P(H) given this information?',None),
        'round_oracle':(f'Round the exact probability {r} to the nearest multiple of 1/20 (ties go to even integer grid index). Return that rounded value as a fraction.',grid(r)),
        'context_round':(observed+' '+RULE+' What is P(H) given this information, rounded to the nearest multiple of 1/20 (ties go to even integer grid index)? Return that rounded value as a fraction.',grid(r)),
    }
    question,key=atomic[arm]
    return question+'\n'+SUFFIX,key
def build():
    if sha(PARENT_ACTUAL.read_bytes())!=PARENT_ACTUAL_SHA:raise ValueError('parent receipt identity')
    parent=strict_json(PARENT_ACTUAL.read_bytes())['summary']
    if not parent['comparison_complete'] or parent['smallest_observed_passing'] is not None:raise ValueError('parent gate unresolved or passed')
    rng=random.Random(760023);factors=[(c,a) for c in CASES for a in ARMS];rng.shuffle(factors);rows=[];keys=[]
    for case,arm in factors:
        prompt,v=render(case,arm);ident=sha(f'b76:{rng.getrandbits(256):064x}'.encode())[:32]
        rows.append(dict(dispatch_id=ident,model='14b',root=ROOT,case=case,arm=arm,payload=dict(model=MODELS['14b'],messages=[dict(role='user',content=prompt)],temperature=0,seed=42,max_tokens=128,stream=False,cache_prompt=False)))
        keys.append(dict(dispatch_id=ident,case=case,arm=arm,exact=None if v is None else ratio(v)))
    return rows,keys
def manifest(rows,keys):
    return dict(schema='v36_b76_rational_stages_v1',root=ROOT,template=TEMPLATE,parent_actual_sha256=PARENT_ACTUAL_SHA,planned=30,cases=CASES,arms=list(ARMS),grammar=GRAMMAR,plan_sha256=sha(canonical(rows)),key_sha256=sha(canonical(keys)),runtime=RUNTIME,guards=GUARDS,artifact=ARTIFACTS['14b'],scope='single 14B artifact, two linked locally authored tuples, diagnostic only; independent single-turn prompts (not independent sampling units). Oracle inputs are deliberate bypass scaffolds, no adaptive chaining. Exact rational and rounded-fraction target differ; neither replaces Dev75 legacy grid contract. Compare only matched cells descriptively; do not infer internal causes, population, or gate pass.',metrics=['transport qualified and unresolved per arm','semantic fraction equality, optional canonical reduced fraction separately','numeric-vs-abstention mode','each case and paired contrasts; no pooled pass threshold'],scientific_acceptance=False,independence_claimed=False,model_training=False,actual_dispatch=False)
def seen(rows):
    return dict(schema='v36_b76_reserved_seen_v1',blocks=[dict(root=ROOT,aliases=[],urls=[],normalized_content_sha256=sorted({digest(TEMPLATE),*(digest(r['payload']['messages'][0]['content']) for r in rows)}),templates=[TEMPLATE],core=False,scientific_admission=False)],actual_dispatch=False,scientific_acceptance=False,independence_claimed=False,model_training=False)
def load():
    rows,keys,m,s=[strict_json(path(x).read_bytes()) for x in ('plan','key','manifest','seen_reservation')]
    if (rows,keys)!=build() or canonical(m)!=canonical(manifest(rows,keys)) or s!=seen(rows):raise ValueError('frozen plan identity')
    if len(rows)!=30 or len({r['dispatch_id'] for r in rows})!=30:raise ValueError('roster')
    return rows,keys,m,s
def add_reservation(candidate,prior):
    from c_blind_packet_containment_dev56 import compose
    from eval_exclusion_reference import evaluate
    rows,keys,m,s=load()
    known=tuple((r['dispatch_id'],(ROOT,),r['payload']['messages'][0]['content']) for r in rows)
    z,_=compose(candidate,prior,known);hit=set(evaluate(candidate,{'blocks':s['blocks']})['collisions'])
    direct=set(z['direct_collisions'])|hit;linked=set(z['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    rows,keys=build();m=manifest(rows,keys);s=seen(rows)
    for n,v in [('plan',rows),('key',keys),('manifest',m),('seen_reservation',s)]:path(n).open('xb').write(canonical(v))
    load();print(m)
