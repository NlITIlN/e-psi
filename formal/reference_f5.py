"""F5 exact finite bridge audit; no scientific sampling or historical runner claim."""
from fractions import Fraction as F
from itertools import product
from math import comb
from functools import lru_cache
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from r13_calibration_contract import finite_threshold,marginal_rank
from r13_exact_reference import binomial_tail,cp_accepts,beta_binomial_pmf,two_score_risk,fpr_missing_verdict_sensitivity

@lru_cache(None)
def lower(n,k,p):
    if n==0:return F(1)
    if k==0:return (1-p)*lower(n-1,0,p)
    return (1-p)*lower(n-1,k,p)+p*lower(n-1,k-1,p)

def urn(n,a,b):
    v=[F(1)]
    for j in range(n):
        w=[F(0)]*(len(v)+1)
        for k,m in enumerate(v):
            w[k]+=m*(b+j-k)/(a+b+j)
            w[k+1]+=m*(a+k)/(a+b+j)
        v=w
    return v

def run():
    ranks=blocked=ties=0
    values=('early',F(-1),F(0),F(1))
    for n in range(1,7):
        for xs in product(values,repeat=n):
            # Independent order by repeated minimum removal, not sorted().
            real=[x for x in xs if x!='early']; early=n-len(real)
            ordered=[]
            while real:
                t=min(real);ordered.append(t);real.remove(t)
            for k in range(1,n+2):
                got=finite_threshold(xs,k,smoothed=True)
                assert (got is not None)==(early+k<=n)
                assert (finite_threshold(xs,k) is not None)==(got is not None)
                ranks+=1
                if got is None:blocked+=1;continue
                t,gamma=got
                assert t==ordered[k-1] and finite_threshold(xs,k)==(t,F(0))
                above=early+sum(x>t for x in ordered)
                tied=sum(x==t for x in ordered)
                assert k+above<=n<k+above+tied
                assert 0<gamma<1 and F(above)+(tied+1)*gamma==n+1-k
                ties+=1
    # Uniform leave-one-out index on a fixed exchangeable score multiset.
    # A blocked calibration contributes zero joint events, not successful negatives.
    loo=0;worst_joint=F(0)
    for n in range(1,6):
        for xs in product(values,repeat=n+1):
            for k in range(1,n+1):
                opened=joint=F(0)
                for i,x in enumerate(xs):
                    got=finite_threshold(xs[:i]+xs[i+1:],k,smoothed=True)
                    if got is None:continue
                    t,g=got
                    opened+=F(1,n+1)
                    joint+=F(1,n+1)*(1 if x=='early' or x>t else g if x==t else 0)
                assert 0<=joint<=opened<=1
                assert joint<=F(n+1-k,n+1)
                loo+=1
    # Exact rational binomial recurrence compared with explicit probability masses.
    tail_checks=cp_checks=coverage=missing=0
    ps=[F(i,10) for i in range(11)]
    for n in range(1,21):
        for p in ps:
            masses=[F(comb(n,k))*p**k*(1-p)**(n-k) for k in range(n+1)]
            assert sum(masses)==1
            prev=F(0)
            for k in range(n+1):
                lo=sum(masses[:k+1]);hi=sum(masses[k:])
                assert lo==lower(n,k,p)==binomial_tail(n,k,p,upper=False)
                assert hi==lower(n,n-k,1-p)==binomial_tail(n,k,p,upper=True)
                assert prev<=lo<=1;prev=lo;tail_checks+=2
                for a in (F(1,20),F(1,40),F(1,2),lo,hi):
                    if not 0<a<1:continue
                    assert cp_accepts(n,k,p,bound='upper',tail=a)==(p==1 or (k<n and lo<=a))
                    assert cp_accepts(n,k,p,bound='lower',tail=a)==(p==0 or (k>0 and hi<=a))
                    cp_checks+=2
            # At the true p, tail rejection events have at most alpha mass.
            # Exclude domain-boundary convention for comparison at p=0/1.
            for a in (F(1,20),F(1,40)):
                assert sum(m for k,m in enumerate(masses) if sum(masses[:k+1])<=a)<=a
                assert sum(m for k,m in enumerate(masses) if sum(masses[k:])<=a)<=a
                coverage+=2
        for x in range(n+1):
            for m in range(n-x+1):
                for cap in (F(1,10),F(1,4),F(1,2)):
                    verdicts=[cp_accepts(n,x+j,cap,bound='upper') for j in range(m+1)]
                    expect='robust_pass' if all(verdicts) else 'unresolved' if any(verdicts) else 'criterion_not_met'
                    assert fpr_missing_verdict_sensitivity(n,x,m,cap)==expect
                    missing+=1
    beta=0
    for n in range(16):
        for a,b in product((F(1,2),F(1),F(2),F(3,2)),repeat=2):
            v=urn(n,a,b)
            assert sum(v)==1 and min(v)>=0
            for k,m in enumerate(v):
                assert m==beta_binomial_pmf(n,k,a,b)
                beta+=1
    assert F(1,100)*F(4,5)/(F(1,100)*F(4,5)+F(99,100)*F(1,10))==F(8,107)
    assert marginal_rank(300,F(1,20))==286
    assert finite_threshold(['early']*15+[F(0)]*285,286) is None
    r,j,c=two_score_risk(1,1,F(1,2),F(1,2),smoothed=False)
    assert (r,j,c)==(F(1,2),F(1,4),F(1,2))
    return dict(rank_cases=ranks,blocked=blocked,finite_gamma=ties,exchangeable_index_cases=loo,
                binomial_tail_comparisons=tail_checks,cp_comparisons=cp_checks,finite_tail_probability_checks=coverage,
                missing_robust_cases=missing,beta_binomial_mass_comparisons=beta,rare_ppv='8/107',
                joint_vs_conditional=[str(r),str(j),str(c)],
                scope='exact finite differential checks; not population coverage or independent observed families')

if __name__=='__main__': print(json.dumps(run(),indent=2))
