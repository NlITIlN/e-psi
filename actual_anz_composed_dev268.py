"""Dev268: actual composed historic+Canada+UK+method+ANZ exposure checks."""
import hashlib,json,time
from pathlib import Path
from seen_cache_batch_dev164 import fingerprint
from seen_cache_dev55 import cached_validators,unknown
from source_screen_dev259 import screen as prior_screen
from source_screen_dev267 import apply_reservations,policy_exposure,load,root

P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def c(u):
    v=unknown();v["source_urls"]=[u];return v
d=load()
fam={q["canonical"] for q in d["records"] if q["family_roots"]}
search=next(q for q in d["records"] if q["source_roots"]==[root("S10")] and q["canonical"] not in fam)
red=next(q for q in d["records"] if q["redacted"])
amb=next(q for q in d["records"] if q["ambiguous"] and "wellbeing-statistics" in q["ambiguous_path"])
cases=[
 ("new_exact_visa","https://www.homeaffairs.gov.au/research-and-stats/files/student-temporary-grad-program-report-june-2025.pdf",root("S04"),"direct",None),
 ("new_mbie_family","https://mbienz.shinyapps.io/migration_data_explorer/",root("S14"),"direct","dev267_mbie_immigration_parent_precaution"),
 ("search_only",search["raw"],root("S10"),"search_only",None),
 ("redacted_path",red["redacted_host_path"],"dev267_redacted_path:"+red["raw_sha256"],"linked",None),
 ("ambiguous_path",amb["ambiguous_path"],"dev267_ambiguous_path:"+hashlib.sha256(amb["raw"].encode()).hexdigest(),"linked",None),
 ("new_policy","https://www.aihw.gov.au/copyright",None,"policy",None),
 ("prior_method","https://www.acas.org.uk/about-us/service-statistics/helpline/2024-to-2025/january-to-march-2025",None,"prior",None),
 ("prior_uk","https://www.gov.uk/government/publications/natural-england-annual-report-and-accounts-2024-to-2025",None,"prior",None),
 ("prior_canada","https://www.toronto.ca/services-payments/recycling-organics-garbage/solid-waste-reports/",None,"prior",None),
 ("prior_library","https://www.indypl.org/uploads/blog/pdfs/2024-Annual-Report-Readerspread-Optimized.pdf",None,"prior",None),
 ("prior_federal","https://www.gsa.gov/system/files/GSA-FY-2024-Annual-Performance-Report-Final-508-Jan-2025.pdf",None,"prior",None),
 ("same_host_unrelated","https://www.nzta.govt.nz/fictional-dev268-unrelated",None,"unrelated",None),
 ("unrelated","https://example.invalid/fictional-dev268-unrelated",None,"unrelated",None),
]
before=fingerprint();assert before["tracked"]["head"]=="051051d07b1a75ce64e82aef98f5c63306d7c626"
rows=[];t=time.monotonic()
with cached_validators() as stats:
 for label,u,r,kind,g in cases:
    candidate=c(u);a=prior_screen(candidate);b=apply_reservations(candidate,a)
    assert not b["admitted"] and not b["independence_verified"]
    assert set(a["direct_collisions"])<=set(b["direct_collisions"])
    assert set(a["linked_collisions"])<=set(b["linked_collisions"])|set(b["direct_collisions"])
    pol=policy_exposure(candidate) if kind=="policy" else []
    if kind in ["direct","search_only"]:assert r in b["direct_collisions"] and r not in a["direct_collisions"],label
    elif kind=="linked":assert r in b["linked_collisions"] and r not in a["linked_collisions"],label
    elif kind=="policy":assert a==b and "https://aihw.gov.au/copyright" in pol,label
    elif kind=="prior":assert a==b and b["excluded"],label
    elif kind=="unrelated":assert a==b and not b["excluded"],label
    if g:assert g in b["linked_collisions"] and g not in a["linked_collisions"],label
    if kind=="search_only":assert "dev267_mbie_immigration_parent_precaution" not in set(b["linked_collisions"])-set(a["linked_collisions"]),label
    rows.append(dict(case=label,url=u,prior=a,current=b,policy_exposure=pol))
after=fingerprint();assert before==after
assert all(x["computed"]==1 for x in stats.values())
out=dict(schema="v37_dev268_actual_anz_composed_screen",scope="actual composed historical+Canada+UK+methods+ANZ exposure extension; synthetic metadata-only probes, no candidate source fetching",before=before,after=after,runner_sha256=sha(Path(__file__)),new_screen_sha256=sha(P/"source_screen_dev267.py"),results=rows,stats=stats,seconds=round(time.monotonic()-t,3),scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
p=P/"evidence/v37_dev268_actual_anz_composed_screen.json";p.open("xb").write((json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
print(sha(p),out["seconds"],len(rows),"validators",len(stats),"hits",sum(x["hits"] for x in stats.values()))
