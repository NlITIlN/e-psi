"""Append-only known-seen lineage extension, not a scientific partition freeze."""
from collections import defaultdict
from pathlib import Path
from eval_exclusion_reference import PATH as BASE_PATH, canonical_url, digest, evaluate
from b_runner_dev01 import canonical, sha, strict_json

BASE=Path(__file__).parent
PATH="evidence/v36_eval_root_extension_dev06_2026-12-23.json"
INDEX="evidence/v36_candidate_content_index_2026-12-23.json"
BASE_PIN="1c087ee3ed57e109c579ff80ef46c96fb1aacf436d96fbadb296af39dd046c2b"
INDEX_PIN="1f986808b920d698937254d5164e3a05fede20e61e922ae7ab5c62b6d7c21486"
PLANS={
    "a006_ambiguity":"f0f2ea7d2cd7768d66e7291ad80b0e67acf2f45c4c4c0aaa0eabcf980f0d8cf1",
    "a007_scope":"934e52c57e1f8d4f28f9e238a4b7a14f0b9b3bef3970a4ce4703a6ee43a2c8f8",
    "a008_binding":"3855953cc355f9a79223bb71c752a4b760bcbbb2c4bcbf55440d85c9ab0a9783",
    "a009_denominator":"8a3afbd2e65da85ea8c4618414e3234e3159468a67dea75e69c56f74cc73e2c2",
    "b_structured_dev04":"d11e8b269119729a2dd5e2e15f46ea2dd6ee21be89008314825b83643cb40073",
}
URLS={
    "epa_landfill_2018":["https://www.epa.gov/facts-and-figures-about-materials-waste-and-recycling/national-overview-facts-and-figures-materials"],
    "nass_corn_2024_vintages":["https://release.nass.usda.gov/reports/cropan25.pdf","https://www.nass.usda.gov/Publications/Todays_Reports/reports/cropan25.pdf","https://release.nass.usda.gov/reports/cropan26.pdf"],
    "bls_atus_2025_cps_linked":["https://www.bls.gov/news.release/archives/atus_06252026.htm"],
    "ncses_sed_2024":["https://ncses.nsf.gov/pubs/nsf26315/report/data-source"],
}
RELATION={"child":"bls_atus_2025_cps_linked","parent":"bls_april_2020_employment_snapshot","reason":"ATUS sampled households completing final CPS interview; shared BLS/CPS provenance; distinct document, not proven independent"}
def checked(path,pin):
    b=(BASE/path).read_bytes()
    if sha(b)!=pin:raise ValueError("pinned artifact changed: "+path)
    return strict_json(b)
def build():
    old=checked(BASE_PATH,BASE_PIN); checked(INDEX,INDEX_PIN)
    roots=defaultdict(lambda:dict(texts=set(),templates=set(),batches=set(),cases=set()))
    evidence={}
    for batch,pin in PLANS.items():
        path=f"evidence/v36_{batch}_plan_2026-12-23.json"
        plan=checked(path,pin); evidence[path]=pin
        if batch.startswith("a"):
            for case,row in plan["cases"].items():
                r=roots[row["root"]]
                r["texts"].update(digest(row[k]) for k in ("dossier","question","answer"))
                r["texts"].add(digest(plan["rules"]))
                r["templates"].add(batch)
                r["batches"].add(batch);r["cases"].add(batch+":"+case)
        else:
            for row in plan:
                r=roots[row["root"]]
                for message in row["payload"]["messages"]:
                    content=message["content"]
                    r["texts"].add(digest(content))
                    r["texts"].add(digest(content.splitlines()[0]))
                r["templates"].update((batch,"b_authored_shared_protocol"))
                r["batches"].add(batch);r["cases"].add(batch+":"+row["arm"])
    old_roots={x["root"] for x in old["blocks"]}
    if len(roots)!=9 or old_roots&set(roots):raise ValueError("unexpected extension root roster")
    if RELATION["child"] not in roots or RELATION["parent"] not in old_roots:raise ValueError("missing relation")
    blocks=[]
    for root,r in sorted(roots.items()):
        blocks.append(dict(root=root,group="method_development_seen_extension",aliases=[],urls=sorted({canonical_url(u) for u in URLS.get(root,[])}),normalized_content_sha256=sorted(r["texts"]),templates=sorted(r["templates"]),core=False,batches=sorted(r["batches"]),authored_case_or_arm_count=len(r["cases"]),scientific_admission=False))
    return dict(schema="v36_known_seen_denylist_extension_v1",base_path=BASE_PATH,base_sha256=BASE_PIN,base_index_path=INDEX,base_index_sha256=INDEX_PIN,plan_sha256=evidence,additional_roots=len(blocks),total_enumerated_roots=len(old["blocks"])+len(blocks),blocks=blocks,provenance_edges=[RELATION],scope="known enumerated artifacts only; not semantic deduplication, not scientific freeze",scientific_acceptance=False,independence_claimed=False,model_training=False)
def verify():
    receipt=checked(PATH,EXTENSION_PIN)
    if receipt!=build():raise ValueError("extension replay mismatch")
    return receipt
def evaluate_extended(candidate):
    extension=verify()
    old=checked(BASE_PATH,BASE_PIN)
    result=evaluate(candidate,{"blocks":old["blocks"]+extension["blocks"]})
    direct=set(result["collisions"]); lineage=set(direct)
    # Undirected transitive closure over explicitly evidenced shared source lineage.
    changed=True
    while changed:
        before=set(lineage)
        for edge in extension["provenance_edges"]:
            pair={edge["child"],edge["parent"]}
            if lineage&pair:lineage|=pair
        changed=before!=lineage
    return dict(excluded=bool(lineage),direct_collisions=sorted(direct),linked_collisions=sorted(lineage-direct),independence_verified=False,admitted=False)
EXTENSION_PIN="e06afe3aee325b37f74f1c3319bc05b5d1409e856c73e9ac26d847f0a8ed551f"
