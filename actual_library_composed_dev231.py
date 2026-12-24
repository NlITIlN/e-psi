import hashlib,json,time
from pathlib import Path
from seen_cache_batch_dev164 import fingerprint
from seen_cache_dev55 import cached_validators,unknown
from source_screen_dev205 import screen as prior_screen
from source_screen_dev230 import apply_reservations,policy_exposure
P=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def c(u):
    v=unknown();v["source_urls"]=[u];return v
cases=[
 ("denver","https://www.denverlibrary.org/sites/dplorg/files/Accessible%20PDFs/Annual%20Reports/Accessible_Annual%20Report%20connect_9-23-25.pdf","dev225_local_library_slot_l04","direct"),
 ("indy_pdf","https://www.indypl.org/uploads/blog/pdfs/2024-Annual-Report-Readerspread-Optimized.pdf","dev225_local_library_slot_l08","direct"),
 ("milwaukee_amended","https://city.milwaukee.gov/File-Library/Agendas/2025/March/Amended-MPL-Board-3.25.25.pdf","dev225_local_library_slot_l12","direct"),
 ("unknown_exposure","https://www.oregon.gov/unseen-probe","dev230_unknown_exposure_host:oregon.gov","linked"),
 ("policy_only","https://www.indypl.org/copyright-notice",None,"policy"),
 ("federal_prior","https://www.gsa.gov/system/files/GSA-FY-2024-Annual-Performance-Report-Final-508-Jan-2025.pdf",None,"prior"),
 ("treasury_prior","https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_202611.pdf",None,"prior"),
 ("unrelated","https://example.invalid/unrelated-source",None,"unrelated")
]
before=fingerprint();assert before["tracked"]["head"]=="e64d010134e99e79cc3ec7d1935e0cb9873240ab"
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
        elif kind=="policy":assert a==b and not b["excluded"] and "https://indypl.org/copyright-notice" in pol
        elif kind=="prior":assert a==b and b["excluded"]
        elif kind=="unrelated":assert a==b and not b["excluded"]
        rows.append(dict(case=label,url=u,prior=a,current=b,policy_exposure=pol))
after=fingerprint();assert before==after
assert all(x["computed"]==1 for x in stats.values())
out=dict(schema="v37_dev231_actual_library_composed_screen",scope="actual prior screen and append-only extension, fixed metadata probes only; no source access or independent admission",before=before,after=after,runner_sha256=sha(Path(__file__)),new_screen_sha256=sha(P/"source_screen_dev230.py"),results=rows,stats=stats,seconds=round(time.monotonic()-t,3),scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
p=P/"evidence/v37_dev231_actual_library_composed_screen.json";p.open("xb").write((json.dumps(out,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode())
print(sha(p),out["seconds"],len(rows),"validators",len(stats),"hits",sum(x["hits"] for x in stats.values()))

