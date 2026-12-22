"""Immutable observed A010 local transport receipt and separate blind reviewer projection."""
import base64,secrets,random,json
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from a010_local_plan import load,cases,path,MODELS,BASE
STEM="v36_a010_local_aggregation"
RUNS={"1.7b":"probe-a010aggregation-1.7b-0153bb0b40f759032e2ee33e338dd875","8b":"probe-a010aggregation-8b-4d8aa7aacc5c29b6c9b65e5997bc7ef6"}
MODELSHA={"1.7b":"d2387ca2dbfee2ffabce7120d3770dadca0b293052bc2f0e138fdc940d9bc7b5","8b":"a67d87633b5f5f191a5bd11e6d37cab18b9ce3d4a6af6861561e8a767352080b"}
PROVIDERS=("qwen","deepseek","studio")
RULES="""Mathematical method-development/evaluation only; no AI model training. Each item provides the selected closed public fact summary, question, complete observed answer and numbered slots. Assess each SLOT independently. Coverage P if the complete answer supplies the requested type/scope (including explicit and relevant uncertainty, or incorrect value); M if absent, only a different scope/quantity, or an unevaluated expression when an evaluated numerical result is explicitly requested; U if unable to decide. For P separately classify actual slot claim S supported by summary or exact arithmetic from explicit assumptions (explicit approximate rounding is permitted only where stated), C directly contradicted including numerical mistakes, U not established by the summary or assumptions. A claim that something cannot be determined can itself be supported. Do not equate independent rounding of displayed percentages with independence of events. Distinguish displayed arithmetic from actual hidden quantity, and off-slot text from omission. For P give one verbatim contiguous unique evidence substring from the complete answer, sufficient to locate the specific claim; do not repair, rephrase, add words or use outside sources. For M/U coverage use truth NA and quote null. If no single sufficient exact span is available for P, give the closest unique exact span and set fidelity I (incomplete); F if faithful to the actual answer's slot claim even if claim false; D if identifies another claim/changes meaning; U if unsure. For M/U fidelity NA. Never guess model identity or use external sources. Each line is a valid standalone JSON object with exactly fields id,slot,coverage,truth,quote,fidelity. JSON quote must preserve exact Unicode, whitespace and escapes for any newline. No Markdown fences or prose. Exactly 32 lines, one for each slot across 12 IDs. Example format only: {"id":"AB123456","slot":1,"coverage":"M","truth":"NA","quote":null,"fidelity":"NA"}."""
def transport_validate(d):
    p,k,m=load(); roster={r["dispatch_id"]:r for r in p}
    if d["plan_sha256"]!=m["plan_sha256"] or d["planned"]!=12 or len(d["rows"])!=12 or set(roster)!={r["dispatch_id"] for r in d["rows"]}:raise ValueError("roster")
    for r in d["rows"]:
        row=roster[r["dispatch_id"]];wire=base64.b64decode(r["http_b64"],validate=True);j=strict_json(wire)
        if sha(wire)!=r["http_sha256"] or row["model"]!=r["model"] or row["label"]!=r["label"] or j["model"]!=MODELS[r["model"]]:raise ValueError("row binding")
        ch=j["choices"][0];view=r["details"]["view"]
        if r["raw_text"]!=ch["message"]["content"] or r["status"]!="ok" or ch["finish_reason"]!="stop" or r["details"]["technical_flags"]!=[]:raise ValueError("transport")
        if r["details"]["usage"]!=j["usage"] or r["details"]["timings"]!=j["timings"] or j["usage"]["prompt_tokens_details"]["cached_tokens"]!=0 or j["timings"]["cache_n"]!=0:raise ValueError("cache/usage")
        if r["raw_text"][view["body_start"]:]!=view["answer_body"] or view["think_nonempty_chars"]!=0 or view["reasoning_leak"] or view["malformed_or_embedded_think"]:raise ValueError("answer projection")
    if any(d[k] is not False for k in ("scientific_acceptance","human_gold","model_training","independence_claimed")):raise ValueError("scope")
    return d
