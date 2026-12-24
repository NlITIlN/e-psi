"""Exact all-success null envelope with arbitrary cross-class dependence."""
from fractions import Fraction as F
from math import lcm
from itertools import product
from finite_frame_fpr_dev106 import require,rational
def envelope(counts,target,grid=10000):
    """Bracket sup min_i p_i**n_i under sum p_i<=k*target."""
    require(type(counts) in (tuple,list) and len(counts)>=2 and all(type(n) is int and n>0 for n in counts),'positive planned counts')
    t=rational(target);require(0<t<1 and type(grid) is int and 1<=grid<=1000000,'target/grid')
    if len(set(counts))==1:
        v=t**counts[0];return dict(lower=v,upper=v,z_lower=t,z_upper=t,common_exponent=counts[0],exact=True)
    L=lcm(*counts);require(L<=4096,'LCM resource cap')
    exponents=[L//n for n in counts];S=len(counts)*t
    def total(z):return sum((z**e for e in exponents),F(0))
    lo,hi=0,grid
    while hi-lo>1:
        m=(lo+hi)//2
        if total(F(m,grid))<=S:lo=m
        else:hi=m
    a,b=F(lo,grid),F(hi,grid)
    if total(a)==S:b=a
    require(total(a)<=S<=total(b),'root bracket')
    return dict(lower=a**L,upper=b**L,z_lower=a,z_upper=b,common_exponent=L,exact=a==b)
def assess(counts,target,alpha,*,all_correct,grid=10000):
    require(type(all_correct) is bool,'known event')
    a=rational(alpha);require(0<a<1,'alpha')
    b=envelope(counts,target,grid)
    status='no_rejection_event_unestablished' if not all_correct else 'conditional_all_correct_pass' if b['upper']<=a else 'selected_test_no_rejection' if b['lower']>a else 'unresolved_numerical_bracket'
    return dict(status=status,planned=sum(counts),counts=list(counts),target=str(rational(target)),alpha=str(a),all_correct=all_correct,**{k:str(v) if type(v) is F else v for k,v in b.items()},assumptions='fixed known class denominators; independent Bernoulli observations within each class; arbitrary dependence across classes; one predeclared all-success-only event, one fixed look',actual_independence_verified=False,scientific_admission=False)
def coupled_joint(counts,ps):
    """Exact finite construction: all-success event indicators nested on common U."""
    require(type(counts) in (tuple,list) and type(ps) in (tuple,list) and len(counts)==len(ps)>=2 and all(type(n) is int and n>0 for n in counts),'coupling roster')
    require(sum(counts)<=16 and all(0<=rational(p)<=1 for p in ps),'coupling size / probabilities')
    ps=[rational(p) for p in ps]
    laws=[]
    for n,p in zip(counts,ps,strict=True):
        law={vec:p**sum(vec)*(1-p)**(n-sum(vec)) for vec in product((0,1),repeat=n)}
        require(sum(law.values())==1,'product Bernoulli law')
        laws.append(law)
    qs=[p**n for p,n in zip(ps,counts,strict=True)]
    bounds=sorted({F(0),F(1),*qs});joint={}
    for lo,hi in zip(bounds,bounds[1:]):
        if hi==lo:continue
        u=(lo+hi)/2;conditional=[]
        for n,q,law in zip(counts,qs,laws,strict=True):
            hit=u<q
            if hit:conditional.append({(1,)*n:F(1)})
            else:conditional.append({v:w/(1-q) for v,w in law.items() if v!=(1,)*n and w})
        for states in product(*(list(law) for law in conditional)):
            w=hi-lo
            for v,law in zip(states,conditional,strict=True):w*=law[v]
            joint[states]=joint.get(states,F(0))+w
    require(sum(joint.values())==1,'joint mass')
    for i,law in enumerate(laws):
        for vec,v in law.items():require(sum(w for states,w in joint.items() if states[i]==vec)==v,'within-class exact marginal product')
    event=tuple((1,)*n for n in counts);a=joint.get(event,F(0))
    require(a==min(qs),'attainment')
    return dict(counts=list(counts),p=list(map(str,ps)),group_success_probabilities=list(map(str,qs)),joint_all_correct=str(a),joint_atoms=len(joint),within_group_marginal_product_verified=True)
def report():
    cases={'balanced_three':assess([3]*3,F(2,3),F(1,20),all_correct=True),
      'unequal_three':assess([1,3,6],F(2,3),F(1,20),all_correct=True,grid=1000000),
      'balanced_A_16':assess([4]*4,F(4,5),F(1,20),all_correct=True),
      'balanced_A_52':assess([13]*4,F(4,5),F(1,20),all_correct=True),
      'balanced_A_56':assess([14]*4,F(4,5),F(1,20),all_correct=True),
      'balanced_A_56_unknown':assess([14]*4,F(4,5),F(1,20),all_correct=False)}
    witnesses=[]
    for ps in product((F(0),F(1,3),F(2,3),F(1)),repeat=3):
        witnesses.append(coupled_joint([1,2,2],ps))
    extra=coupled_joint([3,3,3],[F(2,3)]*3)
    return dict(schema='v36_dev187_macro_ba_dependence_envelope_v1',scope='conditional Fréchet envelope for preregistered all-success-only event, arbitrary cross-group coupling with within-group iid Bernoulli; not a confidence interval or adopted criterion',cases=cases,exact_couplings=witnesses,balanced_example_coupling=extra,scientific_admission=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':
    import json
    print(json.dumps(report(),sort_keys=True,indent=2))
