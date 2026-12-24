"""Prospective exact all-correct-only global macro-BA test; no data admission."""
from fractions import Fraction as F
from itertools import product
from finite_frame_fpr_dev106 import require,rational
def max_all_correct(counts,target):
    """sup product p_i**n_i under sum p_i <= k*target, all p_i in [0,1]."""
    require(type(counts) in (tuple,list) and len(counts)>=2 and all(type(n) is int and n>0 for n in counts),'positive fixed class denominators')
    target=rational(target);require(0<target<1,'interior target')
    k=len(counts);budget=k*target;active=set(range(k));p=[None]*k
    # Any non-saturated class has n_i / p_i = 1/lambda, so p_i=n_i*lambda.
    while active:
        lam=budget/sum(counts[i] for i in active)
        saturated=[i for i in active if counts[i]*lam>=1]
        if not saturated:
            for i in active:p[i]=counts[i]*lam
            break
        for i in saturated:p[i]=F(1);active.remove(i);budget-=1
        require(active and budget>0,'interior remaining budget')
    require(sum(p)==k*target and all(0<x<=1 for x in p),'optimizer domain')
    value=F(1)
    for x,n in zip(p,counts,strict=True):value*=x**n
    return tuple(p),value
def assess(rows,target=F(4,5),alpha=F(1,20)):
    require(type(rows) in (list,tuple) and len(rows)>=2,'class roster')
    require(0<rational(alpha)<1,'alpha')
    ids=set();counts=[];allcorrect=True;possible=True
    for r in rows:
        require(type(r) is dict and set(r)=={'class_id','n','correct','unknown'},'class fields')
        i,n,x,u=r['class_id'],r['n'],r['correct'],r['unknown']
        require(type(i) is str and i and i.strip()==i and i not in ids,'class ID')
        require(all(type(v) is int for v in (n,x,u)) and n>0 and 0<=x<=n and 0<=u<=n-x,'class counts')
        ids.add(i);counts.append(n);allcorrect &= x==n;possible &= x+u==n
    p,v=max_all_correct(counts,target)
    status='conditional_all_correct_pass' if allcorrect and v<=rational(alpha) else 'unresolved_possible_all_correct' if not allcorrect and possible and v<=rational(alpha) else 'selected_test_no_rejection'
    return dict(status=status,planned=sum(counts),class_counts=counts,target=str(rational(target)),alpha=str(rational(alpha)),least_favorable_probabilities=list(map(str,p)),max_null_all_correct_probability=str(v),all_correct_observed=allcorrect,all_correct_possible=possible,conditional_assumptions='fixed known class denominators, independent Bernoulli observations within and ACROSS classes, one family per observation, preregistered all-correct-only test and one fixed look',scientific_admission=False,scientific_acceptance=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
def row(counts,correct=None,unknown=None):
    if correct is None:correct=counts
    if unknown is None:unknown=[0]*len(counts)
    return [dict(class_id=f'c{i}',n=n,correct=x,unknown=u) for i,(n,x,u) in enumerate(zip(counts,correct,unknown,strict=True))]
def report():
    cases={
     'balanced_12':assess(row([3]*4)),
     'balanced_16':assess(row([4]*4)),
     'imbalanced_16':assess(row([1,1,1,13])),
     'balanced_16_one_unknown':assess(row([4]*4,[4,4,4,3],[0,0,0,1])),
     'balanced_16_one_known_error':assess(row([4]*4,[4,4,4,3])),
    }
    # Independent exhaustive coarse grid feasible null points. A continuous optimizer
    # may be off-grid: no feasible grid value may exceed the exact supremum.
    checks=0;hits=0
    for k in (2,3,4):
        for counts in product(range(1,4),repeat=k):
            for target in (F(1,4),F(1,2),F(3,4)):
                p,b=max_all_correct(counts,target)
                require(sum(p)==k*target,'sum')
                require(all(x==1 or x/n==next(y/m for y,m in zip(p,counts) if y<1) for x,n in zip(p,counts)),'KKT')
                if all((x*8).denominator==1 for x in p):hits+=1
                for ints in product(range(9),repeat=k):
                    if sum(ints)>8*k*target:continue
                    v=F(1)
                    for x,n in zip(ints,counts):v*=F(x,8)**n
                    require(v<=b,'feasible grid beats optimizer');checks+=1
    return dict(schema='v36_dev181_macro_ba_all_correct_reference_v1',scope='conditional prospective all-correct-only global macro BA fixed-look test, not the existing BA lower interval and not a selected policy after outcomes',cases=cases,integer_grid_denominator=8,feasible_grid_points_checked=checks,optimizer_on_grid_cases=hits,scientific_admission=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':
    import json
    print(json.dumps(report(),sort_keys=True,indent=2))
