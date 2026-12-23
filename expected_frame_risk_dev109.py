"""Conservative expected-risk reference for a finite set of stochastic families.

One fixed run protocol, p_i=E[Y_i] fixed, independent family outcomes
conditional on the independent uniform size-n sample without replacement.
This is NOT the realized binary finite-frame K/N target and not a rewrite
of the existing IID CP criterion. Exact rational Chernoff certificate.
"""
from fractions import Fraction as F
from math import comb
from itertools import combinations
from finite_frame_fpr_dev106 import require,rational
def params(ps,n):
    require(type(ps) in (tuple,list) and len(ps)>0,'nonempty hypothetical frame')
    ps=tuple(rational(p) for p in ps)
    require(all(0<=p<=1 for p in ps) and type(n) is int and 1<=n<=len(ps),'probabilities and sample')
    return ps
def elementary(values,n):
    dp=[F(1)]+[F(0)]*n
    for v in values:
        for j in range(n,0,-1):dp[j]+=v*dp[j-1]
    return dp[n]
def mgf(ps,n,z):
    ps=params(ps,n);z=rational(z)
    require(0<=z<=1,'lower-tail transform')
    return elementary([1-p+p*z for p in ps],n)/comb(len(ps),n)
def mixture_pmf(ps,n):
    """Independent enumeration reference; limit synthetic computation."""
    ps=params(ps,n)
    require(comb(len(ps),n)<=10000,'enumeration cap')
    out=[F(0)]*(n+1)
    for subset in combinations(ps,n):
        masses=[F(1)]
        for p in subset:
            d=[F(0)]*(len(masses)+1)
            for i,v in enumerate(masses):d[i]+=v*(1-p);d[i+1]+=v*p
            masses=d
        for i,v in enumerate(masses):out[i]+=v
    return tuple(v/comb(len(ps),n) for v in out)
def p_bound(n,x,cap):
    """Upper bound on P(X<=x) over independent heterogeneous outcomes
    and SRSWOR, under mean probability >= cap. Not exact for x>0.
    """
    cap=rational(cap)
    require(type(n) is int and n>0 and type(x) is int and 0<=x<=n and 0<=cap<=1,'count / cap')
    if cap==0 or x>=n*cap:return F(1)
    if cap==1:return F(0)
    if x==0:return (1-cap)**n
    z=F(x)*(1-cap)/(cap*(n-x))
    return (1-cap+cap*z)**n/z**x
def gate(n,x,cap,alpha=F(1,20)):
    alpha=rational(alpha)
    require(0<alpha<1,'tail')
    return p_bound(n,x,cap)<=alpha
def min_sample(x,cap,alpha=F(1,20),limit=3000):
    require(type(x) is int and x>=0 and type(limit) is int and limit>0,'count / resource')
    return next((n for n in range(max(1,x),limit+1) if gate(n,x,cap,alpha)),None)
def missing(n,x,u,cap,alpha=F(1,20)):
    require(type(x) is int and type(u) is int and x>=0 and 0<=u<=n-x,'unresolved known eligible outcomes')
    favorable=p_bound(n,x,cap);robust=p_bound(n,x+u,cap)
    alpha=rational(alpha);require(0<alpha<1,'tail')
    return dict(status='robust_pass' if robust<=alpha else 'unresolved' if favorable<=alpha else 'criterion_not_met',
        favorable=str(favorable),worst=str(robust))
def report():
    minima=[]
    for c in (F(1,10),F(1,20),F(1,50),F(1,100)):
        for x in (0,1,2):
            n=min_sample(x,c)
            minima.append(dict(cap=str(c),x=x,min_sufficient_n=n,prior_bound=str(p_bound(n-1,x,c)) if n and n>max(1,x) else None,bound_at_n=str(p_bound(n,x,c)) if n else None))
    return dict(schema='v36_dev109_expected_risk_reference_v1',scope='independent heterogeneous stochastic families; independent fixed uniform sample; mean per-family probability not realized frame rate',
        alpha='1/20',design_minima=minima,zero_error_sharp_homogeneous_case=True,positive_error_conservative_not_exact_minimum=True,
        common_shock_counterexample={'p_mean':'1/10','all_zero_probability':'9/10','any_n':True},
        no_actual_frame=True,scientific_admission=False,scientific_acceptance=False,model_training=False,holdout_access=False,calibration_access=False)
if __name__=='__main__':
    import json
    print(json.dumps(report(),sort_keys=True,indent=2))
