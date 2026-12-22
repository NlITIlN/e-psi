"""Independent ordered-pair coincidence check; no dependency on primary count formula."""
from fractions import Fraction as F
from itertools import permutations
from collections import defaultdict

def alpha_pairs(units):
    pairs=defaultdict(F)
    for unit in units:
        v=[x for x in unit if x is not None]
        if len(v)<2:continue
        for a,b in permutations(v,2):pairs[(a,b)]+=F(1,len(v)-1)
    n=sum(pairs.values(),F()); margins=defaultdict(F)
    for (a,b),c in pairs.items():margins[a]+=c
    if n<=1:return None
    observed=sum(c for (a,b),c in pairs.items() if a!=b)/n
    expected=sum(a*b/(n*(n-1)) for k,a in margins.items() for l,b in margins.items() if k!=l)
    return None if expected==0 else str(1-observed/expected)
