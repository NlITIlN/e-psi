"""Exact review of B39 reviewer claims; diagnostic math, no scientific inference."""
from fractions import Fraction as F
from collections import Counter
from itertools import product,combinations
from math import comb
from b_runner_dev01 import BASE,canonical,sha,strict_json
from b_seed_covariance_dev39_receipt import read,PATH as B39
from sympy import Matrix
PATH=BASE/'evidence/v36_seed_dependence_dev43_2026-12-23.json'
EXCERPTS=BASE/'evidence/v36_b39_peer_exact_excerpts_2026-12-23.json'
EXCERPTS_SHA='7e99aeb8e4c84c78060ac374e70a8aeac8eaa3fca6c7e6896193b27d346337d2'
def cov(x,y):
    if len(x)!=len(y) or not x:raise ValueError('roster')
    n=len(x);return sum((a*b for a,b in zip(x,y)),F(0))/n-F(sum(x),n)*F(sum(y),n)
def stat(x,y):
    return abs(len(x)*sum(a*b for a,b in zip(x,y))-sum(x)*sum(y))
def exact_perm_p(x,y):
    n=len(x);k=sum(y);s=stat(x,y)
    vals=[]
    for ix in combinations(range(n),k):
        z=[int(j in ix) for j in range(n)]
        vals.append(stat(x,z))
    return F(sum(v>=s for v in vals),len(vals))
def count_perm_p(a,b,c):
    n=a+b+c;k=a+c
    s=abs(b*(c-a));tail=0
    for u in range(a+1):
        for v in range(c+1):
            w=k-u-v
            if 0<=w<=b and abs(n*(v-u)-(c-a)*k)>=s:
                tail+=comb(a,u)*comb(b,w)*comb(c,v)
    return F(tail,comb(n,k))
def exact_size(n=7):
    # X=-1,0,+1 with probability 1/5,3/5,1/5. Y=X^2.
    # EX=EXY=0 so population covariance zero, but X and Y dependent.
    p=F(0);reject_states=[]
    for a in range(n+1):
        for c in range(n-a+1):
            b=n-a-c
            pv=count_perm_p(a,b,c)
            if pv<=F(1,20):
                weight=comb(n,a)*comb(n-a,c)*F(3,5)**b*F(1,5)**(a+c)
                p+=weight;reject_states.append([a,b,c,str(pv),str(weight)])
    direct=F(0);seqs=0
    for x in product((-1,0,1),repeat=n):
        y=[i*i for i in x];a=x.count(-1);b=x.count(0);c=x.count(1)
        pp=exact_perm_p(x,y)
        assert pp==count_perm_p(a,b,c)
        if pp<=F(1,20):direct+=F(3,5)**b*F(1,5)**(a+c)
        seqs+=1
    assert direct==p
    return dict(n=n,sequence_count=seqs,null_covariance='0',exact_rejection_probability=str(p),
                nominal_alpha='1/20',reject_count_states=reject_states,
                permutation_null_independence_not_zero_covariance=True)
def matrix_audit():
    d=read(B39);out={}
    arms=('T+','T-','F+','F-','W+','W-','C1','C2','C3')
    for model in ('1.7b','8b'):
        l=d['summary'][model]['ledger'];lookup={(x['seed'],x['arm']):int(F(x['value'])*100) for x in l}
        seeds=sorted({x['seed'] for x in l});r=Matrix([[lookup[s,a] for a in arms] for s in seeds])
        centered=r-Matrix([[sum(r[:,i])/r.rows for i in range(r.cols)]]*r.rows)
        nz=[i for i in range(r.cols) if len(set(r[:,i]))>1]
        rank=centered.rank();null=len(nz)-rank
        out[model]=dict(centered_rank=rank,nonconstant_cols=len(nz),nonconstant_nullity=null,
            constant_zero_cols=[arms[i] for i in range(r.cols) if i not in nz])
        if model=='1.7b':
            diff=r[1,:]-r[5,:]
            minor=Matrix([list(r[i,[0,1,2,3]]-r[5,[0,1,2,3]]) for i in (0,2,3,4)])
            # Augment 4x4 witness with C3 (not W-) along seed 2.
            witness=Matrix([list(r[i,[0,1,2,3,8]]-r[5,[0,1,2,3,8]]) for i in range(5)])
            out[model].update(deepseek_minor=int(minor.det()),wminus_seed2_minus_seed6=int(diff[5]),
                              c3_seed2_minus_seed6=int(diff[8]),corrected_five_minor=int(witness.det()))
    return out
def covariance_components():
    # independent centered root, seed and genuinely independent residual; fresh-seed within-cell total variance.
    s=[(u,v) for u,v in product((-1,1),repeat=2)]
    y=[u+v for u,v in s]
    # Conditional on a root: e1=S, e2=R*S. Shared seeds have opposite correlation depending on root.
    both=[(r,k) for r,k in product((-1,1),repeat=2)]
    paired={str(r):str(cov([s for s in (-1,1)],[r*s for s in (-1,1)])) for r in (-1,1)}
    p=cov([k for r,k in both],[r*k for r,k in both])
    independent=[(r,k,j) for r,k,j in product((-1,1),repeat=3)]
    unpaired=cov([k for r,k,j in independent],[r*j for r,k,j in independent])
    return dict(within_cell_total_variance=str(cov(y,y)),seed_variance='1',residual_variance='1',
        same_seed_covariance_by_root=paired,average_conditional_covariance=str(p),
        independent_seed_covariance=str(unpaired),root_means_covariance='0',
        general_identity='shared minus independent seed covariance equals expected conditional covariance under common root marginal and conditional independent draws; one root cannot identify across-root distribution',
        additive_root_seed_model_not_assumed=True)
def build():
    if sha(EXCERPTS.read_bytes())!=EXCERPTS_SHA:raise ValueError('review excerpt digest')
    return dict(schema='methodology_seed_dependence_dev43_v1',review_excerpts_sha256=EXCERPTS_SHA,
                matrix=matrix_audit(),permutation=exact_size(),components=covariance_components(),
                scientific_acceptance=False,model_training=False,original_policy_changed=False)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d)