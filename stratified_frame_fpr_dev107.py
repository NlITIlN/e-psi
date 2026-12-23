"""Conservative exact finite stratified reference for one fixed look.

Independent SRSWOR in each disjoint stratum with fixed (N_h,n_h) and
one fixed potential binary result per eligible family. The statistic is
the UNWEIGHTED count of observed events, NOT a pooled estimator of K/N.
Worst-case nuisance allocation across strata ensures finite-frame coverage.
"""
from fractions import Fraction as F
from finite_frame_fpr_dev106 import pmf,lower_tail,gate as pooled_gate,require,rational
def plan(rows):
    require(type(rows) in (tuple,list) and 1<=len(rows)<=8,'stratum count must be 1..8')
    require(all(type(r) in (tuple,list) and len(r)==2 and all(type(v) is int for v in r) and r[0]>0 and 0<=r[1]<=r[0] for r in rows),'stratum (N,n)')
    rows=tuple(map(tuple,rows))
    require(sum(n for N,n in rows)>0,'nonempty total sample')
    return rows
def allocations(sizes,total):
    if not sizes:
        if total==0:yield ()
        return
    lo=max(0,total-sum(sizes[1:]));hi=min(total,sizes[0])
    for k in range(lo,hi+1):
        for rest in allocations(sizes[1:],total-k):yield (k,)+rest
def cdf(rows,ks,x):
    rows=plan(rows)
    require(type(ks) in (tuple,list) and len(ks)==len(rows) and all(type(k) is int and 0<=k<=N for (N,n),k in zip(rows,ks)),'stratum K allocation')
    require(type(x) is int,'integer observed count')
    if x<0:return F(0)
    if x>=sum(n for N,n in rows):return F(1)
    mass={0:F(1)}
    for (N,n),k in zip(rows,ks):
        new={}
        for i,p in mass.items():
            for j in range(max(0,n-(N-k)),min(n,k,x-i)+1):
                new[i+j]=new.get(i+j,F(0))+p*pmf(N,k,n,j)
        mass=new
    return sum(mass.values(),F(0))
def envelope(rows,K,x,*,max_allocations=10000):
    rows=plan(rows)
    require(type(K) is int and 0<=K<=sum(N for N,n in rows),'frame total K')
    require(type(x) is int and 0<=x<=sum(n for N,n in rows),'observed total count')
    require(type(max_allocations) is int and max_allocations>0,'resource limit')
    best=F(-1); witness=None; enumerated=0
    for ks in allocations(tuple(N for N,n in rows),K):
        enumerated+=1
        if enumerated>max_allocations:raise ValueError('allocation resource cap exceeded; do not use partial maximum')
        h=cdf(rows,ks,x)
        if h>best:best=h;witness=ks
    return best,witness,enumerated
def upper(rows,x,alpha=F(1,20),*,max_allocations=10000):
    rows=plan(rows);alpha=rational(alpha)
    require(0<alpha<1 and type(x) is int and 0<=x<=sum(n for N,n in rows),'count / tail')
    lo,hi=0,sum(N for N,n in rows)+1
    while hi-lo>1:
        mid=(lo+hi)//2
        if envelope(rows,mid,x,max_allocations=max_allocations)[0]>alpha:lo=mid
        else:hi=mid
    return lo
def decision(rows,x,cap,alpha=F(1,20),*,max_allocations=10000):
    rows=plan(rows);cap,alpha=rational(cap),rational(alpha)
    require(0<=cap<=1 and 0<alpha<1 and type(x) is int and 0<=x<=sum(n for N,n in rows),'cap/count/tail')
    N=sum(N for N,n in rows);Kbad=(N*cap).numerator//(N*cap).denominator+1
    if Kbad>N:return True
    return envelope(rows,Kbad,x,max_allocations=max_allocations)[0]<=alpha
def missing(rows,x,u,cap,alpha=F(1,20)):
    rows=plan(rows)
    require(type(x) is int and type(u) is int and x>=0 and 0<=u<=sum(n for N,n in rows)-x,'unresolved sample count')
    favorable=decision(rows,x,cap,alpha);robust=decision(rows,x+u,cap,alpha)
    return dict(status='robust_pass' if robust else 'unresolved' if favorable else 'criterion_not_met',upper_count_range=[upper(rows,x,alpha),upper(rows,x+u,alpha)])
def report():
    cases=[]
    for rows,x in ((((50,38),(50,1)),0),(((50,39),(50,0)),0),(((50,20),(50,19)),0),(((50,29),(50,29)),1)):
        N=sum(N for N,n in rows); n=sum(n for N,n in rows)
        p,w,c=envelope(rows,6,x)
        cases.append(dict(strata=rows,N=N,n=n,x=x,unsafe_K=6,worst_tail=str(p),worst_K_allocation=w,allocations=c,
            pooled_srs_tail=str(lower_tail(N,6,n,x)),pooled_pass=pooled_gate(N,n,x,F(1,20)),
            stratified_pass=decision(rows,x,F(1,20)),upper_total=upper(rows,x)))
    return dict(schema='v36_dev107_stratified_frame_reference_v1',cases=cases,cap='1/20',alpha='1/20',
        scope='hypothetical finite frame, independent uniform fixed quota sampling per stratum; unweighted count statistic; worst allocation exact inversion',
        resource_cap=10000,resource_cap_failure_no_inference=True,scientific_admission=False,scientific_acceptance=False,model_training=False,holdout_access=False,calibration_access=False)
if __name__=='__main__':
    import json
    print(json.dumps(report(),indent=2,sort_keys=True))
