"""Append source-seen evidence for A011 before cases. No mutation of dev07 lock."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from seen_content_delta_dev07 import verify as old_verify,evaluate_latest
from a011_source_snapshot import verify as source_verify,PATH as SRC,RAW_SHA,ROOT
from eval_exclusion_reference import canonical_url,digest,evaluate
BASE=Path(__file__).parent
PATH=BASE/"evidence/v36_seen_content_delta_dev11_2026-12-23.json"
SRC_PIN="cbff086f0771c45e4c09897ae1148a473ab0cd23876bf086d66f1a0694ebbbd5"
def build():
    if sha(SRC.read_bytes())!=SRC_PIN:raise ValueError("source ledger digest")
    s=source_verify();o=old_verify();c=s["candidate"]
    block=dict(root=ROOT,group="a011_public_source_seen",aliases=sorted(c["aliases"]),
        urls=sorted(canonical_url(x) for x in c["source_urls"]),
        normalized_content_sha256=sorted({digest(c["source_text"]),digest(c["template_skeleton"])}),
        templates=sorted(c["template_ids"]),core=False,scientific_admission=False,
        original_source_sha256=RAW_SHA)
    return dict(schema="methodology_seen_delta_dev11_v1",source_ledger_sha256=SRC_PIN,
        prior_delta_sha256="e243f8caf97eaacfaf2772097bf90dddc6a5b465cc94a8b7129b08dd8561539f",
        new_block=block,known_roots=o["known_roots"]+1,known_components=o["known_components"]+1,
        known_cross_root_edges_added=[],independence_claimed=False,scientific_acceptance=False,model_training=False)
def verify():
    d=strict_json(PATH.read_bytes())
    if d!=build():raise ValueError("dev11 delta mismatch")
    return d
def evaluate_latest_dev11(c):
    prev=evaluate_latest(c);d=verify();block=d["new_block"]
    hit=evaluate(c,{"blocks":[block]})["collisions"]
    if c.get("source_snapshot_sha256","").lower()==RAW_SHA:hit=[ROOT]
    direct=sorted(set(prev["direct_collisions"])|set(hit))
    return dict(excluded=bool(direct),direct_collisions=direct,
        linked_collisions=sorted(set(prev["linked_collisions"])-set(direct)),independence_verified=False,admitted=False)
if __name__=="__main__":
    d=build();PATH.open("xb").write(canonical(d));print(sha(PATH.read_bytes()),d["known_roots"],d["known_components"])