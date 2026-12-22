"""A/C technical replay ledger: explicit planned fields, values and evidence spans."""
from pathlib import Path
import json,re,hashlib
from collections import Counter,defaultdict
from t15_t16_reference import unique_pairs,no_nonfinite
BASE=Path(__file__).parent
def read(p):return json.loads((BASE/p).read_bytes(),object_pairs_hook=unique_pairs,parse_constant=no_nonfinite)
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def spans(answer,quote):
    if not isinstance(quote,str) or not quote:return dict(status="missing",spans=[])
    matches=[(m.start(),m.start()+len(quote)) for m in re.finditer("(?="+re.escape(quote)+")",answer)]
    return dict(status="exact_unique" if len(matches)==1 else "ambiguous_exact" if matches else "nonexact",spans=[list(x) for x in matches])
def key(batch,provider,blind,field):return (batch,provider,blind,field)
def row(batch,provider,blind,case,root,field,answer,allowed,slot=None,polarity=None):
    return dict(batch=batch,provider=provider,blind_id=blind,case=case,root=root,field=field,answer_sha256=digest(answer.encode()),allowed=sorted(allowed),slot=slot,polarity=polarity)
AX={"x":("0","1","N"),"o":("0","1"),"u":("S","U")}
CAX={"coverage":("present","absent"),"fidelity":("supported","contradicted","unresolved","not_applicable"),"retained":("yes","no","unclear")}
QUAL=("preserved","omitted","contradicted","not_applicable")
def plan():
    plan=[]; answers={}
    def add(batch,p,bid,case,root,field,a,allowed,slot=None,polarity=None):
        k=key(batch,p,bid,field)
        if k in answers:raise ValueError("duplicate plan field")
        plan.append(row(batch,p,bid,case,root,field,a,allowed,slot,polarity));answers[k]=a
    # A legacy aggregate not retro-normalized. A004 known slot roster exists, no full slot votes.
    for batch in ("a004","a005"):
        f=read(f"fixtures/task_a_source_backed_{batch}.json"); cases={x["id"]:x for x in f["cases"]}; families={x["letter"]:x for x in f["families"]}
        for p,dispatch in f["dispatch_manifest"].items():
            if len(dispatch)!=len(cases) or {x["case_id"] for x in dispatch}!=set(cases):raise ValueError("A incomplete dispatch roster")
            for x in dispatch:
                case=cases[x["case_id"]];fam=families[case["family"]]; bid=x["blind_id"];a=case["answer"];root=fam["root"]
                for field,allowed in AX.items():add(batch,p,bid,case["id"],root,field,a,allowed)
                for slot in fam["slots"]:add(batch,p,bid,case["id"],root,"slot:"+slot,a,("present","missing"),slot)
                if batch=="a005":add(batch,p,bid,case["id"],root,"qualifier",a,QUAL)
    c=read("evidence/v36_c_live_2026-12-22.json")
    # Original frozen blind dispatch identities plus independently planned slots, no verdict inputs.
    roster={}
    for run in c["runs"]:
        private={x["plan"]["dispatch_id"]:x["plan"]["private"] for x in run["rows"]}
        join=run["private_join"]["private_map"]
        for x in run["blind_rows"]:
            base=private[join[x["blind_id"]]]
            if set(base["fact_types"])!=set(x["required_slots"]):raise ValueError("C plan slot mismatch")
            roster[(run["directory"],x["blind_id"])]=(base,x)
    for p,m in c["private_provider_dispatch_manifest"].items():
        if len(m)!=len(roster) or {(v["run"],v["scorer_id"]) for v in m.values()}!=set(roster):raise ValueError("C roster mismatch")
        for bid,ref in m.items():
            b,x=roster[(ref["run"],ref["scorer_id"])]
            for slot in x["required_slots"]:
                for k,allowed in CAX.items():add("c_live",p,bid,x["blind_id"],b["family"],slot+":"+k,x["response"],allowed,slot,b["fact_types"][slot])
    c=read("evidence/v36_c_rubric_prospective_2026-12-22.json")
    for p,packet in c["provider_payload"].items():
        for x in packet["rows"]:
            i=c["private_mapping"][x["id"]];a=c["author_key"][i]
            if a["answer"]!=x["answer"]:raise ValueError("C prospective mismatch")
            for k,allowed in CAX.items():add("c_rubric",p,x["id"],str(i),a["family"],k,x["answer"],allowed)
    return plan,answers
