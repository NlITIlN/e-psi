"""F4 independent exact finite reference audit. Not a historical runner or scientific score."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import static_mixture_dev26 as mixture
import panel_identification_dev24 as panel
import trajectory_dev21 as traj
import friction_dev19 as friction
import options_window_dev16 as options

def distribution_grid(k,n):
    return [tuple(F(x,n) for x in c) for c in mixture.compositions(k,n)]

def ols(b,P):
    k=len(b)
    D=[P[i][j]-b[j] for i in range(k) for j in range(k)]
    H=[F(i==j)-b[j] for i in range(k) for j in range(k)]
    norm=sum((h*h for h in H),F(0))
    if not norm:return None
    a=sum((d*h for d,h in zip(D,H)),F(0))/norm
    E=[d-a*h for d,h in zip(D,H)]
    assert sum((e*h for e,h in zip(E,H)),F(0))==0
    assert a<=1
    sse=sum(e*e for e in E)
    for t in (F(-1,2),F(0),F(1,2)):
        shifted=sum((d-(a+t)*h)**2 for d,h in zip(D,H))
        assert shifted==sse+t*t*norm
        assert (shifted>sse)==bool(t)
    R=[[E[i*k+j]-E[j*k+i] for j in range(k)] for i in range(k)]
    assert all(R[i][i]==0 and R[i][j]==-R[j][i] for i in range(k) for j in range(k))
    lower=-min(x/(1-x) for x in b if x<1)
    for v in (lower-F(1,10),lower,(lower+1)/2,F(1),F(11,10)):
        M=[[b[j]+v*(F(i==j)-b[j]) for j in range(k)] for i in range(k)]
        assert all(sum(row)==1 for row in M)
        assert all(x>=0 for row in M for x in row)==(lower<=v<=1)
    return a,lower,sse

def support(xs):
    if not xs:return (1,)
    tail=tuple(1+k for k in support(xs[1:]))
    return (1,) if xs[0] is True else tail if xs[0] is False else (1,)+tail

def run():
    ols_count=outside=0
    for k,n in ((2,4),(3,2)):
        ps=distribution_grid(k,n)
        for b in ps:
            for P in product(ps,repeat=k):
                a,low,sse=ols(b,P)
                outside+=a<low
                ols_count+=1
    assert ols((F(1),),((F(1),),)) is None
    b=(F(4,5),F(1,5));a,low,sse=ols(b,((F(0),F(1)),(F(1),F(0))))
    assert a<low
    # Actual prospective Python contracts; no writes to pinned receipts.
    mix=mixture.checks()
    p=panel.checks()
    t=traj.build()
    f=friction.exhaustive()
    o=options.exhaustive()
    support_checks=0
    for size in range(1,7):
        for x in product((False,True,None),repeat=size):
            assert support(x)==friction.first_useful(x)==friction.first_useful_direct(x)
            support_checks+=1
    # Same taxonomy, exact per-turn contrasts and L1 bound; 625 pair-of-turns.
    ps=distribution_grid(2,4);contrast_checks=0;worst=F(0)
    for p1,p2,q1,q2 in product(ps,repeat=4):
        d=traj.half_l1(traj.sub(traj.sub(p2,q2),traj.sub(p1,q1)))
        bound=traj.half_l1(traj.sub(p2,p1))+traj.half_l1(traj.sub(q1,q2))
        assert 0<=d<=bound<=2
        worst=max(worst,d);contrast_checks+=1
    assert worst==2
    for bound in (F(-100),F(-1),F(0),F(1),F(100)):
        d0=1/(abs(bound)+2)
        assert 0<d0<=1 and traj.convergence(d0,F(1))<bound
    assert traj.convergence(F(0),F(1)) is None
    return dict(ols_synthetic_matrices=ols_count,nondegenerate_ols_below_stochastic_lower=outside,
                degenerate_1_category_ols=None,nonstochastic_ols_counterexample={'b':['4/5','1/5'],'a':str(a),'lower':str(low),'sse':str(sse)},
                mixture=mix,panel=p,trajectory=t['exhaustive'],friction=f,option_support=o,
                first_useful_recursive_comparisons=support_checks,contrast_changes=contrast_checks,contrast_max=str(worst),
                convergence_witness_checks=5,
                scope="exact synthetic bridge checks; OLS independently constructed, historical runner unavailable; no empirical scientific acceptance")

if __name__=='__main__': print(json.dumps(run(),indent=2))