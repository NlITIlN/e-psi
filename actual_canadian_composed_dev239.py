import hashlib,json,time
from pathlib import Path
from seen_cache_batch_dev164 import fingerprint
from seen_cache_dev55 import cached_validators,unknown
from source_screen_dev230 import screen as prior_screen
from source_screen_dev238 import apply_reservations,policy_exposure,load
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def c(u):
    v=unknown();v["source_urls"]=[u];return v
redacted=next(x for x in load()["records"] if x["redacted"])
cases=[
 ("calgary","https://data.calgary.ca/w/3fy4-eztt/6wv6-hjhs?cur=T2_I97kYpV0","dev232_canadian_slot_r01","direct"),
 ("toronto","https://www.toronto.ca/services-payments/recycling-organics-garbage/solid-waste-reports/","dev232_canadian_slot_r15","direct"),
 ("general_method","https://www.canada.ca/en/environment-climate-change/services/environmental-indicators/solid-waste-diversion-disposal.html","dev235_general_method_exposure","direct"),
 ("unknown_exposure","https://donneesquebec.ca/unseen-probe","dev238_unknown_exposure_host:donneesquebec.ca","linked"),
 ("redacted_path",redacted["redacted_host_path"],"dev238_redacted_path:"+redacted["raw_sha256"],"linked"),
 ("policy_only","https://open.toronto.ca/open-data-licence/",None,"policy"),
 ("library_prior","https://www.indypl.org/uploads/blog/pdfs/2024-Annual-Report-Readerspread-Optimized.pdf",None,"prior"),
 ("federal_prior","https://www.gsa.gov/system/files/GSA-FY-2024-Annual-Performance-Report-Final-508-Jan-2025.pdf",None,"prior"),
 ("unrelated","https://example.invalid/unrelated-source",None,"unrelated")
]
before=fingerprint();assert before["tracked"]["head"]=="15dc1793a9226ed47b6ee4efedceb1b2346198a7"
rows=[];t=time.monotonic()
with cached_validators() as stats:
    for label,u,r,kind in cases:
        candidate=c(u);a=prior_screen(candidate);b=apply_reservations(candidate,a)
        assert not b["admitted"] and not b["independence_verified"]
        assert set(a["direct_collisions"])<=set(b["direct_collisions"])
        assert set(a["linked_collisions"])<=set(b["linked_collisions"])|set(b["direct_collisions"])
        pol=policy_exposure(candidate) if kind=="policy" else []
        if kind=="direct":assert r in b["direct_collisions"] and r not in a["direct_collisions"]
        elif kind=="linked":assert r in b["linked_collisions"] and r not in a["linked_collisions"]
        elif kind=="policy":assert a==b and not b["excluded"] and "https://open.toronto.ca/open-data-licence" in pol
        elif kind=="prior":assert a==b and b["excluded"]
        elif kind=="unrelated":assert a==b and not b["excluded"]
        rows.append(dict(case=label,url=u,prior=a,current=b,policy_exposure=pol))
after=fingerprint();assert before==after
assert all(x["computed"]==1 for x in stats.values())
out=dict(schema="v37_dev239_actual_canadian_composed_screen",scope="actual composed prior+redacted Canadian exposure extension, metadata-only synthetic probes, no candidate source fetching",before=before,after=after,runner_sha256=sha(Path(__file__)),new_screen_sha256=sha(P/"source_screen_dev238.py"),results=rows,stats=stats,seconds=round(time.monotonic()-t,3),scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
p=P/"evidence/v37_dev239_actual_canadian_composed_screen.json";p.open("xb").write((json.dumps(out,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode())
print(sha(p),out["seconds"],len(rows),"validators",len(stats),"hits",sum(x["hits"] for x in stats.values()))

