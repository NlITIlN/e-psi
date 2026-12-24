"""Dev238: append-only Canadian rights and dataset exposure ledger; no source admission."""
import json,hashlib,re
from pathlib import Path
from urllib.parse import urlsplit
from eval_exclusion_reference import canonical_url
import source_screen_dev230 as old
BASE=Path(__file__).resolve().parent
PINS={
 "evidence/v37_dev232_rights_first_roster.json":"b6419d3a4f79485e5c0dcdbbb9682edfa3a738134fa15f12541706ce85801f60",
 "evidence/v37_dev233_rights_first_discovery.json":"a171aff20a586ada22c22aeaad67a7923bae2f11712cf8337089a5d406fe8588",
 "evidence/v37_dev234_publisher_policy_screen.json":"f67bc7b015a6bfc9fc8c1c64955ad1cd3c8322cb7a806edad8ae0d547f78c6aa",
 "evidence/v37_dev235_fixed_dataset_metadata_roster.json":"d7afff7ea404eb6dfee6329f4277baa8ef1b33d7b4d054fabb0c4c75329c97ac",
 "evidence/v37_dev236_fixed_dataset_metadata_discovery.json":"7ce6bdad558974455b79ce4b422584af869e0dde8d2adfe0ae0c15ba21beae9e",
 "evidence/v37_dev237_dataset_scope_screen.json":"2b39ac5cfc540c1933180885a14ead4ce29ae4e1cfb4889ff6dd71fd17eba9a1",
 "evidence/v37_dev230_local_library_reservations.json":"486286249a3d14a1ebfc56454e83758db58ecd2d1e8366a3fa72b4e86cf22ada",
 "evidence/v37_dev231_actual_library_composed_screen.json":"253a14aedaa36df78a1b27f863b0c35c160ba2c5495c805f0ceaf482fd78b73f",
}
RECEIPT=BASE/"evidence/v37_dev238_canadian_exposure_reservations.json"
SENSITIVE=re.compile(r"X-(?:Amz|Goog)-|[?&](?:access_token|token|key|api_key|signature|sig|credential|auth|password|sessionid|session_id|code|secret|security_token|sas)=|https?://[^/]+@",re.I)
AMBIG=re.compile(r"(?:Open|\*\*|\)HTML|\)PDF|\)CSV|\)ZIP)$")
ECCC="https://www.canada.ca/en/environment-climate-change/services/environmental-indicators/solid-waste-diversion-disposal.html#toc6"
GENERAL_POLICIES={
"https://creativecommons.org/licenses/by/4.0/",
"https://www.edmonton.ca/sites/default/files/public-files/documents/Web-version2.1-OpenDataAgreement.pdf#page=3",
"https://www.donneesquebec.ca/fr/licence/#cc-by",
"https://www.kitchener.ca/council-and-city-administration/data-and-maps/open-data-licence",
"https://www.cityofkingston.ca/council-and-city-administration/city-policies/open-data-policy/",
"https://openregina.ca/pages/terms-of-use",
"https://ottawa.ca/en/city-hall/open-transparent-and-accountable-government/open-data/open-data-license-change-faq",
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load_inputs():
    d={}
    for name,pin in PINS.items():
        p=BASE/name
        if sha(p)!=pin:raise ValueError("input drift: "+name)
        d[name]=json.loads(p.read_bytes())
    return d
def get(d,n):return next(v for k,v in d.items() if f"dev{n}_" in k)
def root(slot):return "dev232_canadian_slot_"+slot.lower()
def safe_sensitive(u):
    p=urlsplit(u)
    if not p.hostname:raise ValueError("unscoped redaction")
    host=p.hostname.lower().removeprefix("www.")
    if p.port and p.port not in (80,443):host+=":"+str(p.port)
    return "https://"+host+(p.path.rstrip("/") or "/")
def build():
    d=load_inputs();a=get(d,232);b=get(d,233);p=get(d,234);m=get(d,235);c=get(d,236);s=get(d,237)
    if [x["slot"] for x in a["policy_slots"]]!=[x["slot"] for x in b["rows"]]:raise ValueError("policy slots")
    if [x["slot"] for x in m["slots"]]!=[x["slot"] for x in c["rows"]]:raise ValueError("metadata slots")
    if [x["slot"] for x in c["rows"]]!=[x["slot"] for x in s["rows"]]:raise ValueError("metadata screen slots")
    if any(x["scientific_admission"] for group in (b["rows"],p["rows"],c["rows"],s["rows"]) for x in group):raise ValueError("scope")
    policy={canonical_url(u) for u in GENERAL_POLICIES|{x["policy_url"] for x in p["rows"] if x["policy_url"]}}
    # Map source-specific metadata opens to existing slot root when possible, not a family identity claim.
    explicit={}
    for x in p["rows"]:
        if x["policy_url"]:explicit.setdefault(canonical_url(x["policy_url"]),set()).add(root(x["slot"]))
    for x in s["rows"]:
        if x["opened_url"]:explicit.setdefault(canonical_url(x["opened_url"]),set()).add(root(x["slot"]))
    records={}
    def add(u,origin,kind,roots):
        if SENSITIVE.search(u):
            h=hashlib.sha256(u.encode()).hexdigest()
            x=records.setdefault("sha256:"+h,dict(raw=None,raw_sha256=h,redacted_host_path=safe_sensitive(u),unknown_host=None,canonical=None,occurrences=[],source_roots=[],policy_only=False,ambiguous=False,redacted=True))
        elif kind=="inline" and AMBIG.search(u):
            # Preserve returned token, not interpreted canonical path. Host prefix is precaution only.
            match=re.match(r"https?://([a-z0-9.-]+)",u,re.I)
            host=match.group(1).lower().removeprefix("www.") if match else None
            if not host or "." not in host:raise ValueError("unscoped ambiguous token")
            x=records.setdefault(u,dict(raw=u,raw_sha256=None,redacted_host_path=None,unknown_host=host,canonical=None,occurrences=[],source_roots=[],policy_only=False,ambiguous=True,redacted=False))
        else:
            canon=canonical_url(u)
            x=records.setdefault(u,dict(raw=u,raw_sha256=None,redacted_host_path=None,unknown_host=None,canonical=canon,occurrences=[],source_roots=[],policy_only=canon in policy,ambiguous=False,redacted=False))
            if not x["policy_only"]:x["source_roots"]=sorted(set(x["source_roots"])|roots)
        x["occurrences"].append(dict(origin=origin,kind=kind))
    for phase,rows in (("publisher_policy",b["rows"]),("dataset_metadata",c["rows"])):
        for r in rows:
            for k,kind in (("source_result_urls","header"),("additional_urls","inline")):
                for u in r[k]:add(u,phase+":"+r["slot"],kind,{root(r["slot"])})
            if r.get("redacted_references"):raise ValueError("unexpected new redacted row; explicit hash import required")
    for x in p["observed_reference_batches"]:
        for k,kind in (("header_urls","header"),("inline_url_tokens","inline")):
            for u in x[k]:
                rs=explicit.get(canonical_url(u),set()) if not SENSITIVE.search(u) and not (kind=="inline" and AMBIG.search(u)) else set()
                add(u,x["batch"],kind,rs or {"dev234_bounded_policy_metadata_exposure"})
    for x in s["rows"]:
        if x["opened_url"]:add(x["opened_url"],"dev237_open:"+x["slot"],"header",{root(x["slot"])})
    add(ECCC,"dev235_general_method","header",{"dev235_general_method_exposure"})
    out=sorted(records.values(),key=lambda x:x["raw"] or x["raw_sha256"])
    counts=dict(unique_raw_or_hash=len(out),source_tokens=sum(bool(x["source_roots"]) for x in out),policy_tokens=sum(x["policy_only"] for x in out),ambiguous_tokens=sum(x["ambiguous"] for x in out),redacted_tokens=sum(x["redacted"] for x in out),source_canonical=len({x["canonical"] for x in out if x["source_roots"]}),policy_canonical=len({x["canonical"] for x in out if x["policy_only"]}),occurrences=sum(len(x["occurrences"]) for x in out))
    return dict(schema="v37_dev238_canadian_exposure_reservations",prior_pins=PINS,slots=[root(x["slot"]) for x in a["policy_slots"]],records=out,counts=counts,scope="exact/prior exposure only; signed tokens hashed and safe host/path retained; malformed inline token host precaution, policy-only separate; no admission",scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
def load():
    d=json.loads(RECEIPT.read_bytes())
    if d!=build():raise ValueError("reservation replay mismatch")
    return d
def apply_reservations(c,prior):
    if prior["admitted"] or prior["independence_verified"]:raise ValueError("prior scope")
    d=load();direct=set(prior["direct_collisions"]);linked=set(prior["linked_collisions"])
    urls={canonical_url(u) for u in c["source_urls"]}
    if c.get("root") in d["slots"]:direct.add(c["root"])
    for x in d["records"]:
        if x["source_roots"] and x["canonical"] in urls:direct.update(x["source_roots"])
        if x["ambiguous"] and any(urlsplit(u).netloc==x["unknown_host"] for u in urls):
            linked.add("dev238_unknown_exposure_host:"+x["unknown_host"])
        if x["redacted"] and any(u.split("?")[0]==x["redacted_host_path"] for u in urls):
            linked.add("dev238_redacted_path:"+x["raw_sha256"])
    linked-=direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),admitted=False,independence_verified=False)
def screen(c):return apply_reservations(c,old.screen(c))
def policy_exposure(c):
    urls={canonical_url(u) for u in c["source_urls"]}
    return sorted(set(old.policy_exposure(c))|{x["canonical"] for x in load()["records"] if x["policy_only"] and x["canonical"] in urls})
if __name__=="__main__":
    d=build();RECEIPT.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode())
    print(sha(RECEIPT),d["counts"])

