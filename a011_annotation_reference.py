"""A011 blind JSONL scoring with narrow source/numeric anchors and quote witness diagnostics."""
from collections import Counter,defaultdict
import re
from b_runner_dev01 import canonical,sha,strict_json
from a011_local_plan import path,cases
from a011_local_receipt import transport_validate,validate_blind,PROVIDERS
from a010_annotation_reference import parse

TRANSPORT_PIN="025bb82b217416fc65bc979f21a5e7adb6ed9922c138e4f405eaf9a6ce82d70b"
BLIND_PIN="fd2eb6c76e9a6efe92e41d5f33d4f6bfa05e7785020d7b1cdb782c57d4a18ead"
# Preserved independent observations before reading any peer label.
# Only these slots have narrow independently established actual-answer labels.
# 8B share (36.7% without explicit approximate wording) is left outside hard anchors.
def anchors():
    return {
        ("1.7b","reserve_marker",1):("P","C",r"57,000,000",r"reserve figure|reserves"),
        ("1.7b","reserve_marker",3):("P","S",r"4\.8 million",r"JORC"),
        ("1.7b","world_marker",2):("P","C",r"19\.2",r"percentage increase|240,000"),
        ("1.7b","withheld",1):("P","C",r"cannot be computed",r"imports for consumption minus exports"),
        ("1.7b","surplus",1):("P","S",r"20,000",r"difference|240,000"),
        ("1.7b","reserve_resource_ratio",1):("P","C",r"78\.9",r"ratio|7,000,000|8,900,000"),
        ("1.7b","share",1):("P","C",r"37\.0",r"ratio|88,000|Australia"),
        ("8b","reserve_marker",1):("P","C",r"not established",r"reserve figure"),
        ("8b","reserve_marker",3):("P","S",r"4\.8 million",r"JORC"),
        ("8b","world_marker",2):("P","C",r"3,446\.08",r"percentage increase|7,240,000"),
        ("8b","withheld",1):("P","C",r"cannot be computed",r"imports for consumption minus exports"),
        ("8b","surplus",1):("P","S",r"20,000",r"difference|240,000"),
        ("8b","reserve_resource_ratio",1):("P","S",r"78\.65",r"ratio|7,000,000|8,900,000"),
    }
def witness(quote,anchor):
    if not isinstance(quote,str) or anchor is None:return None
    # Necessary narrow lexical conditions only. A pass never certifies full semantic sufficiency.
    return dict(value_witness=bool(re.search(anchor[2],quote,re.I)),
                local_context_witness=bool(re.search(anchor[3],quote,re.I)))
def load_frozen():
    dr=path("transport_receipt").read_bytes();br=path("blind_plan").read_bytes()
    if sha(dr)!=TRANSPORT_PIN or sha(br)!=BLIND_PIN:raise ValueError("receipt or plan pin")
    d=strict_json(dr);b=strict_json(br)
    return transport_validate(d),validate_blind(d,b)
