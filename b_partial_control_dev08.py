"""Prospective completion bounds; no replacement of observed invalid or missing controls."""
from fractions import Fraction as F
from collections.abc import Mapping
from b_joint_feasibility_dev05 import Interval,common,positive_lr
from b_rounding_attainment_dev03 import cell,odds,exact
from b_structured_oracle_dev04 import STEP

def completion_bounds(qplus,qminus,controls,lrplus,lrminus):
    """Missing slots are explicit None; hypothetical valid replacements only.

    A valid interior grid response has exact latent cell in (step/2,1-step/2).
    Cells partition this open domain. Use the fixed count, not the observed count.
    """
    if not isinstance(controls,Mapping) or not controls:
        raise ValueError("fixed nonempty control roster required")
    if any(not isinstance(k,str) or not k or k in ("T+","T-") for k in controls):
        raise ValueError("invalid control identifiers")
    m=len(controls)
    lp,lm=map(positive_lr,(lrplus,lrminus))
    true_intervals=[]
    for q,lr in ((qplus,lp),(qminus,lm)):
        lo,hi,c=cell(q)
        true_intervals.append(Interval((odds(lo)/lr)**m,(odds(hi)/lr)**m,c,c))
    min_o,max_o=odds(STEP/2),odds(1-STEP/2)
    lo=hi=F(1)
    cl=ch=True
    missing=[]
    for k,q in controls.items():
        if q is None:
            missing.append(k)
            lo*=min_o
            hi*=max_o
            cl=ch=False
        else:
            a,b,c=cell(q)
            lo*=odds(a)
            hi*=odds(b)
            cl &= c
            ch &= c
    envelope=Interval(lo,hi,cl,ch)
    pair=common(true_intervals)
    joint=common([*true_intervals,envelope])
    return dict(control_count=m,missing=sorted(missing),
                unrestricted_shared_reference_possible=pair["exact_intersects"],
                hypothetical_valid_completion_possible=joint["exact_intersects"],
                hypothetical_closure_only=joint["closure_only"],
                fixed_roster_actual_calculable=not missing,
                fixed_roster_actual_joint=joint["exact_intersects"] if not missing else None,
                pair_intersection=pair,completion_intersection=joint)