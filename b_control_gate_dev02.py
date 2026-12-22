"""Boundary-safe evaluation-control gate, independent from probability correctness."""
from fractions import Fraction as F
from bc_candidate_reference import rounded
from b_grammar_diagnostics import logit
CONTROL=("C1","C2","C3")
def assess(prior,values,step=F(1,20)):
    p=F(prior);s=F(step)
    if not 0<p<1 or s<=0 or 1%s:raise ValueError("invalid prior/grid")
    if set(values)-set(CONTROL):raise ValueError("unknown control")
    q={k:None if values.get(k) is None else F(values[k]) for k in CONTROL}
    details={}
    for k,v in q.items():
        valid=v is not None and 0<=v<=1 and not v%s
        compat=None if not valid else v==rounded(p,s)
        interior=valid and 0<v<1
        details[k]=dict(probability_compatible=compat,logit_eligible=interior,gate_pass=bool(interior and compat is True),reason="not_observed" if v is None else "out_of_range" if not 0<=v<=1 else "off_grid" if not valid else "boundary" if not interior else "control_mismatch" if not compat else None)
    all_numeric=all(v is not None and 0<=v<=1 for v in q.values())
    all_interior=all(v is not None and 0<v<1 for v in q.values())
    return dict(control_probability_all_compatible=all(d["probability_compatible"] is True for d in details.values()),control_logit_gate_pass=all(d["gate_pass"] for d in details.values()),n_probability_compatible=sum(d["probability_compatible"] is True for d in details.values()),n_logit_eligible=sum(d["logit_eligible"] for d in details.values()),m_C=3,details=details,spread=str(max(q.values())-min(q.values())) if all_numeric else None,max_abs_logit_dC=max(abs(logit(v)-logit(p)) for v in q.values()) if all_interior else None)

