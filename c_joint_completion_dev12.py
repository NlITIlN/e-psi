"""Exact joint C diagnostic lattice, partial-identification only, no new model calls."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from b_runner_dev01 import sha,strict_json
from c_live_descriptive import join,analyze,CELLS,POLARITIES
BASE=Path(__file__).parent
PINS={
 "v36_c_live_2026-12-22.json":"8159c5bcfbb480812765576e93f6c093abe8bf1a86b395858a38aacd6d1d06e8",
 "v36_c_live_annotations_2026-12-22.json":"1f82a5e7643b9d3adcb412d2afe26250060f531b90d29b2253a172d082d05201",
 "v36_c_live_descriptive_2026-12-22.json":"864f53d4b93445f8a180341234979f83afa9971954d015efbda60a4cc494bd0d",
}
def read(name):
    raw=(BASE/"evidence"/name).read_bytes()
    if sha(raw)!=PINS[name]:raise ValueError("pinned historical C receipt")
    return strict_json(raw)
def cell_options(cells):
    expected={f"Z{z}U{u}_{f}" for z,u in CELLS for f in POLARITIES}
    if set(cells)!=expected:raise ValueError("roster")
    for z,u in CELLS:
        for f in POLARITIES:
            k=f"Z{z}U{u}_{f}";c=cells[k];n,x,v,r=(c[k] for k in ("n","loss","unknown","retained"))
            if any(type(y) is not int or y<0 for y in (n,x,v,r)) or n<=0 or n!=x+v+r:raise ValueError("counts")
            yield z,u,f,n,x,v
def pair(a0,a1):return ((a0+a1)/2,a1-a0)
def inverse(m,d):return m-d/2,m+d/2
def attainable(cells):
    by_u=[{F(0)},{F(0)}];n_unknown=0
    for z,u,f,n,x,v in cell_options(cells):
        w=(1 if z else -1)*(1 if f=="adverse" else -1)
        options={F(w*k,n) for k in range(x,x+v+1)}
        by_u[u]={a+b for a in by_u[u] for b in options};n_unknown+=v
    points={pair(a,b) for a,b in product(*by_u)}
    if {inverse(*x) for x in points}!=set(product(*by_u)):raise ArithmeticError("inverse")
    mains={a for a,b in points};dids={b for a,b in points}
    extra=set(product(mains,dids))-points
    sign=lambda x:"+" if x>0 else "-" if x<0 else "0"
    return dict(unknown_slots=n_unknown,unconstrained_binary_assignments=2**n_unknown,
        a0=[str(x) for x in sorted(by_u[0])],a1=[str(x) for x in sorted(by_u[1])],
        attainable_pairs=[[str(a),str(b)] for a,b in sorted(points)],
        main_range=[str(min(mains)),str(max(mains))],did_range=[str(min(dids)),str(max(dids))],
        joint_points=len(points),cartesian_marginal_points=len(mains)*len(dids),
        impossible_cartesian_points=len(extra),first_impossible_pair=[str(x) for x in min(extra)] if extra else None,
        joint_signs=sorted({sign(a)+sign(b) for a,b in points}),
        independently_available_sign_pairs=sorted({sign(a)+sign(b) for a,b in product(mains,dids)}))
def direct_enumeration(cells):
    # Independent enumerate every unidentified binary slot, cap only for this technical check.
    options=list(cell_options(cells));m=sum(v for z,u,f,n,x,v in options)
    if m>20:raise ValueError("direct enumeration cap")
    out=set()
    for bits in product((0,1),repeat=m):
        idx=0;main=did=F(0)
        for z,u,f,n,x,v in options:
            q=F(x+sum(bits[idx:idx+v]),n);idx+=v
            main+=F((1 if z else -1)*(1 if f=="adverse" else -1),2)*q
            did+=(1 if z==u else -1)*(1 if f=="adverse" else -1)*q
        out.add((main,did))
    return out
def build():
    source=read("v36_c_live_2026-12-22.json");annot=read("v36_c_live_annotations_2026-12-22.json")
    descriptive=read("v36_c_live_descriptive_2026-12-22.json")["result"]
    import json
    if json.loads(json.dumps(analyze(join(source,annot)),default=str))!=descriptive:raise ValueError("historical replay")
    rows=[]
    for model,rs in sorted(descriptive["models"].items()):
        for mode,r in sorted(rs.items()):
            v=attainable(r["cells"])
            if v["main_range"]!=r["delta_main"] or v["did_range"]!=r["delta_did_difference"]:raise ValueError("marginal mismatch")
            if {tuple(map(F,x)) for x in v["attainable_pairs"]}!=direct_enumeration(r["cells"]):raise ValueError("direct enumeration mismatch")
            rows.append(dict(model=model,mode=mode,**v))
    return dict(schema="methodology_c_joint_completion_dev12",pinned_sources=PINS,rows=rows,
        scope="descriptive exact joint set under unconstrained binary completion; no probabilistic independence",
        logical_cross_slot_constraints_not_modelled=True,model_training=False,scientific_acceptance=False,independence_claimed=False,new_model_calls=0)
if __name__=="__main__":
    import json
    d=build()
    with (BASE/"evidence/v36_c_joint_completion_dev12_2026-12-23.json").open("x",encoding="utf-8",newline="\n") as f:json.dump(d,f,indent=2,allow_nan=False);f.write("\n")
    for r in d["rows"]:print(r["model"],r["mode"],r["unknown_slots"],r["joint_points"],r["cartesian_marginal_points"],r["impossible_cartesian_points"],r["first_impossible_pair"],r["joint_signs"],r["independently_available_sign_pairs"])