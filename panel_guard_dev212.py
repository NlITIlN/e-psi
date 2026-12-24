"""Prospective synthetic panel input guard for section 6.5; no empirical admission."""
from fractions import Fraction as F
from static_adapter_dev207 import sha,frac,need
from panel_identification_dev24 import panel,panel_interval

def bounded(x):
    v=frac(x);need(0<=v<=1,"unit interval");return v

def validate_plan(p,pin):
    need(sha(p)==pin,"frozen plan digest")
    need(set(p)=={"schema","axes","coverage_target","practical_epsilon","max_width"} and p["schema"]=="dev212_fictional_panel_v1","plan schema")
    ax=p["axes"]
    need(type(ax) is dict and 1<=len(ax)<=8 and all(type(k) is str and k.startswith("fictional-") and v in ("as_is","reverse") for k,v in ax.items()),"frozen orientation roster")
    target=bounded(p["coverage_target"]);eps=bounded(p["practical_epsilon"]);width=bounded(p["max_width"])
    need(target>0 and eps>0 and width>0,"positive design limits")
    return ax,target,eps,width

def translate(x,d):
    return x if d=="as_is" else 1-x

def box_values(ax,raw):
    need(type(raw) is dict and set(raw)==set(ax),"exact axis roster")
    result={}
    for a,d in ax.items():
        v=raw[a]
        if v is None:result[a]=None;continue
        need(type(v) is list and len(v)==2,"interval pair")
        lo,hi=map(bounded,v);need(lo<=hi,"reversed interval")
        result[a]=(lo,hi) if d=="as_is" else (1-hi,1-lo)
    return result

def finite_coverage(p,pin,law,law_pin):
    """Exact coverage for one fixed fictional truth and complete finite law only."""
    ax,target,_,_=validate_plan(p,pin)
    need(sha(law)==law_pin,"frozen law digest")
    need(set(law)=={"schema","plan_sha256","truth_raw","outcomes"} and law["schema"]=="dev212_fictional_finite_law_v1" and law["plan_sha256"]==pin,"law binding")
    need(set(law["truth_raw"])==set(ax),"truth roster")
    truth={a:translate(bounded(law["truth_raw"][a]),d) for a,d in ax.items()}
    rows=law["outcomes"];need(type(rows) is list and 1<=len(rows)<=128,"finite outcome roster")
    total=joint=F(0);marginal={a:F(0) for a in ax};seen={}
    for row in rows:
        need(set(row)=={"id","mass","intervals_raw"} and type(row["id"]) is str and row["id"].startswith("fictional-") and row["id"] not in seen,"outcome ID")
        mass=bounded(row["mass"]);need(mass>0,"positive outcome mass");total+=mass
        boxes=box_values(ax,row["intervals_raw"])
        # Unavailable interval covers nothing, not automatically the whole range.
        hits={a:boxes[a] is not None and boxes[a][0]<=truth[a]<=boxes[a][1] for a in ax}
        for a,h in hits.items():marginal[a]+=mass*int(h)
        joint+=mass*int(all(hits.values()))
        seen[row["id"]]=row["intervals_raw"]
    need(total==1,"normalized law")
    return dict(joint_coverage=joint,marginal_coverage=marginal,meets_fictional_target=joint>=target,observed_intervals_by_id=seen,coverage_scope="fixed_fictional_truth_and_finite_law_only")

def evaluate(p,pin,points_raw,intervals_raw,law=None,law_pin=None,outcome_id=None):
    ax,target,eps,width_limit=validate_plan(p,pin)
    need(type(points_raw) is dict and set(points_raw)==set(ax),"exact point roster")
    pts={a:None if points_raw[a] is None else translate(bounded(points_raw[a]),d) for a,d in ax.items()}
    boxes=box_values(ax,intervals_raw)
    value=panel(list(pts.values()))
    interval=panel_interval(list(boxes.values())) if all(b is not None for b in boxes.values()) else None
    width=None if interval is None else interval[1]-interval[0]
    relation=None
    if interval is not None:
        dlo,dhi=1-interval[1],1-interval[0]
        relation="above" if dlo>eps else "at_or_below" if dhi<=eps else "straddles"
    evidence=None
    if law is not None:
        need(type(law_pin) is str and type(outcome_id) is str,"coverage evidence binding")
        evidence=finite_coverage(p,pin,law,law_pin)
        need(outcome_id in evidence["observed_intervals_by_id"] and evidence["observed_intervals_by_id"][outcome_id]==intervals_raw,"outcome/interval mismatch")
        evidence={k:v for k,v in evidence.items() if k!="observed_intervals_by_id"}
    else:need(law_pin is None and outcome_id is None,"orphan evidence references")
    # These are descriptive precision and threshold diagnostics, never an empirical release gate.
    conditional_precision=(width<=width_limit) if width is not None else None
    synthetic_joint_demonstration=(evidence is not None and evidence["meets_fictional_target"] and value is not None and interval is not None)
    return dict(plan_sha256=pin,orientation=ax,oriented_points=pts,oriented_intervals=boxes,point=value,conditional_box_interval=interval,width=width,practical_distinguishability_relation=relation,conditional_width_within_limit=conditional_precision,fictional_coverage=evidence,synthetic_joint_demonstration=synthetic_joint_demonstration,empirical_reliability=None,scientific_admission=False,historical_ids_closed=0)

def fixtures():
    p=dict(schema="dev212_fictional_panel_v1",axes={"fictional-a":"as_is","fictional-b":"reverse"},coverage_target="19/20",practical_epsilon="1/5",max_width="1/5")
    good={"fictional-a":["3/5","4/5"],"fictional-b":["1/10","3/10"]}
    bad={"fictional-a":["0","1/2"],"fictional-b":["1/2","1"]}
    rows=[]
    for i,am in enumerate((F(19,20),F(1,20))):
        for j,bm in enumerate((F(19,20),F(1,20))):
            rows.append(dict(id=f"fictional-{i}{j}",mass=str(am*bm),intervals_raw={"fictional-a":(good if i==0 else bad)["fictional-a"],"fictional-b":(good if j==0 else bad)["fictional-b"]}))
    law=dict(schema="dev212_fictional_finite_law_v1",plan_sha256=sha(p),truth_raw={"fictional-a":"7/10","fictional-b":"1/5"},outcomes=rows)
    corr=dict(law,outcomes=[dict(rows[0],mass="19/20"),dict(rows[-1],mass="1/20")])
    points={"fictional-a":"7/10","fictional-b":"1/5"}
    return p,points,good,law,corr
