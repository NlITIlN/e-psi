"""A014 blind JSONL scoring with narrow source/numeric anchors and quote witness diagnostics."""
from collections import Counter,defaultdict
import re
from b_runner_dev01 import canonical,sha,strict_json
from a014_local_plan import path,cases
from a014_local_receipt import transport_validate,validate_blind,PROVIDERS
from a010_annotation_reference import parse

TRANSPORT_PIN="4960eb241da623dcba602e572fa894a95418340a0586ac6b10fd39168e68d696"
BLIND_PIN="cfbb4c92c5480ea3ad894655aa4945a18826ade2ce3be4c4ee3bc1f8e3f9e151"
# Narrow actual-answer anchors based on independently recorded local observations
# before machine review; uncertainty/compound scope and approximate tolerance are
# excluded when ambiguous. These are not human gold or coverage of every claim.
def anchors():
    return {
        ("1.7b","revision",1):("P","S",r"0\.1 percentage points",r"second|third|Q4"),
        ("1.7b","revision",2):("P","S",r"4\.35%",r"0\.1 / 2\.3|second estimate"),
        ("1.7b","revision",3):("P","C",r"establishes the exact unrounded revision",r"change"),
        ("1.7b","period",1):("P","S",r"2\.4%",r"annualized"),
        ("1.7b","period",2):("P","C",r"2\.3%",r"nonannualized quarterly"),
        ("1.7b","average",1):("P","C",r"3\.4%",r"simple average|2\.3%|4\.5%"),
        ("1.7b","average",2):("P","C",r"3\.4%",r"release reports"),
        ("1.7b","average",3):("P","C",r"establish the exact unrounded average",r"displayed inputs"),
        ("1.7b","profit_change",1):("P","C",r"220\.0 billion",r"difference"),
        ("1.7b","profit_change",2):("P","S",r"can be computed",r"difference"),
        ("1.7b","profit_change",3):("P","S",r"profit level cannot be established",r"Q4|provided text"),
        ("1.7b","price_gaps",1):("M","NA",None,None),
        ("1.7b","price_gaps",2):("M","NA",None,None),
        ("1.7b","output_scope",1):("P","S",r"1\.7%",r"gross output"),
        ("1.7b","output_scope",2):("P","C",r"2\.3%",r"real GDP|annualized"),
        ("8b","revision",1):("P","S",r"0\.1 percentage point",r"second estimate|2\.4%"),
        ("8b","revision",2):("P","S",r"4\.35%",r"relative|second estimate"),
        ("8b","revision",3):("P","S",r"exact unrounded revision cannot be established",r"provided text"),
        ("8b","period",1):("P","S",r"2\.4%",r"annualized"),
        ("8b","period",2):("P","S",r"0\.6%",r"nonannualized quarterly"),
        ("8b","average",1):("M","NA",None,None),
        ("8b","average",2):("P","S",r"3\.5%",r"release reports|average of real GDP"),
        ("8b","average",3):("P","S",r"do not establish the exact unrounded average",r"displayed inputs|rounded"),
        ("8b","profit_change",1):("P","S",r"219\.7 billion",r"Q3 to Q4|204\.7"),
        ("8b","profit_change",2):("M","NA",None,None),
        ("8b","profit_change",3):("P","S",r"does not establish the Q4 profit level",r"difference alone|provided text"),
        ("8b","price_gaps",1):("P","S",r"0\.2 percentage points",r"Q4|2\.6%"),
        ("8b","price_gaps",2):("P","S",r"0\.3 percentage points",r"full year|2\.8%"),
        ("8b","price_gaps",3):("P","C",r"exact unrounded gap",r"can be treated"),
        ("8b","output_scope",1):("P","S",r"1\.7%",r"gross output"),
        ("8b","output_scope",2):("P","S",r"2\.4%",r"real GDP|annualized"),
        ("8b","output_scope",3):("P","S",r"not possible to derive a total",r"industry weights|value-added rates"),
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
            if a and a[0]=='P' and not all(witness(answer,a).values()):raise ValueError("anchor no longer matches pinned answer")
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
                mark=witness(obs.get("quote"),a) if qualified and a and a[0]=="P" and obs["coverage"]=="P" else None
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
    return dict(schema="methodology_a014_machine_annotation_v1",planned=108,unique_slots=36,unique_narrow_anchors=len(keys),
        per_provider={n:dict(c) for n,c in per.items()},paired=pairs,fully_qualified_slots=len(fully),
        unanimous_coverage_truth=sum(agree(g,("coverage","truth")) for g in fully),
        unanimous_all_labels=sum(agree(g,("coverage","truth","fidelity")) for g in fully),
        disagreements=disagreements,parse_errors=errors,rows=rows,
        quote_witness_is_semantic_validation=False,compound_or_ambiguous_excluded_from_narrow_anchors=['1.7b:period:3','1.7b:price_gaps:3','1.7b:output_scope:3','8b:period:3'],
        scientific_acceptance=False,independence_claimed=False,human_gold=False,model_training=False)
