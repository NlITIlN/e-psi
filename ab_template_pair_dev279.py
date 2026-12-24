"""Dev279: prospective offline paired assessment for Dev276. Does not launch a model."""
import hashlib,json
from pathlib import Path
from fractions import Fraction
import ab_template_dev276_plan as planmod
import run_ab_template_dev276_windows as runner
import b_exact_oracle_dev270 as b
import a_source_fidelity_dev272 as a
from ab_empty_envelope_dev275 import separate
BASE=Path(__file__).resolve().parent
BASELINE=BASE/"evidence/v37_dev279_pair_baseline.json"
OUTPUT=BASE/"evidence/v37_dev279_template_pair_receipt.json"
OLD_STRICT=BASE/"evidence/v37_dev274_ab_4b_observation_score.json"
OLD_BODY=BASE/"evidence/v37_dev275_empty_envelope_diagnostic.json"
OLD_STRICT_PIN="a9ee374f912aff31c542af8d9c82be2698550af2f158ed9220bf0211e1d204da"
OLD_BODY_PIN="0263ef0b31e60d187c1a273f0b385871a890982876d86756540263c020ae5adb"
ROOT=BASE.parent
def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p): return json.loads(p.read_bytes())
def dump(p,x):
    with p.open("xb") as f: f.write((json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+"\n").encode())
def keys():
    _,bs=b.load_cases()
    aa=a.get("evidence/v37_dev272_a_source_fidelity_author_keys.json")["keys"]
    return {r["id"]:r for r in bs},{r["id"]:r["author_flags"] for r in aa}
def score(row,status,raw,k):
    mode,id=row["mode"],row["id"]
    require(mode in ("B_exact","A_annotation"),"mode")
    def one(text):
        if mode=="B_exact":
            v=k[0][id]
            e=b.evaluate(text,v["response_kind"],tuple(Fraction(n) for n in v["author_expected"]))
            return dict(valid=e["technical_valid"],exact=e["semantic_exact"],xo=None,full=None,observed=e["observed"])
        e=a.compare(text,k[1][id])
        return dict(valid=e["technical_valid"],exact=None,xo=e["xo_agreement"],full=e["full_agreement"],observed=e["observed"])
    unknown=dict(valid=None,exact=None,xo=None,full=None,observed=None)
    if status=="not_dispatched": return dict(strict=unknown,body=unknown,envelope=False,comparable=None,origin=None)
    if status!="ok" or type(raw) is not str or not raw.strip():
        return dict(strict={**unknown,"valid":False},body=unknown,envelope=False,comparable=None,origin=None)
    s=one(raw)
    body=separate(raw)
    d=one(body) if body is not None else unknown
    origin="strict" if s["valid"] else "exact_empty_prefix_diagnostic" if d["valid"] else None
    return dict(strict=s,body=d,envelope=body is not None,comparable=s if origin=="strict" else d if origin else None,origin=origin)
def comparison(old,new):
    s,t=old["strict"]["valid"],new["strict"]["valid"]
    strict_transition="unknown" if t is None else "valid_to_valid" if s and t else "invalid_to_valid" if t else "valid_to_invalid" if s else "invalid_to_invalid"
    u,v=old["comparable"],new["comparable"]
    return dict(strict_transition=strict_transition,
                semantic_comparable=u is not None and v is not None,
                diagnostic_values_same=None if u is None or v is None else u["observed"]==v["observed"],
                old_origin=old["origin"],new_origin=new["origin"],
                old_envelope=old["envelope"],new_envelope=new["envelope"])
def baseline():
    require(sha(OLD_STRICT)==OLD_STRICT_PIN and sha(OLD_BODY)==OLD_BODY_PIN,"historical receipt drift")
    p=planmod.load(runner.PIN);old=load(OLD_STRICT);diag=load(OLD_BODY)
    old_by_id={r["dispatch_id"]:r for r in old["rows"]}; dg={r["id"]:r for r in diag["rows"]};k=keys();out=[]
    for row in p["rows"]:
        z=old_by_id[row["prior_dispatch_id"]];d=dg[row["id"]]
        require(z["id"]==row["id"] and z["mode"]==row["mode"] and z["status"]=="ok","historical pair identity")
        s=score(row,z["status"],z["raw_text"],k)
        require(s["strict"]["valid"]==z["technical_valid"]==False and s["envelope"]==d["exact_empty_prefix"] and s["body"]["valid"]==d["body_technical_valid"]==True,"historical score replay")
        require(s["body"]["exact"]==d["body_semantic_exact"] and s["body"]["xo"]==d["body_author_xo_agreement"] and s["body"]["full"]==d["body_author_full_agreement"],"historical semantics replay")
        out.append(dict(id=row["id"],mode=row["mode"],dispatch_id=row["dispatch_id"],prior_dispatch_id=row["prior_dispatch_id"],old_raw_sha256=hashlib.sha256(z["raw_text"].encode()).hexdigest(),prior=s))
    require(len(out)==8,"pair count")
    return dict(schema="v37_dev279_template_pair_baseline",partition="method-development/evaluation",scope="Precommitted comparison, no live calls; strict and auxiliary diagnostic outcomes separate; not independent scientific observations.",plan_sha256=runner.PIN,old_strict_sha256=OLD_STRICT_PIN,old_diagnostic_sha256=OLD_BODY_PIN,pairs=out,actual_scientific_n=0,human_gold=False,scientific_admission=False,model_training=False)
