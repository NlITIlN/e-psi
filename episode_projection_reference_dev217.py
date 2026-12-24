"""Independent labeled-slot census oracle for synthetic episode projections."""
from fractions import Fraction as F
from itertools import product
import json,hashlib
from episode_projection_dev216 import project,sha,SCHEMA

def choices(n):
    yield ("unreceived",tuple("absent" for _ in range(n)),0)
    for slots in product(("absent","recognized_only","structural_only","qualified"),repeat=n):
        for state,error in product(("partial","final"),range(2)):
            yield state,slots,error

def build_fixture(ns,roster):
    ep=dict(episode_id="fictional-enumeration",scope="method-development/evaluation",basis="Fictional bounded slot roster",
        alternative="Absence does not imply semantic failure",next_check="Resolve missing receipts",packets=[])
    sources={};obs=[];received=[];missing=[];partial=[];final=[];N=sum(ns)
    recognized=qualified=gated=0
    for j,(n,(state,slots,error)) in enumerate(zip(ns,roster,strict=True)):
        pid=f"fictional-packet-{j}";sid=f"fictional-source-{j}"
        ep["packets"].append(dict(packet_id=pid,source_id=sid,planned=n))
        if state=="unreceived":
            missing.append(pid);continue
        received.append(pid)
        if state=="partial":partial.append(pid)
        else:final.append(pid)
        # Direct per-slot indicators independent of PacketState and summary.
        r=len([x for x in slots if x!="absent"])
        st=len([x for x in slots if x in ("structural_only","qualified")])
        q=slots.count("qualified")
        recognized+=r;qualified+=q
        if state=="final" and error==0 and all(x=="qualified" for x in slots):gated+=n
        record=dict(packet_id=pid,observed=r,structural=st,qualified=q,errors=error,state=state)
        text=json.dumps(record,sort_keys=True,separators=(",",":"),ensure_ascii=False)
        source="\U0001F311\u00e9 "+text+" end"
        sources[sid]=source
        obs.append(dict(record,quote=dict(source_id=sid,sha256=hashlib.sha256(source.encode()).hexdigest(),start=3,end=3+len(text),quote=text)))
    p=dict(schema=SCHEMA,component_scope="technical_packet_coverage_only",representation="counts_over_planned_or_received_denominator",episode=ep)
    h=dict(plan=sha(p),sources=sha(sources),observations=sha(obs))
    expected=dict(received=received,missing=missing,partial=partial,final=final,counts=((recognized,N),(qualified,N),(qualified,recognized),(gated,N)))
    return p,sources,obs,h,expected

def verify():
    cases=no_rows=zero_packet_received=partial_full=final_full_with_error=0
    suites=[]
    for ns in ((1,1),(1,2),(2,2)):
        ncases=0
        for roster in product(*(tuple(choices(n)) for n in ns)):
            p,s,o,h,e=build_fixture(ns,roster);z=project(p,s,o,h);u=z["user_card"];r=z["research_card"]
            assert u["unreceived_packets"]==r["missing"]==e["missing"]
            assert u["partial_packets"]==r["partial"]==e["partial"]
            assert set(u["quotes"])==set(e["received"])
            assert r["source_text"]==s and r["raw_observations"]==o
            assert u["semantic_assessment"]["state"]=="unknown" and u["semantic_assessment"]["value"] is None
            assert r["semantic_assessment"]==u["semantic_assessment"]
            assert not r["scientific_admission"] and not u["scientific_admission"]
            assert not r["intervals_available"] and r["historical_ids_closed"]==0
            assert "source_text" not in u and "raw_observations" not in u
            assert sha(u)==z["manifest"]["user_sha256"] and sha(r)==z["manifest"]["research_sha256"]
            for key,(a,b) in zip(("received_coverage","qualified_planned","qualified_given_received","packet_gated_planned"),e["counts"],strict=True):
                x=u["components"][key]
                assert x==r["components"][key]
                assert (x["numerator"],x["denominator"],x["value"])==(a,b,str(F(a,b)) if b else None)
                assert x["state"]==("observed" if b else "undefined") and x["interval"] is None
                assert x["evidence_packet_ids"]==e["received"] and x["missing_packet_ids"]==e["missing"]
            no_rows+=e["counts"][0][0]==0
            zero_packet_received+=any(state!="unreceived" and all(x=="absent" for x in slots) for state,slots,_ in roster)
            partial_full+=any(state=="partial" and all(x=="qualified" for x in slots) for state,slots,_ in roster)
            final_full_with_error+=any(state=="final" and error and all(x=="qualified" for x in slots) for state,slots,error in roster)
            ncases+=1
        cases+=ncases;suites.append(dict(planned_slots=list(ns),labeled_fixtures=ncases))
    return dict(cases=cases,suites=suites,zero_recognized_cases=no_rows,observed_receipt_with_zero_recognized_cases=zero_packet_received,full_partial_cases=partial_full,full_final_with_error_cases=final_full_with_error,historical_ids_closed=0,scientific_actual_n=0)
if __name__=="__main__":print(verify())
