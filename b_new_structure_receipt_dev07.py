"""Append-only structured B receipt and exact diagnostics; methodology evaluation only."""
import base64,json,sys
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
from b_runner_dev01 import BASE,MODELS,B_ARMS,CONTROL,canonical,sha,strict_json,decode,from_http
from b_new_structure_dispatch_dev07 import load,ROOTS
from b_control_gate_dev02 import assess
from b_rounding_attainment_dev03 import image,odds
from b_structured_oracle_dev04 import STEP
from b_joint_feasibility_dev05 import check_rows

PRE="4a3d748b3c5c46d270155c69ada2a2d95f4c26e3"
PLAN_RAW="d404a0f579803c9b7955dfc6366df21b2979cffe83a961b7f968289580c39b05"
PLAN_PIN="20cb6f04fa405c27841669ff165a692d80b9681867bf2f9afb06d7b622ba1c27"
ORACLE_PIN="ec2d3d57cf3dac34e09d0af1830e5f2a146d9b2067416377c48f6c4f57e72540"

def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(p): return strict_json(p.read_bytes())
def scoring_row(r,k,obs):
    status=obs["status"] if obs else "not_observed"
    v=decode(obs["text"]) if status=="ok" else None
    reason=None if status=="ok" else status
    if status=="ok":
        if v is None: reason="invalid_format"
        elif not 0<=v<=1 or v%STEP: reason="off_grid"
    valid=reason is None
    return dict(model=r["model"],root=r["root"],arm=r["arm"],dispatch_id=r["dispatch_id"],
        transport=status,value=None if v is None else str(v),parsed=v is not None,grid_valid=valid,
        logit_eligible=bool(valid and 0<v<1),oracle_match=None if not valid else v==F(k["grid"]),
        oracle_exact=k["exact"],oracle_grid=k["grid"],lr=k["lr"],reason=reason)
def summarize(rows):
    by=defaultdict(dict)
    for r in rows:
        key=(r["model"],r["root"])
        require(r["arm"] not in by[key],"duplicate arm")
        by[key][r["arm"]]=r
    blocks=[]
    for (model,root),rs in sorted(by.items()):
        require(set(rs)==set(B_ARMS),"incomplete planned roster")
        p=F(rs["C1"]["oracle_exact"]);po=odds(p)
        good={a:F(r["value"]) for a,r in rs.items() if r["logit_eligible"]}
        controls={a:rs[a]["value"] for a in CONTROL}
        gate=assess(p,controls)
        full=set(CONTROL)<=good.keys()
        neg=dict.fromkeys(CONTROL,-F(1,3));pos=dict.fromkeys(CONTROL,F(1,3))
        lr={a:F(rs[a]["lr"]) for a in B_ARMS}
        contrasts={}
        def add(name,w,t):contrasts[name]=image(good,w,t)
        if full:add("dC",pos,[(po,1)])
        for a in B_ARMS[:6]:
            if a not in good:continue
            add("r0:"+a,{a:1},[(po,1),(lr[a],1)])
            if full:add("rC:"+a,{a:1,**neg},[(lr[a],1)])
        for lab in ("T","F","W"):
            a,z=lab+"+",lab+"-"
            if not {a,z}<=good.keys():continue
            both=[(lr[a],F(1,2)),(lr[z],F(1,2))]
            add("g:"+lab,{a:F(1,2),z:-F(1,2)},[(lr[a],F(1,2)),(lr[z],-F(1,2))])
            add("b0:"+lab,{a:F(1,2),z:F(1,2)},[(po,1),*both])
            if full:add("bC:"+lab,{a:F(1,2),z:F(1,2),**neg},both)
        for a in B_ARMS[:6]:
            if full and a in good:
                # rC = r0 - dC, all with scale 3 or 1. Compare exact exponentiated residuals.
                d=contrasts["dC"];x=contrasts["r0:"+a];y=contrasts["rC:"+a]
                residual=lambda z:F(z["exp_scaled_point"])/F(z["exp_scaled_target"])
                require(residual(y)==residual(x)**3/residual(d),"exact point residual identity")
        for lab in ("T","F","W"):
            if full and "b0:"+lab in contrasts:
                d=contrasts["dC"];x=contrasts["b0:"+lab];y=contrasts["bC:"+lab]
                residual=lambda z:F(z["exp_scaled_point"])/F(z["exp_scaled_target"])
                require(residual(y)==residual(x)**3/residual(d)**2,"exact paired residual identity")
        counts=dict(planned=len(rs),observed=sum(r["transport"]!="not_observed" for r in rs.values()),
                    parsed=sum(r["parsed"] for r in rs.values()),grid_valid=sum(r["grid_valid"] for r in rs.values()),
                    logit_eligible=sum(r["logit_eligible"] for r in rs.values()),oracle_match=sum(r["oracle_match"] is True for r in rs.values()))
        blocks.append(dict(model=model,root=root,counts=counts,control=gate,contrasts=contrasts,joint_feasibility=check_rows(rs,p,lr["T+"],lr["T-"]),
                           combined_control_and_gT=gate["control_logit_gate_pass"] and contrasts.get("g:T",{}).get("exact_contains_target",False)))
    return blocks

