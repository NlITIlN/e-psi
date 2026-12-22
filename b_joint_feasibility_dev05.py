"""Simultaneous feasibility of paired logit diagnostics, exact rational arithmetic.
Mathematical method-development evaluation only; no model training or scientific release.
"""
from fractions import Fraction as F
from collections import Counter,defaultdict
from dataclasses import dataclass
import json
from b_rounding_attainment_dev03 import cell,odds,image
from b_runner_dev01 import BASE,CONTROL,B_ARMS,prior,oracle_for,strict_json,sha
from bc_candidate_reference import rounded
from b_structured_oracle_dev04 import STEP

@dataclass(frozen=True)
class Interval:
    lo:F
    hi:F
    lower_attained:bool
    upper_attained:bool
    def __post_init__(self):
        if self.lo>self.hi or self.lo<=0:raise ValueError("invalid positive interval")
        if self.lo==self.hi and (not self.lower_attained or not self.upper_attained):raise ValueError("empty interval")
    def contains(self,t):
        return (self.lo<t or self.lo==t and self.lower_attained) and (t<self.hi or t==self.hi and self.upper_attained)

def common(intervals):
    if not intervals:raise ValueError("no intervals")
    lo=max(x.lo for x in intervals);hi=min(x.hi for x in intervals)
    # Only intervals that actually constrain an endpoint affect its membership.
    lc=all(x.lower_attained for x in intervals if x.lo==lo)
    hc=all(x.upper_attained for x in intervals if x.hi==hi)
    closed=lo<=hi
    exact=lo<hi or (lo==hi and lc and hc)
    return dict(exp_scaled_lower=str(lo),exp_scaled_upper=str(hi),lower_attained=lc,upper_attained=hc,
                closure_intersects=closed,exact_intersects=exact,closure_only=closed and not exact)

def positive_lr(v):
    if isinstance(v,float):raise TypeError("use exact rational")
    v=F(v)
    if v<=0:raise ValueError("positive finite LR required")
    return v

def pair_prior(qplus,qminus,prior_p,lrplus,lrminus):
    p=odds(prior_p);lp,lm=map(positive_lr,(lrplus,lrminus))
    v={"T+":F(qplus),"T-":F(qminus)}
    # Inverse of g,b transformation: L+=b+g, L-=b-g.
    true={a:(p*l)/(1+p*l) for a,l in (("T+",lp),("T-",lm))}
    margin_g=image(v,{"T+":F(1,2),"T-":-F(1,2)},[(lp,F(1,2)),(lm,-F(1,2))])
    margin_b=image(v,{"T+":F(1,2),"T-":F(1,2)},[(p,1),(lp,F(1,2)),(lm,F(1,2))])
    cells={a:cell(v[a]) for a in v}
    contains={a:(lo<t<hi or closed and t in (lo,hi)) for a,t in true.items() for lo,hi,closed in (cells[a],)}
    closure={a:cells[a][0]<=t<=cells[a][1] for a,t in true.items()}
    for a,t in true.items():
        if contains[a]!=(rounded(t,STEP)==v[a]):raise ArithmeticError("inverse/rounding mismatch")
    joint=all(contains.values())
    mg,mb=margin_g["exact_contains_target"],margin_b["exact_contains_target"]
    if joint and not (mg and mb):raise ArithmeticError("joint implies marginals")
    return dict(g_compatible=mg,b_prior_compatible=mb,both_marginal=mg and mb,
                pair_exact_joint=joint,pair_closure_joint=all(closure.values()),
                both_marginal_but_joint_false=mg and mb and not joint,
                exact_arm_membership=contains,closure_arm_membership=closure,
                exact_oracle={a:str(t) for a,t in true.items()})

