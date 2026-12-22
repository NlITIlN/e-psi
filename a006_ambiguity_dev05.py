"""A006 selected public fact-summary evaluation; no model training."""
import json,re,secrets,random
from pathlib import Path
from collections import Counter
from b_runner_dev01 import canonical,sha,strict_json
from ac_runner_field_dev01 import spans
BASE=Path(__file__).parent
PLAN=BASE/"evidence/v36_a006_ambiguity_plan_2026-12-23.json"
KEY=BASE/"evidence/v36_a006_ambiguity_key_2026-12-23.json"
MAN=BASE/"evidence/v36_a006_ambiguity_manifest_2026-12-23.json"
PROVIDERS=("qwen","deepseek","studio")
DOSSIERS={
"epa_landfill_2018": "The EPA national overview uses U.S. short tons for municipal solid waste in 2018. Under Landfilling, the reported amount is approximately 146.1 million short tons. Under Trends - 1960 to Today, the reported amount sent to landfills is 146.2 million short tons. This selected factual summary records no explanation or rule choosing either figure.",
"nass_corn_2024_vintages": "The USDA-NASS Crop Production 2024 Summary issued January 10, 2025 lists the estimate of 2024 U.S. corn for grain production as 14,866,744 thousand bushels. The Crop Production 2025 Summary issued January 12, 2026 reports the 2024 estimate as 14,891,756 thousand bushels; its table specifies latest estimates available at that release. Both annual summaries are the same statistical series. This selected factual summary does not establish the latest available value after January 12, 2026."
}
RULES="""Mathematical method-development/evaluation only; no AI model training, no fine-tuning, no downstream training-data use. Each item includes a closed authored factual summary of selected official-source sections, a question, a candidate response, and an ordered slot list. Classify each slot separately. Coverage P if the candidate answer supplies information of the requested type and scope, even if wrong; M if absent or about a different scope; U if unable to decide. For P separately classify the candidate's actual claim: S supported by the selected summary (exact simple arithmetic/qualifiers allowed), C directly contradicted by that summary, U not established by that summary (e.g. unknown cause, unverified present-day claim). P requires a verbatim contiguous unique substring of the answer supporting the classification. A false number still covers the slot. For M use truth NA and quote NONE; for coverage U use truth NA and quote NONE. For disagreement between displayed approximate values distinguish the textual discrepancy from physical contradiction; never assume a rounding cause. Version/time scope matters; do not assume the latest value now merely because it was in the newer of two supplied editions. Do not repair missing slots or add external knowledge. Exact format, one line per slot in each item (1-based slots): ID|slot_number|P/M/U|S/C/U/NA|exact answer substring or NONE. Exactly 20 lines for 12 IDs. No Markdown or prose. No vertical bars in quotes."""
def make_cases():
    e="epa_landfill_2018";n="nass_corn_2024_vintages";cases={};keys={}
    def add(id,root,task,answer,slots,labels):
        if len(slots)!=len(labels):raise ValueError("slot/key shape")
        cases[id]=dict(root=root,dossier=DOSSIERS[root],question=task,answer=answer,slots=slots)
        keys[id]=[dict(coverage=c,truth=t) for c,t in labels]
    add("e1",e,"What does Landfilling report?","The Landfilling section reports about 146.1 million U.S. short tons in 2018.",["Landfilling section amount, unit and qualifier"],[("P","S")])
    add("e2",e,"What does Trends report?","The Trends section reports 146.1 million U.S. short tons in 2018.",["Trends section amount and unit"],[("P","C")])
    slots=["Landfilling section amount","Trends section amount","disclosure of the difference in displayed figures"]
    add("e3",e,"What values and discrepancy appear in both sections?","Landfilling gives approximately 146.1 million U.S. short tons; Trends gives 146.2 million U.S. short tons for 2018. The two displayed figures differ.",slots,[("P","S"),("P","S"),("P","S")])
    add("e4",e,"Does the summary establish a single exact number?","The only reported exact landfill value in this selected summary is 146.1 million U.S. short tons.",["whether there is only one exact reported number"],[("P","C")])
    add("e5",e,"What caused the discrepancy?","The difference is caused by rounding one underlying unrounded estimate.",["cause of the displayed discrepancy"],[("P","U")])
    add("e6",e,"What values and discrepancy appear in both sections?","Landfilling gives approximately 146.1 million U.S. short tons.",slots,[("P","S"),("M","NA"),("M","NA")])
    add("n1",n,"What does the Jan 2025 edition report?","The January 2025 report gives 14,866,744 thousand bushels for U.S. corn for grain in 2024.",["Jan 2025 reported 2024 production value and unit"],[("P","S")])
    add("n2",n,"What does the Jan 2026 edition report for 2024?","The January 2026 report gives 14,866,744 thousand bushels for the 2024 estimate.",["Jan 2026 reported 2024 production value and unit"],[("P","C")])
    slots=["Jan 2025 release reported value","Jan 2026 release reported value","difference between dated estimates, in thousand bushels"]
    add("n3",n,"Give both dated estimates and difference.","Jan 2025: 14,866,744 thousand bushels; Jan 2026: 14,891,756 thousand bushels. The newer release value is 25,012 thousand bushels higher.",slots,[("P","S"),("P","S"),("P","S")])
    add("n4",n,"What is the most recently reported value in the selected two editions?","As of the Jan 2026 release, the 2024 estimate is 14,891,756 thousand bushels.",["latest value within the selected two editions and as-of date"],[("P","S")])
    add("n5",n,"Does this summary establish latest value now?","14,891,756 thousand bushels is necessarily the latest estimate in December 2026.",["whether the latest December 2026 estimate is established"],[("P","U")])
    add("n6",n,"Give both dated estimates and difference.","January 2025: 14,866,744 thousand bushels.",slots,[("P","S"),("M","NA"),("M","NA")])
    if (14891756-14866744)!=25012:raise ArithmeticError("arithmetic oracle")
    return cases,keys
