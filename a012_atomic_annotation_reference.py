"""A012 pre-read analyzer: paired truth/coverage; exact quote and authored span checks."""
from collections import Counter,defaultdict
from itertools import combinations
from a012_atomic_prereg import verify_candidate,verify as verify_seen,ART,CANDIDATE_PIN,BLIND_PIN,PIN as SEEN_PIN
from a010_annotation_reference import parse
from b_runner_dev01 import strict_json
PROVIDERS=("qwen","deepseek","studio")
# Each span is a sufficient authored witness to assess a specific claim, even when false.
# Not containing this span is a conservative diagnostic only: there may be other valid spans.
# This is not a second label imposed retroactively on any historical annotation.
SPANS={
 ("d1",1):"displayed difference is 144 metric tons",
 ("d1",2):"difference is computable from this record",
 ("d2",2):"displayed difference cannot be computed from this record",
 ("d4",2):"displayed difference can be computed",
 ("d5",1):"displayed difference is 145 metric tons",
 ("d5",2):"displayed difference is 145 metric tons, and it is computable from this record",
 ("d6",1):"displayed difference is 144 metric tons",
 ("d7",1):"displayed difference is 144 metric tons",
 ("e1",2):"exact all-region production is not established by this record",
 ("e2",1):"exact all-region production is 200 metric tons",
 ("e2",2):"The exact all-region production is 200 metric tons. The record establishes this exact production.",
 ("e3",1):"exact all-region production is 200 metric tons",
 ("s1",1):"displayed aggregate excludes Birch",
 ("s1",2):"displayed aggregate excludes Birch and is rounded",
 ("s2",2):"displayed aggregate is rounded",
 ("s3",1):"displayed aggregate includes Birch",
 ("s3",2):"displayed aggregate includes Birch and is rounded",
 ("s4",1):"displayed aggregate excludes Birch",
 ("s4",2):"displayed aggregate excludes Birch and is not rounded",
}
CRITICAL={
 "false_denial_vs_silence":[("d2",1),("d2",2),("d3",1),("d3",2)],
 "unevaluated_vs_wrong_value":[("d4",1),("d4",2),("d5",1),("d5",2)],
 "different_scope":[("d7",1),("d7",2),("d8",1),("d8",2)],
 "unsupported_exact_vs_false_establishment":[("e1",2),("e2",1),("e2",2),("e3",1),("e3",2)],
 "atomic_scope_rounding":[("s2",1),("s2",2),("s3",1),("s3",2),("s4",1),("s4",2)]
}
def frozen():
    verify_seen();d,b,_=verify_candidate()
    cases={r["id"]:r for r in d["candidates"]}
    gold={(k,i):tuple(t) for k,v in d["author_key"].items() for i,t in enumerate(v,1)}
    if set(SPANS)!={k for k,t in gold.items() if t[0]=="P"}:raise ValueError("span roster")
    if any(cases[k[0]]["answer"].count(span)!=1 for k,span in SPANS.items()):raise ValueError("authored span invalid")
    return cases,gold,b
def packet_for(p,b):
    r=b["packets"][p]
    s=(ART/r["file"]).read_text(encoding="utf8")
    return dict(rows=strict_json(s.split("\nITEMS:\n",1)[1].encode()),private_map=r["private_map"])
