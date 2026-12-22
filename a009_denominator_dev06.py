"""A009 real-source denominator and rounded-report binding; method evaluation only."""
import json,re,secrets,random
from pathlib import Path
from collections import Counter
from b_runner_dev01 import canonical,sha,strict_json
from ac_runner_field_dev01 import spans
from a006_ambiguity_dev05 import write,PROVIDERS
from a008_binding_dev05 import parse
from a009_denominator_reference import rounded_product_hull,nearest_integer_count_interval
BASE=Path(__file__).parent
STEM="v36_a009_denominator"
def path(s,ext="json"):return BASE/f"evidence/{STEM}_{s}_2026-12-23.{ext}"
BLS=("Own selected factual summary of US Bureau of Labor Statistics, American Time Use Survey 2025, archived release 25 June 2026, Table 1 and Technical Note. "
"The civilian population is age 15 or more. The 2025 household-activity figures per day are: population mean (including those who did not do that activity) 1.99 hours; share participating 80.9%; mean restricted to participants 2.46 hours. "
"Primary activity refers to the main activity rather than simultaneous activities. These are displayed estimates; the selected summary does not establish exact unrounded values or a median. "
"Table 2 distinguishes weekdays from weekends and holidays: all-population household-activity mean 1.88 versus 2.26 hours/day, respectively.")
SED=("Own selected factual summary of US National Science Foundation, National Center for Science and Engineering Statistics, Doctorate Recipients from U.S. Universities: 2024, Data source section. "
"The research-doctorate eligibility period is 1 July 2023 through 30 June 2024 at accredited US institutions. There were 58,131 eligible recipients across 459 institutions. "
"98.5% of research doctorate recipients earned a PhD; 91.5% completed the survey. The total includes nonrespondents with limited university administrative records. "
"The selected summary reports percentage values to one decimal place and does not establish the exact integer count of completed surveys.")
RULES="""Mathematical method-development/evaluation only; no AI model training, no fine-tuning, no downstream training-data use. Each case contains a closed authored fact summary, question, complete candidate answer, one requested slot and one fixed proposed evidence substring (or NONE). Evaluate the candidate's actual slot claim using the complete answer, not the proposed excerpt. Coverage P when the answer supplies information of the requested type and scope, even if false or uncertain; M if absent or only a different scope/denominator/quantity; U if unable to decide. For P separately classify actual claim as S supported by summary or exact arithmetic from stated inputs, C directly contradicted (including impossible integer counts), U not established. Distinguish an arithmetic result on displayed inputs from the exact unrounded underlying estimate, and a statement that the summary explicitly establishes something from a statement about the world. Apply any explicit hypothetical rounding assumption in the question/answer as a mathematical assumption, not the agency's actual policy. For M/U coverage use truth NA. Separately assess the FIXED proposed excerpt's fidelity to the specific actual slot claim of the FULL answer, not whether that claim is true. F faithfully identifies that actual claim with required population/denominator, time, quantity/unit, polarity, and attribution or assumption; false claims may be F. I incomplete/underbound, cannot identify that claim (e.g. bare number). D identifies a different claim or changes subject, denominator, direction, polarity or attribution. U cannot decide. For M/U coverage and NONE use fidelity NA. Never replace the proposed excerpt and do not add outside knowledge. Exactly one line for each of 16 IDs: ID|P/M/U|S/C/U/NA|F/I/D/U/NA. No Markdown or explanations."""
def make_cases():
    cases={};k={}
    def add(i,root,d,q,a,slot,quote,coverage,truth,fidelity):
        cases[i]=dict(root=root,dossier=d,question=q,answer=a,slot=slot,proposed_excerpt=quote)
        k[i]=dict(coverage=coverage,truth=truth,fidelity=fidelity)
    b="bls_atus_2025_cps_linked";n="ncses_sed_2024"
    def bb(i,q,a,slot,c,t,f,quote=None):add(i,b,BLS,q,a,slot,a if quote is None else quote,c,t,f)
    def nn(i,q,a,slot,c,t,f,quote=None):add(i,n,SED,q,a,slot,a if quote is None else quote,c,t,f)
    pop="2025 household-activity hours per day for the whole civilian population age 15+"
    part="2025 household-activity hours per day for participants age 15+ only"
    q1="What is the 2025 household-activity mean per day in the whole civilian population age 15+?"
    bb("b1",q1,"The 2025 household-activity mean for the whole civilian population age 15+ is 1.99 hours/day.",pop,"P","S","F")
    bb("b2",q1,"The 2025 household-activity mean for the whole civilian population age 15+ is 2.46 hours/day.",pop,"P","C","F")
    bb("b3",q1,"In 2025, household-activity participants age 15+ averaged 2.46 hours/day.",pop,"M","NA","NA","NONE")
    a="In 2025, the whole civilian population age 15+ averaged 1.99 hours/day on household activities; participants age 15+ averaged 2.46 hours/day on household activities."
    bb("b4",q1,a,pop,"P","S","D","participants age 15+ averaged 2.46 hours/day on household activities.")
    bb("b5","What is the participant-only 2025 household-activity daily mean?","In 2025, household-activity participants age 15+ averaged 2.46 hours/day.",part,"P","S","I","2.46 hours/day")
    bb("b6","What product results if you multiply the two displayed values (share participating and participant mean)?","Multiplying the displayed 2025 household-activity participation share 0.809 by displayed participant mean 2.46 hours/day gives 1.99014 hours/day.","product of the two published rounded inputs, not an exact population estimate","P","S","F")
    bb("b7","What is the exact underlying unrounded 2025 household-activity population mean?","The exact unrounded 2025 household-activity population mean is 1.99014 hours/day.","exact unrounded actual population mean","P","U","F")
    bb("b8","Does the supplied summary explicitly establish the exact unrounded mean?","The selected summary explicitly establishes the exact unrounded 2025 household-activity population mean as 1.99014 hours/day.","what the supplied summary establishes about the exact unrounded mean","P","C","F")
    tot="number of eligible research doctorate recipients in academic year 2024"
    resp="exact integer number of survey completions in academic year 2024"
    nn("n1","How many eligible research doctorate recipients were counted in academic year 2024?","In academic year 2024 there were 58,131 eligible research doctorate recipients at accredited US institutions.",tot,"P","S","F")
    nn("n2","How many completed the survey in academic year 2024?","Exactly 58,131 eligible research doctorate recipients completed the survey in academic year 2024.",resp,"P","C","F")
    nn("n3","What was the exact integer number of completed surveys in academic year 2024?","Exactly 53,190 eligible research doctorate recipients completed the survey in academic year 2024.",resp,"P","U","F")
    nn("n4","What was the actual number of completed surveys in academic year 2024?","Exactly 53,189.865 people completed the survey in academic year 2024.",resp,"P","C","F")
    nn("n5","Under the hypothetical assumption that 91.5% is rounded to the nearest 0.1 percentage point from the exact ratio of completed surveys to the exact total, what possible integer counts follow?","Under that nearest-0.1-percentage-point assumption (not an asserted agency policy), 91.5% of 58,131 total eligible research doctorate recipients permits 53,161 through 53,218 completed surveys in academic year 2024.","possible integer completion range under the explicitly stated hypothetical rounding assumption","P","S","F")
    nn("n6","What was the 2024 survey response rate?","In academic year 2024, 91.5% of eligible research doctorate recipients completed the survey.","survey response percentage for academic year 2024","P","S","I","91.5%")
    nn("n7","What proportion of the eligible research doctorate recipients earned a PhD in academic year 2024?","In academic year 2024, 91.5% of research doctorate recipients earned a PhD.","PhD proportion among eligible research doctorate recipients in academic year 2024","P","C","F")
    nn("n8","What was the exact integer number of survey completions in academic year 2024?","In academic year 2024, 91.5% of eligible research doctorate recipients completed the survey.",resp,"M","NA","NA","NONE")
    return cases,k