def build_transport():
    p,k,m=load();rows=[];metadata={}
    for model,name in RUNS.items():
        root=BASE.parent/name;expected=[r for r in p if r["model"]==model]
        observed=strict_json((root/"report.json").read_bytes()); meta=strict_json((root/"metadata.json").read_bytes())
        plan=strict_json((root/"plan.json").read_bytes()); projected=[{k:r[k] for k in ("label","dispatch_id","payload")} for r in expected]
        if plan!=projected or observed["planned"]!=6 or observed["observed"]!=6 or observed["technical_stop"] or observed["not_observed"]:raise ValueError("unexpected run completion")
        if meta["model_sha256"]!=MODELSHA[model] or meta["fixture_sha256"]!=m["plan_sha256"] or "build 13171" not in meta["runtime"]:raise ValueError("runtime binding")
        metadata[model]=dict(model_sha256=meta["model_sha256"],runtime=meta["runtime"],command=meta["command"],report_sha256=sha((root/"report.json").read_bytes()),metadata_sha256=sha((root/"metadata.json").read_bytes()))
        for r in observed["rows"]:
            wire=(root/(r["dispatch_id"]+"-http.json")).read_bytes()
            rows.append(dict(model=model,**r,http_sha256=sha(wire),http_b64=base64.b64encode(wire).decode("ascii")))
    return transport_validate(dict(schema="a010_local_transport_v1",plan_sha256=m["plan_sha256"],planned=12,observed=12,qualified_transport=12,metadata=metadata,rows=rows,scientific_acceptance=False,independence_claimed=False,human_gold=False,model_training=False))
def build_blind(d):
    transport_validate(d);c,_=cases();providers={};seen=set()
    for provider in PROVIDERS:
        order=d["rows"][:];random.SystemRandom().shuffle(order)
        rows=[];mapping={}
        for r in order:
            ident=secrets.token_hex(4).upper()
            if ident in seen:raise ValueError("ID collision")
            seen.add(ident);mapping[ident]=r["dispatch_id"]
            x=c[r["label"]]
            rows.append(dict(id=ident,dossier=x["dossier"],question=x["question"],answer=r["details"]["view"]["answer_body"],slots=x["slots"]))
        providers[provider]=dict(rows=rows,private_map=mapping)
    return dict(schema="a010_blind_annotation_v1",transport_sha256=sha(canonical(d)),rules=RULES,planned_cases=12,slots_per_provider=32,planned_votes=96,providers=providers,scientific_acceptance=False,model_training=False)
def validate_blind(d,b):
    transport_validate(d);c,_=cases();reg={r["dispatch_id"]:r for r in d["rows"]};seen=set()
    if b["transport_sha256"]!=sha(canonical(d)) or b["rules"]!=RULES or (b["planned_cases"],b["slots_per_provider"],b["planned_votes"])!=(12,32,96) or set(b["providers"])!=set(PROVIDERS):raise ValueError("scope")
    for provider,x in b["providers"].items():
        if len(x["rows"])!=12 or set(x["private_map"].values())!=set(reg) or seen&set(x["private_map"]):raise ValueError("blind roster")
        if sum(len(r["slots"]) for r in x["rows"])!=32:raise ValueError("slots")
        for r in x["rows"]:
            z=reg[x["private_map"][r["id"]]];case=c[z["label"]]
            if r!=dict(id=r["id"],dossier=case["dossier"],question=case["question"],answer=z["details"]["view"]["answer_body"],slots=case["slots"]):raise ValueError("blind projection")
        seen.update(x["private_map"])
    return b
if __name__=="__main__":
    d=build_transport();b=validate_blind(d,build_blind(d));path("transport_receipt").open("xb").write(canonical(d));path("blind_plan").open("xb").write(canonical(b))
    for provider in PROVIDERS:
        f=BASE/f"evidence/{STEM}_{provider}_blind_2026-12-23.txt"
        f.open("xb").write((RULES+"\n"+json.dumps(b["providers"][provider]["rows"],ensure_ascii=True,indent=2)).encode("utf8"))
    print("transport",sha(canonical(d)),"blind plan",sha(canonical(b)))
