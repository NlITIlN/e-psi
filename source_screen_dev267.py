"""Dev267: ANZ method-first exposure reservations, not scientific admission."""
import hashlib,json,re
from pathlib import Path
from urllib.parse import urlsplit,unquote
from eval_exclusion_reference import canonical_url
import source_screen_dev259 as previous

BASE=Path(__file__).resolve().parent
PINS={
"evidence/v37_dev261_method_first_statistics_roster.json":"7e847279f4e4f44ccbc6627dbd5f2ccd819fbc12d82d01f0b253c228e2a0bd6d",
"evidence/v37_dev262_method_first_statistics_discovery.json":"41e51b6b0a1a9d72f6fb3343d84ceebdf59aef9a2a96b220199fe4e008b509fa",
"evidence/v37_dev263_method_first_title_screen.json":"c8aacd4137b1135bf624886a817a536224fa3af3cf4dbd482564a98959517988",
"evidence/v37_dev264_method_first_scope_preflight.json":"a73391e71e2c5a8689f846638d802ed0d203f4d6dcfa051cfb4a5f0b0edf656d",
"evidence/v37_dev265_method_first_bounded_followup.json":"b78463f9ccb956e0a31dcd16d688af38b9cded6e272041d588124f6234c5b036",
"evidence/v37_dev266_method_first_bounded_followup_result.json":"6746288e100f35eb39b9f50a853633be76d8afe13e2df6a87853010c4f72bf4d",
"evidence/v37_dev259_method_exposure_reservations.json":"4e0597ac83536daa573d9be44f6910327584ddce6c6bdedae856e6354a9c8406",
"evidence/v37_dev260_actual_method_composed_screen.json":"58d86caf3b1cf378209fae0ebcc77c8bb1abae933b45e32adfb6862ad9cf9897",
}
RECEIPT=BASE/"evidence/v37_dev267_anz_statistics_exposure_reservations.json"
SLOTS=[f"S{i:02}" for i in range(1,16)]
POLICY_URLS=[
"https://www.aihw.gov.au/copyright",
"https://www.homeaffairs.gov.au/access-and-accountability/using-our-website/copyright-and-disclaimer",
"https://www.asic.gov.au/about-asic/dealing-with-asic/copyright-and-linking-to-our-websites",
"https://cer.gov.au/about-us/our-policies/copyright",
"https://www.acma.gov.au/copyright-notice",
"https://www.justice.govt.nz/about-this-site/copyright/",
"https://www.dia.govt.nz/Legal-Copyright-Index",
"https://www.immigration.govt.nz/about-us/about-this-site/copyright/",
]
FAMILY_LINKS={
"https://www.homeaffairs.gov.au/research-and-stats/files/student-temporary-grad-program-report-june-2025.pdf",
"https://data.gov.au/dataset/ds-dga-324aa4f7-46bb-4d56-bc2d-772333a2317e/details",
"https://mbienz.shinyapps.io/migration_data_explorer/",
}
GROUPS={"dev267_mbie_immigration_parent_precaution":["S10","S14"]}
def root(s):return "dev261_anz_statistics_slot_"+s.lower()
def sensitive(u):
    p=urlsplit(u);keys=[unquote(q.split("=",1)[0]) for q in p.query.split("&") if "=" in q]
    return previous.sensitive(u) or any(re.search(r"searchanalytics|analytics[_-]?id|tracking[_-]?id",k,re.I) for k in keys)
def safe_path(u):
    p=urlsplit(u);previous.req(p.hostname and p.scheme in ("https","http"),"invalid path")
    host=p.hostname.lower()
    if p.port and p.port not in (80,443):host+=":"+str(p.port)
    return canonical_url(p.scheme+"://"+host+p.path)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(n):
    k=next(k for k in PINS if f"dev{n}_" in k);p=BASE/k
    previous.req(sha(p)==PINS[k],"input drift: "+k)
    return json.loads(p.read_bytes())
