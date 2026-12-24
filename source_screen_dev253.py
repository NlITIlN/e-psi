"""Dev253: append-only official-report exposure reservations, not admission or independence."""
import json,hashlib,re
from pathlib import Path
from urllib.parse import urlsplit
from eval_exclusion_reference import canonical_url
import source_screen_dev238 as previous

BASE=Path(__file__).resolve().parent
PINS={
 "evidence/v37_dev240_official_report_roster.json":"4c21d6bd330746bbfbb82372478e2f6c9edb0e5b2a27cd8cb5cf49096b1cd7c3",
 "evidence/v37_dev241_official_report_discovery.json":"9a8377d990013f1c10ee82b6118756faab99bcc33d2b3e0f6065d230f36c52a9",
 "evidence/v37_dev242_official_report_title_screen.json":"bf43d3bd1b2cd9d1ba2c65bbc55e58c40278132dfaf767c798efb56b04ce5d58",
 "evidence/v37_dev243_official_report_rights_preflight.json":"2163a7a9ef1ea741a0d0ddb8e2cf986d1a30a397c48c88a5eecfd7b5476acf19",
 "evidence/v37_dev250_field_matrix.json":"db4ae728067bcd2073efc2462eaf7856c86b25a3a275eb57b8703b7096c6f04d",
 "evidence/v37_dev251_candidate_visual_provenance.json":"d340fb686355cd0075084b7320a5e12f16053b82032237f44dc7536b1e9ae4ed",
 "evidence/v37_dev252_layout_flag_review.json":"594cb824ee27824e5603130a2ec9d8ecf67cc7dd14dd053f17b81200e50efad2",
 "evidence/v37_dev253_bounded_link_reconciliation.json":"c3624bb4ae8bece243f6e5ec470e0a0ad077865e6f0e90de4d9c53505b8f95de",
 "evidence/v37_dev238_canadian_exposure_reservations.json":"c4491db77666fd9972c8689a2562f97a3fb398f48f6187a0fd7df9b0ad2fd370",
 "evidence/v37_dev239_actual_canadian_composed_screen.json":"dc8d3cfb5ca5a46ef15ede480e5449fd298f3cd4ec52c715daab909979a259cd",
}
RECEIPT=BASE/"evidence/v37_dev253_official_report_exposure_reservations.json"
SLOTS=[f"G{i:02}" for i in range(1,19)]
SENSITIVE=previous.SENSITIVE
AMBIG=previous.AMBIG
GROUPS={
 "dev253_defra_shared_parent_precaution":["G02","G05","G07","G13","G16"],
 "dev253_dbt_shared_parent_precaution":["G01","G04","G11"],
 "dev253_hmrc_related_operations_precaution":["G17","G18"],
}
def root(s):return "dev240_uk_report_slot_"+s.lower()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load_inputs():
    d={}
    for path,pin in PINS.items():
        p=BASE/path
        if sha(p)!=pin:raise ValueError("input drift: "+path)
        d[path]=json.loads(p.read_bytes())
    return d
def get(d,n,term=None):
    return next(v for k,v in d.items() if f"dev{n}_" in k and (term is None or term in k))
def req(ok,msg):
    if not ok:raise ValueError(msg)

