"""Dev260: actual composed historic+Canada+UK+method extension."""
import hashlib,json,time
from pathlib import Path
from seen_cache_batch_dev164 import fingerprint
from seen_cache_dev55 import cached_validators,unknown
from source_screen_dev253 import screen as prior_screen,load as old_load
from source_screen_dev259 import apply_reservations,policy_exposure,load,root

P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def c(u):
    v=unknown();v["source_urls"]=[u];return v
d=load();old=old_load()
old_c={z["canonical"] for z in old["records"] if z["source_roots"]}
fam={z["canonical"] for z in d["records"] if z["family_roots"]}
new_family=next(z for z in d["records"] if z["family_roots"]==[root("G01")] and z["canonical"] not in old_c and not any(z["canonical"].startswith(p+"/") for p in old["report_path_prefixes"]))
search_only=next(z for z in d["records"] if z["source_roots"]==[root("G07")] and z["canonical"] not in fam|old_c and not any(z["canonical"].startswith(p+"/") for p in old["report_path_prefixes"]))
red=next(z for z in d["records"] if z["redacted"])
cases=[
 ("new_method_family",new_family["raw"],root("G01"),"direct","dev253_dbt_shared_parent_precaution"),
 ("search_only",search_only["raw"],root("G07"),"search_only",None),
 ("redacted_path",red["redacted_host_path"],"dev259_redacted_path:"+red["raw_sha256"],"linked",None),
 ("acas_policy","https://www.acas.org.uk/copyright",None,"policy",None),
 ("g13_kpi","https://www.gov.uk/government/publications/natural-england-key-performance-indicator-information/natural-england-key-performance-indicator-information-2024-to-2025",root("G13"),"known_family","dev253_defra_shared_parent_precaution"),
 ("prior_uk","https://www.gov.uk/government/publications/natural-england-annual-report-and-accounts-2024-to-2025",None,"prior",None),
 ("prior_canada","https://www.toronto.ca/services-payments/recycling-organics-garbage/solid-waste-reports/",None,"prior",None),
 ("prior_library","https://www.indypl.org/uploads/blog/pdfs/2024-Annual-Report-Readerspread-Optimized.pdf",None,"prior",None),
 ("prior_federal","https://www.gsa.gov/system/files/GSA-FY-2024-Annual-Performance-Report-Final-508-Jan-2025.pdf",None,"prior",None),
 ("same_host_unrelated","https://www.gov.uk/fictional-unrelated-dev260",None,"unrelated",None),
 ("unrelated","https://example.invalid/fictional-unrelated-dev260",None,"unrelated",None),
]
before=fingerprint();assert before["tracked"]["head"]=="15bc4d0c9ac95df0941bf4d832c38ad845749ba1"
rows=[];t=time.monotonic()
with cached_validators() as stats:
 for label,u,r,kind,g in cases:
    candidate=c(u);a=prior_screen(candidate);b=apply_reservations(candidate,a)
    assert not b["admitted"] and not b["independence_verified"]
    assert set(a["direct_collisions"])<=set(b["direct_collisions"])
    assert set(a["linked_collisions"])<=set(b["linked_collisions"])|set(b["direct_collisions"])
    pol=policy_exposure(candidate) if kind=="policy" else []
    if kind in ["direct","search_only"]:assert r in b["direct_collisions"] and r not in a["direct_collisions"],label
    elif kind=="known_family":assert r in b["direct_collisions"],label
    elif kind=="linked":assert r in b["linked_collisions"] and r not in a["linked_collisions"],label
    elif kind=="policy":assert a==b and "https://acas.org.uk/copyright" in pol,label
    elif kind=="prior":assert a==b and b["excluded"],label
    elif kind=="unrelated":assert a==b and not b["excluded"],label
    if g:assert g in b["linked_collisions"],label
    if kind=="search_only":assert "dev253_defra_shared_parent_precaution" not in set(b["linked_collisions"])-set(a["linked_collisions"]),label
    rows.append(dict(case=label,url=u,prior=a,current=b,policy_exposure=pol))
after=fingerprint();assert before==after
assert all(x["computed"]==1 for x in stats.values())
out=dict(schema="v37_dev260_actual_method_composed_screen",scope="actual composed historical+Canada+UK+method exposure extension; synthetic metadata-only probes, no candidate source fetching",before=before,after=after,runner_sha256=sha(Path(__file__)),new_screen_sha256=sha(P/"source_screen_dev259.py"),results=rows,stats=stats,seconds=round(time.monotonic()-t,3),scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
p=P/"evidence/v37_dev260_actual_method_composed_screen.json";p.open("xb").write((json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
print(sha(p),out["seconds"],len(rows),"validators",len(stats),"hits",sum(x["hits"] for x in stats.values()))