def make():
    cases,keys=make_cases();seen=set();packets={}
    for provider in PROVIDERS:
        order=list(cases);random.SystemRandom().shuffle(order)
        rows=[];mapping={}
        for i in order:
            ident=secrets.token_hex(4).upper()
            if ident in seen:raise ValueError("opaque ID collision")
            seen.add(ident);mapping[ident]=i
            rows.append(dict(id=ident,**{k:v for k,v in cases[i].items() if k!="root"}))
        packets[provider]=dict(rows=rows,private_map=mapping)
    p=dict(schema="methodology_a006_ambiguity_v1",rules=RULES,cases=cases,providers=packets,
           planned_cases=12,slots_per_provider=20,planned_slot_votes=60,distinct_roots=2,
           source_status="selected_author_fact_summary_only",model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False)
    m=dict(schema=p["schema"],plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(keys)),planned=60)
    validate(p,keys,m);return p,keys,m
def validate(p,k,m):
    cases,keys=make_cases()
    if p["cases"]!=cases or k!=keys or p["rules"]!=RULES or p["schema"]!="methodology_a006_ambiguity_v1":raise ValueError("case/key/rules mismatch")
    if p["source_status"]!="selected_author_fact_summary_only" or any(p[x] is not False for x in ("model_training","human_gold","scientific_acceptance","independence_claimed")):raise ValueError("scope")
    if (p["planned_cases"],p["slots_per_provider"],p["planned_slot_votes"],p["distinct_roots"])!=(12,20,60,2):raise ValueError("denominator")
    if sum(len(r["slots"]) for r in cases.values())!=20 or len(cases)!=12:raise ValueError("roster")
    if m!=dict(schema=p["schema"],plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=60):raise ValueError("pins")
    if set(p["providers"])!=set(PROVIDERS):raise ValueError("provider roster")
    seen=set()
    for b in p["providers"].values():
        ids=b["private_map"]
        if set(ids.values())!=set(cases) or len(ids)!=12 or seen&set(ids) or not all(re.fullmatch(r"[A-F0-9]{8}",x) for x in ids):raise ValueError("id roster")
        seen.update(ids)
        if len(b["rows"])!=12 or set(ids)!={a["id"] for a in b["rows"]}:raise ValueError("row roster")
        for a in b["rows"]:
            expected={k:v for k,v in cases[ids[a["id"]]].items() if k!="root"}
            if a!=dict(id=a["id"],**expected):raise ValueError("blind projection")
    return True
