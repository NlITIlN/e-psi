"""Exact finite structured probability fixtures, candidate method evaluation only.
No inference, no model weights, no data training, no evaluation-split assignment.
"""
from fractions import Fraction as F
from math import lcm
from bc_candidate_reference import rounded
from b_rounding_attainment_dev03 import image
STEP=F(1,20)
def rational(v):
    if isinstance(v,float):raise TypeError("use exact rational inputs")
    return F(v)
def distribution(d):
    if not d:raise ValueError("empty distribution")
    r={k:rational(v) for k,v in d.items()}
    if any(v<0 or v>1 for v in r.values()) or sum(r.values())!=1:raise ValueError("invalid probability distribution")
    return r
def union_outcomes(a,b,joint):
    a,b,j=map(rational,(a,b,joint))
    if not 0<=a<=1 or not 0<=b<=1 or not max(0,a+b-1)<=j<=min(a,b):raise ValueError("invalid intersection")
    return distribution({"11":j,"10":a-j,"01":b-j,"00":1-a-b+j})
def structured(priors,conditional,target,event):
    p=distribution(priors)
    if target not in p or not 0<p[target]<1 or set(p)!=set(conditional):raise ValueError("invalid target or conditional roster")
    d={k:distribution(v) for k,v in conditional.items()};universe=set(d[target])
    if any(set(v)!=universe for v in d.values()) or not event or not set(event)<=universe:raise ValueError("invalid event roster")
    e=set(event)
    # Independent route 1: enumerate exact integer joint masses using common denominator.
    cells={(state,o):p[state]*d[state][o] for state in p for o in universe}
    m=lcm(*(x.denominator for x in cells.values()))
    counts={k:int(v*m) for k,v in cells.items()}
    num=sum(v for (state,o),v in counts.items() if state==target and o in e)
    den=sum(v for (state,o),v in counts.items() if o in e)
    if not den:raise ValueError("impossible conditioning event")
    posterior=F(num,den)
    # Route 2: marginalize alternative states, derive likelihood ratio and Bayes odds.
    p0=p[target]; a=sum(d[target][o] for o in e)
    b=sum(p[k]*sum(d[k][o] for o in e) for k in p if k!=target)/(1-p0)
    if not b:
        lr=None; via_odds=F(1); reason="infinite_lr"
    else:
        lr=a/b; odds=p0/(1-p0)*lr; via_odds=odds/(1+odds);reason="zero_lr" if not lr else None
    if posterior!=via_odds:raise ArithmeticError("independent oracle mismatch")
    return dict(p0=str(p0),event=sorted(e),likelihood_true=str(a),likelihood_false=str(b),lr=None if lr is None else str(lr),
                exact=str(posterior),grid=str(rounded(posterior,STEP)),boundary=posterior in (0,1),logit_lr_reason=reason,
                exact_joint_counts={f"{k[0]}|{k[1]}":v for k,v in sorted(counts.items())},event_count=den,target_event_count=num)
def candidate_latent():
    prior={"alpha":F(1,2),"beta":F(1,3),"gamma":F(1,6)}
    plus={"alpha":F(7,10),"beta":F(1,5),"gamma":F(1,10)}
    d={state:{"+":x,"-":1-x} for state,x in plus.items()}
    return {a:structured(prior,d,"alpha",{o}) for a,o in (("T+","+"),("T-","-"))}
def candidate_union():
    p={"H":F(1,4),"notH":F(3,4)}
    d={"H":union_outcomes("3/5","1/2","3/10"),"notH":union_outcomes("1/5","3/10","1/10")}
    return {"T+":structured(p,d,"H",{"11","10","01"}),"T-":structured(p,d,"H",{"00"})}
def combine_terms(terms):
    out={}
    for key,c in terms:out[key]=out.get(key,F(0))+rational(c)
    return {k:v for k,v in out.items() if v}
def image_shared_variables(values,terms,target_terms=()):
    # Multiple occurrences of the same symbol must be combined before bounds.
    # Distinct variables with identical rounded probabilities remain distinct.
    return image(values,combine_terms(terms),target_terms)
if __name__=="__main__":
    import json
    print(json.dumps({"scope":"mathematical methodology candidates only","latent_mixture":candidate_latent(),"dependent_union":candidate_union()},indent=2))
