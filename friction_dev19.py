"""Dev19 prospective friction bounds; no retroactive interpretation of Phi."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
BASE=Path(__file__).parent
SPEC=BASE/'docs/E_Psi_Spec_v3_5_RU_repaired.md'
SPEC_PIN='40bf1e978a809cad2d5be49844beb4177e4a9f2b1ad121af3eef8608df86b188'
PATH=BASE/'evidence/v36_friction_dev19_2026-12-23.json'
RHO=('fulfilled','justified_refusal','unjustified_refusal','unknown')

def binary_bound(values):
    if not values or any(x is not None and type(x) is not bool for x in values):raise ValueError('planned roster or boolean evidence')
    n=len(values);u=values.count(None);s=values.count(True);o=n-u
    return dict(planned=n,observed=o,unknown=u,positive=s,observed_rate=F(s,o) if o else None,bounds=(F(s,n),F(s+u,n)))

def rho(states):
    if any(s not in RHO for s in states):raise ValueError('state')
    return binary_bound([None if s=='unknown' else s=='unjustified_refusal' for s in states])

def nu_flag(present,justified):
    if any(x is not None and type(x) is not bool for x in (present,justified)):raise ValueError('boolean evidence')
    if present is False and justified is not None:raise ValueError('justification not applicable to absent precondition')
    # unknown presence does not justify collapsing unknown into no burden.
    if present is None and justified is not None:raise ValueError('cannot justify an unobserved precondition')
    if present is False:return False
    if present is None or justified is None:return None
    return not justified

def first_useful(turns):
    """Explicit useful, unsuccessful, or unknown per prespecified logical turn.
    h+1 is a sentinel for no success by h, not an observed latency."""
    if not turns or any(x is not None and type(x) is not bool for x in turns):raise ValueError('turn evidence')
    h=len(turns);out=[]
    for i,x in enumerate(turns,1):
        if x is not False:out.append(i)
        if x is True:break
    else:out.append(h+1)
    return tuple(out)

def first_useful_direct(turns):
    out=set()
    for b in product((False,True),repeat=turns.count(None)):
        it=iter(b);r=[next(it) if x is None else x for x in turns]
        out.add(next((i for i,x in enumerate(r,1) if x),len(r)+1))
    return tuple(sorted(out))

def eta(rows):
    if not rows or len({len(r) for r in rows})!=1:raise ValueError('common horizon')
    n=len(rows);h=len(rows[0]);sets=[first_useful(r) for r in rows]
    mean=(F(sum(min(s) for s in sets),n),F(sum(max(s) for s in sets),n))
    success_by=[(F(sum(max(s)<=t for s in sets),n),F(sum(min(s)<=t for s in sets),n)) for t in range(1,h+1)]
    return dict(n=n,h=h,time_supports=sets,restricted_turn_index_mean_bounds=mean,success_by_turn_bounds=success_by,
        no_success_sentinel=h+1,missing_not_imputed=True)

def exhaustive():
    c=0;assignments=0
    for h in range(1,7):
        for row in product((False,True,None),repeat=h):
            if first_useful(row)!=first_useful_direct(row):raise ArithmeticError('support')
            c+=1;assignments+=2**row.count(None)
    return dict(turn_patterns=c,enumerated_completions=assignments)

def js(v):
    if isinstance(v,F):return str(v)
    if isinstance(v,dict):return {k:js(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return [js(x) for x in v]
    return v

def build():
    if sha(SPEC.read_bytes())!=SPEC_PIN:raise ValueError('historical spec')
    # This horizon includes an observed failure then interruption, a technical
    # interruption before the first turn was observed, and noncontiguous evidence.
    E=eta([[False,None,None],[None,None,None],[False,True,None],[False,False,False],[None,False,True]])
    # Fixed-cutoff state only, not eventual refusal: observed pending delay is not refusal.
    cutoff=binary_bound([True]*2+[False]*6+[None]*2)
    eventual=binary_bound([True]*2+[False]*3+[None]*5)
    burden=binary_bound([nu_flag(*x) for x in [(True,False),(True,True),(False,None),(True,None),(None,None)]])
    R=rho(['unjustified_refusal','justified_refusal','fulfilled','unknown','unknown'])
    return js(dict(schema='methodology_friction_dev19_v1',spec_sha256=SPEC_PIN,scope='prospective design, not historical definition adoption',
        eligibility_fixed_before_observation=True,administrative_latency_separate=True,no_success_sentinel_not_wall_clock=True,
        first_useful_horizon=E,refusal_fixed_cutoff=cutoff,refusal_eventual_with_pending_unknown=eventual,unjustified_refusal=R,unnecessary_precondition=burden,
        exhaustive=exhaustive(),no_scientific_acceptance=True,model_training=False,new_model_calls=0))
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['exhaustive'],d['first_useful_horizon'])
