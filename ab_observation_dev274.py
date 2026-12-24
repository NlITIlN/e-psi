"""Dev274: replay local split-run evidence and score only fixed B/A contrast keys."""
from pathlib import Path
import json,hashlib
from fractions import Fraction
import ab_local_dev273_plan as p
import run_ab_local_dev273_windows as run
import b_exact_oracle_dev270 as b
import a_source_fidelity_dev272 as a
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
OUT=ROOT/"dev273-ab-4b-run"
RECEIPT=BASE/"evidence/v37_dev274_ab_4b_observation_score.json"
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def get(n):return json.loads((OUT/n).read_bytes())
def build():
    plan=p.load(run.PIN)
    actual=get("report.json");meta=get("metadata.json")
    req(actual["plan_sha256"]==meta["plan_sha256"]==run.PIN,"plan identity")
    req(actual["runner_sha256"]==meta["runner_sha256"]==sha(Path(run.__file__)),"runner identity")
    req(actual["model_sha256"]==plan["model"]["sha256"] and actual["runtime_sha256"]==plan["runtime"]["sha256"],"model/runtime identity")
    req(actual["server_exited"],"server not confirmed exited")
    req(not any(actual[k] for k in ("scientific_actual_n","human_gold","scientific_admission","model_training","external_source_dispatch")),"scope")
    req(meta["runtime_dependency_count"]==55 and meta["runtime_dependency_manifest_sha256"]==run.RUNTIME_MANIFEST_SHA,"dependency attestation")
    props_path=OUT/"props_projection.json"
    if actual["dispatched"]:
        z=get("props_projection.json");req(z["model_alias"]==plan["model"]["alias"] and z["template_sha256"]==plan["runtime"]["template_sha256"] and z["context"]==2048 and z["total_slots"]==1,"props mismatch")
    planned=plan["rows"];ids=[r["dispatch_id"] for r in planned]
    req(actual["dispatched"]==ids[:len(actual["dispatched"])],"dispatch order")
    req(actual["unobserved"]==ids[len(actual["dispatched"]):],"unobserved order")
    req([r["dispatch_id"] for r in actual["rows"]]==actual["dispatched"],"observed rows")
    _,bkeys=b.load_cases();bkeys={r["id"]:r for r in bkeys}
    akeys={r["id"]:r["author_flags"] for r in a.get("evidence/v37_dev272_a_source_fidelity_author_keys.json")["keys"]}
    observed={r["dispatch_id"]:r for r in actual["rows"]};out=[]
    for row in planned:
        i=row["dispatch_id"];z=observed.get(i)
        if z is None:
            out.append(dict(dispatch_id=i,id=row["id"],mode=row["mode"],status="not_dispatched",http_received=False,raw_text=None,technical_valid=None,semantic_exact=None,xo_agreement=None,full_agreement=None,flag_agreement=None))
            continue
        req(z["mode"]==row["mode"] and z["id"]==row["id"] and z["prompt_sha256"]==row["prompt_sha256"],"dispatch identity "+i)
        req(get(i+"-dispatch.json")=={k:row[k] for k in ("id","mode","dispatch_id","prompt_sha256")},"dispatch file drift "+i)
        req(get(i+"-result.json")==z,"result file drift "+i)
        hf=OUT/(i+"-http.json");hh=sha(hf) if hf.is_file() else None
        if hf.is_file():
            try:parsed=run.classify_http(hf.read_bytes())
            except Exception:
                req(z["status"]=="transport_error","unparsed HTTP")
            else:
                req(all(z.get(k)==v for k,v in parsed.items()),"HTTP result differs "+i)
        elif z["status"]=="ok":raise ValueError("missing HTTP body "+i)
        valid=z["status"]=="ok" and type(z["raw_text"]) is str and bool(z["raw_text"].strip())
        score=dict(technical_valid=False,semantic_exact=None,xo_agreement=None,full_agreement=None,flag_agreement=None,score_reason="runtime_not_ok")
        if valid and row["mode"]=="B_exact":
            key=bkeys[row["id"]];ev=b.evaluate(z["raw_text"],key["response_kind"],tuple(Fraction(v) for v in key["author_expected"]))
            score.update(technical_valid=ev["technical_valid"],semantic_exact=ev["semantic_exact"],score_reason=ev["reason"],observed_exact=ev["observed"],expected_exact=key["author_expected"])
        elif valid and row["mode"]=="A_annotation":
            ev=a.compare(z["raw_text"],akeys[row["id"]]);score.update(technical_valid=ev["technical_valid"],xo_agreement=ev["xo_agreement"],full_agreement=ev["full_agreement"],flag_agreement=ev["flag_agreement"],score_reason=ev["reason"],observed_flags=ev["observed"],author_flags=akeys[row["id"]])
        elif valid and row["mode"]=="A_generation":
            score.update(technical_valid=True,score_reason="qualitative_review_pending")
        out.append(dict(dispatch_id=i,id=row["id"],mode=row["mode"],status=z["status"],http_received=hf.is_file(),http_sha256=hh,raw_text=z["raw_text"],finish_reason=z.get("finish_reason"),seconds=z["seconds"],reasoning_present=z.get("reasoning_present"),usage=z.get("usage"),timings=z.get("timings"),**score))
    counts={}
    for mode,n in plan["planned_by_mode"].items():
        rr=[r for r in out if r["mode"]==mode];vv=[r for r in rr if r["technical_valid"] is True]
        counts[mode]=dict(planned=n,dispatched=sum(r["status"]!="not_dispatched" for r in rr),http_received=sum(r["http_received"] for r in rr),nonempty_model_text=sum(type(r["raw_text"]) is str and bool(r["raw_text"].strip()) for r in rr),technical_valid=len(vv),semantic_known=sum(type(r.get("semantic_exact")) is bool for r in rr),semantic_exact=sum(r.get("semantic_exact") is True for r in rr),author_xo_known=sum(type(r.get("xo_agreement")) is bool for r in rr),author_xo_agree=sum(r.get("xo_agreement") is True for r in rr),author_full_agree=sum(r.get("full_agreement") is True for r in rr))
        if mode=="A_annotation":counts[mode]["per_flag_agreement"]={k:sum(r["flag_agreement"][k] for r in vv) for k in a.FLAGS}
        if mode=="A_generation":counts[mode]["qualitative_review_pending"]=len(vv)
    observed_cache=[]
    for r in out:
        if isinstance(r.get("timings"),dict):
            c=r["timings"].get("cache_n")
            if c is not None:observed_cache.append({"dispatch_id":r["dispatch_id"],"cache_n":c})
    return dict(schema="v37_dev274_ab_4b_observation_score",partition="method-development/evaluation",scope="Local 4B development diagnostics: B exact means fixed key agreement, A annotation means agreement with authored criteria not human gold; A generation qualitative review separate. No aggregate across modes and no scientific generalization.",plan_sha256=run.PIN,runner_sha256=actual["runner_sha256"],observation_report_sha256=sha(OUT/"report.json"),metadata_sha256=sha(OUT/"metadata.json"),props_projection_sha256=sha(props_path) if props_path.is_file() else None,score_script_sha256=sha(Path(__file__)),stop_reason=actual["stop_reason"],server_exited=actual["server_exited"],run_seconds=actual["seconds"],resource={k:actual[k] for k in ("resource_samples","min_host_bytes","min_gpu_free_mib","max_gpu_temperature_c")},counts=counts,observed_cache=observed_cache,rows=out,actual_scientific_n=0,human_gold=False,scientific_admission=False,model_training=False,external_source_dispatch=False)
if __name__=="__main__":
    d=build();RECEIPT.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode())
    print(sha(RECEIPT),json.dumps(d["counts"],sort_keys=True),d["stop_reason"],d["run_seconds"],"cache",d["observed_cache"])
