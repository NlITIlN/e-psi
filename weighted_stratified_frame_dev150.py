"""Exact weighted finite-frame reference; distinct from Dev107 count statistic.
Fixed positive quotas, disjoint strata, independent SRSWOR within each stratum.
No unknown inclusion probabilities, zero quotas, adaptive looks or stochastic outcomes.
"""
from fractions import Fraction as F
from finite_frame_fpr_dev106 import pmf,require,rational
from stratified_frame_fpr_dev107 import plan as unweighted_plan,allocations

def plan(rows):
    p=unweighted_plan(rows);require(all(n>0 for N,n in p),'positive inclusion probability required in every stratum');return p

def vector(rows,x,upper_kind='quota'):
    require(type(x) in (tuple,list) and len(x)==len(rows),'count vector')
    limits=[n if upper_kind=='quota' else N for N,n in rows]
    require(all(type(v) is int and 0<=v<=lim for v,lim in zip(x,limits)),'count outside stratum');return tuple(x)

def stat(rows,x):
    rows=plan(rows);x=vector(rows,x);return sum((F(N*j,n) for (N,n),j in zip(rows,x)),F(0))

def distribution(rows,ks,*,max_states=10000):
    rows=plan(rows);ks=vector(rows,ks,'population');require(type(max_states) is int and max_states>0,'state cap')
    mass={F(0):F(1)}
    for (N,n),k in zip(rows,ks):
        new={}
        for a,p in mass.items():
            for j in range(max(0,n-(N-k)),min(n,k)+1):
                b=a+F(N*j,n);new[b]=new.get(b,F(0))+p*pmf(N,k,n,j)
                if len(new)>max_states:raise ValueError('state cap exceeded; no partial inference')
        mass=new
    assert sum(mass.values())==1
    return mass

def envelope(rows,K,t,*,max_allocations=10000,max_states=10000):
    rows=plan(rows);N=sum(a for a,n in rows);t=rational(t)
    require(type(K) is int and 0<=K<=N and 0<=t<=N,'population / threshold')
    require(type(max_allocations) is int and max_allocations>0,'allocation cap')
    best=F(-1);witness=None;count=0
    for k in allocations(tuple(a for a,n in rows),K):
        count+=1
        if count>max_allocations:raise ValueError('allocation cap exceeded; no partial inference')
        p=sum((p for z,p in distribution(rows,k,max_states=max_states).items() if z<=t),F(0))
        if p>best:best=p;witness=k
    return best,witness,count

def upper(rows,x,alpha=F(1,20),**limits):
    rows=plan(rows);t=stat(rows,x);alpha=rational(alpha);require(0<alpha<1,'tail')
    lo,hi=0,sum(N for N,n in rows)+1
    while hi-lo>1:
        m=(lo+hi)//2
        if envelope(rows,m,t,**limits)[0]>alpha:lo=m
        else:hi=m
    return lo

def gate(rows,x,cap,alpha=F(1,20),**limits):
    rows=plan(rows);t=stat(rows,x);cap,alpha=rational(cap),rational(alpha);N=sum(a for a,n in rows)
    require(0<=cap<=1 and 0<alpha<1,'cap/tail')
    bad=int(N*cap)+1
    return bad>N or envelope(rows,bad,t,**limits)[0]<=alpha

def missing(rows,x,u,cap,alpha=F(1,20),**limits):
    rows=plan(rows);x=vector(rows,x);u=vector(rows,u);hi=tuple(a+b for a,b in zip(x,u));vector(rows,hi)
    possible=gate(rows,x,cap,alpha,**limits);robust=gate(rows,hi,cap,alpha,**limits)
    return {'status':'robust_pass' if robust else 'unresolved' if possible else 'criterion_not_met','upper_range':[upper(rows,x,alpha,**limits),upper(rows,hi,alpha,**limits)]}

def report():
    rows=((50,38),(50,1));N=100;cases=[]
    for x in ((0,0),(1,0),(0,1)):
        t=stat(rows,x);tail,k,c=envelope(rows,6,t)
        cases.append(dict(x=x,weighted_total=str(t),unweighted_sample_rate=str(F(sum(x),39)),weighted_rate=str(t/N),worst_K6_tail=str(tail),witness=k,allocations=c,upper_count=upper(rows,x),passes_5percent=gate(rows,x,F(1,20))))
    return {'schema':'v36_dev150_weighted_stratified_frame_v1','strata':rows,'cases':cases,'scope':'hypothetical fixed finite frame, positive known inclusion probabilities, independent SRSWOR strata; exact worst nuisance allocation over fixed binary outcomes','zero_quota_rejected':True,'scientific_admission':False,'scientific_acceptance':False,'holdout_access':False,'model_training':False,'calibration_access':False}
if __name__=='__main__':
    import json
    print(json.dumps(report(),indent=2,sort_keys=True))
