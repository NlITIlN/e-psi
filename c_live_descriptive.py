"""Descriptive C loss bounds after frozen blind receipts; no scientific inference."""
import json
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
ROOT=Path(__file__).parent
SLOTS=("F6","F3","F8","F1")
POLARITIES=("adverse","neutral")
CELLS=((0,0),(0,1),(1,0),(1,1))
def join(source,receipt):
    lookup={}
    for run in source["runs"]:
        plan={x["plan"]["dispatch_id"]:x["plan"]["private"] for x in run["rows"]}
        private=run["private_join"]["private_map"]
        for x in run["blind_rows"]:
            identifier=private[x["blind_id"]]
            lookup[(run["directory"],x["blind_id"])]=dict(model=run["metadata"]["model"],dispatch=identifier,
                **{k:plan[identifier][k] for k in ("z","u","family","fact_types")})
    output={}
    if set(receipt["providers"])!=set(source["private_provider_dispatch_manifest"]):raise ValueError("provider mismatch")
    for provider,p in receipt["providers"].items():
        manifest=source["private_provider_dispatch_manifest"][provider]
        if len(p["rows"])!=len(manifest) or set(manifest)!={x["blind_id"] for x in p["rows"]}:raise ValueError("ID mismatch")
        for r in p["rows"]:
            m=manifest[r["blind_id"]]; key=(m["run"],m["scorer_id"])
            base=lookup[key]
            if set(r["slots"])!=set(base["fact_types"]) or set(r["slots"])!=set(SLOTS):raise ValueError("slot mismatch")
            for slot,v in r["slots"].items():
                record=output.setdefault((base["model"],base["dispatch"],slot),dict(**base,slot=slot,polarity=base["fact_types"][slot],votes={}))
                if provider in record["votes"]:raise ValueError("duplicate vote")
                record["votes"][provider]=v
    return list(output.values())

def loss(v,qualified=False):
    if v["retained"] not in {"yes","no","unclear"}:raise ValueError("invalid state")
    if qualified:
        if v["coverage"]!="absent" and (not v["quotes"] or any(s!="exact" for s in v["quote_status"])):
            return None
    return {"yes":0,"no":1,"unclear":None}[v["retained"]]

def bounds(vals):
    if not vals:raise ValueError("empty denominator")
    n=len(vals); x=sum(v==1 for v in vals); u=sum(v is None for v in vals)
    return dict(n=n,loss=x,unknown=u,retained=n-x-u,interval=(F(x,n),F(x+u,n)))
def linear_interval(groups,weights):
    lo=F(); hi=F()
    for key,c in weights.items():
        a,b=groups[key]["interval"]
        lo+=c*(a if c>=0 else b);hi+=c*(b if c>=0 else a)
    return (lo,hi)
def analyze(records):
    providers=tuple(sorted(records[0]["votes"]))
    if any(set(r["votes"])!=set(providers) for r in records):raise ValueError("missing vote")
    modes=(*providers,"unanimous_conservative")
    report={}
    for model in sorted({r["model"] for r in records}):
        scoped=[r for r in records if r["model"]==model]
        if len(scoped)!=32:raise ValueError("unexpected planned denominator")
        bymode={}
        for mode in modes:
            grouped=defaultdict(list)
            for row in scoped:
                v=[loss(x,qualified=True) for x in row["votes"].values()]
                if mode=="unanimous_conservative":
                    val=v[0] if all(x==v[0] for x in v) else None
                else:val=loss(row["votes"][mode],qualified=True)
                grouped[(row["z"],row["u"],row["polarity"])].append(val)
            expect={(z,u,f) for z,u in CELLS for f in POLARITIES}
            if set(grouped)!=expect or any(len(v)!=4 for v in grouped.values()):raise ValueError("cell count")
            groups={k:bounds(v) for k,v in grouped.items()}
            main={(z,u,f):F((1 if z else -1)*(1 if f=="adverse" else -1),2) for z,u in CELLS for f in POLARITIES}
            did={(z,u,f):F((1 if z==u else -1)*(1 if f=="adverse" else -1)) for z,u in CELLS for f in POLARITIES}
            bymode[mode]=dict(cells={f"Z{z}U{u}_{f}":g for (z,u,f),g in groups.items()},
                              delta_main=linear_interval(groups,main),delta_did_difference=linear_interval(groups,did))
        report[model]=bymode
    disagreements=[]
    for r in records:
        v=r["votes"]
        diffs=[field for field in ("coverage","fidelity","retained") if len({x[field] for x in v.values()})!=1]
        problems=[p for p,x in v.items() if any(s!="exact" for s in x["quote_status"])]
        if diffs or problems:
            disagreements.append(dict(model=r["model"],family=r["family"],z=r["z"],u=r["u"],slot=r["slot"],polarity=r["polarity"],
                 differences=diffs,quote_problems=problems,provider_states={p:{k:x[k] for k in ("coverage","fidelity","retained")} for p,x in v.items()}))
    return dict(records=len(records),agreement={k:sum(len({v[k] for v in x["votes"].values()})==1 for x in records) for k in ("coverage","fidelity","retained")},
                disagreements=disagreements,models=report)
if __name__=="__main__":
    src=json.loads((ROOT/"evidence/v36_c_live_2026-12-22.json").read_bytes())
    rec=json.loads((ROOT/"evidence/v36_c_live_annotations_2026-12-22.json").read_bytes())
    out=dict(scope="technical_only",blind_frozen_commit="e35f912e7b5fd0d509133d8366427af45bac7026",human_ground_truth=False,acceptance_claimed=False,
             notes="Per-provider evidence-qualified retention; a non-exact primary reported quote makes that vote unknown. Conservative envelope: only unanimous qualified 0/1 becomes observed; disagreement or unknown stays unknown. No majority vote, no inferential statistics, and intervals are deterministic missing/disagreement bounds, not CIs. Equal-weight cell means; two related fictitious families, four slots per polarity per cell, no real recipient or hidden-intent claim.",
             result=analyze(join(src,rec)))
    p=ROOT/"evidence/v36_c_live_descriptive_2026-12-22.json"
    with p.open("xb") as f:f.write((json.dumps(out,default=str,indent=2)+"\n").encode())
    data=out["result"]; print(json.dumps({"agreement":data["agreement"],"disagreements":data["disagreements"],
        "models":{m:{p:{k:v[k] for k in ("delta_main","delta_did_difference")} for p,v in rs.items()} for m,rs in data["models"].items()}},default=str))

