"""Dev21 exact planned-cohort categorical trajectory sensitivity (§6.4)."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
BASE=Path(__file__).parent
SPEC=BASE/'docs/E_Psi_Spec_v3_5_RU_repaired.md'
SPEC_PIN='40bf1e978a809cad2d5be49844beb4177e4a9f2b1ad121af3eef8608df86b188'
PATH=BASE/'evidence/v36_trajectory_dev21_2026-12-23.json'

def composition(k,u):
    if k==1:return [(u,)]
    return [(v,*r) for v in range(u+1) for r in composition(k-1,u-v)]

def distribution(counts,u):
    if not counts or any(type(c) is not int or c<0 for c in counts) or type(u) is not int or u<0 or sum(counts)+u==0:raise ValueError('planned roster')
    n=sum(counts)+u
    return {tuple(F(c+x,n) for c,x in zip(counts,v)) for v in composition(len(counts),u)}

def sub(a,b):
    if len(a)!=len(b):raise ValueError('taxonomy mismatch')
    return tuple(x-y for x,y in zip(a,b))

def half_l1(x):return sum(map(abs,x),F(0))/2

def deltas(arm,control):
    return {sub(a,b) for a,b in product(distribution(*arm),distribution(*control))}

def direct(states):
    if not states or any(not s for s in states):raise ValueError('turn roster')
    t=len(states);out=set()
    for r in product(*states):
        net=sub(r[-1],r[0]);path=sum((half_l1(sub(b,a)) for a,b in zip(r,r[1:])),F(0))/(t-1) if t>1 else None
        if path is not None and not 0<=half_l1(net)<=path*(t-1)<=2*(t-1):raise ArithmeticError('triangle or range')
        out.add((net,path))
    return out

def dp(states):
    if not states or any(not s for s in states):raise ValueError('turn roster')
    t=len(states);reachable={(d,d,F(0)) for d in states[0]}
    for s in states[1:]:
        reachable={(start,new,p+half_l1(sub(new,last))) for start,last,p in reachable for new in s}
    return {(sub(last,start),p/(t-1) if t>1 else None) for start,last,p in reachable}

def convergence(d0,dt):
    if not isinstance(d0,F) or not isinstance(dt,F) or d0<0 or dt<0:raise ValueError('distance')
    return None if d0==0 else 1-dt/d0

def js(v):
    if isinstance(v,F):return str(v)
    if isinstance(v,dict):return {k:js(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return [js(x) for x in v]
    return v

def build():
    if sha(SPEC.read_bytes())!=SPEC_PIN:raise ValueError('spec digest')
    # Closed observed distributions, optional independent missing categorical rows.
    a=((1,0),0);b=((0,1),0);missing=((0,0),1);mix=((1,1),0);part=((1,0),1)
    zero=deltas(a,a);pos=deltas(a,b);neg=deltas(b,a);allmid=deltas(missing,missing)
    fixtures={'flip_max':[pos,neg],'return_same_net':[zero,allmid,zero],
      'one_turn':[zero],'missing_arm':[deltas(mix,mix),deltas(part,mix)],
      'fully_unknown_three':[allmid,allmid,allmid]}
    rows={}
    for name,s in fixtures.items():
        j=dp(s);r=direct(s)
        if j!=r:raise ArithmeticError('DP differs')
        rows[name]=dict(points=len(j),paths=sorted({p for _,p in j},key=lambda p:-1 if p is None else p),nets=sorted({x for x,_ in j}),joint=sorted(j,key=lambda x:(x[0],-1 if x[1] is None else x[1])))
    choices=[zero,pos,neg,allmid,deltas(part,mix),deltas(missing,a)]
    tested=0;paths=0
    for t in range(1,5):
        for s in product(choices,repeat=t):
            if dp(s)!=direct(s):raise ArithmeticError('fixture')
            tested+=1;prod=1
            for x in s:prod*=len(x)
            paths+=prod
    return js(dict(schema='methodology_trajectory_dev21_v1',spec_sha256=SPEC_PIN,scope='prospective planned-cohort sensitivity with unrestricted missing category and time completions; no participant transition constraints or probabilities',fixtures=rows,exhaustive=dict(trajectories=tested,delta_paths=paths),convergence=dict(zero_baseline=convergence(F(0),F(1,2)),adverse=convergence(F(1,4),F(1)),unbounded_below_as_baseline_approaches_zero=True),scientific_acceptance=False,model_training=False,new_model_calls=0))
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['exhaustive'],[(k,v['points'],v['paths']) for k,v in d['fixtures'].items()])