def pair_control(qplus,qminus,controls,lrplus,lrminus):
    if set(controls)!=set(CONTROL):raise ValueError("three distinct controls required")
    lp,lm=map(positive_lr,(lrplus,lrminus))
    # qT logit = log(LR) + mean_C(logit(qC)); equivalently common R=exp(3*meanC).
    # All R constraints are rational, no numerical logarithms or cube roots needed.
    ints=[]
    for q,lr in ((qplus,lp),(qminus,lm)):
        lo,hi,closed=cell(q)
        ints.append(Interval((odds(lo)/lr)**3,(odds(hi)/lr)**3,closed,closed))
    cl=ch=F(1);cc=True
    for q in controls.values():
        lo,hi,closed=cell(q);cl*=odds(lo);ch*=odds(hi);cc &= closed
    ints.append(Interval(cl,ch,cc,cc))
    shared=common(ints)
    vals={"T+":F(qplus),"T-":F(qminus),**controls}
    g=image(vals,{"T+":F(1,2),"T-":-F(1,2)},[(lp,F(1,2)),(lm,-F(1,2))])
    b=image(vals,{"T+":F(1,2),"T-":F(1,2),**dict.fromkeys(CONTROL,-F(1,3))},[(lp,F(1,2)),(lm,F(1,2))])
    mg,mb=g["exact_contains_target"],b["exact_contains_target"]
    if shared["exact_intersects"] and not (mg and mb):raise ArithmeticError("joint implies marginals")
    return dict(g_compatible=mg,b_control_compatible=mb,both_marginal=mg and mb,
                joint_control_relative=shared["exact_intersects"],closure_control_relative=shared["closure_intersects"],
                both_marginal_but_joint_false=mg and mb and not shared["exact_intersects"],
                intersection=shared)

def check_rows(rows,prior_p,lp,lm):
    def valid(a):
        row=rows.get(a);return row and (row.get("logit_eligible", row.get("valid",False))) and row["value"] is not None and 0<F(row["value"])<1
    if not all(valid(a) for a in ("T+","T-")):return dict(prior=None,control=None,reason="T_arm_not_eligible")
    a,b=(F(rows[k]["value"]) for k in ("T+","T-"))
    r=pair_prior(a,b,prior_p,lp,lm)
    for k in ("T+","T-"):
        row=rows[k];expected=row.get("oracle_match",row.get("correct"))
        if expected is not r["exact_arm_membership"][k]:raise ArithmeticError("independent oracle mismatch")
    if all(valid(k) for k in CONTROL):
        c=pair_control(a,b,{k:F(rows[k]["value"]) for k in CONTROL},lp,lm)
    else:c=None
    return dict(prior=r,control=c,reason=None if c else "control_arm_not_eligible")

def build():
    historical=BASE/"evidence/v36_b_runner_replay_dev01_2026-12-23.json"
    new=BASE/"evidence/v36_b_structured_dev04_receipt_2026-12-23.json"
    hraw=historical.read_bytes();nraw=new.read_bytes()
    h=strict_json(hraw);n=strict_json(nraw)
    groups=defaultdict(dict)
    for r in h["score"]["ledger"]:
        groups[("historical",r["model"],r["block"])][r["arm"]]=r
    for r in n["ledger"]:
        groups[("structured_dev04",r["model"],r["root"])][r["arm"]]=r
    out=[];counts=Counter(planned=len(groups))
    for (stage,model,b),rs in sorted(groups.items()):
        if stage=="historical":
            p=prior(b);lp,lm=F(oracle_for(b,"T+")[2]),F(oracle_for(b,"T-")[2])
        else:p=F(rs["C1"]["oracle_exact"]);lp,lm=F(rs["T+"]["lr"]),F(rs["T-"]["lr"])
        r=check_rows(rs,p,lp,lm)
        if r["prior"] is not None:
            v=r["prior"];counts["prior_calculable"]+=1
            counts["prior_both_marginal"]+=v["both_marginal"];counts["prior_joint"]+=v["pair_exact_joint"]
            counts["prior_marginal_false_joint"]+=v["both_marginal_but_joint_false"]
        if r["control"] is not None:
            v=r["control"];counts["control_calculable"]+=1
            counts["control_both_marginal"]+=v["both_marginal"];counts["control_joint"]+=v["joint_control_relative"]
            counts["control_marginal_false_joint"]+=v["both_marginal_but_joint_false"]
        out.append(dict(stage=stage,model=model,root=b,**r))
    return dict(schema="methodology_b_joint_feasibility_v1",scope="method-development/evaluation only; no model training",
                model_training=False,scientific_acceptance=False,independence_claimed=False,new_model_calls=0,
                sources={historical.name:sha(hraw),new.name:sha(nraw)},counts=dict(counts),blocks=out)
if __name__=="__main__":
    d=build()
    print(d["counts"])
    for r in d["blocks"]:
        if (r["prior"] and r["prior"]["both_marginal_but_joint_false"]) or (r["control"] and r["control"]["both_marginal_but_joint_false"]):
            print(r["stage"],r["model"],r["root"],r["prior"]["both_marginal_but_joint_false"],None if r["control"] is None else r["control"]["both_marginal_but_joint_false"])
    with (BASE/"evidence/v36_b_joint_feasibility_2026-12-23.json").open("x",encoding="utf8") as f:json.dump(d,f,indent=2,allow_nan=False);f.write("\n")
