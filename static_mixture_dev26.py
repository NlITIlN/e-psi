"""Prospective §6.1 fixed-stratum valid-response mixture with unresolved rows."""
from fractions import Fraction as F
from itertools import product

def compositions(k,n):
    if k==1:return [(n,)]
    return [(v,*r) for v in range(n+1) for r in compositions(k-1,n-v)]

def group(counts,refusal,outside,unknown):
    if not counts or any(type(x) is not int or x<0 for x in [*counts,refusal,outside,unknown]) or sum(counts)+refusal+outside+unknown==0:raise ValueError('planned group')
    n=sum(counts)+refusal+outside+unknown;K=len(counts);points=set()
    for comp in compositions(K+2,unknown):
        c=tuple(a+b for a,b in zip(counts,comp));d=sum(c)
        q=tuple(F(x,d) for x in c) if d else None
        points.add((q,F(refusal+comp[K],n),F(outside+comp[K+1],n)))
    return points

def group_direct(counts,refusal,outside,unknown):
    n=sum(counts)+refusal+outside+unknown;K=len(counts);out=set()
    for rows in product(range(K+2),repeat=unknown):
        c=tuple(x+rows.count(i) for i,x in enumerate(counts));d=sum(c)
        out.add((tuple(F(x,d) for x in c) if d else None,F(refusal+rows.count(K),n),F(outside+rows.count(K+1),n)))
    return out

def mixture(groups,weights,pstar):
    if len(groups)!=len(weights) or not weights or any(not isinstance(w,F) or w<0 for w in weights) or sum(weights)!=1:raise ValueError('stratum weights')
    if not pstar or any(not isinstance(p,F) or p<0 for p in pstar) or sum(pstar)!=1:raise ValueError('target distribution')
    if any(len(g[0])!=len(pstar) for g in groups):raise ValueError('taxonomy')
    values=set()
    for p in product(*(group(*g) for g in groups)):
        undef=any(w>0 and q is None for w,(q,r,o) in zip(weights,p))
        r=sum(w*x[1] for w,x in zip(weights,p));o=sum(w*x[2] for w,x in zip(weights,p))
        if undef:values.add((None,None,r,o));continue
        b=tuple(sum(w*q[i] for w,(q,_,_) in zip(weights,p) if w) for i in range(len(pstar)))
        delta=tuple(a-b0 for a,b0 in zip(b,pstar));tv=sum(map(abs,delta))/2
        assert sum(b)==1 and 0<=tv<=1
        values.add((b,tv,r,o))
    return values

def checks():
    fixtures=0;assignments=0
    for K in range(1,4):
        for nobs in range(3):
            for x in compositions(K+2,nobs):
                c,ref,outside=x[:K],x[K],x[K+1]
                for u in range(4):
                    if nobs+u==0:continue
                    if group(c,ref,outside,u)!=group_direct(c,ref,outside,u):raise ArithmeticError('group support')
                    fixtures+=1;assignments+=(K+2)**u
    # Equal fixed stratum weights, unequal valid counts; pooling changes target
    g=[((9,0),0,0,0),((0,1),0,0,0)];weights=(F(1,2),F(1,2));p=(F(1,2),F(1,2))
    assert mixture(g,weights,p)=={(p,F(0),F(0),F(0))}
    pooled=(F(9,10),F(1,10));pooled_tv=sum(abs(a-b) for a,b in zip(pooled,p))/2;assert pooled_tv==F(2,5)
    # Positive-weight empty stratum could resolve to category A/B or remain invalid.
    v=mixture([((1,0),0,0,0),((0,0),0,0,1)],weights,p)
    assert any(q is None for q,_,_,_ in v) and {tv for q,tv,_,_ in v if q is not None}=={F(0),F(1,2)}
    # A zero-weight stratum does not poison the positive-weight mixture.
    z=mixture([((1,0),0,0,0),((0,0),1,0,0)],(F(1),F(0)),p)
    assert z=={((F(1),F(0)),F(1,2),F(0),F(0))}
    return dict(group_fixtures=fixtures,group_assignments=assignments,weighted_tv='0',incorrect_pooled_tv='2/5',unknown_stratum_defined_tv=['0','1/2'],unknown_stratum_undefined_possible=True,positive_weight_empty_not_imputed=True)
if __name__=='__main__':print(checks())
