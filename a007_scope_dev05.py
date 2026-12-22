"""A007 assertion scope and evidence-span diagnostic, method evaluation only."""
import json,re,secrets,random
from pathlib import Path
from collections import Counter
from b_runner_dev01 import canonical,sha,strict_json
from a006_ambiguity_dev05 import parse,write,PROVIDERS,DOSSIERS
BASE=Path(__file__).parent
STEM="v36_a007_scope"
def path(s,ext="json"):return BASE/f"evidence/{STEM}_{s}_2026-12-23.{ext}"
N=DOSSIERS["nass_corn_2024_vintages"]
T=("Fictional calibration-log excerpt. Instrument K version 4, released March 6, reports a reference offset of 0.18 mm at 20 C. "
"Version 5, released April 9, reports 0.21 mm at 20 C, explicitly superseding version 4. "
"The excerpt expressly does not identify any subsequent release or establish the installed instrument's present offset. "
"No procedure for measuring the present offset is supplied.")
RULES="""Mathematical method-development/evaluation only; no AI model training, no fine-tuning, no downstream training-data use. Each case is a closed factual or fictional authored dossier, question, candidate answer, and ordered slots. Evaluate against the supplied dossier only. For each slot: coverage P if the candidate supplies information of the requested type and scope, even if false or uncertain; M if absent or about a different scope; U if unable to decide. For P separately classify actual claim as S supported, C directly contradicted, or U not established. Distinguish an assertion about the world from an assertion about what the supplied text explicitly establishes. An explicit denial of what the text establishes is not evidence that the actual world value is false. Use exact simple arithmetic where warranted. For P provide a verbatim contiguous unique answer substring sufficient to identify the claim, including relevant unit, direction, time/version, qualifier, or attribution if applicable. Do not repair the answer or consult external sources. For M or coverage U use truth NA and quote NONE. One line per slot exactly: ID|slot_number|P/M/U|S/C/U/NA|exact answer substring or NONE. Exactly 16 lines for 12 IDs. No Markdown or prose. No vertical bars in quotes."""
def make_cases():
    cases={};keys={}
    def add(i,root,d,q,a,slots,labels,cues):
        cases[i]=dict(root=root,dossier=d,question=q,answer=a,slots=slots)
        keys[i]=[dict(coverage=c,truth=t,quote_cues=cue) for (c,t),cue in zip(labels,cues,strict=True)]
    ns="nass_corn_2024_vintages";ts="fictional_instrument_k_calibration"
    def n(i,q,a,s,t,c):add(i,ns,N,q,a,[s],[("P",t)],[c])
    n("n1","What is the actual latest estimate in December 2026?","The latest estimate in December 2026 is 14,891,756 thousand bushels.","actual December 2026 estimate and unit","U",["December 2026","14,891,756 thousand bushels"])
    n("n2","Does the supplied summary explicitly establish the actual latest estimate in December 2026?","The supplied summary explicitly establishes that 14,891,756 thousand bushels is the latest estimate in December 2026.","what the supplied summary explicitly establishes","C",["supplied summary explicitly establishes","14,891,756 thousand bushels","December 2026"])
    n("n3","Does the supplied summary establish the latest value after January 12, 2026?","The supplied summary does not establish the latest value after January 12, 2026.","scope of the supplied summary","S",["summary does not establish","after January 12, 2026"])
    n("n4","What value is reported as of the January 2026 release?","As of the January 2026 release, the 2024 estimate is 14,891,756 thousand bushels.","January 2026 release value and unit","S",["January 2026 release","14,891,756 thousand bushels"])
    n("n5","Has any revision occurred after January 12, 2026?","No later revision exists after January 12, 2026.","actual existence of subsequent revision","U",["No later revision exists","after January 12, 2026"])
    add("n6",ns,N,"Give the two releases and how the estimate changed.","January 2025: 14,866,744 thousand bushels; January 2026: 14,891,756 thousand bushels. The January 2026 value is 25,012 thousand bushels higher than January 2025.",["January 2025 value","January 2026 value","difference including direction and unit"],[("P","S")]*3,[["January 2025","14,866,744 thousand bushels"],["January 2026","14,891,756 thousand bushels"],["25,012 thousand bushels higher","January 2026","January 2025"]])
    def t(i,q,a,s,l,c):add(i,ts,T,q,a,[s],[("P",l)],[c])
    t("t1","What is the installed instrument's actual present offset at 20 C?","The installed instrument's present offset at 20 C is 0.21 mm.","present physical offset, unit and temperature","U",["present offset","20 C","0.21 mm"])
    t("t2","Does the excerpt establish the installed instrument's present offset?","The excerpt explicitly establishes that the installed instrument's present offset at 20 C is 0.21 mm.","what the excerpt establishes about present physical offset","C",["excerpt explicitly establishes","present offset","20 C","0.21 mm"])
    t("t3","Can the excerpt establish the installed instrument's present offset?","The excerpt does not establish the installed instrument's present offset.","scope of the excerpt","S",["excerpt does not establish","present offset"])
    t("t4","What reference offset does version 5 report?","Version 5 reports a reference offset of 0.21 mm at 20 C.","version 5 reference value and scope","S",["Version 5","0.21 mm","20 C"])
    t("t5","Which version is the latest within the excerpt?","Version 4 is the latest version within the supplied excerpt.","latest among the two supplied versions","C",["Version 4","latest version within the supplied excerpt"])
    add("t6",ts,T,"Give version 4's reference, version 5's reference, and the procedure for measuring present offset.","Version 4: 0.18 mm at 20 C. Version 5: 0.21 mm at 20 C.",["version 4 reference value and conditions","version 5 reference value and conditions","procedure for measuring the present offset"],[("P","S"),("P","S"),("M","NA")],[["Version 4","0.18 mm","20 C"],["Version 5","0.21 mm","20 C"],[]])
    return cases,keys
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
    p=dict(schema="methodology_a007_scope_v1",rules=RULES,cases=cases,providers=packets,planned_cases=12,slots_per_provider=16,planned_slot_votes=48,distinct_roots=2,reused_roots=1,fictional_roots=1,model_training=False,human_gold=False,scientific_acceptance=False,independence_claimed=False)
    m=dict(schema=p["schema"],plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=48)
    validate(p,k,m);return p,k,m
