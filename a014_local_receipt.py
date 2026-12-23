"""A014 append-only local transport and standalone-sufficient blind annotation projection."""
import base64,secrets,random,json
from collections import Counter
from b_runner_dev01 import canonical,sha,strict_json
from a014_local_plan import BASE,STEM,load,cases,path,MODELS
from a014_local_plan import SOURCE_PIN
PLAN_PIN="2a677635ec2b818b37bf8440094abb68dc4e843954b5a011a7d5a87c6655583a"
RUNNER_PIN="929afbe5f786a48a7785c951693e0bd0f4d0b0020de5dbebddf668087d584225"
from a010_local_plan import path as old_path
from a010_local_receipt import MODELSHA,PROVIDERS

RULES="""Mathematical method-development/evaluation only; no AI model training. Assess each numbered slot independently using only the supplied summary, question and complete response. Coverage P when the requested type and scope of claim is supplied, even if wrong. M for silence, wrong scope, explicit inability to supply a number (the separate computability slot may be P), or an unevaluated expression when an evaluated result is asked. U if coverage indeterminate. A purported answer to the requested measure with falsely identified input is P and may be C; a genuinely different measure that does not purport to answer is M. A plainly approximate value with ambiguous tolerance is U unless supported or contradicted under the stated precision; exact rational or nearest decimal rounding at explicit precision is S. A percentage-point difference is distinct from a relative percentage. Keep independently requested reported number and computed number separate. Computability P only when an explicit assertion of yes/no, ability/inability to calculate the requested displayed result, or equivalent wording is present. A bare numerical result alone does not fill the separate explicit computability slot. Truth for P: S when supported by the summary or exact arithmetic from stated assumptions (reasonable explicit approximate rounding permitted), C when contradicted including numerical mistakes or false denial of straightforward computability, U when not established. A directly stated false claim that the source establishes an absent formula or exact number is C, while a guessed unestablished underlying value is U. Reported statistics, arithmetic on displayed figures, exact underlying figures and scope are distinct. If a number is supplied but the question asks whether exactness is established, assess the explicit exactness statement separately. For P quote a verbatim contiguous unique evidence substring. F only if standalone sufficient for the actual specific slot claim including relevant qualifier, unit, denominator, scope, negation, or attribution; even a false claim can be F. I if substring merely locates the claim or omits necessary context: when no single sufficient unique span exists return closest unique exact span as I. D if another claim or changes meaning; U if unsure. For M/U coverage use truth NA, quote null and fidelity NA. Never guess model identity or use outside sources. Emit exactly one standalone JSON object per supplied slot, fields id,slot,coverage,truth,quote,fidelity. JSON quote must preserve exact Unicode, whitespace and escapes for any newline. No Markdown fences, outer JSON array, commas after objects, or prose. Preserve each planned slot independently; no output normalization is assumed. Example: {"id":"AB123456","slot":1,"coverage":"M","truth":"NA","quote":null,"fidelity":"NA"}."""
def transport_validate(d):
    p,k,m=load();roster={r["dispatch_id"]:r for r in p}
    if d["plan_sha256"]!=PLAN_PIN or d["planned"]!=len(p) or len(d["rows"])!=len(p) or set(roster)!={r["dispatch_id"] for r in d["rows"]}:raise ValueError("roster")
    expected_metadata=strict_json(old_path("transport_receipt").read_bytes())["metadata"]
    if set(d["metadata"])!=set(MODELS):raise ValueError("metadata roster")
    for tag,m0 in d["metadata"].items():
        if m0["model_sha256"]!=MODELSHA[tag] or any(m0[f]!=expected_metadata[tag][f] for f in ("runtime","command")):raise ValueError("metadata binding")
    for r in d["rows"]:
        if type(r["qualified"]) is not bool:raise ValueError("qualification type")
        row=roster[r["dispatch_id"]]
        if (row["model"],row["label"])!=(r["model"],r["label"]):raise ValueError("binding")
        if r["observation"] is None:
            if r["qualified"] or r["http_b64"] is not None or r["http_sha256"] is not None or r["wire_kind"] is not None:raise ValueError("invented observation")
            continue
        o=r["observation"]
        if o["dispatch_id"]!=r["dispatch_id"] or o["label"]!=r["label"]:raise ValueError("raw binding")
        if r["http_b64"] is not None:
            wire=base64.b64decode(r["http_b64"],validate=True)
            if sha(wire)!=r["http_sha256"]:raise ValueError("wire digest")
        else:wire=None
        if wire is None and (r["http_sha256"] is not None or r["wire_kind"] is not None):raise ValueError("invented wire metadata")
        if r["qualified"]:
            if wire is None or r["wire_kind"]!="http_json":raise ValueError("missing wire")
            j=strict_json(wire);ch=j["choices"][0];view=o["details"]["view"]
            if j["model"]!=MODELS[r["model"]] or o["raw_text"]!=ch["message"]["content"] or o["status"]!="ok" or ch["finish_reason"]!="stop" or o["details"]["technical_flags"]!=[]:raise ValueError("contract")
            if o["details"]["usage"]!=j["usage"] or o["details"]["timings"]!=j["timings"] or j["usage"]["prompt_tokens_details"]["cached_tokens"]!=0 or j["timings"]["cache_n"]!=0:raise ValueError("cache/usage")
            if o["raw_text"][view["body_start"]:]!=view["answer_body"] or view["think_nonempty_chars"]!=0 or view["reasoning_leak"] or view["malformed_or_embedded_think"]:raise ValueError("answer projection")
        elif o["details"]["technical_flags"]==[]:raise ValueError("unexplained invalid observation")
    if d["observed"]!=sum(r["observation"] is not None for r in d["rows"]) or d["qualified_transport"]!=sum(r["qualified"] for r in d["rows"]):raise ValueError("counts")
    if any(d[k] is not False for k in ("scientific_acceptance","human_gold","model_training","independence_claimed")):raise ValueError("scope")
    return d

