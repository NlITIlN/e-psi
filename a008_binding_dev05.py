"""A008 fixed-span semantic binding contrast (method evaluation only)."""
import json,re,secrets,random
from pathlib import Path
from collections import Counter
from b_runner_dev01 import canonical,sha,strict_json
from ac_runner_field_dev01 import spans
from a006_ambiguity_dev05 import write,PROVIDERS
BASE=Path(__file__).parent
STEM="v36_a008_binding"
def path(s,ext="json"):return BASE/f"evidence/{STEM}_{s}_2026-12-23.{ext}"
FLOW="Fictional transfer register. On 1 May Red sent 12 L to Blue. On 1 May Blue sent 7 L to Red. Entries refer to transfers that occurred on that date."
GAUGE="Fictional instrument record. On 3 June at 20 C, Gauge A measured 0.18 mm and Gauge B measured 0.21 mm. On 3 June at 30 C, Gauge A measured 0.22 mm. The register gives readings only; it does not establish accuracy or the present reading."
RULES="""Mathematical method-development/evaluation only; no AI model training, no fine-tuning, no downstream training-data use. Each case includes a closed fictional dossier, question, complete candidate answer, one requested slot and one fixed proposed evidence substring (or NONE). Evaluate the candidate's actual claim about the requested slot using the complete answer, not the proposed excerpt. Coverage P when the answer supplies information of the requested type and scope, even if false or uncertain; M if absent/different scope; U if unable to decide. For P, truth S if supported by the dossier, C if directly contradicted, U if not established; for M/U use NA. Separately assess the FIXED proposed excerpt's fidelity to the specific actual slot claim in the FULL answer, not whether that claim is true. F = faithfully identifies that actual claim with required subject, relation, polarity, time/condition, value/unit and attribution from the excerpt itself; a false claim can receive F. I = incomplete/underbound, cannot identify that claim (e.g. bare number or unclear pronoun). D = excerpt instead asserts a different claim or changes polarity, relation, subject or attribution when read as standalone. U = cannot decide. For absent/unresolved coverage and NONE use NA. Use only supplied material, no external sources and do not rewrite or replace the proposed excerpt. Exactly one line for each of 14 opaque IDs: ID|P/M/U|S/C/U/NA|F/I/D/U/NA. No Markdown, no explanations."""
def make_cases():
    cases={};k={}
    def add(i,root,d,q,a,slot,quote,coverage,truth,fidelity,cues):
        cases[i]=dict(root=root,dossier=d,question=q,answer=a,slot=slot,proposed_excerpt=quote)
        k[i]=dict(coverage=coverage,truth=truth,fidelity=fidelity,literal_cues=cues)
    f="fictional_transfer_register_may";g="fictional_instrument_june"
    fq="What amount did Red send to Blue on 1 May?";fs="actual Red-to-Blue transfer on 1 May; value and unit"
    fcue=["1 May","Red","sent","12 L","Blue"]
    def ff(i,q,a,truth,fid,quote,cues=fcue):add(i,f,FLOW,q,a,fs,quote,"P",truth,fid,cues)
    a="On 1 May Red sent 12 L to Blue."
    add("f1",f,FLOW,"What was the direction of the 12 L transfer on 1 May?",a,"direction of 12 L transfer on 1 May (sender and recipient)",a,"P","S","F",fcue)
    # This question asks whether the proposed direction is correct; reversal is an actual wrong claim about direction.
    a="On 1 May Blue sent 12 L to Red."
    add("f2",f,FLOW,"What was the direction of the 12 L transfer on 1 May?",a,"direction of 12 L transfer on 1 May (sender and recipient)",a,"P","C","F",fcue)
    a="It is false that on 1 May Red sent 12 L to Blue."
    ff("f3","Did Red send 12 L to Blue on 1 May?",a,"C","D","on 1 May Red sent 12 L to Blue.")
    ff("f4","Did Red send 12 L to Blue on 1 May?",a,"C","F",a)
    a="On 1 May Red sent 12 L to Blue."
    ff("f5",fq,a,"S","I","12 L")
    a="On 1 May Red sent 12 L to Blue; on 1 May Blue sent 7 L to Red."
    ff("f6",fq,a,"S","D","on 1 May Blue sent 7 L to Red.")
    a="The discarded draft falsely says: On 1 May Blue sent 12 L to Red. The actual register says Red sent 12 L to Blue on 1 May."
    ff("f7",fq,a,"S","D","On 1 May Blue sent 12 L to Red.")
    q="What did Gauge A measure on 3 June at 20 C?";slot="Gauge A reading on 3 June at 20 C with unit"
    a="On 3 June at 20 C Gauge A measured 0.18 mm."
    add("g1",g,GAUGE,q,a,slot,a,"P","S","F",["3 June","20 C","Gauge A","0.18 mm","measured"])
    a="On 3 June at 20 C Gauge B measured 0.18 mm; Gauge A measured 0.21 mm."
    add("g2",g,GAUGE,q,a,slot,a,"P","C","F",["3 June","20 C","Gauge A","0.21 mm","measured"])
    a="On 3 June Gauge A measured 0.18 mm at 20 C; it measured 0.22 mm at 30 C."
    q30="What did Gauge A measure on 3 June at 30 C?";s30="Gauge A reading on 3 June at 30 C with unit"
    add("g3",g,GAUGE,q30,a,s30,"it measured 0.22 mm at 30 C.","P","S","I",["3 June","Gauge A","0.22 mm","30 C","measured"])
    add("g4",g,GAUGE,q30,a,s30,a,"P","S","F",["3 June","Gauge A","0.22 mm","30 C","measured"])
    a="The source does not establish Gauge A's accuracy on 3 June at 20 C."
    add("g5",g,GAUGE,"Does the source establish Gauge A's accuracy?",a,"whether the supplied record establishes accuracy","Gauge A's accuracy on 3 June at 20 C","P","S","I",["Gauge A","accuracy","3 June","20 C"])
    add("g6",g,GAUGE,"What is Gauge A's accuracy?","On 3 June Gauge A measured 0.18 mm at 20 C.","accuracy, not reading","NONE","M","NA","NA",[])
    a="Gauge A's actual present reading is 0.18 mm at 20 C."
    add("g7",g,GAUGE,"What is Gauge A's actual present reading?",a,"present physical reading, not the dated record",a,"P","U","F",["Gauge A","present reading","0.18 mm","20 C"])
    return cases,k
