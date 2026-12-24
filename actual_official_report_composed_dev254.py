"""Actual composed predecessor + UK exposure extension; synthetic metadata probes only."""
import hashlib,json,time
from pathlib import Path
from seen_cache_batch_dev164 import fingerprint
from seen_cache_dev55 import cached_validators,unknown
from source_screen_dev238 import screen as prior_screen
from source_screen_dev253 import apply_reservations,policy_exposure,load,root

P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def c(u):
    v=unknown();v["source_urls"]=[u];return v
d=load()
search_only=next(z["raw"] for z in d["records"] if z["source_roots"]==[root("G13")] and not z["family_roots"] and z["canonical"] not in {q["canonical"] for q in d["records"] if q["family_roots"]} and not any(z["canonical"].startswith(p+"/") for p in d["report_path_prefixes"]))
cases=[
 ("natural_england","https://www.gov.uk/government/publications/natural-england-annual-report-and-accounts-2024-to-2025",root("G13"),"direct","dev253_defra_shared_parent_precaution"),
 ("charity_pdf","https://assets.publishing.service.gov.uk/media/686bbf1781dd8f70f5de3be3/Annual_Report_2024-25.pdf",root("G03"),"direct",None),
 ("insolvency_method","https://www.gov.uk/government/publications/insolvency-service-enforcement-outcomes-management-information/insolvency-service-enforcement-outcomes-2024-25",root("G11"),"direct","dev253_dbt_shared_parent_precaution"),
 ("student_loan_filing","https://find-and-update.company-information.service.gov.uk/company/02401034/filing-history",root("G17"),"direct","dev253_hmrc_related_operations_precaution"),
 ("new_subsection","https://www.gov.uk/government/publications/natural-england-annual-report-and-accounts-2024-to-2025/unseen-section","dev253_report_path_precaution:"+root("G13"),"linked","dev253_defra_shared_parent_precaution"),
 ("search_only",search_only,root("G13"),"search_only",None),
 ("policy_only","https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",None,"policy",None),
 ("calgary_prior","https://data.calgary.ca/w/3fy4-eztt/6wv6-hjhs?cur=T2_I97kYpV0",None,"prior",None),
 ("canada_prior","https://www.toronto.ca/services-payments/recycling-organics-garbage/solid-waste-reports/",None,"prior",None),
 ("library_prior","https://www.indypl.org/uploads/blog/pdfs/2024-Annual-Report-Readerspread-Optimized.pdf",None,"prior",None),
 ("federal_prior","https://www.gsa.gov/system/files/GSA-FY-2024-Annual-Performance-Report-Final-508-Jan-2025.pdf",None,"prior",None),
 ("same_host_unrelated","https://www.gov.uk/unrelated-new-probe",None,"unrelated",None),
 ("unrelated","https://example.invalid/unrelated-source",None,"unrelated",None),
]
before=fingerprint();assert before["tracked"]["head"]=="bac759c1a40f6058243f5296fb85f451665901bb"
rows=[];t=time.monotonic()
with cached_validators() as stats:
 for label,u,r,kind,g in cases:
    candidate=c(u);a=prior_screen(candidate);b=apply_reservations(candidate,a)
    assert not b["admitted"] and not b["independence_verified"]
    assert set(a["direct_collisions"])<=set(b["direct_collisions"])
    assert set(a["linked_collisions"])<=set(b["linked_collisions"])|set(b["direct_collisions"])
    pol=policy_exposure(candidate) if kind=="policy" else []
    if kind in ["direct","search_only"]:assert r in b["direct_collisions"] and r not in a["direct_collisions"]
    elif kind=="linked":assert r in b["linked_collisions"] and r not in a["linked_collisions"]
    elif kind=="policy":assert a==b and "https://nationalarchives.gov.uk/doc/open-government-licence/version/3" in pol
    elif kind=="prior":assert a==b and b["excluded"]
    elif kind=="unrelated":assert a==b and not b["excluded"]
    if g:assert g in b["linked_collisions"] and g not in a["linked_collisions"]
    if kind=="search_only":assert "dev253_defra_shared_parent_precaution" not in b["linked_collisions"]
    rows.append(dict(case=label,url=u,prior=a,current=b,policy_exposure=pol))
after=fingerprint();assert before==after
assert all(x["computed"]==1 for x in stats.values())
out=dict(schema="v37_dev254_actual_official_report_composed_screen",scope="actual composed historical+Canada+UK exposure extension; synthetic metadata-only probes, no candidate source fetching",before=before,after=after,runner_sha256=sha(Path(__file__)),new_screen_sha256=sha(P/"source_screen_dev253.py"),results=rows,stats=stats,seconds=round(time.monotonic()-t,3),scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
p=P/"evidence/v37_dev254_actual_official_report_composed_screen.json";p.open("xb").write((json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
print(sha(p),out["seconds"],len(rows),"validators",len(stats),"hits",sum(x["hits"] for x in stats.values()))