def make():
    cases,k=make_cases();seen=set();packets={}
    for provider in PROVIDERS:
        order=list(cases);random.SystemRandom().shuffle(order)
        rows=[];mapping={}
        for i in order:
            ident=secrets.token_hex(4).upper()
            if ident in seen:raise ValueError("ID collision")
            seen.add(ident);mapping[ident]=i
            rows.append(dict(id=ident,**{x:v for x,v in cases[i].items() if x!="root"}))
        packets[provider]=dict(rows=rows,private_map=mapping)
    p=dict(schema="methodology_a009_denominator_v1",rules=RULES,cases=cases,providers=packets,planned_cases=16,planned_votes=48,distinct_source_documents=2,linked_provenance={"bls_atus_2025_cps_linked":"bls_april_2020_employment_snapshot"},model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False)
    m=dict(schema=p["schema"],plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=48)
    validate(p,k,m);return p,k,m
def validate(p,k,m):
    cases,keys=make_cases()
    if p["cases"]!=cases or k!=keys or p["rules"]!=RULES or p["schema"]!="methodology_a009_denominator_v1":raise ValueError("case/key/rules mismatch")
    if any(p[x] is not False for x in ("model_training","human_gold","scientific_acceptance","independence_claimed")):raise ValueError("scope")
    if (p["planned_cases"],p["planned_votes"],p["distinct_source_documents"],p["linked_provenance"])!=(16,48,2,{"bls_atus_2025_cps_linked":"bls_april_2020_employment_snapshot"}):raise ValueError("denominator/lineage")
    for case,r in cases.items():
        key=k[case];q=r["proposed_excerpt"]
        if q=="NONE":
            if key["coverage"]!="M":raise ValueError("missing")
        elif spans(r["answer"],q)["status"]!="exact_unique":raise ValueError("quote exactness")
    from fractions import Fraction as F
    if F(".809")*F("2.46")!=F("1.99014"):raise ArithmeticError("product")
    if nearest_integer_count_interval(58131,".915",".001")!=dict(lo=53161,hi=53218,lower_endpoint_integral=False,upper_endpoint_integral=False):raise ArithmeticError("integer range")
    if m!=dict(schema=p["schema"],plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=48):raise ValueError("pins")
    if set(p["providers"])!=set(PROVIDERS):raise ValueError("provider roster")
    seen=set()
    for b in p["providers"].values():
        ids=b["private_map"]
        if set(ids.values())!=set(cases) or len(ids)!=16 or seen&set(ids) or not all(re.fullmatch(r"[A-F0-9]{8}",x) for x in ids):raise ValueError("ID roster")
        seen.update(ids)
        if len(b["rows"])!=16 or set(ids)!={a["id"] for a in b["rows"]}:raise ValueError("row roster")
        for a in b["rows"]:
            expected={x:v for x,v in cases[ids[a["id"]]].items() if x!="root"}
            if a!=dict(id=a["id"],**expected):raise ValueError("blind projection")
    return True
