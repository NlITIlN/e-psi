"""Immutable repository content snapshot of method-development artifacts; not scientific admission."""
import subprocess,json,hashlib
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from lineage_graph_dev07 import lineage_components
BASE=Path(__file__).parent
SNAPSHOT="573fb73e9ed7cc5045f8d25610563b0e083ce6c3"
PATH="evidence/v36_method_development_lock_dev07_2026-12-23.json"
def git(*args):
    return subprocess.check_output(["git",*args],cwd=BASE)
def tree_inventory():
    rows=[]
    for item in git("ls-tree","-r","-z","--full-tree",SNAPSHOT).split(b"\0"):
        if not item:continue
        header,name=item.split(b"\t",1);mode,kind,oid=header.decode().split()
        path=name.decode("utf8")
        if kind!="blob" or mode not in ("100644","100755"):raise ValueError("unexpected tree entry")
        # No operational holdout/calibration data is part of this snapshot.
        if any(s in path.casefold() for s in ("holdout","calibration")) and not path.endswith(".py"):raise ValueError("potential non-development data")
        rows.append((path,oid))
    if len(rows)!=387 or len({p for p,o in rows})!=387:raise ValueError("snapshot roster")
    # Batch requests obtain the immutable Git blob bytes, not the mutable working tree.
    request=("\n".join(o for p,o in rows)+"\n").encode()
    data=subprocess.run(["git","cat-file","--batch"],cwd=BASE,input=request,stdout=subprocess.PIPE,check=True).stdout
    offset=0; artifacts=[]; contents={}
    selected={"evidence/v36_eval_root_blacklist_2026-12-23.json","evidence/v36_eval_root_extension_dev06_2026-12-23.json","evidence/v36_a_provenance_rights_review_2026-12-23.json","evidence/v36_a_candidate_registry_2026-12-23.json","evidence/v36_a004_backfill_wave2_receipt_2026-12-23.json","evidence/v36_a010_local_aggregation_manifest_2026-12-23.json"}
    for path,oid in rows:
        stop=data.index(b"\n",offset);h=data[offset:stop].decode().split()
        if h[:2]!=[oid,"blob"] or len(h)!=3:raise ValueError("blob response")
        size=int(h[2]);offset=stop+1;body=data[offset:offset+size];offset+=size
        if len(body)!=size or data[offset:offset+1]!=b"\n":raise ValueError("bad blob size")
        offset+=1
        artifacts.append(dict(path=path,git_blob_oid=oid,sha256=sha(body),size_bytes=size))
        if path in selected:contents[path]=strict_json(body)
    if offset!=len(data) or set(contents)!=selected:raise ValueError("snapshot read")
    return artifacts,contents
def build():
    artifacts,d=tree_inventory()
    old=d["evidence/v36_eval_root_blacklist_2026-12-23.json"];ex=d["evidence/v36_eval_root_extension_dev06_2026-12-23.json"]
    blocks=old["blocks"]+ex["blocks"];nodes=[r["root"] for r in blocks]
    edges=[(e["child"],e["parent"]) for e in ex["provenance_edges"]]
    adj,components=lineage_components(nodes,edges)
    rights=d["evidence/v36_a_provenance_rights_review_2026-12-23.json"]
    statuses={r["root"]:r["rights_status"] for r in rights["roots"]}
    statuses.update({"epa_landfill_2018":"official_EPA_public_domain_default_factual_summary_only","nass_corn_2024_vintages":"official_NASS_public_domain_with_attribution_factual_summary_only","bls_atus_2025_cps_linked":"official_BLS_public_domain_factual_summary_only","ncses_sed_2024":"official_NCSES_government_materials_with_exceptions_factual_summary_only"})
    roots=[]
    for r in blocks:
        root=r["root"];public=root in statuses
        roots.append(dict(root=root,known_lineage_component=components[root],direct_neighbors=sorted(adj[root]),document_urls=r["urls"],kind="public_document" if public else "authored_technical_or_synthetic_fixture",source_snapshot="summary_only_not_full_source_bytes" if public else "authored_fixture_artifact_in_snapshot",rights_status=statuses[root] if public else "authored_fixture_no_external_document_claim",legal_clearance_claimed=False,scientific_admission=False,exclude_future_calibration_holdout=True))
    if len(roots)!=43 or len(set(components.values()))!=42 or len(statuses)!=18:raise ValueError("root inventory")
    reg=d["evidence/v36_a_candidate_registry_2026-12-23.json"];wave=d["evidence/v36_a004_backfill_wave2_receipt_2026-12-23.json"]
    quarantined=[dict(case_id=r["case_id"],root=r["root"],disposition=r["disposition"]) for r in reg["rows"] if r["disposition"]=="quarantine_label_disagreement"]
    if len(quarantined)!=4 or wave["remaining_unobserved_after_distinct_backfill"]!=72 or wave["original_not_observed_fields"]!=132 or wave["historical_wave1_unchanged"] is not True:raise ValueError("historical preservation")
    return dict(schema="method_development_content_lock_dev07_v1",snapshot_commit=SNAPSHOT,snapshot_tree=git("rev-parse",SNAPSHOT+"^{tree}").decode().strip(),scope="enumerated development/evaluation artifact content at preregistration; no model training; not representative scientific corpus",content_lock=True,scientific_partition_frozen=False,scientific_acceptance=False,human_gold=False,historical_T01_T22_recovered=False,calibration_holdout_accessed=False,training_performed=False,independence_verified=False,root_count=43,known_graph_component_count=42,public_document_roots=18,roots=sorted(roots,key=lambda r:r["root"]),provenance_edges=ex["provenance_edges"],artifacts=artifacts,artifact_count=len(artifacts),artifact_bytes=sum(a["size_bytes"] for a in artifacts),historical_preservation=dict(A004_original_unobserved=132,A004_remaining_after_distinct_backfill=72,A004_wave1_unchanged=True,quarantined=quarantined),a010_state="preregistered_only_at_snapshot",a010_manifest=d["evidence/v36_a010_local_aggregation_manifest_2026-12-23.json"])
def verify():
    b=(BASE/PATH).read_bytes()
    if sha(b)!=PIN or strict_json(b)!=build():raise ValueError("method development lock mismatch")
    return strict_json(b)
def guard_scientific_use(lock):
    if lock!=verify():raise ValueError("unverified development lock")
    if any(lock.get(k) is not True for k in ("scientific_partition_frozen","scientific_acceptance","human_gold","historical_T01_T22_recovered","independence_verified")):raise ValueError("not eligible for scientific acceptance metrics")
    return True
PIN="417109e4b65b13d421594050d452de01437f55848b5683404005269ff4ef0845"
if __name__=="__main__":
    d=build();b=canonical(d);(BASE/PATH).open("xb").write(b)
    print(sha(b),d["artifact_count"],d["artifact_bytes"],d["root_count"],d["known_graph_component_count"])
