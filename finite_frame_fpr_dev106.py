"""Exact finite-frame FPR reference, separate from the IID CP criterion.

Uniform sampling without replacement from a frozen frame of N eligible
negative families with one fixed binary outcome per family. No optional
stopping; no inference to future/unframed families or stochastic reruns.
"""
from fractions import Fraction as F
from math import comb
from r13_exact_reference import cp_accepts
def require(ok,msg):
    if not ok:raise ValueError(msg)
def rational(v):
    require(type(v) in (str,int,F),'exact rational required')
    return F(v)
def counts(N,K,n):
    require(all(type(v) is int for v in (N,K,n)) and N>0 and 0<=K<=N and 0<=n<=N,'finite frame counts')
def bounds(N,K,n):
    counts(N,K,n)
    return max(0,n-(N-K)),min(n,K)
def pmf(N,K,n,x):
    lo,hi=bounds(N,K,n)
    require(type(x) is int,'integer event count')
    return F(comb(K,x)*comb(N-K,n-x),comb(N,n)) if lo<=x<=hi else F(0)
def lower_tail(N,K,n,x):
    lo,hi=bounds(N,K,n)
    require(type(x) is int,'integer event count')
    if x<lo:return F(0)
    if x>=hi:return F(1)
    return F(sum(comb(K,j)*comb(N-K,n-j) for j in range(lo,x+1)),comb(N,n))
def validate(N,n,x,alpha):
    counts(N,0,n)
    require(n>0 and type(x) is int and 0<=x<=n,'nonempty fixed sample and valid count')
    alpha=rational(alpha)
    require(0<alpha<1,'tail probability')
    return alpha
def upper_count(N,n,x,alpha=F(1,20)):
    """Max K not rejected by inclusive lower-tail p <= alpha.
    P_K(U(X)<K) <= alpha under fixed-frame SRSWOR.
    """
    alpha=validate(N,n,x,alpha)
    lo,hi=0,N+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if lower_tail(N,mid,n,x)>alpha:lo=mid
        else:hi=mid
    return lo
def gate(N,n,x,cap,alpha=F(1,20)):
    """U/N <= cap, equivalently reject smallest integer unsafe K.
    Strict unsafe hypothesis K/N > cap, NOT K/N >= cap.
    """
    alpha=validate(N,n,x,alpha); cap=rational(cap)
    require(0<=cap<=1,'cap')
    k_bad=(N*cap).numerator//(N*cap).denominator+1
    return k_bad>N or lower_tail(N,k_bad,n,x)<=alpha
def missing_sensitivity(N,n,x,unknown,cap,alpha=F(1,20)):
    validate(N,n,x,alpha)
    require(type(unknown) is int and 0<=unknown<=n-x,'unknown verdict count')
    possible=gate(N,n,x,cap,alpha)
    robust=gate(N,n,x+unknown,cap,alpha)
    return dict(observed=x,unknown=unknown,upper_count_range=[upper_count(N,n,x,alpha),upper_count(N,n,x+unknown,alpha)],
        status='robust_pass' if robust else 'unresolved' if possible else 'criterion_not_met')
def min_sample(N,x,cap,alpha=F(1,20)):
    """Design sensitivity for a fixed observed error count, NOT a sequential stopping rule."""
    counts(N,0,0)
    require(type(x) is int and 0<=x<=N,'error count')
    return next((n for n in range(max(1,x),N+1) if gate(N,n,x,cap,alpha)),None)
def report():
    rows=[]
    for cap in (F(1,10),F(1,20),F(1,50),F(1,100)):
        for N in (100,300,1000):
            for x in (0,1):
                n=min_sample(N,x,cap)
                k_bad=(N*cap).numerator//(N*cap).denominator+1
                rows.append(dict(N=N,cap=str(cap),errors=x,min_fixed_sample=n,smallest_unsafe_K=k_bad,
                    tail_at_boundary=str(lower_tail(N,k_bad,n,x)) if n is not None else None,
                    prior_sample_tail=str(lower_tail(N,k_bad,n-1,x)) if n is not None and n>max(1,x) else None,
                    iid_cp_min=next(n for n in range(max(1,x),2000) if cp_accepts(n,x,cap,bound='upper'))))
    return dict(schema='v36_dev106_finite_frame_reference_v1',scope='synthetic frame sizes only, one fixed binary outcome per eligible negative family, SRS without replacement, one fixed look',
        tail='1/20',rows=rows,finite_population_target_only=True,not_iid_cp_replacement=True,not_generalization_to_unseen_population=True,
        no_real_frame=True,scientific_admission=False,scientific_acceptance=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':
    import json
    print(json.dumps(report(),sort_keys=True,indent=2))
