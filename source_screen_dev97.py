"""Append-only known source reservations after Dev97; no scientific admission."""
from b_runner_dev01 import BASE,sha,strict_json
from eval_exclusion_reference import evaluate,canonical_url,digest
from c_blind_packet_containment_dev56 import compose
import nara_fy24_source_dev97 as n
import dev78_eia_linked_reference as e
import source_screen_dev77 as old

SCREEN=BASE/"evidence/v36_dev97_nara_actual_screen.json"
PIN="9ff2411e07ab43a2c03f2f4a64b64c845cb40c7a12305d0b45ebc924d4aa2665"
def require(ok,msg):
    if not ok: raise ValueError(msg)
def verify_screen():
    b=SCREEN.read_bytes();require(sha(b)==PIN,"actual screen pin")
    d=strict_json(b)
    require(d["candidate"]==n.candidate() and d["source_candidate_sha256"]==sha(n.OUT.read_bytes()),"candidate pin")
    require(d["before"]==d["after"] and d["before"]["head"]=="7fbb86bbd5267ca2ffbe1a478bcd67fc6c6133ef"
        and d["before"]["tracked_count"]==1296 and d["elapsed_seconds"]>0,"actual screen scope")
    for x in (d["prior_dev77"],d["dev78_linked_variant"]):
        require(x["excluded"] is False and x["admitted"] is False and x["independence_verified"] is False,
                "actual no collision not approval")
    require(d["known_artifact_collision"] is False and d["known_coverage_only"] is True,
            "known coverage only")
    for k in ("independence_verified","admitted","scientific_acceptance","model_training",
              "model_dispatch","holdout_access","calibration_access"):
        require(d[k] is False,"no admission")
    return d
def reservations():
    d=verify_screen();c=d["candidate"];v=e.candidate()
    return c,v
def apply_reservations(candidate,prior):
    c,v=reservations()
    known=tuple((x["root"]+":"+field,(x["root"],),x[field]) for x in (c,v)
                for field in ("source_text","template_skeleton"))
    z,_=compose(candidate,prior,known)
    hit=set()
    for x in (c,v):
        b=dict(root=x["root"],group="source_only_known",aliases=x["aliases"],
               urls=[canonical_url(u) for u in x["source_urls"]],
               normalized_content_sha256=[digest(x["source_text"]),digest(x["template_skeleton"])],
               templates=x["template_ids"])
        hit.update(evaluate(candidate,{"blocks":[b]})["collisions"])
    raw=candidate.get("source_snapshot_sha256","")
    require(type(raw) is str,"source hash")
    if raw.lower()==n.PDF_SHA:hit.add(n.ROOT)
    if raw.lower()==e.RAW_SHA:hit.add(e.VARIANT)
    direct=set(z["direct_collisions"])|hit
    linked=set(z["linked_collisions"])
    if e.VARIANT in direct:linked.add(e.ROOT)
    linked-=direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),
                linked_collisions=sorted(linked),independence_verified=False,admitted=False)
def screen(candidate):
    return apply_reservations(candidate,old.screen(candidate))