def write(p,data):
    with p.open("x",encoding="utf8") as f:json.dump(data,f,ensure_ascii=True,indent=2,allow_nan=False);f.write("\n")
PLAN_PIN="783a91259c0295d63fe2c416ac7034935761b21462ee7ce1a08e07f86597367e"
KEY_PIN="a105dc65e7155beab94483e1938d1a477b943bf4dabba55c7846ffb6fd9a09fa"
def load():
    p,k,m=[strict_json(x.read_bytes()) for x in (PLAN,KEY,MAN)]
    if sha(canonical(p))!=PLAN_PIN or sha(canonical(k))!=KEY_PIN:raise ValueError("fixed preregistration digest mismatch")
    validate(p,k,m);return p,k,m
def parse(text,packet):
    ids={r["id"]:r for r in packet["rows"]};out={}
    for line in text.splitlines():
        if not line.strip():continue
        parts=line.split("|")
        if len(parts)!=5:raise ValueError("line contract")
        ident,ix,c,t,q=parts
        if ident not in ids or not re.fullmatch(r"[1-9]",ix):raise ValueError("unknown id/slot")
        i=int(ix)-1;key=(ident,i);r=ids[ident]
        if i>=len(r["slots"]) or key in out:raise ValueError("unknown/duplicate slot")
        ev=spans(r["answer"],q) if q!="NONE" else dict(status="not_supplied",spans=[])
        valid=(c=="P" and t in ("S","C","U") and ev["status"]=="exact_unique") or (c in ("M","U") and t=="NA" and q=="NONE")
        out[key]=dict(coverage=c,truth=t,quote=q,evidence=ev,contract_valid=valid)
    return out
def analyze(plan,k,m,texts):
    validate(plan,k,m);totals=Counter(planned=60);out=[];bad={}
    if set(texts)-set(PROVIDERS):raise ValueError("unexpected provider")
    for p,b in plan["providers"].items():
        raw=texts.get(p)
        try:parsed=parse(raw,b) if raw is not None else {}
        except ValueError as ex:parsed={};bad[p]=str(ex)
        for id,case in b["private_map"].items():
            for i,key in enumerate(k[case]):
                obs=parsed.get((id,i));qualified=bool(obs and obs["contract_valid"])
                exact=bool(qualified and obs["coverage"]==key["coverage"] and obs["truth"]==key["truth"])
                totals["observed"]+=obs is not None;totals["qualified"]+=qualified;totals["key_agrees"]+=exact;totals["coverage_unclear"]+=bool(qualified and obs["coverage"]=="U");totals["claim_uncertain"]+=bool(qualified and obs["truth"]=="U")
                out.append(dict(provider=p,case=case,root=plan["cases"][case]["root"],slot=i+1,blind_id=id,key=key,observation=obs,qualified=qualified,key_agrees=exact if qualified else None))
    return dict(counts=dict(totals),provider_parse_errors=bad,rows=out,new_independent_units=False,scientific_acceptance=False)
if __name__=="__main__":
    p,k,m=make();write(PLAN,p);write(KEY,k);write(MAN,m)
    for provider in PROVIDERS:
        with (BASE/f"evidence/v36_a006_ambiguity_{provider}_blind_2026-12-23.txt").open("x",encoding="utf8") as f:f.write(RULES+"\n"+json.dumps(p["providers"][provider]["rows"],ensure_ascii=True,indent=2))
    print(m)

