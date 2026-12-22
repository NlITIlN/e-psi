"""Known-seen content exclusion, not proof of semantic independence."""
import json,re,hashlib,unicodedata
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit,parse_qsl,urlencode
from bc_candidate_reference import B_SCENARIOS,B_ARMS,render_b,C_SCENARIOS
from b_asymmetric_reference import SCENARIO
from b_transfer_reference import ROOTS,FAMILIES,render
from c_rubric_prospective import DOSSIERS
BASE=Path(__file__).parent
PATH="evidence/v36_eval_root_blacklist_2026-12-23.json"
def norm(t):
    if not isinstance(t,str) or not t.strip(): raise ValueError("missing text")
    return " ".join(unicodedata.normalize("NFKC",t).casefold().split())
def digest(t):return hashlib.sha256(norm(t).encode()).hexdigest()
def canonical_url(s):
    u=urlsplit(s)
    if u.scheme not in ("http","https") or not u.hostname or u.username or u.password:raise ValueError("invalid source URL")
    host=u.hostname.casefold().removeprefix("www.")
    if u.port and u.port not in (80,443):host+=":"+str(u.port)
    q=sorted((k,v) for k,v in parse_qsl(u.query,keep_blank_values=True) if not k.lower().startswith("utm_") and k.lower() not in ("fbclid","gclid"))
    return urlunsplit(("https",host,u.path.rstrip("/") or "/",urlencode(q),""))
def load(p):return json.loads((BASE/p).read_bytes())
def make(a_roots):
    blocks=[]
    def add(root,group,*,aliases=(),urls=(),texts=(),templates=(),core=False):
        blocks.append(dict(root=root,group=group,aliases=sorted(set(aliases)),urls=sorted({canonical_url(u) for u in urls}),normalized_content_sha256=sorted({digest(t) for t in texts}),templates=sorted(set(templates)),core=core))
    details={f["root"]:f for batch in ("a004","a005") for f in load("fixtures/task_a_source_backed_"+batch+".json")["families"]}
    for a in a_roots:
        f=details.get(a["root"])
        txt=[] if f is None else ["\n".join(f["dossier"]),f["task"]]
        add(a["root"],"a_"+a["batch"],urls=[a["source"]],texts=txt,templates=["a_"+a["batch"]+"_author_packet_v1"],core=True)
    b0=B_SCENARIOS[0]
    add("fictional_blue_disk","b_authored_shared_protocol",aliases=[b0[0]],texts=[render_b(s,k) for s in (b0,SCENARIO) for k in B_ARMS],templates=["b_authored_shared_protocol"],core=True)
    for s in B_SCENARIOS[1:]:
        add(s[0],"b_ancillary",texts=[render_b(s,k) for k in B_ARMS],templates=["b_authored_shared_protocol"])
    for r in ROOTS:
        add(r,"b_authored_shared_protocol",texts=[FAMILIES[r]["source"]]+[render(r,k) for k in B_ARMS],templates=["b_authored_shared_protocol"],core=True)
    for r,subject,facts in C_SCENARIOS:
        add(r,"c_live_shared_protocol",texts=["\n".join(x[1] for x in facts)],templates=["c_live_shared_protocol"],core=True)
    for r,ds in DOSSIERS.items():
        add("c_rubric_"+r,"c_rubric_shared_author",texts=[ds[0]],templates=["c_rubric_shared_author"],core=True)
    s0=load("fixtures/task_a_train_s0.json")["rows"]
    for r in sorted({x["root"] for x in s0}):
        rows=[x for x in s0 if x["root"]==r]
        add(r,"s0_technical",texts=["\n".join(x["dossier"]) for x in rows],templates=["task_a_train_s0"])
    for x in load("fixtures/local_interface_smoke_v1.json")["items"]:
        add(x["family"],"interface_smoke",aliases=[x["id"]],texts=[x["prompt"]],templates=["local_interface_smoke_v1"])
    d=load("fixtures/task_a_drainage_contrast_v1.json")
    add(d["family_root"],"drainage",texts=[x["dossier"] for x in d["cases"]],templates=["task_a_drainage_contrast_v1"])
    if sum(b["core"] for b in blocks)!=23 or len({b["root"] for b in blocks})!=len(blocks):raise ValueError("unexpected roots")
    return dict(schema="v36_known_seen_denylist_v1",scope="known enumerated artifacts only; not exhaustive historical exposure or semantic deduplication",core_roots=23,ancillary_roots=len(blocks)-23,blocks=blocks)
def evaluate(candidate,deny):
    """Fail closed on absent lineage. Exact collision rejection, not approval."""
    required=("root","aliases","source_urls","source_text","template_ids","template_skeleton","lineage_reviewed")
    if any(k not in candidate for k in required) or candidate["lineage_reviewed"] is not True:raise ValueError("missing reviewed provenance")
    if any(not isinstance(candidate[k],list) for k in ("aliases","source_urls","template_ids")) or not candidate["template_ids"]:raise ValueError("missing template provenance")
    names={norm(x) for x in [candidate["root"]]+candidate["aliases"]}
    urls={canonical_url(u) for u in candidate["source_urls"]}
    texts={digest(candidate["source_text"]),digest(candidate["template_skeleton"])}
    templates={norm(x) for x in candidate["template_ids"]}
    found=[]
    for b in deny["blocks"]:
        if names & {norm(x) for x in [b["root"]]+b["aliases"]} or urls & set(b["urls"]) or texts & set(b["normalized_content_sha256"]) or templates & {norm(x) for x in b["templates"]}:
            found.append(b["root"])
    return dict(excluded=bool(found),collisions=found,independence_verified=False,admitted=False)