def build():
    d=load_inputs();a=get(d,240);b=get(d,241);t=get(d,242);p=get(d,243)
    m=get(d,250);v=get(d,251);x=get(d,253,"bounded_link")
    req([r["slot"] for r in a["slots"]]==SLOTS,"roster order")
    for group in (b["rows"],t["rows"],p["rows"],m["rows"]):
        req([r["slot"] for r in group]==SLOTS,"slot order")
        req(all(r["scientific_admission"] is False for r in group),"scope")
    req(a["actual_scientific_n"]==b["actual_scientific_n"]==p["actual_scientific_n"]==m["actual_scientific_n"]==v["actual_scientific_n"]==0,"scientific n")
    policy={canonical_url(u) for u in a["policy_basis"]}
    records={}
    def add(u,origin,kind,roots,family=False):
        if SENSITIVE.search(u):
            h=hashlib.sha256(u.encode()).hexdigest()
            q=records.setdefault("sha256:"+h,dict(raw=None,raw_sha256=h,redacted_host_path=previous.safe_sensitive(u),unknown_host=None,canonical=None,occurrences=[],source_roots=[],family_roots=[],policy_only=False,ambiguous=False,redacted=True))
        elif kind=="inline" and AMBIG.search(u):
            match=re.match(r"https?://([a-z0-9.-]+)",u,re.I)
            host=match.group(1).lower().removeprefix("www.") if match else None
            if not host or "." not in host:raise ValueError("unscoped ambiguous token")
            # A broad GOV.UK host match would be disproportionate; any such ambiguity requires explicit review.
            q=records.setdefault(u,dict(raw=u,raw_sha256=None,redacted_host_path=None,unknown_host=host,canonical=None,occurrences=[],source_roots=[],family_roots=[],policy_only=False,ambiguous=True,redacted=False))
        else:
            c=canonical_url(u)
            q=records.setdefault(u,dict(raw=u,raw_sha256=None,redacted_host_path=None,unknown_host=None,canonical=c,occurrences=[],source_roots=[],family_roots=[],policy_only=c in policy,ambiguous=False,redacted=False))
            if not q["policy_only"]:
                q["source_roots"]=sorted(set(q["source_roots"])|roots)
                if family:q["family_roots"]=sorted(set(q["family_roots"])|roots)
        q["occurrences"].append(dict(origin=origin,kind=kind))
    def add_link(link,origin,roots,family=True):
        if "url" in link:add(link["url"],origin,"explicit_link",roots,family)
        else:
            # Hash-only input never reconstructed. The actual frozen input has no redacted links.
            h=link["redacted_sha256"];path=link["safe_host_path"]
            req(re.fullmatch(r"[a-f0-9]{64}",h) and "?" not in path and "#" not in path,"bad hash-only link")
            q=records.setdefault("sha256:"+h,dict(raw=None,raw_sha256=h,redacted_host_path="https://"+path,unknown_host=None,canonical=None,occurrences=[],source_roots=[],family_roots=[],policy_only=False,ambiguous=False,redacted=True))
            q["occurrences"].append(dict(origin=origin,kind="redacted_link"))
    for u in a["policy_basis"]:add(u,"dev240_policy","policy",set())
    for r in b["rows"]:
        for key,kind in (("source_result_urls","header"),("additional_urls","inline")):
            for u in r[key]:add(u,"dev241_discovery:"+r["slot"],kind,{root(r["slot"])})
        req(not r["redacted_references"],"unexpected redacted discovery input")
    for r in t["rows"]:add(r["candidate_url"],"dev242_title:"+r["slot"],"header",{root(r["slot"])},True)
    prefixes={}
    for r in p["rows"]:
        rr={root(r["slot"])}
        add(r["landing_url"],"dev243_landing:"+r["slot"],"header",rr,True)
        add(r["selected_url"],"dev243_selected:"+r["slot"],"header",rr,True)
        for link in r["attachments"]:add_link(link,"dev243_attachment:"+r["slot"],rr)
        prefix=x["charity_parent"]["parent_url"] if r["slot"]=="G03" else r["landing_url"]
        c=canonical_url(prefix)
        req(c.startswith("https://gov.uk/government/publications/") and not urlsplit(c).query,"invalid report prefix")
        prefixes[c]=root(r["slot"])
    for r in x["rows"]:
        for link in r["links"]:add_link(link,"dev253_related:"+r["slot"],{root(r["slot"])})
    q=x["charity_parent"]
    add(q["parent_url"],"dev253_g03_parent","header",{root(q["slot"])},True)
    for link in q["attachments"]:add_link(link,"dev253_g03_attachment",{root(q["slot"])})
    for r in v["rows"]:
        for link in r["links"]:add_link(link,"dev251_provenance:"+r["slot"],{root(r["slot"])})
        if r["slot"]=="G13":
            # Defra plan hyperlink appeared twice in the report page.
            u="https://www.gov.uk/government/publications/department-for-environment-food-and-rural-affairs-outcome-delivery-plan"
            add(u,"dev251_provenance:G13","repeat_link",{root("G13")},True)
    # Exact same report landing/attachment/linked URL only, not URL-host generalization.
    out=sorted(records.values(),key=lambda z:z["raw"] or z["raw_sha256"])
    counts=dict(unique_raw_or_hash=len(out),source_tokens=sum(bool(z["source_roots"]) for z in out),policy_tokens=sum(z["policy_only"] for z in out),ambiguous_tokens=sum(z["ambiguous"] for z in out),redacted_tokens=sum(z["redacted"] for z in out),source_canonical=len({z["canonical"] for z in out if z["source_roots"]}),family_canonical=len({z["canonical"] for z in out if z["family_roots"]}),policy_canonical=len({z["canonical"] for z in out if z["policy_only"]}),occurrences=sum(len(z["occurrences"]) for z in out))
    return dict(schema="v37_dev253_official_report_exposure_reservations",prior_pins=PINS,slots=[root(s) for s in SLOTS],records=out,counts=counts,report_path_prefixes=prefixes,precaution_groups={k:[root(s) for s in ss] for k,ss in GROUPS.items()},scope="search tokens are prior exposure, not family identity. Explicit linked report formats and precise slug prefix precaution only. Shared parent/operations group precaution, no empirical independence or data overlap claim. General policies separate. Bounded actual URL tokens only; not exhaustive web graph.",scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
def load():
    d=json.loads(RECEIPT.read_bytes())
    if d!=build():raise ValueError("reservation replay mismatch")
    return d
def apply_reservations(c,prior):
    if prior["admitted"] or prior["independence_verified"]:raise ValueError("prior scope")
    d=load();direct=set(prior["direct_collisions"]);linked=set(prior["linked_collisions"])
    urls={canonical_url(u) for u in c["source_urls"]}
    family=set()
    if c.get("root") in d["slots"]:
        direct.add(c["root"]);family.add(c["root"])
    for z in d["records"]:
        if z["source_roots"] and z["canonical"] in urls:
            direct.update(z["source_roots"]);family.update(z["family_roots"])
        if z["ambiguous"] and z["unknown_host"] not in ("gov.uk","assets.publishing.service.gov.uk") and any(urlsplit(u).netloc==z["unknown_host"] for u in urls):
            linked.add("dev253_unknown_exposure_host:"+z["unknown_host"])
        if z["redacted"] and any(u.split("?")[0]==z["redacted_host_path"] for u in urls):
            linked.add("dev253_redacted_path:"+z["raw_sha256"])
    for prefix,r in d["report_path_prefixes"].items():
        if any(u.split("?")[0].startswith(prefix+"/") for u in urls):
            if r not in direct:linked.add("dev253_report_path_precaution:"+r)
            family.add(r)
    for group,roots in d["precaution_groups"].items():
        if set(roots)&family:linked.add(group)
    linked-=direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),admitted=False,independence_verified=False)
def screen(c):return apply_reservations(c,previous.screen(c))
def policy_exposure(c):
    urls={canonical_url(u) for u in c["source_urls"]}
    return sorted(set(previous.policy_exposure(c))|{z["canonical"] for z in load()["records"] if z["policy_only"] and z["canonical"] in urls})
if __name__=="__main__":
    d=build();RECEIPT.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
    print(sha(RECEIPT),d["counts"])
