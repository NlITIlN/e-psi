"""Exact conditional arithmetic, not agency rounding policy or inferred joint counts."""
from fractions import Fraction as F
from math import ceil, floor

def count_bin(total, published, step):
    """Integer counts compatible with explicitly assumed nearest-step ties-to-even."""
    if type(total) is not int or total<=0:raise ValueError("total")
    p,s=F(published),F(step)
    if s<=0 or not 0<=p<=1 or (p/s).denominator!=1:raise ValueError("grid")
    idx=int(p/s); a=total*(p-s/2); b=total*(p+s/2)
    lo=max(0,ceil(a));hi=min(total,floor(b))
    if idx%2:
        if a.denominator==1 and a>=0:lo+=1
        if b.denominator==1 and b<=total:hi-=1
    if lo>hi:raise ValueError("no compatible integer counts")
    return lo,hi

def joint_interval(total,a,b):
    if type(total) is not int or total<=0:raise ValueError("total")
    for x in (a,b):
        if len(x)!=2 or any(type(i) is not int for i in x) or not 0<=x[0]<=x[1]<=total:raise ValueError("marginal interval")
    return max(0,a[0]+b[0]-total),min(a[1],b[1])

def witness(total,a,b,j):
    """Build a 2x2 table for any feasible intersection, proving integer sharpness."""
    lo,hi=joint_interval(total,a,b)
    if type(j) is not int or not lo<=j<=hi:raise ValueError("intersection impossible")
    x=max(a[0],j); y=max(b[0],j)
    cells=(j,x-j,y-j,total-x-y+j)
    assert min(cells)>=0 and sum(cells)==total and a[0]<=x<=a[1] and b[0]<=y<=b[1]
    return cells

def weighted_displayed(values,weights):
    v=list(map(F,values));w=list(map(F,weights))
    if not v or len(v)!=len(w) or any(x<0 for x in w) or sum(w)!=1:raise ValueError("weights must be explicit simplex")
    return sum(x*y for x,y in zip(v,w))