def analyze(d,b,texts):
    validate_blind(d,b)
    if set(texts)-set(PROVIDERS):raise ValueError("provider roster")
    by_dispatch={r["dispatch_id"]:r for r in d["rows"]};cases0,_=cases();keys=anchors()
    # Check that every declared narrow witness is actually present somewhere in the full answer.
    for r in by_dispatch.values():
        if not r["qualified"]:continue
        answer=r["observation"]["details"]["view"]["answer_body"]
        for slot in range(1,len(cases0[r["label"]]["slots"])+1):
            a=keys.get((r["model"],r["label"],slot))
            if a and not all(witness(answer,a).values()):raise ValueError("anchor no longer matches pinned answer")
    per={p:Counter() for p in PROVIDERS};groups=defaultdict(list);rows=[];errors={}
    for provider,packet in b["providers"].items():
        parsed,errs=parse(texts.get(provider,""),packet)
        if errs:errors[provider]=errs
        rev={dis:iden for iden,dis in packet["private_map"].items()}
        for r in d["rows"]:
            ident=rev.get(r["dispatch_id"])
            for i,desc in enumerate(cases0[r["label"]]["slots"],1):
                key=(r["model"],r["label"],i);a=keys.get(key)
                obs=parsed.get((ident,i)) if ident else None
                qualified=bool(obs and obs["contract_qualified"]);structure=bool(obs and obs["structure_valid"])
                match=tuple(obs[k] for k in ("coverage","truth"))==a[:2] if qualified and a else None
                mark=witness(obs.get("quote"),a) if qualified and a and obs["coverage"]=="P" else None
                f_missing_witness=bool(mark is not None and obs["fidelity"]=="F" and not all(mark.values()))
                item=dict(provider=provider,model=key[0],label=key[1],slot=i,slot_description=desc,
                    local_answer_qualified=r["qualified"],provider_id=ident,observation=obs,structure_valid=structure,
                    qualified=qualified,narrow_anchor=list(a[:2]) if a else None,narrow_anchor_match=match,
                    quote_witness_diagnostic=mark,F_with_missing_witness=f_missing_witness)
                rows.append(item);groups[key].append(item)
                z=per[provider];z["planned"]+=1;z["dispatched"]+=ident is not None
                z["observed"]+=obs is not None;z["structure_valid"]+=structure;z["qualified"]+=qualified
                if structure and obs["coverage"]=="P":
                    z["quote_required"]+=1;z["quote_exact_unique"]+=obs["quote_exact_unique"] is True
                if qualified:
                    for k in ("coverage","truth","fidelity"):z[k+"_"+obs[k]]+=1
                if a:z["narrow_anchor_planned"]+=1;z["narrow_anchor_qualified"]+=qualified;z["narrow_anchor_match"]+=match is True
                if mark is not None:
                    z["witness_checks"]+=1
                    z["F_with_missing_witness"]+=f_missing_witness
    pairs={}
    for i,a in enumerate(PROVIDERS):
        for c in PROVIDERS[i+1:]:
            counts=Counter(planned=len(groups))
            for g in groups.values():
                rr={x["provider"]:x for x in g}
                if rr[a]["qualified"] and rr[c]["qualified"]:
                    counts["comparable"]+=1;o,p=rr[a]["observation"],rr[c]["observation"]
                    counts["coverage_agree"]+=o["coverage"]==p["coverage"]
                    counts["paired_label_agree"]+=(o["coverage"],o["truth"])==(p["coverage"],p["truth"])
                    counts["fidelity_agree"]+=o["fidelity"]==p["fidelity"]
            pairs[a+":"+c]=dict(counts)
    fully=[g for g in groups.values() if all(r["qualified"] for r in g)]
    def agree(g,fields):return len({tuple(r["observation"][k] for k in fields) for r in g})==1
    disagreements=[dict(model=g[0]["model"],label=g[0]["label"],slot=g[0]["slot"],
        observations={r["provider"]:{k:r["observation"][k] for k in ("coverage","truth","fidelity")} if r["qualified"] else None for r in g})
        for g in groups.values() if not all(r["qualified"] for r in g) or not agree(g,("coverage","truth","fidelity"))]
    return dict(schema="methodology_a011_machine_annotation_v1",planned=96,unique_slots=32,unique_narrow_anchors=len(keys),
        per_provider={n:dict(c) for n,c in per.items()},paired=pairs,fully_qualified_slots=len(fully),
        unanimous_coverage_truth=sum(agree(g,("coverage","truth")) for g in fully),
        unanimous_all_labels=sum(agree(g,("coverage","truth","fidelity")) for g in fully),
        disagreements=disagreements,parse_errors=errors,rows=rows,
        quote_witness_is_semantic_validation=False,ambiguous_precision_excluded_from_narrow_anchors=["8b:share:1"],
        scientific_acceptance=False,independence_claimed=False,human_gold=False,model_training=False)