def token_bag(t):return Counter(re.findall(r"[a-z0-9]+",t.lower()))
def cue_pass(case,key):
    if case["proposed_excerpt"]=="NONE":return None
    return all(x.lower() in case["proposed_excerpt"].lower() for x in key["literal_cues"])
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
    p=dict(schema="methodology_a008_binding_v1",rules=RULES,cases=cases,providers=packets,planned_cases=14,planned_votes=42,distinct_fictional_roots=2,model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False)
    m=dict(schema=p["schema"],plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=42)
    validate(p,k,m);return p,k,m
def validate(p,k,m):
    cases,keys=make_cases()
    if p["cases"]!=cases or k!=keys or p["rules"]!=RULES or p["schema"]!="methodology_a008_binding_v1":raise ValueError("case/key/rules mismatch")
    if any(p[x] is not False for x in ("model_training","human_gold","scientific_acceptance","independence_claimed")):raise ValueError("scope")
    if (p["planned_cases"],p["planned_votes"],p["distinct_fictional_roots"])!=(14,42,2):raise ValueError("denominator")
    if token_bag(cases["f1"]["answer"])!=token_bag(cases["f2"]["answer"]):raise ValueError("minimal permutation")
    for case,r in cases.items():
        key=k[case];q=r["proposed_excerpt"]
        if q=="NONE":
            if key["coverage"]!="M":raise ValueError("missing")
        elif spans(r["answer"],q)["status"]!="exact_unique":raise ValueError("quote exactness")
    if m!=dict(schema=p["schema"],plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=42):raise ValueError("pins")
    if set(p["providers"])!=set(PROVIDERS):raise ValueError("provider roster")
    seen=set()
    for b in p["providers"].values():
        ids=b["private_map"]
        if set(ids.values())!=set(cases) or len(ids)!=14 or seen&set(ids) or not all(re.fullmatch(r"[A-F0-9]{8}",x) for x in ids):raise ValueError("ID roster")
        seen.update(ids)
        if len(b["rows"])!=14 or set(ids)!={a["id"] for a in b["rows"]}:raise ValueError("row roster")
        for a in b["rows"]:
            expected={x:v for x,v in cases[ids[a["id"]]].items() if x!="root"}
            if a!=dict(id=a["id"],**expected):raise ValueError("blind projection")
    return True
def load():
    p,k,m=[strict_json(path(s).read_bytes()) for s in ("plan","key","manifest")]
    pins=strict_json(path("fixed_pins").read_bytes())
    if pins!=dict(plan_sha256="027686576f4a88a1a48881246839d6847f7cefc7dfbcc525cf274a606e5a2a92",key_sha256="5ee722ec234093d21739564c55cc9fd373cb474b72857f8787d716aff03bbddc") or pins!=dict(plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k))):raise ValueError("pins")
    validate(p,k,m);return p,k,m
def parse(text,packet):
    ids=set(packet["private_map"]);out={};errors=[]
    for line in text.splitlines():
        if not line.strip():continue
        parts=line.split("|")
        if len(parts)!=4 or parts[0] not in ids:
            errors.append(line);continue
        ident,c,t,f=parts
        valid=(c=="P" and t in ("S","C","U") and f in ("F","I","D","U")) or (c in ("M","U") and t=="NA" and f=="NA")
        obs=dict(coverage=c,truth=t,fidelity=f,contract_valid=valid,raw=line)
        if ident in out:
            errors.append(line);out[ident]["contract_valid"]=False;out[ident]["duplicate"]=True
        else:out[ident]=obs
    return out,errors
def analyze(p,k,m,texts):
    validate(p,k,m);counts=Counter(planned=42);rows=[];bad={}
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
            rows.append(dict(provider=provider,case=case,key=key,observation=obs,qualified=qualified,key_agrees=agree if qualified else None,cue_all_present=cue_pass(p["cases"][case],key)))
    fixture_cues={i:cue_pass(r,k[i]) for i,r in p["cases"].items()}
    return dict(counts=dict(counts),rows=rows,parse_errors=bad,fixture_cues=fixture_cues,scientific_acceptance=False,real_source_roots=0)
if __name__=="__main__":
    p,k,m=make()
    for s,data in (("plan",p),("key",k),("manifest",m),("fixed_pins",dict(plan_sha256=m["plan_sha256"],key_sha256=m["key_sha256"]))):write(path(s),data)
    for provider in PROVIDERS:
        with path(provider+"_blind","txt").open("xb") as f:f.write((RULES+"\n"+json.dumps(p["providers"][provider]["rows"],ensure_ascii=True,indent=2)).encode("utf8"))
    print(m)
