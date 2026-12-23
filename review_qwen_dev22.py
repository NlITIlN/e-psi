"""Independent Qwen review checks; exact excerpts rather than full response transfer."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from hashlib import sha256
import json
BASE=Path(__file__).parent
EXCERPTS=(('5b7c16484dd92f794a7d3a9d1ad721c9d8261fb25f913ab98fc743fcf46a04e2',1281,2258026884),('83a7546ebc24711e841d2cd569bcf1500000f2bc4c05cdbb4cb0b664e4bfc401',1418,3533576853),('739b0b58437c9606e7fc86660201e39071b52bfadcc492ea68b0941567d37ab3',1702,903979107),('e8704c6268c57189da191ca0cb89d811eb0db9b84ef2362ee673d4f7d9e478a3',2275,3483944956),('369115fcecf108e493cabaaa96ed1d6ef8e2585edf8dc32ada0408f3d1a711d9',1571,1656320353))

def observed_feasible(k,r,e,m):
    return (len(m)==k and 0<=e<=r and all(0<=x<=r-e for x in m) and r-e<=sum(m)<=k*(r-e))

def projected_formula(k,u):
    if k==1:return {(y,u-y,y) for y in range(u+1)}
    return {(y,z,s) for y in range(u+1) for z in range(u-y+1) for s in range(u-z,(k-1)*(u-z)+y+1)}

def all_sets(k):return [frozenset(i for i in range(k) if j>>i&1) for j in range(2**k)]

def projected_direct(k,u):
    return {(sum(0 in r for r in rows),sum(not r for r in rows),sum(len(r) for r in rows)) for rows in product(all_sets(k),repeat=u)}

def verify_excerpts(path):
    result=[]
    for i,(pin,n,h) in enumerate(EXCERPTS):
        p=path/f'ex{i}.txt';b=p.read_bytes();s=b.decode('utf8');v=0
        for x in s:v=(v*31+ord(x))&0xffffffff
        if (sha256(b).hexdigest(),len(s),v)!=(pin,n,h):raise ValueError('excerpt binding')
        result.append(dict(file=p.name,sha256=pin,length=n,rolling32=h))
    return result

def checks():
    obs=0;proj=0;assignments=0
    for k in range(1,5):
        S=all_sets(k)
        for r in range(4):
            direct={(sum(not a for a in rows),tuple(sum(i in a for a in rows) for i in range(k))) for rows in product(S,repeat=r)}
            proposed={(e,m) for e in range(r+1) for m in product(range(r+1),repeat=k) if observed_feasible(k,r,e,m)}
            if direct!=proposed:raise ArithmeticError('observed feasibility')
            obs+=len(direct)
            if projected_formula(k,r)!=projected_direct(k,r):raise ArithmeticError('single-category projection')
            proj+=len(projected_formula(k,r));assignments+=len(S)**r
    r={(F(1+y,3),F(1+z,3),F(1+y,2+s)) for y,z,s in projected_formula(3,1)}
    exp={(F(1,3),F(2,3),F(1,2)),(F(2,3),F(1,3),F(2,3)),(F(1,3),F(1,3),F(1,3)),(F(2,3),F(1,3),F(1,2)),(F(1,3),F(1,3),F(1,4)),(F(2,3),F(1,3),F(2,5))}
    if r!=exp:raise ArithmeticError('Qwen fixture')
    c=Counter((F(x,2)+2*F(y,4),F(x,2)-F(y,4)) for x,y in product((0,1),repeat=2) if x+y==1)
    assert c==Counter({(F(1,2),F(1,2)):1,(F(1,2),F(-1,4)):1})
    logical=Counter((F(x,2),F(y,4)) for x,y in product((0,1),repeat=2) if x+y==1 and x<=y)
    assert logical==Counter({(F(0),F(1,4)):1})
    # Redundant under exact budget => no change; distinct nonredundant relation
    # can alter multiplicities while preserving projected support.
    raw=Counter((x+y,x+y) for x,y in product((0,1),repeat=2) if x+y==1)
    redundant=Counter((x+y,x+y) for x,y in product((0,1),repeat=2) if x+y==1 and x+y<=1)
    nonredundant=Counter((x+y,x+y) for x,y in product((0,1),repeat=2) if x+y==1 and x<=y)
    assert raw==redundant and set(raw)==set(nonredundant) and raw[(1,1)]==2 and nonredundant[(1,1)]==1
    return dict(observed_feasible_vectors=obs,projected_vectors=proj,enumerated_subset_assignments=assignments,qwen_fixture_projected_points=len(r),
        qwen_fixed_k1_points=[['1/2','-1/4'],['1/2','1/2']],qwen_constrained_k1_point=['0','1/4'],redundant_relation_no_effect=True,nonredundant_support_same_multiplicity_changed=[2,1],
        refusal_cutoff=['1/8','3/8'],refusal_eventual=['1/8','5/8'],decided_refusal='1/4',decided_alternative='1/6')
if __name__=='__main__':
    print(checks());print(verify_excerpts(BASE.parent/'a013-blind/qwen-review-excerpts'))