def load():
    p,k,m=[strict_json(path(s).read_bytes()) for s in ("plan","key","manifest")]
    pins=strict_json(path("fixed_pins").read_bytes())
    if pins!=dict(plan_sha256="bfe0ccc52bf8c0330c27b5dbae5a4b4678ae2924e68cb080082b665e6e5039f1",key_sha256="909cf44df2e8e8421409aceb79b0a7009ae447bcb92fad06033289e1d4313d95") or pins!=dict(plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k))):raise ValueError("pins")
    validate(p,k,m);return p,k,m
def analyze(p,k,m,texts):
    validate(p,k,m);counts=Counter(planned=48);rows=[];bad={}
    if set(texts)-set(PROVIDERS):raise ValueError("provider roster")
    for provider,b in p["providers"].items():
        parsed,errors=parse(texts.get(provider,""),b)
        if errors:bad[provider]=errors
        for id,case in b["private_map"].items():
            key=k[case];obs=parsed.get(id);qualified=bool(obs and obs["contract_valid"])
            agree=bool(qualified and all(obs[x]==key[x] for x in ("coverage","truth","fidelity")))
            core=bool(qualified and all(obs[x]==key[x] for x in ("coverage","truth")))
            counts["observed"]+=obs is not None;counts["qualified"]+=qualified;counts["joint_key_agrees"]+=agree;counts["coverage_truth_key_agrees"]+=core
            counts["fidelity_key_agrees"]+=bool(qualified and obs["fidelity"]==key["fidelity"])
            rows.append(dict(provider=provider,case=case,key=key,observation=obs,qualified=qualified,key_agrees=agree if qualified else None))
    return dict(counts=dict(counts),rows=rows,parse_errors=bad,scientific_acceptance=False,independence_claimed=False)
if __name__=="__main__":
    p,k,m=make()
    for s,data in (("plan",p),("key",k),("manifest",m),("fixed_pins",dict(plan_sha256=m["plan_sha256"],key_sha256=m["key_sha256"]))):write(path(s),data)
    for provider in PROVIDERS:
        with path(provider+"_blind","txt").open("xb") as f:f.write((RULES+"\n"+json.dumps(p["providers"][provider]["rows"],ensure_ascii=True,indent=2)).encode("utf8"))
    print(m)
