"""Prospective F0 variable eligibility: exact possible ratios, not a population CI."""
from fractions import Fraction as F
from itertools import product

def support(B,H,I,P,U,unknown_can_be_ineligible=False):
    """H is verified fulfillment; P pending must remain eligible."""
    x=(B,H,I,P,U)
    if any(type(t) is not int or t<0 for t in x) or not sum(x):
        raise ValueError("nonempty nonnegative integer planned roster")
    if type(unknown_can_be_ineligible) is not bool:raise ValueError("eligibility policy")
    D=B+H+P+U
    vals=set()
    for k in range(U+1 if unknown_can_be_ineligible else 1):
        den=D-k
        if not den:vals.add(None);continue
        vals.update(F(B+b,den) for b in range(P+U-k+1))
    return frozenset(vals)

def hull(B,H,I,P,U,unknown_can_be_ineligible=False):
    # Formula is identical for defined numeric extrema whenever D>0:
    # minimizer and maximizer can both retain all U as eligible.
    support(B,H,I,P,U,unknown_can_be_ineligible)
    D=B+H+P+U
    undefined=(D==0 or unknown_can_be_ineligible and D==U)
    return (F(B,D),F(B+P+U,D),undefined) if D else (None,None,True)

def brute(B,H,I,P,U,variable):
    vals=set()
    for a in product((0,1),repeat=P):
        for b in product((0,1,2) if variable else (0,1),repeat=U):
            den=B+H+P+U-b.count(2)
            vals.add(F(B+sum(a)+b.count(1),den) if den else None)
    return frozenset(vals)

def checks():
    rosters=assignments=changed_support=0
    for B,H,I,P,U in product(range(5),repeat=5):
        if not 1<=B+H+I+P+U<=10:continue
        for variable in (False,True):
            s=support(B,H,I,P,U,variable)
            assert s==brute(B,H,I,P,U,variable)
            vals=s-{None}
            assert hull(B,H,I,P,U,variable)==(min(vals) if vals else None,max(vals) if vals else None,None in s)
            rosters+=1;assignments+=2**P*(3 if variable else 2)**U
        changed_support+=support(B,H,I,P,U,True)!=support(B,H,I,P,U,False)
    fixture=(1,1,0,1,2)
    fixed=support(*fixture,False);var=support(*fixture,True)
    fmt=lambda s:[str(x) for x in sorted(s-{None})]+([None] if None in s else [])
    return dict(rosters=rosters,assignments=assignments,changed_support=changed_support,
        sample_fixed=fmt(fixed),sample_variable=fmt(var),sample_hull=['1/5','4/5'],
        all_unknown_fixed=fmt(support(0,0,0,0,2,False)),
        all_unknown_variable=fmt(support(0,0,0,0,2,True)),
        sample_resolved='1/2',probability_weights_assigned=False,scientific_acceptance=False)