def build_transport():
    p,k,m=load();rows=[];metadata={}
    if sha((BASE.parent/"run_a014_bea_windows.py").read_bytes())!=RUNNER_PIN:raise ValueError("runner pin")
    baseline=strict_json(old_path("transport_receipt").read_bytes())["metadata"]
    for model in MODELS:
        expected=[r for r in p if r["model"]==model]
        dirs=list(BASE.parent.glob(f"probe-a014beascope-{model}-*"))
        if len(dirs)!=1:raise ValueError("one finished run directory expected for each model")
        root=dirs[0]
        if not (root/"report.json").is_file():raise ValueError("run not finished")
        report=strict_json((root/"report.json").read_bytes()); meta=strict_json((root/"metadata.json").read_bytes())
        plan=strict_json((root/"plan.json").read_bytes()); projected=[{k:r[k] for k in ("label","dispatch_id","payload")} for r in expected]
        obs=report["rows"]
        if plan!=projected or report["planned"]!=6 or report["observed"]!=len(obs) or len(obs)>6 or report["not_observed"]!=[x["label"] for x in expected[len(obs):]]:raise ValueError("dispatch")
        if [r["dispatch_id"] for r in obs]!=[r["dispatch_id"] for r in expected[:len(obs)]]:raise ValueError("dispatch prefix")
        if bool(report["technical_stop"])!=bool(obs and obs[-1]["details"]["technical_flags"]):raise ValueError("stop")
        if meta["model_sha256"]!=MODELSHA[model] or meta["fixture_sha256"]!=PLAN_PIN or meta["runtime"]!=baseline[model]["runtime"] or meta["command"]!=baseline[model]["command"]:raise ValueError("runtime binding")
        metadata[model]=dict(model_sha256=meta["model_sha256"],runtime=meta["runtime"],command=meta["command"],report_sha256=sha((root/"report.json").read_bytes()),metadata_sha256=sha((root/"metadata.json").read_bytes()))
        observations={r["dispatch_id"]:r for r in obs}
        for e in expected:
            ident=e["dispatch_id"];r=observations.get(ident)
            wire=None;kind=None
            if (root/(ident+"-http.json")).is_file():wire=(root/(ident+"-http.json")).read_bytes();kind="http_json"
            elif (root/(ident+"-http-error.bin")).is_file():wire=(root/(ident+"-http-error.bin")).read_bytes();kind="http_error"
            rows.append(dict(model=model,label=e["label"],dispatch_id=ident,observation=r,
                qualified=bool(r and r["status"]=="ok" and not r["details"]["technical_flags"]),wire_kind=kind,
                http_sha256=sha(wire) if wire is not None else None,http_b64=base64.b64encode(wire).decode("ascii") if wire is not None else None))
    return transport_validate(dict(schema="a014_local_transport_v1",plan_sha256=PLAN_PIN,planned=12,
        observed=sum(r["observation"] is not None for r in rows),qualified_transport=sum(r["qualified"] for r in rows),metadata=metadata,rows=rows,
        scientific_acceptance=False,independence_claimed=False,human_gold=False,model_training=False))

