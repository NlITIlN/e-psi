"""Dev101: corroborate registered source facts without asserting historical byte identity."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,json,re
BASE=Path(__file__).parent
SNAPSHOTS={
"release":("census_2020_apportionment_release_retrieved_20261224.html",342696,"6436b7e782d946feb6cff016a477bc0f12e6abf05319eb791ca101d1da977952","https://www.census.gov/newsroom/press-releases/2021/2020-census-apportionment-results.html","2026-12-24T00:06:10.4967995+03:00"),
"citation":("census_citation_policy_retrieved_20261224.html",369368,"ead208dffc4853b9e9f1e14b6fde815084e6f0f7bab3456d0cd3d7a237fe1c77","https://www.census.gov/about/policies/citation.html","2026-12-24T00:06:12.4061206+03:00"),
"open_data":("census_open_data_policy_retrieved_20261224.html",335448,"a479fba6394f0f182bde63946d11f91b6e6b26923b778ef2dcbc04bc670d5c0e","https://www.census.gov/topics/research/research-transparency-public-access/open-data.html","2026-12-24T00:06:13.5402928+03:00"),
}
class Text(HTMLParser):
    def __init__(self):super().__init__();self.hidden=0;self.chunks=[]
    def handle_starttag(self,t,a):
        if t in ("script","style"):self.hidden+=1
    def handle_endtag(self,t):
        if t in ("script","style") and self.hidden:self.hidden-=1
    def handle_data(self,d):
        if not self.hidden and d.strip():self.chunks.append(d.strip())
def plain(raw):
    a=Text();a.feed(raw.decode("utf-8",errors="strict"));return re.sub(r"\s+"," "," ".join(a.chunks))
def checked(raw,size,digest):
    if len(raw)!=size or hashlib.sha256(raw).hexdigest()!=digest:raise ValueError("snapshot changed")
    return plain(raw)
def facts(text):
    # Match the role/date/scope in a single sentence sequence, not merely numbers anywhere in the page.
    pat=r"resident population of the United States on April 1, 2020, was ([\d,]+)\. The U\.S\. resident population represents the total number of people living in the 50 states and the District of Columbia\. The resident population increased by ([\d,]+) or ([\d.]+)% from ([\d,]+) in 2010\."
    m=re.search(pat,text)
    if not m or "CB21-CN.30" not in text or "April 26, 2021" not in text:raise ValueError("missing exact release anchors")
    a,b,p,c=m.groups();a,b,c=[int(v.replace(",","")) for v in (a,b,c)]
    if a-c!=b:raise ValueError("inconsistent published absolute change")
    return dict(resident_2020=a,resident_2010=c,absolute_increase=b,displayed_percent_increase=p,reference_date="2020-04-01",publication_date="2021-04-26",scope="50 states and DC",release_id="CB21-CN.30")
def verify_local(directory):
    pages={};meta={}
    for k,(name,size,h,url,stamp) in SNAPSHOTS.items():
        raw=(directory/name).read_bytes();pages[k]=checked(raw,size,h)
        meta[k]=dict(file=name,bytes=size,sha256=h,requested_url=url,http_status=200,local_creation_msk=stamp,normalized_text_sha256=hashlib.sha256(pages[k].encode()).hexdigest())
    f=facts(pages["release"])
    if "Public-Use Statement" not in pages["citation"] or "Census Bureau as the source" not in pages["citation"]:
        raise ValueError("citation policy anchor")
    if "restricted-use data are not publicly available" not in pages["open_data"]:raise ValueError("open data policy scope")
    return dict(facts=f,snapshots=meta)
def fixture(root,path):
    d=json.loads(path.read_bytes());rows=[f for f in d["families"] if f["root"]==root]
    if len(rows)!=1:raise ValueError("source fixture roster")
    return rows[0]
def build(directory):
    c=verify_local(directory)
    a=fixture("census_2020_apportionment",BASE/"fixtures/task_a_source_backed_a004.json")
    b=fixture("bls_april_2020_employment_snapshot",BASE/"fixtures/task_a_source_backed_a005.json")
    if c["facts"]["resident_2020"]!=331449281 or c["facts"]["resident_2010"]!=308745538:raise ValueError("fixture disagreement")
    if not all(token in " ".join(a["dossier"]) for token in ("331,449,281","308,745,538","April 1, 2020","Washington, DC")):raise ValueError("unexpected historical anchor")
    if not all(token in " ".join(b["dossier"]) for token in ("14.7%","10.3 percentage points","20.5 million","881,000")):raise ValueError("unexpected BLS fixture anchors")
    return dict(schema="dev101_source_corroboration_v1",scope="method-development/evaluation partition only",
      census=dict(root=a["root"],**c,prior_fixture=a["dossier"],status="current_authoritative_snapshot_corroborates_old_summary",historical_original_hash_available=False,
      policy_summary="Attribute published aggregate facts to Census, author conclusions separately; restricted-use data excluded."),
      bls=dict(root=b["root"],url=b["source"],prior_fixture=b["dossier"],status="official_web_read_corroborates_summary_bytes_unavailable",direct_http_status=403,policy_direct_http_status=403,
      archived_release_id="USDL-20-0815",publication_date="2020-05-08",correction_dates=["2020-05-11","2020-09-23"],
      april_rate_percent="14.7",april_rate_change_pp="10.3",april_payroll_change_million="-20.5",march_payroll_change="-881000",
      correction_april_payroll_change_lower_by=37000,policy_url="https://www.bls.gov/opub/copyright-information.htm",
      policy_summary="BLS published public-domain material with attribution requested; third-party copyrighted visuals and emblem exception.",
      known_related_root="bls_atus_2025_cps_linked",historical_original_hash_available=False),
      pins={p:hashlib.sha256((BASE/p).read_bytes()).hexdigest() for p in ("fixtures/task_a_source_backed_a004.json","fixtures/task_a_source_backed_a005.json","evidence/v36_public_source_registry_dev53.json")},
      original_registry_unchanged=True,existing_source_root_count_unchanged=True,exclude_future_calibration_holdout=True,
      new_independent_families=0,legal_clearance=False,independence_verified=False,human_reference=False,scientific_acceptance=False,model_training=False,new_model_calls=0)
if __name__=="__main__":
    d=build(BASE.parent)
    raw=(json.dumps(d,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()
    with (BASE/"evidence/v36_dev101_source_corroboration.json").open("xb") as f:f.write(raw)
    print(hashlib.sha256(raw).hexdigest(),d["census"]["facts"])
