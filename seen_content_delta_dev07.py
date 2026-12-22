"""Append-only seen-content delta for A010 and B dev07; no scientific admission."""
from collections import defaultdict
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from eval_exclusion_reference import PATH as BASE_PATH,digest,evaluate
from eval_exclusion_extension_dev06 import verify as verify_prior,BASE_PIN
from lineage_graph_dev07 import lineage_components
BASE=Path(__file__).parent
PATH="evidence/v36_seen_content_delta_dev07_2026-12-23.json"
A_PLAN="evidence/v36_a010_local_aggregation_plan_2026-12-23.json"
B_PLAN="evidence/v36_b_new_structure_dev07_plan_2026-12-23.json"
A_PIN="055011606b3556e07184c4ba0fae3144ea5fffff4a58400386445849e6427be5"
B_PIN="d404a0f579803c9b7955dfc6366df21b2979cffe83a961b7f968289580c39b05"
def read(path,pin):
    b=(BASE/path).read_bytes()
    if sha(b)!=pin:raise ValueError("pinned artifact")
    return strict_json(b)
def build():
    old=read(BASE_PATH,BASE_PIN);prior=verify_prior()
    existing={b["root"] for b in old["blocks"]+prior["blocks"]}
    a=read(A_PLAN,A_PIN);b=read(B_PLAN,B_PIN)
    patches=defaultdict(set);new=defaultdict(set)
    for x in a:
        if x["root"] not in existing:raise ValueError("A010 root unexpected")
        patches[x["root"]].add(digest(x["payload"]["messages"][0]["content"]))
    for x in b:
        if x["root"] in existing:raise ValueError("B root unexpectedly known")
        content=x["payload"]["messages"][0]["content"]
        new[x["root"]].update((digest(content),digest(content.splitlines()[0])))
    if len(new)!=2 or len(patches)!=2:raise ValueError("roster")
    blocks=[dict(root=k,group="b_new_structure_dev07_seen",aliases=[],urls=[],normalized_content_sha256=sorted(v),templates=["b_new_structure_dev07","b_authored_shared_protocol"],core=False,scientific_admission=False) for k,v in sorted(new.items())]
    added=[dict(root=k,normalized_content_sha256=sorted(v),templates=["a010_local_aggregation"]) for k,v in sorted(patches.items())]
    nodes=sorted(existing|set(new));edges=[(x["child"],x["parent"]) for x in prior["provenance_edges"]]
    _,comp=lineage_components(nodes,edges)
    return dict(schema="methodology_seen_delta_dev07_v1",prior_extension_sha256="e06afe3aee325b37f74f1c3319bc05b5d1409e856c73e9ac26d847f0a8ed551f",plan_sha256={A_PLAN:A_PIN,B_PLAN:B_PIN},new_blocks=blocks,existing_root_patches=added,known_roots=len(nodes),known_components=len(set(comp.values())),independence_claimed=False,scientific_acceptance=False,model_training=False)
def verify():
    receipt=read(PATH,PIN)
    if receipt!=build():raise ValueError("delta mismatch")
    return receipt
def evaluate_latest(candidate):
    old=read(BASE_PATH,BASE_PIN);prior=verify_prior();delta=verify()
    blocks=old["blocks"]+prior["blocks"]+delta["new_blocks"]
    for p in delta["existing_root_patches"]:
        dest=next(b for b in blocks if b["root"]==p["root"])
        for k in ("normalized_content_sha256","templates"):dest[k]=sorted(set(dest[k]+p[k]))
    r=evaluate(candidate,{"blocks":blocks})
    _,comp=lineage_components([b["root"] for b in blocks],[(e["child"],e["parent"]) for e in prior["provenance_edges"]])
    direct=set(r["collisions"]);cl={comp[x] for x in direct};linked={x for x,c in comp.items() if c in cl}-direct
    return dict(excluded=bool(direct),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
PIN="e243f8caf97eaacfaf2772097bf90dddc6a5b465cc94a8b7129b08dd8561539f"
if __name__=="__main__":
    d=build();b=canonical(d);(BASE/PATH).open("xb").write(b);print(sha(b),d["known_roots"],d["known_components"])
