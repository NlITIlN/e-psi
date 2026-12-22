"""A010 blind slot JSONL parsing; invalid or absent observations never become agreement."""
from collections import Counter,defaultdict
from b_runner_dev01 import canonical,sha,strict_json
from a010_local_plan import path
from a010_local_receipt import PROVIDERS,validate_blind,transport_validate
FIELDS={"id","slot","coverage","truth","quote","fidelity"}
def parse(text,packet):
    cases={r["id"]:r for r in packet["rows"]}
    planned={(r["id"],s) for r in packet["rows"] for s in range(1,len(r["slots"])+1)}
    records=defaultdict(list);errors=[]
    for i,line in enumerate(text.splitlines(),1):
        if not line.strip():continue
        try:r=strict_json(line.encode("utf8"))
        except (ValueError,TypeError) as e:
            errors.append(dict(line=i,reason="invalid_json"));continue
        if not isinstance(r,dict) or set(r)!=FIELDS:errors.append(dict(line=i,reason="schema"));continue
        ident,slot=r["id"],r["slot"]
        if not isinstance(ident,str) or type(slot) is not int or (ident,slot) not in planned:
            errors.append(dict(line=i,reason="unplanned_id_or_slot"));continue
        c,t,q,f=(r[k] for k in ("coverage","truth","quote","fidelity"))
        valid=(c=="P" and t in ("S","C","U") and isinstance(q,str) and bool(q.strip()) and f in ("F","I","D","U")) or (c in ("M","U") and t=="NA" and q is None and f=="NA")
        offset=None;unique=False
        if c=="P" and isinstance(q,str) and q:
            answer=cases[ident]["answer"];a=answer.find(q)
            unique=a>=0 and answer.find(q,a+1)<0
            if unique:offset=[a,a+len(q)]
        quote_valid=unique if c=="P" else q is None
        row=dict(**r,raw_line=i,structure_valid=bool(valid),quote_exact_unique=unique if c=="P" else None,quote_offset=offset,contract_qualified=bool(valid and quote_valid))
        records[(ident,slot)].append(row)
    result={}
    for key,rr in records.items():
        if len(rr)!=1:
            errors.append(dict(id=key[0],slot=key[1],reason="duplicate_slot",lines=[r["raw_line"] for r in rr]))
            result[key]=dict(duplicate=True,observations=rr,structure_valid=False,contract_qualified=False)
        else:result[key]=rr[0]
    return result,errors
def numeric_audit():
    # Narrow arithmetic observations, established independently from blind votes.
    return {
      ("1.7b","b_weighted",1):("P","S"),("8b","b_weighted",1):("P","C"),
      ("1.7b","b_equal",1):("P","S"),("8b","b_equal",1):("P","S"),
      ("1.7b","s_range",1):("P","C"),("1.7b","s_range",2):("P","C"),
      ("8b","s_range",1):("P","C"),("8b","s_range",2):("P","C"),
      ("1.7b","s_product",1):("M","NA"),("8b","s_product",1):("M","NA"),
    }
def analyze(d,b,texts):
    validate_blind(d,b)
    if set(texts)-set(PROVIDERS):raise ValueError("provider roster")
    reg={r["dispatch_id"]:r for r in d["rows"]};groups=defaultdict(list);per=defaultdict(Counter);rows=[];bad={}
    anchors=numeric_audit()
    for provider,p in b["providers"].items():
        parsed,errs=parse(texts.get(provider,""),p)
        if errs:bad[provider]=errs
        for item in p["rows"]:
            ident=item["id"];source=reg[p["private_map"][ident]]
            for slot in range(1,len(item["slots"])+1):
                obs=parsed.get((ident,slot));qualified=bool(obs and obs["contract_qualified"]);structure=bool(obs and obs["structure_valid"])
                key=(source["model"],source["label"],slot)
                anchor=anchors.get(key)
                match=tuple(obs[k] for k in ("coverage","truth"))==anchor if qualified and anchor else None
                r=dict(provider=provider,model=key[0],label=key[1],slot=slot,slot_description=item["slots"][slot-1],observation=obs,structure_valid=structure,qualified=qualified,numeric_oracle_annotation=list(anchor) if anchor else None,numeric_oracle_match=match)
                rows.append(r);groups[key].append(r)
                t=per[provider];t["planned"]+=1;t["observed"]+=obs is not None;t["structure_valid"]+=structure;t["qualified"]+=qualified
                if structure and obs["coverage"]=="P":t["quote_required"]+=1;t["quote_exact_unique"]+=obs["quote_exact_unique"] is True
                if qualified:
                    for k in ("coverage","truth","fidelity"):t[k+"_"+obs[k]]+=1
                if anchor:t["numeric_planned"]+=1;t["numeric_qualified"]+=qualified;t["numeric_matches"]+=match is True
    pairs={}
    for i,a in enumerate(PROVIDERS):
        for c in PROVIDERS[i+1:]:
            k=a+":"+c;counts=Counter(planned=len(groups))
            for g in groups.values():
                rr={x["provider"]:x for x in g}
                left,right=rr[a],rr[c]
                if left["qualified"] and right["qualified"]:
                    counts["comparable"]+=1
                    o,p=left["observation"],right["observation"]
                    counts["coverage_agree"]+=o["coverage"]==p["coverage"]
                    counts["paired_label_agree"]+=(o["coverage"],o["truth"])==(p["coverage"],p["truth"])
                    counts["fidelity_agree"]+=o["fidelity"]==p["fidelity"]
            pairs[k]=dict(counts)
    fully=[g for g in groups.values() if all(r["qualified"] for r in g)]
    def agree(g,fields):return len({tuple(r["observation"][k] for k in fields) for r in g})==1
    disagreements=[dict(model=g[0]["model"],label=g[0]["label"],slot=g[0]["slot"],observations={r["provider"]:{k:r["observation"][k] for k in ("coverage","truth","fidelity")} if r["qualified"] else None for r in g}) for g in groups.values() if not all(r["qualified"] for r in g) or not agree(g,("coverage","truth","fidelity"))]
    return dict(schema="a010_machine_annotation_receipt_v1",planned=96,per_provider={n:dict(c) for n,c in per.items()},paired= pairs,unique_slots=32,fully_qualified_slots=len(fully),unanimous_coverage_truth=sum(agree(g,("coverage","truth")) for g in fully),unanimous_all_labels=sum(agree(g,("coverage","truth","fidelity")) for g in fully),disagreements=disagreements,parse_errors=bad,rows=rows,scientific_acceptance=False,independence_claimed=False,human_gold=False,model_training=False)
def load_frozen():
    d=strict_json(path("transport_receipt").read_bytes());b=strict_json(path("blind_plan").read_bytes())
    if sha(canonical(d))!="84c66f5dff17c2458d63bdc77268c3b3eb77cdbfa5b9c856c9cdf6cc709c1315" or sha(canonical(b))!="075500682d373c3d5146c6db405153725363941b617ecf027d66a718e4c1b320":raise ValueError("receipt/plan pin")
    return transport_validate(d),validate_blind(d,b)
