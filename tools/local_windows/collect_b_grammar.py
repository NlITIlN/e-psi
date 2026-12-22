"""Collect terminal B technical runs without replacing missing/strictly invalid outcomes."""
import argparse, base64, hashlib, json, sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from bc_candidate_reference import b_oracle,strict_b_output,B_ARMS

def read(p): return json.loads(p.read_bytes())
def sha(b): return hashlib.sha256(b).hexdigest()
def frac(p): return str(p) if p is not None else None

def collect(root,run_name,manual):
    p=(root/run_name).resolve()
    if p.parent!=root.resolve() or not p.name.startswith("probe-bgrammar-"):
        raise ValueError("unexpected run directory")
    meta=read(p/"metadata.json")
    meta["command"]=[s.replace(str(root),"<workspace>") for s in meta["command"]]
    report=read(p/"report.json"); plan=read(p/"plan.json")
    assert len(plan)==report["planned"]==9 and tuple(r["label"] for r in plan)==B_ARMS
    planned={r["dispatch_id"]:r for r in plan}
    observed={r["dispatch_id"]:r for r in report["rows"]}
    assert len(observed)==report["observed"] and set(observed)<=set(planned)
    assert report["not_observed"]==[r["label"] for r in plan if r["dispatch_id"] not in observed]
    rows=[]
    for req in plan:
        ident=req["dispatch_id"]; label=req["label"]
        exact,grid,lr=b_oracle(req["payload"]["messages"][0]["content"])
        row=dict(label=label,dispatch_id=ident,request=req["payload"],
                 oracle=dict(exact=frac(exact),grid=frac(grid),lr=frac(lr)),status="not_observed")
        obs=observed.get(ident)
        if obs is None:
            rows.append(row);continue
        row.update(observation=obs,status=obs["status"])
        for suffix in ("-http.json","-http-error.bin"):
            path=p/(ident+suffix)
            if path.exists():
                raw=path.read_bytes()
                if suffix=="-http.json":
                    assert json.loads(raw)["choices"][0]["message"]["content"]==obs["raw_text"]
                row["http"]=dict(filename=path.name,base64=base64.b64encode(raw).decode("ascii"),sha256=sha(raw))
        body=obs.get("details",{}).get("view",{}).get("answer_body")
        qualified=(obs["status"]=="ok" and obs["details"]["technical_flags"]==[] and isinstance(body,str))
        parsed=strict_b_output(body) if qualified else None
        row["strict"]=dict(valid=parsed is not None,value=frac(parsed),
            grid_valid=None if parsed is None else parsed%F(1,20)==0,
            correct=None if parsed is None else parsed==grid)
        man=manual.get(label)
        if man is not None:
            assert qualified and man["final_span"] in body and man["final_span"].strip()
            v=F(man["value"])
            assert 0<=v<=1
            row["manual_descriptive"]=dict(**man,grid_valid=v%F(1,20)==0,
                                            correct_nearest_grid=v==grid)
        rows.append(row)
    if set(manual)-{r["label"] for r in rows if "manual_descriptive" in r}:
        raise ValueError("manual entry not tied to observed terminal answer")
    props=p/"server_props.json"
    return dict(directory=p.name,metadata=meta,server_props=read(props) if props.exists() else None,
                server_log_sha256=sha((p/"server.log").read_bytes()),
                report_summary={k:v for k,v in report.items() if k!="rows"},
                rows=rows)

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--root",type=Path,required=True)
    a.add_argument("--run",action="append",required=True)
    a.add_argument("--manual",type=Path,required=True)
    a.add_argument("--out",type=Path,required=True)
    args=a.parse_args()
    man=read(args.manual)
    runs=[collect(args.root,n,man.get(n,{})) for n in args.run]
    if set(man)-set(args.run):raise ValueError("manual run not known")
    obj=dict(scope="technical_train_only",predeclared_commit="58191a250d059eb3b20dc988ca668c5c6c615465",
             runs=runs,acceptance_claimed=False,human_ground_truth=False,
             notes="One fictional family. Strict parser and descriptive final values are separate. Grammar-conditional results only; baseline controls drift and scientific gate remains closed. No Holdout or training.")
    with args.out.open("xb") as f: f.write((json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode())
    print(args.out,sha(args.out.read_bytes()))
if __name__=="__main__":main()

