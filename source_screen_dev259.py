"""Dev259: incremental method exposure ledger; no scientific admission."""
import hashlib,json,re
from pathlib import Path
from urllib.parse import urlsplit,unquote
from eval_exclusion_reference import canonical_url
import source_screen_dev253 as previous

BASE=Path(__file__).resolve().parent
PINS={
"evidence/v37_dev255_fixed_method_followup_roster.json":"1e9c2940b28e8117e2cc9db0f39380121375f5c145da2ddc99ca90b86cf6b2de",
"evidence/v37_dev256_method_followup_discovery.json":"c48cddfd75b217a603d6c9ab0c26601b843d192f1abf040187f26f1f487d3179",
"evidence/v37_dev257_method_title_screen.json":"7669762f5c75ec535033f35059c0f95cd6682cd4f5f37e187635b60c56cb5970",
"evidence/v37_dev258_method_scope_screen.json":"faa534fa0d93b4a5e709b3af56ffb68bb2c977a8b10056cd1d183b20c957919a",
"evidence/v37_dev253_official_report_exposure_reservations.json":"aa95b88270adc10207e71c5d000c5a14c727c5bda44d7728c3b36a80f13ddcac",
"evidence/v37_dev254_actual_official_report_composed_screen.json":"44c10b145b90802acdfaaa123e783c5816ac98bf327a481cdb042d5ed303018c",
}
RECEIPT=BASE/"evidence/v37_dev259_method_exposure_reservations.json"
SLOTS=["G01","G03","G07","G10","G11","G13","G14","G16"]
SENSITIVE=re.compile(r"X-(?:Amz|Goog)-|[?&](?:access_token|token|key|api_key|signature|sig|credential|auth|password|sessionid|session_id|code|secret|security_token|sas|nonce|_rt_nonce|_wpnonce)=|https?://[^/]+@",re.I)
KEYS=re.compile(r"(?:nonce|token|secret|password|signature|credential|session|authentication|api[_-]?key)",re.I)
def sensitive(u):
    p=urlsplit(u)
    return bool(SENSITIVE.search(u) or p.username or any(KEYS.search(unquote(k.split("=",1)[0])) for k in p.query.split("&") if "=" in k))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def get(n):
    k=next(k for k in PINS if f"dev{n}_" in k)
    p=BASE/k
    req(sha(p)==PINS[k],"input drift: "+k)
    return json.loads(p.read_bytes())
def root(s):return previous.root(s)

