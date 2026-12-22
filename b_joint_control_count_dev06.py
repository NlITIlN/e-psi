"""Prospective variable-count control feasibility. No change to historical 3-control contract."""
from fractions import Fraction as F
from collections.abc import Mapping
from b_joint_feasibility_dev05 import Interval,common,positive_lr
from b_rounding_attainment_dev03 import cell,odds,image,exact

def pair_control_m(qplus,qminus,controls,lrplus,lrminus):
    if not isinstance(controls,Mapping) or not controls:raise ValueError("one or more distinct registered controls required")
    if any(not isinstance(k,str) or not k or k in ("T+","T-") for k in controls):raise ValueError("invalid control identifiers")
    m=len(controls)
    lp,lm=map(positive_lr,(lrplus,lrminus))
    qplus,qminus=exact(qplus),exact(qminus)
    controls={k:exact(v) for k,v in controls.items()}
    # R=exp(m*mean(logit(C))) = product of control odds.
    # Continuity/monotonicity gives complete interval image; endpoints require all extrema attained.
    ints=[]
    for q,lr in ((qplus,lp),(qminus,lm)):
        lo,hi,closed=cell(q)
        ints.append(Interval((odds(lo)/lr)**m,(odds(hi)/lr)**m,closed,closed))
    cl=ch=F(1);cc=True
    for q in controls.values():
        lo,hi,closed=cell(q);cl*=odds(lo);ch*=odds(hi);cc &= closed
    ints.append(Interval(cl,ch,cc,cc))
    shared=common(ints)
    vals={"T+":qplus,"T-":qminus,**controls}
    g=image(vals,{"T+":F(1,2),"T-":-F(1,2)},[(lp,F(1,2)),(lm,-F(1,2))])
    b=image(vals,{"T+":F(1,2),"T-":F(1,2),**dict.fromkeys(controls,-F(1,m))},[(lp,F(1,2)),(lm,F(1,2))])
    mg,mb=g["exact_contains_target"],b["exact_contains_target"]
    if shared["exact_intersects"] and not (mg and mb):raise ArithmeticError("joint implies marginals")
    return dict(control_count=m,g_compatible=mg,b_control_compatible=mb,both_marginal=mg and mb,
                joint_control_relative=shared["exact_intersects"],closure_control_relative=shared["closure_intersects"],
                both_marginal_but_joint_false=mg and mb and not shared["exact_intersects"],intersection=shared)
