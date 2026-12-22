"""Exact tie-even image of a weighted logit sum, separate from closed hull.
All inputs are exact rationals. Scaling by the LCM of coefficient denominators
and exponentiating turns comparison of log sums into rational comparison.
No model inference, no statistical interval or verdict changes.
"""
from fractions import Fraction as F
from math import lcm
from collections import defaultdict,Counter
import json
from b_runner_dev01 import BASE,CONTROL,B_ARMS,STEP,prior,oracle_for
from runner_dev02_supplement import load,digest,B_FILE,block_metrics

def exact(x):
    if isinstance(x,float):raise TypeError("float is not an exact input")
    return F(x)
def odds(p):
    p=exact(p)
    if not 0<p<1:raise ValueError("interior probability required")
    return p/(1-p)
def cell(p,step=STEP):
    p,s=exact(p),exact(step)
    if s<=0 or 1%s or p%s or not 0<p<1:raise ValueError("interior grid observation required")
    k=int(p/s);a=p-s/2;b=p+s/2
    if not 0<a<=b<1:raise ValueError("cell has non-interior endpoint")
    # At both exact halfway endpoints, an even grid index wins both ties.
    return a,b,k%2==0
def image(values,coefficients,target_terms=(),step=STEP):
    """Target is a sum of weight*ln(positive rational), not a float log."""
    w={k:exact(v) for k,v in coefficients.items() if exact(v)!=0}
    items=[(exact(b),exact(c)) for b,c in target_terms if exact(c)!=0]
    if any(b<=0 for b,c in items):raise ValueError("target log domain")
    scale=lcm(*(c.denominator for c in list(w.values())+[v for _,v in items]))
    lo=hi=target=point=F(1);lo_closed=hi_closed=True
    for k,c in w.items():
        p=exact(values[k]);a,b,closed=cell(p,step);e=int(c*scale)
        lo*=odds(a if c>0 else b)**e
        hi*=odds(b if c>0 else a)**e
        point*=odds(p)**e
        lo_closed &= closed; hi_closed &= closed
    for base,c in items:target*=base**int(c*scale)
    if not lo<=hi:raise ValueError("bad bounds")
    in_closure=lo<=target<=hi
    in_exact=(target>lo or (target==lo and lo_closed)) and (target<hi or (target==hi and hi_closed))
    return dict(scale=scale,exp_scaled_lower=str(lo),exp_scaled_upper=str(hi),exp_scaled_target=str(target),
                exp_scaled_point=str(point),lower_attained=lo_closed,upper_attained=hi_closed,
                closure_contains_target=in_closure,exact_contains_target=in_exact,
                closure_only=in_closure and not in_exact)

def replay():
    raw=load(B_FILE);groups=defaultdict(dict)
    for r in raw["score"]["ledger"]:
        groups[(r["model"],r["block"])][r["arm"]]=r
    reports=[];cnt=Counter()
    for (model,b),rs in sorted(groups.items()):
        old=block_metrics(b,rs); p=prior(b);p_odds=odds(p)
        vals={k:F(r["value"]) for k,r in rs.items() if r["valid"] and 0<F(r["value"])<1}
        specs={}; ctlp=dict.fromkeys(CONTROL,F(1,3)); ctln=dict.fromkeys(CONTROL,-F(1,3));full=all(k in vals for k in CONTROL)
        lr={a:F(oracle_for(b,a)[2]) for a in B_ARMS[:6]}
        if full:specs["dC"]=(ctlp,[(p_odds,1)],old["dC"])
        for arm in B_ARMS[:6]:
            if arm not in vals:continue
            specs["r0:"+arm]=({arm:1},[(p_odds,1),(lr[arm],1)],old["r0"][arm])
            if full:specs["rC:"+arm]=({arm:1,**ctln},[(lr[arm],1)],old["rC"][arm])
        for lab in ("T","F","W"):
            a,z=lab+"+",lab+"-"
            if a not in vals or z not in vals:continue
            common=[(lr[a],F(1,2)),(lr[z],F(1,2))]
            specs["g:"+lab]=({a:F(1,2),z:-F(1,2)},[(lr[a],F(1,2)),(lr[z],-F(1,2))],old["pairs"][lab]["g_residual"])
            specs["b0:"+lab]=({a:F(1,2),z:F(1,2)},[(p_odds,1),*common],old["pairs"][lab]["b_prior_residual"])
            if full:specs["bC:"+lab]=({a:F(1,2),z:F(1,2),**ctln},common,old["pairs"][lab]["b_control_residual"])
        rows={}
        for name,(co,t,prev) in specs.items():
            res=image(vals,co,t)
            res["legacy_float_hull_contains_target"]=prev["within_rounding_band"]
            res["legacy_float_differs_from_exact_closure"]=(res["legacy_float_hull_contains_target"]!=res["closure_contains_target"])
            cnt["calculable"]+=1
            cnt["closure_contains"]+=res["closure_contains_target"]
            cnt["exact_contains"]+=res["exact_contains_target"]
            cnt["closure_only"]+=res["closure_only"]
            cnt["floating_closure_mismatch"]+=res["legacy_float_differs_from_exact_closure"]
            rows[name]=res
        reports.append(dict(model=model,block=b,arm_logit_usable={k:k in vals for k in B_ARMS},contrasts=rows))
    return dict(schema="v36_b_exact_attainment_dev03",source_sha256=digest(B_FILE),counts=dict(cnt),blocks=reports,
                scope="exact diagnostic; previous descriptive closed hull unchanged; no inference",model_training=False,scientific_acceptance=False)
if __name__=="__main__":
    d=replay()
    with (BASE/"evidence/v36_b_exact_attainment_dev03_2026-12-23.json").open("x",encoding="utf8") as f:json.dump(d,f,indent=2,allow_nan=False);f.write("\n")
    print(d["counts"])