def req(ok,msg):previous.req(ok,msg)
def build():
    a,b,t,m,f,z,old,prior=[get(n) for n in (261,262,263,264,265,266,259,260)]
    req([r["slot"] for r in a["slots"]]==[r["slot"] for r in b["rows"]]==[r["slot"] for r in t["rows"]]==[r["slot"] for r in m["rows"]]==SLOTS,"slot order")
    req([(r["slot"],r["url"]) for r in f["slots"]]==[(r["slot"],r["url"]) for r in z["rows"]]==[(r["slot"],r["url"]) for r in z["direct_fetches"]],"follow-up substitution")
    req(all(x["actual_scientific_n"]==0 and not x["external_source_dispatch"] and not x["weight_training"] for x in (a,b,t,m,f,z)),"scope")
    req(all(not r["method_verified"] and not r["scientific_admission"] for r in m["rows"]+z["rows"]),"method scope")
    req(z["eligible_field_count"]==0 and prior["before"]==prior["after"],"closeout")
    d={};policy={canonical_url(u) for u in POLICY_URLS}
    for r in m["direct_fetches"]:
        for l in r.get("links",[]):
            if "url" in l and re.search(r"^(?:copyright|crown copyright|terms of use)",l.get("label",""),re.I) and not sensitive(l["url"]):
                policy.add(canonical_url(l["url"]))
    def add_hash(h,path,slot,origin,kind):
        req(re.fullmatch(r"[a-f0-9]{64}",h) and "?" not in path and "#" not in path,"bad hash-only input")
        if not path.startswith(("https://","http://")):path="https://"+path
        q=d.setdefault("sha256:"+h,dict(raw=None,raw_sha256=h,redacted_host_path=safe_path(path),ambiguous_path=None,canonical=None,occurrences=[],source_roots=[],family_roots=[],policy_only=False,ambiguous=False,redacted=True))
        q["occurrences"].append(dict(slot=slot,origin=origin,kind=kind))
    def add(u,slot,origin,kind,family=False):
        if sensitive(u):
            add_hash(hashlib.sha256(u.encode()).hexdigest(),safe_path(u),slot,origin,kind)
            return
        # Preserve ambiguous inline punctuation tokens, never infer an entire host family.
        if kind=="inline" and re.search(r"(?:\)\.|/\.|\*\*|\)HTML|\)PDF|\)CSV|\)ZIP)$",u):
            p=urlsplit(u);trimmed=u.rstrip(").*")
            q=d.setdefault(u,dict(raw=u,raw_sha256=None,redacted_host_path=None,ambiguous_path=safe_path(trimmed),canonical=None,occurrences=[],source_roots=[],family_roots=[],policy_only=False,ambiguous=True,redacted=False))
        else:
            c=canonical_url(u)
            q=d.setdefault(u,dict(raw=u,raw_sha256=None,redacted_host_path=None,ambiguous_path=None,canonical=c,occurrences=[],source_roots=[],family_roots=[],policy_only=c in policy,ambiguous=False,redacted=False))
            if not q["policy_only"]:
                q["source_roots"]=sorted(set(q["source_roots"])|{root(slot)})
                if family:q["family_roots"]=sorted(set(q["family_roots"])|{root(slot)})
        q["occurrences"].append(dict(slot=slot,origin=origin,kind=kind))
    for r in b["rows"]:
        req(r["headers_complete"] and not r["redacted_references"],"discovery incomplete")
        for key,kind in (("source_result_urls","header"),("additional_urls","inline")):
            for u in r[key]:add(u,r["slot"],"dev262_search",kind)
    owners={}
    for r,mr in zip(t["rows"],m["rows"]):
        req(r["selected_urls"]==mr["selected_urls"],"substitution")
        s=r["slot"]
        for u in r["selected_urls"]:
            owners[u]=s;add(u,s,"dev263_selection","header",True)
        for u in mr.get("refs",[]):add(u,s,"dev264_bounded_reference","explicit_link",u in FAMILY_LINKS)
    req(set(owners)=={r["url"] for r in m["direct_fetches"]} and len(owners)==16,"initial fetch whitelist")
    def add_fetch(r,origin):
        s=r["slot"];add(r["url"],s,origin,"header",True)
        if r.get("final_url") and r["final_url"]!=r["url"]:add(r["final_url"],s,origin+"_final","explicit_link",True)
        if r.get("redirect"):
            v=r["redirect"]
            if isinstance(v,str):add(v,s,origin+"_redirect","explicit_link")
            else:add_hash(v["sha256"],v["safe_host_path"],s,origin+"_redirect","redacted_link")
        for l in r.get("links",[]):
            if "url" in l:add(l["url"],s,origin+"_related","explicit_link",l["url"] in FAMILY_LINKS)
            else:add_hash(l["raw_sha256"],l["safe_host_path"],s,origin+"_related","redacted_link")
    for r in m["direct_fetches"]:add_fetch(r,"dev264_fetch")
    for r in f["slots"]:add(r["url"],r["slot"],"dev265_whitelist","header",True)
    for r in z["direct_fetches"]:add_fetch(r,"dev266_fetch")
    out=sorted(d.values(),key=lambda q:q["raw"] or q["raw_sha256"])
    counts=dict(unique_raw_or_hash=len(out),source_tokens=sum(bool(q["source_roots"]) for q in out),policy_tokens=sum(q["policy_only"] for q in out),ambiguous_tokens=sum(q["ambiguous"] for q in out),redacted_tokens=sum(q["redacted"] for q in out),source_canonical=len({q["canonical"] for q in out if q["source_roots"]}),family_canonical=len({q["canonical"] for q in out if q["family_roots"]}),policy_canonical=len({q["canonical"] for q in out if q["policy_only"]}),occurrences=sum(len(q["occurrences"]) for q in out),search_occurrences=sum(o["origin"]=="dev262_search" for q in out for o in q["occurrences"]))
    req(counts["search_occurrences"]==194,"search count")
    return dict(schema="v37_dev267_anz_statistics_exposure_reservations",prior_pins=PINS,records=out,counts=counts,precaution_groups={k:[root(s) for s in ss] for k,ss in GROUPS.items()},scope="Append-only method-first search/source exposure, no empirical family identity or independence. Only selected method/series and explicitly linked series receive family precaution. Policy links separate. Analytics or sensitive tokens only SHA and safe path. Ambiguous inline punctuation is reserved by normalized exact path, not host-wide exclusion.",scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
def load():
    d=json.loads(RECEIPT.read_bytes());req(d==build(),"replay mismatch");return d
def apply_reservations(c,prior):
    req(not prior["admitted"] and not prior["independence_verified"],"prior scope")
    d=load();direct=set(prior["direct_collisions"]);linked=set(prior["linked_collisions"])
    urls={canonical_url(u) for u in c["source_urls"]};paths={safe_path(u) for u in urls};family=set()
    for q in d["records"]:
        if q["source_roots"] and q["canonical"] in urls:
            direct.update(q["source_roots"]);family.update(q["family_roots"])
        if q["redacted"] and q["redacted_host_path"] in paths:linked.add("dev267_redacted_path:"+q["raw_sha256"])
        if q["ambiguous"] and q["ambiguous_path"] in paths:linked.add("dev267_ambiguous_path:"+hashlib.sha256(q["raw"].encode()).hexdigest())
    for group,roots in d["precaution_groups"].items():
        if family & set(roots):linked.add(group)
    linked-=direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),admitted=False,independence_verified=False)
def screen(c):return apply_reservations(c,previous.screen(c))
def policy_exposure(c):
    urls={canonical_url(u) for u in c["source_urls"]}
    return sorted(set(previous.policy_exposure(c))|{q["canonical"] for q in load()["records"] if q["policy_only"] and q["canonical"] in urls})
if __name__=="__main__":
    d=build();RECEIPT.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
    print(sha(RECEIPT),d["counts"])
