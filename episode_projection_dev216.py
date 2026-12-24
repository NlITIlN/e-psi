"""Prospective R12 user/research projection of fictional technical packet receipts."""
from copy import deepcopy
from episode_card_dev51 import build as build_lineage,METRICS
from episode_card_dev27 import digest
from static_adapter_dev207 import sha,need
from b_runner_dev01 import canonical

SCHEMA="v37_dev216_fictional_episode_projection_v1"
def validate_inputs(plan,sources,obs,pin):
    need(type(pin) is dict and set(pin)=={"plan","sources","observations"},"external input pins")
    need(sha(plan)==pin["plan"] and sha(sources)==pin["sources"] and sha(obs)==pin["observations"],"input digest")
    need(type(plan) is dict and set(plan)=={"schema","episode","component_scope","representation"} and plan["schema"]==SCHEMA,"outer plan")
    need(plan["component_scope"]=="technical_packet_coverage_only","component scope")
    need(plan["representation"]=="counts_over_planned_or_received_denominator","representation")
    episode=plan["episode"]
    need(type(episode) is dict and set(episode)=={"episode_id","scope","packets","basis","alternative","next_check"} and type(episode["episode_id"]) is str and episode["episode_id"].startswith("fictional-"),"fictional episode")
    need(type(episode["packets"]) is list and all(type(x) is dict and set(x)=={"packet_id","planned","source_id"} and all(type(x[k]) is str and x[k].startswith("fictional-") for k in ("packet_id","source_id")) for x in episode["packets"]),"fictional roster")
    need(type(sources) is dict and type(obs) is list,"input types")
    need(all(type(o) is dict and type(o.get("quote")) is dict and type(o["quote"].get("source_id")) is str for o in obs),"observation source reference")
    expected={o["quote"]["source_id"] for o in obs}
    need(set(sources)==expected,"no unused or hidden source text")
    return episode

def project(plan,sources,obs,pin):
    episode=validate_inputs(plan,sources,obs,pin)
    data=build_lineage(episode,sources,obs)
    # Derived exact excerpt references. Technical quotes attest what was received,
    # never independently validate the semantics of the receipt.
    quote_index={}
    for row in data["raw_lineage"]:
        if row["quote"] is not None:
            quote_index[row["packet_id"]]=row["quote"]
    components={}
    for key in METRICS:
        x=data["components"][key]
        components[key]=dict(state=x["state"],value=x["value"],numerator=x["numerator"],denominator=x["denominator"],interval=None,
            evidence_packet_ids=x["received_packet_ids"],missing_packet_ids=x["unobserved_packet_ids"],
            meaning="technical_coverage_not_semantic_quality",reason=x["reason"])
    missing=[x["packet_id"] for x in data["raw_lineage"] if x["state"]=="unobserved"]
    partial=[x["packet_id"] for x in data["raw_lineage"] if x["state"]=="partial"]
    # No value or probability can be fabricated for the absent semantic reference.
    semantic=dict(state="unknown",value=None,interval=None,reason="independent_semantic_reference_unavailable")
    user=dict(schema_version="3.5-prospective-technical-user-view",scope="method-development/evaluation",episode_id=episode["episode_id"],route="research_only",
        basis=episode["basis"],alternative=episode["alternative"],next_check=episode["next_check"],
        quotes=quote_index,components=components,semantic_assessment=semantic,unreceived_packets=missing,partial_packets=partial,
        statement="Fictional technical receipt census; no conclusion about model intent or factual correctness.",scientific_admission=False)
    research=dict(schema_version="3.5-prospective-technical-research-view",scope="method-development/evaluation",episode_id=episode["episode_id"],route="research_only",
        input_pins=pin,plan=plan,source_text=sources,raw_observations=obs,raw_lineage=data["raw_lineage"],components=components,
        missing=missing,partial=partial,semantic_assessment=semantic,representation=plan["representation"],replay_method="deterministic_exact_packet_census",
        intervals_available=False,logistic_candidate_fitted=False,scientific_admission=False,historical_ids_closed=0,model_training=False)
    # Separate outputs, each deterministic. Digests bind the user projection to
    # research inputs/results without exposing entire source text in that view.
    manifest=dict(schema=SCHEMA,plan_sha256=pin["plan"],research_sha256=sha(research),user_sha256=sha(user),scientific_actual_n=0,historical_ids_closed=0)
    return dict(user_card=deepcopy(user),research_card=deepcopy(research),manifest=manifest)

def validate(candidate,plan,sources,obs,pin):
    need(candidate==project(plan,sources,obs,pin),"projection differs from deterministic reconstruction")
    return True

def fixture(empty=False):
    p=dict(schema=SCHEMA,component_scope="technical_packet_coverage_only",representation="counts_over_planned_or_received_denominator",
        episode=dict(episode_id="fictional-episode-a",scope="method-development/evaluation",basis="Technical packet census of fictional records.",
        alternative="No receipt does not establish semantic error.",next_check="Resolve partial and unreceived packets before semantic review.",
        packets=[dict(packet_id=f"fictional-packet-{i}",source_id=f"fictional-source-{i}",planned=2) for i in ("a","b","c")]))
    sources={};obs=[]
    if not empty:
        for i,state,qual in [("a","final",2),("b","partial",1)]:
            z=dict(packet_id=f"fictional-packet-{i}",observed=2,structural=2,qualified=qual,errors=0,state=state)
            q=canonical(z).decode("utf8");source=f"fictional-source-{i}";s="Fictional prefix \u00e9 \U0001F311\n"+q+"\nFictional suffix";sources[source]=s
            obs.append(dict(z,quote=dict(source_id=source,sha256=digest(s),start=s.index(q),end=s.index(q)+len(q),quote=q)))
    return p,sources,obs,dict(plan=sha(p),sources=sha(sources),observations=sha(obs))
