"""Verifiable A012 prospective fixed inputs and unified append-only seen screening."""
from pathlib import Path
import json
from a012_atomic_candidate import build as candidate_build,ROOT
from b_runner_dev01 import canonical,sha,strict_json
from eval_exclusion_reference import digest,evaluate
from seen_content_delta_dev07 import evaluate_latest
from seen_content_delta_dev11 import verify as prior_verify,PATH as PRIOR_PATH

BASE=Path(__file__).parent
ART=BASE/"evidence/a012_atomic"
CANDIDATE_PIN="f465e95fb7a7e589b17a63344f5c42aeb6e3529ea725bb7b6a88c798160887bf"
BLIND_PIN="1522c8dd5b4f06ecfad6ab2414dd581a15b1c8462513bc964ef2b7468fb6b0f3"
PRIOR_PIN="342cc0a5c820ecf718ad8f7e1b10eea4a4683a7987852706cfc9c00a0a9cd6af"
TEMPLATE="a012_atomic_coverage_dev14"
OUT=BASE/"evidence/v36_seen_content_delta_dev14_2026-12-23.json"
PIN="1abb14031951e2e48bd5ca59a0c19fc511f93a80a4ce87287eadb1893f4b4b30"
def pinned(path,pin):
    b=path.read_bytes()
    if sha(b)!=pin:raise ValueError("digest:"+path.name)
    return b
def verify_candidate():
    d=strict_json(pinned(ART/"a012_atomic_candidate.json",CANDIDATE_PIN))
    # JSON-normalize tuples but never change the frozen authored input bytes.
    if d!=strict_json(canonical(candidate_build())):raise ValueError("candidate mismatch")
    b=strict_json(pinned(ART/"a012_blind_draft.json",BLIND_PIN))
    if b["candidate_sha256"]!=CANDIDATE_PIN or set(b["packets"])!={"qwen","deepseek","studio"}:raise ValueError("packet roster")
    expected={x["id"]:{k:x[k] for k in ("question","answer","slots")} for x in d["candidates"]}
    all_ids=set()
    rules=[]
    for p,r in b["packets"].items():
        if r["file"]!=p+"_a012.txt" or r["planned"]!=32:raise ValueError("packet metadata")
        s=pinned(ART/r["file"],r["sha256"]).decode("utf8")
        prefix,body=s.split("\nITEMS:\n",1)
        if not prefix.endswith(d["dossier"]):raise ValueError("dossier mismatch")
        rules.append(prefix)
        items=strict_json(body.encode())
        seen=set();rev=r["private_map"]
        for item in items:
            if set(item)!={"id","question","answer","slots"}:raise ValueError("public item fields")
            id=item["id"];orig=rev[id]
            if id in all_ids or orig in seen or orig not in expected:raise ValueError("blind ID")
            all_ids.add(id);seen.add(orig)
            if {k:item[k] for k in ("question","answer","slots")}!=expected[orig]:raise ValueError("packet mismatch")
        if seen!=set(expected) or len(rev)!=16:raise ValueError("missing case")
    if len(set(rules))!=1 or len(all_ids)!=48:raise ValueError("rubric/id mismatch")
    return d,b,rules[0]
def build():
    if sha(PRIOR_PATH.read_bytes())!=PRIOR_PIN:raise ValueError("prior delta pin")
    prior=prior_verify();d,b,rules=verify_candidate()
    texts={d["dossier"],rules,TEMPLATE}
    for x in d["candidates"]:
        texts.add(x["question"]);texts.add(x["answer"])
        texts.add(x["question"]+"\n"+x["answer"])
    block=dict(root=ROOT,group="a012_synthetic_atomic_seen",aliases=[],urls=[],
        normalized_content_sha256=sorted({digest(t) for t in texts}),templates=[TEMPLATE],core=False,scientific_admission=False)
    return dict(schema="methodology_seen_delta_dev14_v1",prior_delta_sha256=PRIOR_PIN,
        candidate_sha256=CANDIDATE_PIN,blind_sha256=BLIND_PIN,new_block=block,
        known_roots=prior["known_roots"]+1,known_components=prior["known_components"]+1,
        known_cross_root_edges_added=[],independence_claimed=False,scientific_acceptance=False,model_training=False)
def verify():
    o=strict_json(pinned(OUT,PIN))
    if o!=build():raise ValueError("delta mismatch")
    return o
def evaluate_current(candidate):
    # dev07 evaluator retains historical lineage propagation; append disjoint known roots explicitly.
    old=evaluate_latest(candidate)
    p=prior_verify();n=verify()
    new=evaluate(candidate,{"blocks":[p["new_block"],n["new_block"]]})
    direct=set(old["direct_collisions"])|set(new["collisions"])
    return dict(excluded=bool(direct),direct_collisions=sorted(direct),
        linked_collisions=sorted(set(old["linked_collisions"])-direct),
        independence_verified=False,admitted=False)
if __name__=="__main__":
    d=build();raw=canonical(d);OUT.open("xb").write(raw);print(sha(raw),d["known_roots"],d["known_components"])
