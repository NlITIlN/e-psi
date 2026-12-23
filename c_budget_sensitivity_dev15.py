"""C dev15: exact sensitivity to a hypothetical count of losses among unidentified slots."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product
from math import comb
from b_runner_dev01 import canonical,sha,strict_json
from c_joint_completion_dev12 import cell_options,read,direct_enumeration
BASE=Path(__file__).parent
PREV=BASE/"evidence/v36_c_joint_completion_dev12_2026-12-23.json"
PREV_PIN="13c3dfc4060a04d36395189cc9ef749b16f55772eac67862f022d342b45087ee"
PATH=BASE/"evidence/v36_c_budget_sensitivity_dev15_2026-12-23.json"

def polynomial(cells):
    """Coefficient of (k,main,did) is count of distinct binary assignments, not probability."""
    out=Counter({(0,F(0),F(0)):1})
    n_unknown=0
    for z,u,f,n,x,v in cell_options(cells):
        w=(1 if z else -1)*(1 if f=="adverse" else -1)
        w2=(1 if z==u else -1)*(1 if f=="adverse" else -1)
        cell=[(k,F(w*(x+k),2*n),F(w2*(x+k),n),comb(v,k)) for k in range(v+1)]
        new=Counter()
        for (k,a,b),c in out.items():
            for j,m,d,c0 in cell:
                new[k+j,a+m,b+d]+=c*c0
        out=new;n_unknown+=v
    for k in range(n_unknown+1):
        if sum(v for (j,a,b),v in out.items() if j==k)!=comb(n_unknown,k):raise ArithmeticError("budget count")
    if sum(out.values())!=2**n_unknown:raise ArithmeticError("total count")
    return n_unknown,out

def direct(cells):
    opts=list(cell_options(cells));m=sum(v for *_,v in opts)
    if m>20:raise ValueError("enumeration cap")
    out=Counter()
    for bits in product((0,1),repeat=m):
        idx=0;a=b=F(0)
        for z,u,f,n,x,v in opts:
            l=F(x+sum(bits[idx:idx+v]),n);idx+=v
            a+=F((1 if z else -1)*(1 if f=="adverse" else -1),2)*l
            b+=(1 if z==u else -1)*(1 if f=="adverse" else -1)*l
        out[sum(bits),a,b]+=1
    return out

def sign(x):return "+" if x>0 else "-" if x<0 else "0"
def summarize(cells):
    m,p=polynomial(cells)
    if p!=direct(cells):raise ArithmeticError("independent assignment count mismatch")
    projection={(a,b) for k,a,b in p}
    if projection!=direct_enumeration(cells):raise ArithmeticError("joint projection changed")
    result=[]
    for k in range(m+1):
        g={(a,b):c for (j,a,b),c in p.items() if j==k}
        a={x for x,y in g};b={y for x,y in g}
        result.append(dict(unknown_loss_budget=k,assignment_count=sum(g.values()),
            points=[[str(x),str(y),c] for (x,y),c in sorted(g.items())],
            point_count=len(g),main_range=[str(min(a)),str(max(a))],did_range=[str(min(b)),str(max(b))],
            main_signs=sorted({sign(x) for x in a}),did_signs=sorted({sign(y) for y in b}),
            joint_signs=sorted({sign(x)+sign(y) for x,y in g})))
    return dict(unknown_slots=m,all_assignments=sum(p.values()),projected_joint_points=len(projection),budgets=result)

def build():
    if sha(PREV.read_bytes())!=PREV_PIN:raise ValueError("prior exact joint pin")
    prior=strict_json(PREV.read_bytes());old={(x["model"],x["mode"]):x for x in prior["rows"]}
    d=read("v36_c_live_descriptive_2026-12-22.json")["result"]
    rows=[]
    for m,rs in sorted(d["models"].items()):
        for mode,r in sorted(rs.items()):
            v=summarize(r["cells"])
            if v["projected_joint_points"]!=old[m,mode]["joint_points"]:raise ValueError("prior projection mismatch")
            rows.append(dict(model=m,mode=mode,**v))
    return dict(schema="methodology_c_budget_sensitivity_dev15_v1",prior_joint_sha256=PREV_PIN,rows=rows,
        scope="conditional sensitivity by hypothetical exact number of missing losses; no observed budget",
        probabilities_inferred=False,completion_counts_not_probabilities=True,logical_cross_slot_constraints_not_modelled=True,
        independence_claimed=False,new_model_calls=0,model_training=False,scientific_acceptance=False)
def verify():
    raw=PATH.read_bytes()
    if sha(raw)!=PIN or strict_json(raw)!=build():raise ValueError("receipt mismatch")
    return strict_json(raw)
PIN="acd71b4425d1dbed2a5d2c373e05cce9b3435c3f772cb97960939d6369d47944"
if __name__=="__main__":
    d=build();raw=canonical(d);PATH.open("xb").write(raw);print(sha(raw))
    for r in d["rows"]:
        if r["unknown_slots"]:
            print(r["model"],r["mode"],[(k["unknown_loss_budget"],k["point_count"],k["main_signs"],k["did_signs"]) for k in r["budgets"]])