POLICY={canonical_url(u) for u in [
"https://www.acas.org.uk/copyright",
"https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
"https://www.nationalarchives.gov.uk/doc/open-government-licence/",
]}
# Links warrant family precautions only if directly tied to the same operational series.
RELATED_FAMILY_LABELS={
"Bulletin: Acas helpline data (January to March 2025)",
"Tables: Acas helpline data January to March 2025 (OpenDocument Spreadsheet format, 13KB)",
"Bulletin: Acas helpline data (October to December 2024)",
"Tables: Acas helpline data October to December 2024 (OpenDocument Spreadsheet format, 13KB)",
"Bulletin: Acas helpline data (July to September 2024)",
"Tables: Acas helpline data July to September 2024 (OpenDocument Spreadsheet format, 38KB)",
"data set","Insolvency Service Legal Services Directorate and Insolvency Service Criminal Investigations Team",
"management information","statistical glossary","background quality report",
}
def build():
    a,b,t,m,p,q=[get(n) for n in (255,256,257,258,253,254)]
    req([r["slot"] for r in b["rows"]]==[r["slot"] for r in t["rows"]]==[r["slot"] for r in m["rows"]]==SLOTS,"slot order")
    req(all(x["actual_scientific_n"]==0 and not x["external_source_dispatch"] and not x["weight_training"] for x in (b,t,m)),"scope")
    req(all(not r["method_verified"] and not r["scientific_admission"] for r in m["rows"]),"method scope")
    req(q["before"]==q["after"],"prior fingerprint")
    d={}
    def add(u,slot,origin,kind,family=False):
        if sensitive(u):
            h=hashlib.sha256(u.encode()).hexdigest()
            z=d.setdefault("sha256:"+h,dict(raw=None,raw_sha256=h,redacted_host_path=previous.previous.safe_sensitive(u),unknown_host=None,canonical=None,occurrences=[],source_roots=[],family_roots=[],policy_only=False,ambiguous=False,redacted=True))
        elif kind=="inline" and previous.AMBIG.search(u):
            h=urlsplit(u).hostname
            req(h and "." in h,"unscoped ambiguous token")
            h=h.lower().removeprefix("www.")
            z=d.setdefault(u,dict(raw=u,raw_sha256=None,redacted_host_path=None,unknown_host=h,canonical=None,occurrences=[],source_roots=[],family_roots=[],policy_only=False,ambiguous=True,redacted=False))
        else:
            c=canonical_url(u)
            z=d.setdefault(u,dict(raw=u,raw_sha256=None,redacted_host_path=None,unknown_host=None,canonical=c,occurrences=[],source_roots=[],family_roots=[],policy_only=c in POLICY,ambiguous=False,redacted=False))
            if not z["policy_only"]:
                z["source_roots"]=sorted(set(z["source_roots"])|{root(slot)})
                if family:z["family_roots"]=sorted(set(z["family_roots"])|{root(slot)})
        z["occurrences"].append(dict(origin=origin,kind=kind,slot=slot))
    for r in b["rows"]:
        req(r["headers_complete"] and not r["redacted_references"],"discovery incomplete")
        for key,kind in (("source_result_urls","header"),("additional_urls","inline")):
            for u in r[key]:add(u,r["slot"],"dev256_search",kind)
    owners={}
    for r,mr in zip(t["rows"],m["rows"]):
        req(r["selected_method_url"]==mr["selected_method_url"],"substitution")
        s=r["slot"]
        if r["selected_method_url"]:
            owners[r["selected_method_url"]]=s
            add(r["selected_method_url"],s,"dev257_selection","header",True)
        for u in mr.get("auxiliary_urls",[]):
            owners[u]=s
            add(u,s,"dev258_direct_aux","header",True)
    req(set(owners)=={r["url"] for r in m["direct_fetches"]} and len(owners)==10,"fetch whitelist")
    for r in m["direct_fetches"]:
        req(r["http"]==200,"fetch")
        s=owners[r["url"]];add(r["url"],s,"dev258_fetch","header",True)
        for link in r["related_links"]:
            req("url" in link,"unexpected redacted link needs separate review")
            add(link["url"],s,"dev258_related","explicit_link",link["label"] in RELATED_FAMILY_LABELS)
    out=sorted(d.values(),key=lambda z:z["raw"] or z["raw_sha256"])
    counts=dict(unique_raw_or_hash=len(out),source_tokens=sum(bool(z["source_roots"]) for z in out),policy_tokens=sum(z["policy_only"] for z in out),ambiguous_tokens=sum(z["ambiguous"] for z in out),redacted_tokens=sum(z["redacted"] for z in out),source_canonical=len({z["canonical"] for z in out if z["source_roots"]}),family_canonical=len({z["canonical"] for z in out if z["family_roots"]}),policy_canonical=len({z["canonical"] for z in out if z["policy_only"]}),occurrences=sum(len(z["occurrences"]) for z in out),search_occurrences=sum(o["origin"]=="dev256_search" for z in out for o in z["occurrences"]))
    req(counts["search_occurrences"]==139,"search count")
    return dict(schema="v37_dev259_method_exposure_reservations",prior_pins=PINS,records=out,counts=counts,scope="Append-only extension, research exposure not empirical family identity or independence. Only directly related selected sources/series links receive family precaution. Previously captured generic policies separate. Nonce-like token only hash and safe path.",scientific_actual_n=0,admitted=False,independence_verified=False,model_training=False,calibration_access=False,holdout_access=False)
def load():
    d=json.loads(RECEIPT.read_bytes())
    req(d==build(),"replay mismatch")
    return d
def apply_reservations(c,prior):
    req(not prior["admitted"] and not prior["independence_verified"],"prior scope")
    d=load();direct=set(prior["direct_collisions"]);linked=set(prior["linked_collisions"])
    urls={canonical_url(u) for u in c["source_urls"]};family=set()
    for z in d["records"]:
        if z["source_roots"] and z["canonical"] in urls:
            direct.update(z["source_roots"]);family.update(z["family_roots"])
        if z["ambiguous"] and z["unknown_host"] not in ("gov.uk","assets.publishing.service.gov.uk") and any(urlsplit(u).netloc==z["unknown_host"] for u in urls):
            linked.add("dev259_unknown_exposure_host:"+z["unknown_host"])
        if z["redacted"] and any(u.split("?")[0]==z["redacted_host_path"] for u in urls):
            linked.add("dev259_redacted_path:"+z["raw_sha256"])
    for group,slots in previous.GROUPS.items():
        if family & {root(s) for s in slots}:linked.add(group)
    linked-=direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),admitted=False,independence_verified=False)
def screen(c):return apply_reservations(c,previous.screen(c))
def policy_exposure(c):
    urls={canonical_url(u) for u in c["source_urls"]}
    return sorted(set(previous.policy_exposure(c))|{z["canonical"] for z in load()["records"] if z["policy_only"] and z["canonical"] in urls})
if __name__=="__main__":
    d=build();RECEIPT.open("xb").write((json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
    print(sha(RECEIPT),d["counts"])