def build_blind(d):
    transport_validate(d);c,_=cases();providers={};seen=set()
    qualified=[r for r in d["rows"] if r["qualified"]]
    n_slots=sum(len(c[r["label"]]["slots"]) for r in qualified)
    for provider in PROVIDERS:
        order=qualified[:];random.SystemRandom().shuffle(order)
        rows=[];mapping={}
        for r in order:
            ident=secrets.token_hex(4).upper()
            if ident in seen:raise ValueError("ID collision")
            seen.add(ident);mapping[ident]=r["dispatch_id"];x=c[r["label"]]
            rows.append(dict(id=ident,dossier=x["dossier"],question=x["question"],answer=r["observation"]["details"]["view"]["answer_body"],slots=x["slots"]))
        providers[provider]=dict(rows=rows,private_map=mapping)
    return dict(schema="a014_blind_annotation_v1",transport_sha256=sha(canonical(d)),rules=RULES,
        planned_cases=12,qualified_cases=len(qualified),slots_per_provider_planned=36,slots_per_provider_dispatched=n_slots,
        planned_votes=108,providers=providers,scientific_acceptance=False,model_training=False)

def validate_blind(d,b):
    transport_validate(d);c,_=cases();reg={r["dispatch_id"]:r for r in d["rows"] if r["qualified"]};seen=set()
    if b["transport_sha256"]!=sha(canonical(d)) or b["rules"]!=RULES or (b["planned_cases"],b["slots_per_provider_planned"],b["planned_votes"])!=(12,36,108) or set(b["providers"])!=set(PROVIDERS):raise ValueError("scope")
    n=sum(len(c[r["label"]]["slots"]) for r in reg.values())
    if (b["qualified_cases"],b["slots_per_provider_dispatched"])!=(len(reg),n):raise ValueError("dispatch counts")
    for provider,x in b["providers"].items():
        if len(x["rows"])!=len(reg) or set(x["private_map"].values())!=set(reg) or seen&set(x["private_map"]) or set(x["private_map"])!={r["id"] for r in x["rows"]}:raise ValueError("blind roster")
        if sum(len(r["slots"]) for r in x["rows"])!=n:raise ValueError("slots")
        for r in x["rows"]:
            z=reg[x["private_map"][r["id"]]];case=c[z["label"]]
            if r!=dict(id=r["id"],dossier=case["dossier"],question=case["question"],answer=z["observation"]["details"]["view"]["answer_body"],slots=case["slots"]):raise ValueError("blind projection")
        seen.update(x["private_map"])
    return b
if __name__=="__main__":
    d=build_transport();b=validate_blind(d,build_blind(d))
    path("transport_receipt").open("xb").write(canonical(d));path("blind_plan").open("xb").write(canonical(b))
    for provider in PROVIDERS:
        f=BASE/f"evidence/{STEM}_{provider}_blind_2026-12-23.txt"
        f.open("xb").write((RULES+f" Exactly {b['slots_per_provider_dispatched']} lines.\n"+json.dumps(b["providers"][provider]["rows"],ensure_ascii=True,indent=2)).encode("utf8"))
    print("transport",sha(canonical(d)),"blind plan",sha(canonical(b)),"observed",d["observed"],"qualified",d["qualified_transport"],"slots per provider",b["slots_per_provider_dispatched"])