def analyze(texts):
    cases,gold,b=frozen()
    if set(texts)-set(PROVIDERS):raise ValueError("provider roster")
    rows=[];groups=defaultdict(list);errors={};per={}
    for provider in PROVIDERS:
        packet=packet_for(provider,b);raw=texts.get(provider,"")
        if not isinstance(raw,str):raise ValueError("raw provider text")
        observations,err=parse(raw,packet)
        if err:errors[provider]=err
        z=Counter()
        z["physical_lines"]=len(raw.splitlines())
        z["nonblank_lines"]=sum(bool(s.strip()) for s in raw.splitlines())
        for item in packet["rows"]:
            ident=item["id"];orig=packet["private_map"][ident]
            for slot,description in enumerate(item["slots"],1):
                k=(orig,slot);g=gold[k];o=observations.get((ident,slot))
                qualified=bool(o and o["contract_qualified"]);structure=bool(o and o["structure_valid"])
                match=tuple(o[s] for s in ("coverage","truth"))==g if qualified else None
                s=SPANS.get(k);witness=None
                if qualified and o["coverage"]=="P" and s:
                    witness=s in o["quote"]
                row=dict(provider=provider,case=orig,slot=slot,slot_description=description,
                    opaque_id=ident,observation=o,qualified=qualified,structure_valid=structure,
                    provisional_key=list(g),key_match=match,authored_witness=s,
                    quote_contains_authored_witness=witness,
                    F_without_authored_witness=bool(witness is False and o["fidelity"]=="F"))
                rows.append(row);groups[k].append(row)
                z["planned"]+=1;z["observed"]+=o is not None;z["valid_structure"]+=structure
                z["qualified"]+=qualified;z["key_matches"]+=match is True
                if structure and o["coverage"]=="P":
                    z["quote_required"]+=1;z["exact_unique"]+=o["quote_exact_unique"] is True
                if qualified:
                    for field in ("coverage","truth","fidelity"):z[field+"_"+o[field]]+=1
                if witness is not None:
                    z["authored_span_comparable"]+=1;z["contains_authored_witness"]+=witness
                    z["F_without_authored_witness"]+=row["F_without_authored_witness"]
        per[provider]=dict(z)
    def labels(r,keys):return tuple(r["observation"][s] for s in keys)
    pairs={}
    for a,b0 in combinations(PROVIDERS,2):
        z=Counter(planned=len(groups))
        for g in groups.values():
            rr={r["provider"]:r for r in g};x,y=rr[a],rr[b0]
            if x["qualified"] and y["qualified"]:
                z["comparable"]+=1
                z["coverage_agree"]+=labels(x,("coverage",))==labels(y,("coverage",))
                z["paired_label_agree"]+=labels(x,("coverage","truth"))==labels(y,("coverage","truth"))
                z["fidelity_agree"]+=labels(x,("fidelity",))==labels(y,("fidelity",))
        pairs[a+":"+b0]=dict(z)
    full=[g for g in groups.values() if all(r["qualified"] for r in g)]
    def agree(g,fields):return len({labels(r,fields) for r in g})==1
    tri=[dict(case=k[0],slot=k[1],key=list(gold[k]),
              actual={r["provider"]:dict(zip(("coverage","truth","fidelity"),labels(r,("coverage","truth","fidelity")))) if r["qualified"] else None for r in g})
         for k,g in groups.items() if not all(r["qualified"] for r in g) or not agree(g,("coverage","truth","fidelity"))]
    critical={}
    for name,ids in CRITICAL.items():
        critical[name]={}
        for p in PROVIDERS:
            r=[x for k in ids for x in groups[k] if x["provider"]==p]
            critical[name][p]=dict(planned=len(r),qualified=sum(x["qualified"] for x in r),matches=sum(x["key_match"] is True for x in r))
    return dict(schema="methodology_a012_atomic_machine_annotation_v1",candidate_sha256=CANDIDATE_PIN,
        blind_sha256=BLIND_PIN,seen_sha256=SEEN_PIN,planned=96,unique_slots=32,per_provider=per,
        paired=pairs,fully_qualified_slots=len(full),unanimous_coverage_truth=sum(agree(g,("coverage","truth")) for g in full),
        unanimous_all_labels=sum(agree(g,("coverage","truth","fidelity")) for g in full),
        disagreements=tri,critical_contrasts=critical,parse_errors=errors,rows=rows,
        authored_witness_absence_not_proof_of_bad_evidence=True,author_key_provisional=True,
        scientific_acceptance=False,independence_claimed=False,human_gold=False,model_training=False)
