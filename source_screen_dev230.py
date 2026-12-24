"""Dev230 append-only exclusions from library discovery. Never certifies independence."""
import json, hashlib, re
from pathlib import Path
from urllib.parse import urlsplit
from eval_exclusion_reference import canonical_url
import source_screen_dev205 as old

BASE=Path(__file__).resolve().parent
PINS={
 "evidence/v37_dev225_local_library_discovery_roster.json":"ac4eba90f0385a03d653e860026a7b2517d4ab33a0485c4ee141c1113e27013c",
 "evidence/v37_dev226_local_library_discovery_wave1.json":"18b6f2125452869dfb347dec956d21cf00f621998f8bf9f59a759279e25e6dc5",
 "evidence/v37_dev227_local_library_discovery_continuation.json":"0da9c0cef4c1149f1407ade84373eebb26811e0d979b688db1870dc8ff820fba",
 "evidence/v37_dev228_local_library_scope_screen.json":"630eb82c4f61073748f3f77b2a7620041f0c97a6bd99985218251d50b230acef",
 "evidence/v37_dev229_local_library_rights_version_screen.json":"a901ec0723c21891f2e9363d9bf351a78e070daccd2b9625c37f8e17a3797aea",
 "evidence/v37_dev205_seen_reservations.json":"da10fe7af6dc2d7b79528f2c21fec6406ab10ac6d3161d807a97351d22f9faf4",
 "evidence/v37_dev206_actual_composed_source_screen.json":"1ec9a4d0342729d73aca8f8b69f0b2068e6fec826a7d9f18b08eb63cecf7240d",
}
RECEIPT=BASE/"evidence/v37_dev230_local_library_reservations.json"
POLICIES={
 "http://rightsstatements.org/vocab/InC/1.0/",
 "https://www.indypl.org/copyright-notice",
 "https://www.indypl.org/plans-policies/web-content-policy",
 "https://digital.denverlibrary.org/pages/terms",
 "https://history.denverlibrary.org/about/conditions-and-image-permissions",
 "https://www.indypl.org/plans-policies/acceptable-use-policy",
 "https://www.indypl.org/plans-policies/materials-selection-policy",
 "https://indypl.org/plans-policies/library-circulation-policies",
 "https://denverlibrary.org/content/library-use-policy",
 "https://denverlibrary.org/computer-internet-policy",
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load_inputs():
    d={}
    for name,pin in PINS.items():
        p=BASE/name
        if sha(p)!=pin:raise ValueError("input drift: "+name)
        d[name]=json.loads(p.read_bytes())
    return d
def get(d,n):
    return next(v for k,v in d.items() if f"dev{n}_" in k)
def root(slot):return "dev225_local_library_slot_"+slot.lower()
def ambiguous(token,kind):
    # Only for returned inline tokens, not arbitrary future URLs.
    return kind=="inline" and (token.endswith("Open") or token.endswith("**"))
def build():
    d=load_inputs();roster=get(d,225);first=get(d,226);second=get(d,227);screen=get(d,228);rights=get(d,229)
    rows=first["rows"]+second["rows"]
    if [(r["slot"],r["query"]) for r in rows]!=[(r["slot"],r["query"]) for r in roster["slots"]]:raise ValueError("roster/order")
    if any(r["scientific_admission"] for r in rows+screen["rows"]+rights["rows"]):raise ValueError("scope")
    records={}
    explicit={}
    for r in rights["rows"]:
        for u in [r["source"]]+r.get("report_urls",[])+r.get("alternate_urls",[]):
            explicit.setdefault(canonical_url(u),set()).add(root(r["slot"]))
    def add(u,origin,kind,roots):
        x=records.setdefault(u,dict(raw=u,occurrences=[],source_roots=[],policy_only=False,ambiguous=False,canonical=None,unknown_host=None))
        x["occurrences"].append(dict(origin=origin,kind=kind))
        if ambiguous(u,kind):
            x["ambiguous"]=True
        else:x["source_roots"]=sorted(set(x["source_roots"])|roots)
    for r in rows:
        for k,kind in (("source_result_urls","header"),("additional_urls","inline")):
            for u in r[k]:add(u,r["slot"],kind,{root(r["slot"])})
    for b in rights["observed_reference_batches"]:
        for k,kind in (("header_urls","header"),("inline_url_tokens","inline")):
            for u in b[k]:
                rs=explicit.get(canonical_url(u),set()) if not ambiguous(u,kind) else set()
                add(u,b["batch"],kind,rs or {"dev229_bounded_metadata_exposure"})
    policy_canon={canonical_url(u) for u in POLICIES}
    for x in records.values():
        u=x["raw"]
        if x["ambiguous"]:
            p=urlsplit(u)
            x["unknown_host"]=p.hostname.lower().removeprefix("www.") if p.hostname and p.port in (None,80,443) else None
            if x["unknown_host"] is None:raise ValueError("unscoped unknown exposure")
            # Ambiguous raw token and host precaution, not inferred canonical path.
            x["canonical"]=None;x["source_roots"]=[]
        else:
            x["canonical"]=canonical_url(u)
            if x["canonical"] in policy_canon:
                x["policy_only"]=True;x["source_roots"]=[]
    out=sorted(records.values(),key=lambda x:x["raw"])
    # Policy exposure is distinct; previous source collisions preserved at compose time.
    counts=dict(exact_tokens=len(out),source_tokens=sum(bool(x["source_roots"]) for x in out),policy_tokens=sum(x["policy_only"] for x in out),
                ambiguous_tokens=sum(x["ambiguous"] for x in out),source_canonical=len({x["canonical"] for x in out if x["source_roots"]}),
                policy_canonical=len({x["canonical"] for x in out if x["policy_only"]}),unknown_hosts=len({x["unknown_host"] for x in out if x["ambiguous"]}),
                occurrences=sum(len(x["occurrences"]) for x in out))
    return dict(schema="v37_dev230_local_library_reservations",prior_pins=PINS,slots=[root(r["slot"]) for r in rows],records=out,counts=counts,
                scope="exact exposed URLs, policy-only references, raw ambiguous tokens and exact-host precaution; not assumed source family identity or exhaustive semantic deduplication",scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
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
            linked.add("dev230_unknown_exposure_host:"+x["unknown_host"])
    linked-=direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),admitted=False,independence_verified=False)
def screen(c):return apply_reservations(c,old.screen(c))
def policy_exposure(c):
    urls={canonical_url(u) for u in c["source_urls"]}
    return sorted(set(old.policy_exposure(c))|{x["canonical"] for x in load()["records"] if x["policy_only"] and x["canonical"] in urls})
if __name__=="__main__":
    d=build();RECEIPT.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=True)+"\n").encode())
    print(sha(RECEIPT),d["counts"])