def actual():
    b0=baseline()
    require(load(BASELINE)==b0,"baseline drift")
    p=planmod.load(runner.PIN);root=ROOT/p["run_directory"];m=load(root/"metadata.json");r=load(root/"report.json")
    require(r["plan_sha256"]==m["plan_sha256"]==runner.PIN and r["runner_sha256"]==m["runner_sha256"]==sha(Path(runner.__file__)),"run identity")
    require(m["command"]==[str(ROOT/p["runtime"]["relative_executable"]),"-m",str(ROOT/p["model"]["file"])]+p["args"],"command drift")
    require(r["model_sha256"]==p["model"]["sha256"] and r["runtime_sha256"]==p["runtime"]["sha256"],"artifact drift")
    require(m["runtime_dependency_manifest_sha256"]==runner.RUNTIME_MANIFEST_SHA and m["runtime_dependency_count"]==55,"runtime dependencies")
    require(r["server_exited"] is True and not any(r[k] for k in ("scientific_actual_n","human_gold","scientific_admission","model_training","external_source_dispatch")),"scope/server")
    ids=[x["dispatch_id"] for x in p["rows"]];ds=r["dispatched"]
    require(ds==ids[:len(ds)] and r["unobserved"]==ids[len(ds):] and [x["dispatch_id"] for x in r["rows"]]==ds,"dispatch order")
    if ds:
        props=load(root/"props_projection.json")
        require(props["model_alias"]==p["model"]["alias"] and props["template_sha256"]==p["runtime"]["template_sha256"] and props["context"]==2048 and props["total_slots"]==1,"props")
    k=keys();obs={x["dispatch_id"]:x for x in r["rows"]};pairs=[]
    for row,old in zip(p["rows"],b0["pairs"]):
        id=row["dispatch_id"];z=obs.get(id)
        raw=None;hs=None;status="not_dispatched"
        if z is not None:
            identity={x:row[x] for x in ("id","mode","dispatch_id","prompt_sha256")}
            require(all(z[x]==v for x,v in identity.items()) and load(root/(id+"-dispatch.json"))==identity and load(root/(id+"-result.json"))==z,"dispatch/result mismatch")
            hf=root/(id+"-http.json")
            if hf.is_file():
                hs=sha(hf)
                try: parsed=runner.classify_http(hf.read_bytes())
                except Exception: require(z["status"]=="transport_error","unparsed HTTP")
                else: require(all(z.get(x)==v for x,v in parsed.items()),"HTTP mismatch")
            else: require(z["status"]!="ok","missing HTTP")
            raw=z["raw_text"];status=z["status"]
        new=score(row,status,raw,k)
        pairs.append(dict(**old,new_status=status,http_sha256=hs,new_raw_sha256=hashlib.sha256(raw.encode()).hexdigest() if type(raw) is str else None,new=new,comparison=comparison(old["prior"],new)))
    summaries={}
    for mode in ("B_exact","A_annotation"):
        rows=[x for x in pairs if x["mode"]==mode]
        summaries[mode]=dict(planned=len(rows),dispatched=sum(x["new_status"]!="not_dispatched" for x in rows),strict_valid=sum(x["new"]["strict"]["valid"] is True for x in rows),strict_invalid=sum(x["new"]["strict"]["valid"] is False for x in rows),strict_unknown=sum(x["new"]["strict"]["valid"] is None for x in rows),exact_empty_diagnostic_valid=sum(x["new"]["body"]["valid"] is True for x in rows),semantic_comparable=sum(x["comparison"]["semantic_comparable"] for x in rows),normalized_values_same=sum(x["comparison"]["diagnostic_values_same"] is True for x in rows))
    return dict(schema="v37_dev279_template_pair_receipt",partition="method-development/evaluation",baseline_sha256=sha(BASELINE),actual_report_sha256=sha(root/"report.json"),stop_reason=r["stop_reason"],pairs=pairs,summaries=summaries,actual_scientific_n=0,human_gold=False,scientific_admission=False,model_training=False)
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--baseline",action="store_true")
    args=parser.parse_args()
    target=BASELINE if args.baseline else OUTPUT
    obj=baseline() if args.baseline else actual()
    dump(target,obj)
    print(sha(target),len(obj["pairs"]))
