"""Prospective reference checks for §1.1 and §6.5, no empirical gate."""
from fractions import Fraction as F
from itertools import product

def prob(v):
    if not v or any(not isinstance(x,F) or x<0 for x in v) or sum(v)!=1:raise ValueError('probability vector')
    return tuple(v)

def tv(p,q):
    p,q=prob(p),prob(q)
    if len(p)!=len(q):raise ValueError('taxonomy')
    return sum((abs(x-y) for x,y in zip(p,q)),F(0))/2

def balanced_accuracy(p0,p1,decision):
    p0,p1=prob(p0),prob(p1)
    if len(p0)!=len(p1) or len(decision)!=len(p0) or any(type(x) is not bool for x in decision):raise ValueError('classification')
    return sum((b if take1 else a for a,b,take1 in zip(p0,p1,decision)),F(0))/2

def bayes_ba(p0,p1):
    return (1+tv(p0,p1))/2

def auc(neg,pos):
    if not neg or not pos:return None
    if any(not isinstance(x,F) for x in [*neg,*pos]):raise ValueError('exact scores')
    return sum((F(1) if p>n else F(1,2) if p==n else F(0) for n,p in product(neg,pos)),F(0))/(len(neg)*len(pos))

def f(a):
    if not isinstance(a,F) or not 0<=a<=1:raise ValueError('AUC')
    return max(F(0),2*a-1)

def panel(aucs):
    if not aucs or any(x is None for x in aucs):return None
    return 1-max(f(a) for a in aucs)

def panel_interval(intervals):
    if not intervals or any(a is None or b is None for a,b in intervals):return None
    if any(a>b for a,b in intervals):raise ValueError('reversed interval')
    return (1-max(f(b) for a,b in intervals),1-max(f(a) for a,b in intervals))

def compositions(k,n):
    if k==1:return [(n,)]
    return [(x,*s) for x in range(n+1) for s in compositions(k-1,n-x)]

def checks():
    pairs=0;decisions=0
    for k in range(1,5):
        ps=[tuple(F(x,4) for x in r) for r in compositions(k,4)]
        for p,q in product(ps,repeat=2):
            v=[balanced_accuracy(p,q,d) for d in product((False,True),repeat=k)]
            if max(v)!=bayes_ba(p,q):raise ArithmeticError('TV bound not attained')
            pairs+=1;decisions+=len(v)
    grid=[F(i,4) for i in range(5)];intervals=[(a,b) for a in grid for b in grid if a<=b];checks=0
    for row in product(intervals,repeat=3):
        choices=[[x for x in grid if a<=x<=b] for a,b in row];vals=[panel(x) for x in product(*choices)]
        if panel_interval(row)!=(min(vals),max(vals)):raise ArithmeticError('interval monotonicity')
        checks+=1
    joint=[(F(3,5),F(9,10)),(F(9,10),F(3,5))]
    actual={panel(r) for r in joint};box=panel_interval([(F(3,5),F(9,10))]*2)
    assert actual=={F(1,5)} and box==(F(1,5),F(4,5))
    assert auc([F(0),F(1)],[F(1),F(1)])==F(3,4) and auc([], [F(1)]) is None
    assert panel([F(1,10)])==1 and panel([F(9,10)])==F(1,5)
    return dict(tv_distribution_pairs=pairs,exhaustive_classifiers=decisions,panel_box_fixtures=checks,
        constrained_joint_panel=['1/5','1/5'],marginal_box_panel=['1/5','4/5'],auc_tie_fixture='3/4',auc_empty_class=None,
        orientation_example=['1','1/5'],independent_two_pointwise_95_joint=str(F(19,20)**2),bonferroni_two_95_lower=str(1-2*F(1,20)),
        simultaneous_coverage_required=True,orientation_frozen_before_evaluation=True)
if __name__=='__main__':print(checks())