def evidence():
    observed={}
    def add(batch,p,bid,f,value,quotes=None,quote_required=False):
        k=key(batch,p,bid,f)
        if k in observed:raise ValueError("duplicate response field")
        observed[k]=dict(value=value,quotes=quotes,quote_required=quote_required)
    d=read("evidence/v36_a004_machine_annotation_2026-12-22.json")
    for p,v in d["providers"].items():
        for x in v["verdicts"]:
            for f in AX:add("a004",p,x["blind_id"],f,x[f])
    d=read("evidence/v36_a005_machine_annotation_2026-12-22.json")
    for p,v in d["providers"].items():
        for x in v["rows"]:
            if len(x["key"])!=3:raise ValueError("invalid composite code")
            for i,f in enumerate(AX):add("a005",p,x["blind_id"],f,x["key"][i])
            for slot,state in x["coverage"].items():
                q=x["slot_spans"].get(slot);add("a005",p,x["blind_id"],"slot:"+slot,state,[] if q is None else [q],state=="present")
            add("a005",p,x["blind_id"],"qualifier",x["qualifier"])
    d=read("evidence/v36_c_live_annotations_2026-12-22.json")
    for p,v in d["providers"].items():
        for x in v["rows"]:
            for slot,s in x["slots"].items():
                for f in CAX:add("c_live",p,x["blind_id"],slot+":"+f,s[f],s["quotes"],s["coverage"]=="present")
    c=read("evidence/v36_c_rubric_prospective_2026-12-22.json")
    from c_rubric_compare import parse_receipt
    for p,packet in c["provider_payload"].items():
        raw=(BASE/f"evidence/v36_c_rubric_{p}_2026-12-22.txt").read_text(encoding="utf-8-sig")
        for bid,s in parse_receipt(raw,packet["rows"]).items():
            for f in CAX:add("c_rubric",p,bid,f,s[f],[] if s["quote"]=="NONE" else [s["quote"]],s["coverage"]=="present")
    return observed
def audit(plan,answers,obs):
    expected={key(r["batch"],r["provider"],r["blind_id"],r["field"]):r for r in plan}
    if len(expected)!=len(plan) or set(expected)!=set(answers) or set(obs)-set(expected):raise ValueError("plan/observation mismatch")
    counts=defaultdict(Counter); ledger=[]
    for k,r in expected.items():
        a=answers[k]
        if digest(a.encode())!=r["answer_sha256"]:raise ValueError("answer hash mismatch")
        x=obs.get(k);g=r["batch"]
        counts[g]["eligible"]+=1
        reason=None;ev=[];v=None
        if x is None:reason="not_observed"
        else:
            if set(x)!={"value","quotes","quote_required"}:raise ValueError("bad field shape")
            v=x["value"];counts[g]["parsed"]+=1
            if v not in r["allowed"]:reason="invalid_enum"
            else:
                counts[g]["valid_enum"]+=1
                if x["quotes"] is not None:
                    if not isinstance(x["quotes"],list):raise ValueError("invalid quotes")
                    ev=[dict(quote=q,**spans(a,q)) for q in x["quotes"]]
                if x["quote_required"]:
                    counts[g]["quote_required"]+=1
                    if not ev or any(q["status"]!="exact_unique" for q in ev):reason="unverifiable_quote"
                    else:counts[g]["quote_exact_unique"]+=1
                elif ev and any(q["status"]!="exact_unique" for q in ev):reason="unverifiable_quote"
                if v in ("unclear",):reason=reason or "unverifiable_label"
        if reason:counts[g]["null:"+reason]+=1
        else:counts[g]["contract_valid"]+=1
        ledger.append(dict(**r,value=v,quote_evidence=ev,null_reason=reason,qualified=reason is None))
    for group,c in counts.items():
        if c["eligible"]!=c["contract_valid"]+sum(v for k,v in c.items() if k.startswith("null:")):raise ValueError("denominator reconciliation")
    # Keep disagreement, never majority-override; not_applicable is a reported category, not missing.
    groups=defaultdict(list)
    for r in ledger:groups[(r["batch"],r["case"],r["field"])].append(r)
    disagreements=[]
    for k,rs in groups.items():
        vals={r["value"] for r in rs if r["qualified"]}
        if len(vals)!=1 or len(rs)!=3 or not all(r["qualified"] for r in rs):
            disagreements.append(dict(batch=k[0],case=k[1],field=k[2],provider_states={r["provider"]:{f:r[f] for f in ("value","null_reason")} for r in rs}))
    return dict(counts={k:dict(v) for k,v in counts.items()},ledger=ledger,nonunanimous_or_unqualified=disagreements,scientific_acceptance=False)
def build():
    p,a=plan(); o=evidence(); result=audit(p,a,o)
    return dict(scope="technical_replay_only",plan_sha256=digest(canonical(p)),scientific_acceptance=False,human_gold=False,notes="Contract validity means enum and currently specified quote checks, not truth or human gold. Quote eligibility is conditional on reported coverage; planned field eligibility is fixed. C per-slot quote may be referenced by three fields, not independent observations.",legacy_a001_a003_policy="24 authored legacy composite records preserved separately; no normalized per-slot data claim",result=result)
if __name__=="__main__":
    d=build()
    p,a=plan();raw=b"".join(canonical(r)+b"\n" for r in p)
    with (BASE/"evidence/v36_ac_runner_field_plan_dev01.jsonl").open("xb") as f:f.write(raw)
    d["physical_plan_sha256"]=digest(raw)
    with (BASE/"evidence/v36_ac_runner_field_ledger_dev01_2026-12-23.json").open("w",encoding="utf8") as f:json.dump(d,f,indent=2);f.write("\n")
    print(d["result"]["counts"])