def export(root):
    plan,keys,m=load()
    require(sha(canonical(plan))==PLAN_PIN and sha(canonical(keys))==ORACLE_PIN,"prereg pins")
    kmap={r["dispatch_id"]:r for r in keys};obs={};runs=[]
    baseline={x["metadata"]["model"]:x["metadata"] for x in read(BASE/"evidence/v36_b_grammar_2026-12-22.json")["runs"]}
    ids={r["dispatch_id"] for r in plan}
    for model in MODELS:
        dirs=list(root.glob("probe-bnewstructure-"+model+"-*"))
        require(len(dirs)==1,"one run directory per model required");p=dirs[0]
        meta=read(p/"metadata.json");actual=read(p/"plan.json");report=read(p/"report.json")
        expected=[dict(label=r["root"]+":"+r["arm"],dispatch_id=r["dispatch_id"],payload=r["payload"]) for r in plan if r["model"]==model]
        require(actual==expected and meta["model"]==model and meta["planned"]==18 and meta["fixture_sha256"]==PLAN_RAW,"dispatch differs from prereg")
        meta["command"]=[a.replace(str(root),"<workspace>") for a in meta["command"]]
        for field in ("model_sha256","runtime","grammar","command"):
            require(meta[field]==baseline[model][field],"runtime changed: "+field)
        observed=report["rows"]
        require(report["planned"]==18 and report["observed"]==len(observed)<=18,"report count")
        require(report["not_observed"]==[x["label"] for x in expected[len(observed):]],"missing rows")
        require(bool(report["technical_stop"])==bool(observed and observed[-1]["details"]["technical_flags"]),"stop mismatch")
        captured=[]
        for q,o in zip(expected,observed):
            ident=q["dispatch_id"]
            require(o["dispatch_id"]==ident and o["label"]==q["label"] and ident not in obs and ident in ids,"observation identity mismatch")
            require(o==read(p/(ident+"-result.json")),"per-row result mismatch")
            rawpath=p/(ident+"-http.json")
            raw=rawpath.read_bytes() if rawpath.exists() else None
            if raw is not None:
                parsed=from_http(dict(case_id=ident,payload=q["payload"]),raw)
                require(parsed["text"]==o["raw_text"],"raw answer mismatch")
                if o["details"]["technical_flags"]:
                    parsed.update(status="technical_error",reason="runner_flags:"+",".join(o["details"]["technical_flags"]))
            else:
                require(o["status"]!="ok","successful call missing HTTP response")
                parsed=dict(case_id=ident,status="technical_error",text=o["raw_text"],reason="transport:"+o["status"])
            obs[ident]=parsed
            errpath=p/(ident+"-http-error.bin")
            err=errpath.read_bytes() if errpath.exists() else None
            captured.append(dict(dispatch_id=ident,request=q["payload"],observation=o,http_error=None if err is None else dict(base64=base64.b64encode(err).decode(),sha256=sha(err)),raw_http=None if raw is None else dict(base64=base64.b64encode(raw).decode(),sha256=sha(raw)),parsed=parsed))
        props=read(p/"server_props.json") if (p/"server_props.json").exists() else None
        if props is not None:
            require(props["model_alias"]==MODELS[model] and props["total_slots"]==1 and props["default_generation_settings"]["n_ctx"]==2048,"server properties mismatch")
        runs.append(dict(directory=p.name,metadata=meta,server_props=props,server_log_sha256=sha((p/"server.log").read_bytes()),
                         technical_stop=report["technical_stop"],rows=captured))
    ledger=[scoring_row(r,kmap[r["dispatch_id"]],obs.get(r["dispatch_id"])) for r in plan]
    blocks=summarize(ledger)
    totals={key:sum(b["counts"][key] for b in blocks) for key in blocks[0]["counts"]}
    return dict(schema="methodology_b_new_structure_dev07_receipt_v1",scope="method-development/evaluation partition only; no AI model training",
                preregistered_commit=PRE,plan_sha256=PLAN_PIN,oracle_sha256=ORACLE_PIN,model_training=False,
                scientific_acceptance=False,independent_samples=False,totals=totals,counts_by_reason=dict(Counter(r["reason"] or "grid_valid" for r in ledger)),
                runs=runs,ledger=ledger,blocks=blocks)
if __name__=="__main__":
    d=export(Path(sys.argv[1]).resolve());print(d["totals"])
    for b in d["blocks"]:
        print(b["model"],b["root"],b["counts"],"control",b["control"]["control_logit_gate_pass"],"gT",b["contrasts"].get("g:T",{}).get("exact_contains_target"))
    dst=BASE/"evidence/v36_b_new_structure_dev07_receipt_2026-12-23.json"
    with dst.open("x",encoding="utf8") as f:json.dump(d,f,ensure_ascii=True,indent=2,allow_nan=False);f.write("\n")