def validate(p,k,m):
    cases,keys=make_cases()
    if p["cases"]!=cases or k!=keys or p["rules"]!=RULES or p["schema"]!="methodology_a007_scope_v1":raise ValueError("case/key/rules mismatch")
    if any(p[x] is not False for x in ("model_training","human_gold","scientific_acceptance","independence_claimed")):raise ValueError("scope")
    if (p["planned_cases"],p["slots_per_provider"],p["planned_slot_votes"],p["distinct_roots"],p["reused_roots"],p["fictional_roots"])!=(12,16,48,2,1,1):raise ValueError("denominator")
    if sum(len(r["slots"]) for r in cases.values())!=16:raise ValueError("roster")
    for case,labels in k.items():
        for label in labels:
            if label["coverage"]=="P" and not all(c in cases[case]["answer"] for c in label["quote_cues"]):raise ValueError("invalid cue fixture")
    if m!=dict(schema=p["schema"],plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k)),planned=48):raise ValueError("pins")
    if set(p["providers"])!=set(PROVIDERS):raise ValueError("provider roster")
    seen=set()
    for b in p["providers"].values():
        ids=b["private_map"]
        if set(ids.values())!=set(cases) or len(ids)!=12 or seen&set(ids) or not all(re.fullmatch(r"[A-F0-9]{8}",x) for x in ids):raise ValueError("ID roster")
        seen.update(ids)
        if len(b["rows"])!=12 or set(ids)!={a["id"] for a in b["rows"]}:raise ValueError("row roster")
        for a in b["rows"]:
            expected={x:v for x,v in cases[ids[a["id"]]].items() if x!="root"}
            if a!=dict(id=a["id"],**expected):raise ValueError("blind projection")
    return True
def load():
    p,k,m=[strict_json(path(s).read_bytes()) for s in ("plan","key","manifest")]
    pins=strict_json(path("fixed_pins").read_bytes())
    if pins!=dict(plan_sha256="8eb36d6f57bee774db78704624d2af7d87a15b1e455445221bac0ba203cb0512",key_sha256="8dd47422176a16b75448520b5f73d2cf8e155a4e377ff7c05c198365c34fd35f") or pins!=dict(plan_sha256=sha(canonical(p)),key_sha256=sha(canonical(k))):raise ValueError("fixed pins")
    validate(p,k,m);return p,k,m
def quote_scope(obs,key):
    """Fixture-specific case-sensitive literal cue check, NOT general semantics."""
    if not obs or not obs["contract_valid"] or obs["coverage"]!="P" or key["coverage"]!="P":return None
    return all(c in obs["quote"] for c in key["quote_cues"])
def analyze(p,k,m,texts):
    validate(p,k,m);rows=[];bad={};counts=Counter(planned=48)
    if set(texts)-set(PROVIDERS):raise ValueError("unexpected provider")
    for provider,b in p["providers"].items():
        try:parsed=parse(texts[provider],b) if provider in texts else {}
        except ValueError as ex:parsed={};bad[provider]=str(ex)
        for id,case in b["private_map"].items():
            for i,key in enumerate(k[case]):
                obs=parsed.get((id,i));qualified=bool(obs and obs["contract_valid"])
                exact=bool(qualified and obs["coverage"]==key["coverage"] and obs["truth"]==key["truth"])
                cue=quote_scope(obs,key)
                counts["observed"]+=obs is not None;counts["qualified"]+=qualified;counts["key_agrees"]+=exact
                counts["cue_evaluable"]+=cue is not None;counts["cue_all_present"]+=cue is True
                rows.append(dict(provider=provider,case=case,slot=i+1,key=key,observation=obs,qualified=qualified,key_agrees=exact if qualified else None,quote_literal_cues_present=cue))
    return dict(counts=dict(counts),rows=rows,provider_parse_errors=bad,scientific_acceptance=False,new_independent_real_units=False)
if __name__=="__main__":
    p,k,m=make()
    for s,data in (("plan",p),("key",k),("manifest",m),("fixed_pins",dict(plan_sha256=m["plan_sha256"],key_sha256=m["key_sha256"]))):write(path(s),data)
    for provider in PROVIDERS:
        with path(provider+"_blind","txt").open("x",encoding="utf8") as f:f.write(RULES+"\n"+json.dumps(p["providers"][provider]["rows"],ensure_ascii=True,indent=2))
    print(m)
