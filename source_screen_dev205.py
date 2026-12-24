"""Append-only Dev205 reservations. Exclusion is not admission or independence."""
import json,hashlib
from pathlib import Path
from urllib.parse import urlsplit
from eval_exclusion_reference import canonical_url
import source_screen_dev177 as old
BASE=Path(__file__).resolve().parent
RECEIPT=BASE/"evidence/v37_dev205_seen_reservations.json"
PIN="da10fe7af6dc2d7b79528f2c21fec6406ab10ac6d3161d807a97351d22f9faf4"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load():
    if sha(RECEIPT)!=PIN:raise ValueError("reservation digest")
    d=json.loads(RECEIPT.read_bytes())
    for name,pin in d["prior_pins"].items():
        if sha(BASE/name)!=pin:raise ValueError("prior digest")
    return d
def apply_reservations(c,prior):
    if prior["admitted"] or prior["independence_verified"]:raise ValueError("prior exceeds scope")
    d=load(); direct=set(prior["direct_collisions"]);linked=set(prior["linked_collisions"])
    urls={canonical_url(u) for u in c["source_urls"]}
    raw=c.get("source_snapshot_sha256","")
    if type(raw) is not str:raise ValueError("raw hash type")
    roots={r["slot"]:r["root"] for r in d["rows"]}
    hit=set()
    for r in d["rows"]:
        if c.get("root")==r["root"] or urls.intersection(r["canonical_urls"]) or (raw and raw.lower() in r["raw_hashes"]):
            direct.add(r["root"]);hit.add(r["slot"])
        if r["unknown_exposure"] and any(urlsplit(u).netloc==r["domain"] or urlsplit(u).netloc.endswith("."+r["domain"]) for u in urls):
            linked.add(r["root"]);hit.add(r["slot"])
    for a,b in d["possible_links"]:
        if a in hit:linked.add(roots[b])
        if b in hit:linked.add(roots[a])
    linked-=direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),admitted=False,independence_verified=False)
def screen(c):return apply_reservations(c,old.screen(c))
def policy_exposure(c):
    d=load();urls={canonical_url(u) for u in c["source_urls"]}
    return sorted(set(old.policy_exposure(c))|(urls&{canonical_url(u) for u in d["policy_urls"]}))
