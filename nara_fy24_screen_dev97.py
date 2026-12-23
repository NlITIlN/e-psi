"""Actual screen of frozen NARA candidate, no data admission or dispatch."""
import subprocess,time
from b_runner_dev01 import BASE,sha,strict_json,canonical
from eval_exclusion_reference import evaluate,canonical_url,digest
import source_screen_dev77 as prior
import dev78_eia_linked_reference as eia
import nara_fy24_source_dev97 as n
PIN="061b833dab9bb3c5fd3471bb4907a2ca0c54da01f800d960d5ee301d3f4f627b"
OUT=BASE/"evidence/v36_dev97_nara_actual_screen.json"
def require(ok,msg):
    if not ok: raise ValueError(msg)
def tracked():
    g=["git","-C",str(BASE)]
    head=subprocess.check_output([*g,"rev-parse","HEAD"],text=True).strip()
    require(not subprocess.check_output([*g,"status","--porcelain","--untracked-files=no"]),"tracked worktree dirty")
    files=subprocess.check_output([*g,"ls-files","-z"]).decode().split("\0")
    h={p:sha((BASE/p).read_bytes()) for p in files if p}
    return dict(head=head,tracked_count=len(h),tracked_fingerprint=sha(canonical(h)))
def eia_variant_screen(c):
    q=eia.candidate()
    d=dict(root=q["root"],group="dev78_linked_source_only",aliases=q["aliases"],
        urls=[canonical_url(u) for u in q["source_urls"]],
        normalized_content_sha256=[digest(q["source_text"]),digest(q["template_skeleton"])],
        templates=q["template_ids"])
    hits=evaluate(c,{"blocks":[d]})
    if c.get("source_snapshot_sha256")==eia.RAW_SHA:
        hits=dict(excluded=True,collisions=[eia.VARIANT],admitted=False,independence_verified=False)
    return hits
def main():
    before=tracked();start=time.monotonic()
    raw=n.OUT.read_bytes();require(sha(raw)==PIN,"source candidate pin")
    candidate=strict_json(raw)["candidate"]
    require(candidate==n.candidate(),"candidate changed")
    result=prior.screen(candidate)
    v=eia_variant_screen(candidate)
    after=tracked()
    require(before==after and sha(n.OUT.read_bytes())==PIN,"tracked artifact changed during screen")
    require(result["independence_verified"] is False and result["admitted"] is False and
        v["independence_verified"] is False and v["admitted"] is False,"exclusion never admission")
    return dict(schema="v36_dev97_nara_actual_screen_v1",source_candidate_sha256=PIN,
        candidate=candidate,prior_dev77=result,dev78_linked_variant=v,
        known_artifact_collision=bool(result["excluded"] or v["excluded"]),
        before=before,after=after,elapsed_seconds=round(time.monotonic()-start,3),
        known_coverage_only=True,independence_verified=False,admitted=False,
        scientific_acceptance=False,model_training=False,model_dispatch=False,
        holdout_access=False,calibration_access=False)
if __name__=="__main__":
    d=main()
    OUT.open("xb").write(canonical(d));print(sha(OUT.read_bytes()),d["prior_dev77"],
        d["dev78_linked_variant"],d["elapsed_seconds"])
