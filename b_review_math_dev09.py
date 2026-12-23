"""Review-driven exact mathematical checks, distinct from model runs."""
from fractions import Fraction as F
from math import prod
from collections import defaultdict
from b_joint_feasibility_dev05 import pair_prior
from b_joint_control_count_dev06 import pair_control_m
from b_rounding_attainment_dev03 import cell,odds,exact
from b_new_structure_replay_dev07 import replay,PIN,PATH
from b_structured_oracle_dev04 import STEP

def scale_bounds(qs,p):
    p=exact(p)
    if not qs:raise ValueError("nonempty observations")
    o=odds(p);m=len(qs)
    qs=list(map(exact,qs));cells=[cell(q) for q in qs]
    lo=sum(c[0] for c in cells)/m;hi=sum(c[1] for c in cells)/m
    closed=all(c[2] for c in cells)
    prlo=prod(odds(c[0]) for c in cells);prhi=prod(odds(c[1]) for c in cells)
    target=o**m
    def sign(a,b,t):
        if b<t or b==t and not closed:return -1
        if a>t or a==t and not closed:return 1
        return 0
    return dict(n=m,mean_point=str(sum(qs)/m),mean_lower=str(lo),mean_upper=str(hi),
         endpoints_attained=closed,odds_product_point=str(prod(map(odds,qs))),
         odds_product_lower=str(prlo),odds_product_upper=str(prhi),odds_product_target=str(target),
         mean_probability_sign_all=sign(lo,hi,p),mean_logit_sign_all=sign(prlo,prhi,target))

def symbolic_inverse():
    import sympy as s
    r,lp,lm=s.symbols("r lp lm",positive=True)
    tplus=r*lp/(1+r*lp);tminus=r*lm/(1+r*lm)
    g=(s.log(lp)-s.log(lm))/2
    b=(s.log(lp)+s.log(lm))/2
    lplus=s.log(r)+b+g;lminus=s.log(r)+b-g
    check=[s.simplify(tplus/(1-tplus)-r*lp),s.simplify(tminus/(1-tminus)-r*lm),
           s.simplify(lplus-s.log(r*lp)),s.simplify(lminus-s.log(r*lm)),
           s.simplify(s.exp(lplus)/(1+s.exp(lplus))-tplus),
           s.simplify(s.exp(lminus)/(1+s.exp(lminus))-tminus)]
    return [str(x) for x in check]

def midpoint():
    # Build a realizable binary test, not just two unrelated likelihood ratios.
    lp,lm=F(33,7),F(9,31)
    p=F(1,2);not_h=(1-lm)/(lp-lm);h=lp*not_h
    joint=(h*p,not_h*(1-p),(1-h)*p,(1-not_h)*(1-p))
    a=joint[0]/(joint[0]+joint[1]);b=joint[2]/(joint[2]+joint[3])
    return dict(likelihood_H=str(h),likelihood_not_H=str(not_h),
                exact=[str(a),str(b)],rounded=[str(round(a/STEP)*STEP),str(round(b/STEP)*STEP)],
                pair=pair_prior(F(4,5),F(1,5),p,lp,lm),
                odd_pair=pair_prior(F(17,20),F(1,4),p,lp,lm),
                full_controls=pair_control_m(F(4,5),F(1,5),dict.fromkeys(("C1","C2","C3"),p),lp,lm))

def probability_descriptive():
    groups=defaultdict(list)
    for r in replay()["ledger"]:
        groups[r["model"],r["root"]].append(r)
    out=[]
    for (model,root),rs in sorted(groups.items()):
        observed=[]
        for r in rs:
            q=None if r["value"] is None else F(r["value"])
            # Noncensored numeric deviations are descriptive, not actual contract scores.
            err=abs(q-F(r["oracle_exact"])) if q is not None and 0<=q<=1 else None
            observed.append(dict(arm=r["arm"],value=r["value"],reason=r["reason"],
                absolute_error=None if err is None else str(err),contract_grid_valid=r["grid_valid"]))
        errors=[F(r["absolute_error"]) for r in observed if r["absolute_error"] is not None]
        out.append(dict(model=model,root=root,planned=len(rs),numeric_errors_observed=len(errors),
            mean_absolute_error=str(sum(errors)/len(errors)) if errors else None,
            rows=observed))
    return out

def build():
    return dict(schema="methodology_b_review_math_dev09",source=PATH.name,source_sha256=PIN,
        scientific_acceptance=False,model_training=False,new_model_calls=0,independence_claimed=False,
        studio_pair=scale_bounds([F(19,20),F(1,5)],F(3,5)),
        fixed_three_control=scale_bounds([F(3,10),F(9,20),F(19,20)],F(3,5)),
        mirrored_three_control=scale_bounds([F(7,10),F(11,20),F(1,20)],F(2,5)),
        symbolic_residuals=symbolic_inverse(),midpoint=midpoint(),probability_descriptive=probability_descriptive())
if __name__=="__main__":
    import json
    from b_runner_dev01 import BASE
    d=build()
    with (BASE/"evidence/v36_b_review_math_dev09_2026-12-23.json").open("x",encoding="utf-8") as f:
        json.dump(d,f,indent=2,allow_nan=False);f.write("\n")
    print({k:v for k,v in d.items() if k not in ("midpoint","probability_descriptive")})