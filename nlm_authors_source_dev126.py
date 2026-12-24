"""Dev126 NLM aggregate source-only interpretation, no data admission."""
import json,hashlib
from html.parser import HTMLParser
from pathlib import Path
from fractions import Fraction as F
from source_intake_dev105 import manifest,freeze,digest,claim,assess,REQUIRED
R=Path(__file__).resolve().parent
PREREG='evidence/v36_dev125_nlm_source_prereg.json'
PREREG_PIN='bab04c8c136b1b0cb15581b5a9afe70664a9cc0411cdf24c9a425c2161ec388a'
ROOT='nlm_pubmed_2023_baseline_personal_author_counts'
URL='https://www.nlm.nih.gov/bsd/authors1.html'
POLICY='https://www.nlm.nih.gov/web_policies.html'
SOURCE='nlm_authors_baseline2023_candidate_20261224.html'
REDIRECT='nlm_web_copyright_policy_20261224.html'
POLICY_FILE='nlm_web_policies_current_20261224.html'
META='nlm_authors_baseline2023_candidate_20261224.meta.json'
POLICY_META='nlm_web_policies_current_20261224.meta.json'
SOURCE_SHA='692b6ed68d1506a485fc0c6ccf6c1e6846cec5d08728442fb682b8b230cc0598'
REDIRECT_SHA='e1541618507e6b71430670b999e49039a6397a3860bdb741a83ce43a8723311e'
POLICY_SHA='c8b7026b5c3fcfd1b0cb88755077f6a99a5f2159eecd42b0e7d1a5ad9b30ec55'
HEADER=['Publication Dates','Total Number Records','Records with Personal Author Information','Personal Author Occurrences','Average # Personal Author Occurrence','Maximum # Personal Author Occurrence']
ROWS={'All':(34960700,34218945,150368250,F('4.39'),5154),'2020-2023*':(4581533,4537573,28972185,F('6.38'),2959),'2015-2019':(5734130,5659731,33319720,F('5.89'),5154)}
SUMMARY=('Source: National Library of Medicine. Own factual summary of 2023 MEDLINE/PubMed baseline statistics webpage, personal author count table; completed records at the end of NLM 2022 production year. All publication bins: available records 34960700, records with personal author information 34218945, personal author occurrences 150368250, displayed mean 4.39/max 5154. The 2020-2023 publication-date group: 4581533,4537573,28972185,6.38,2959. The 2015-2019 group: 5734130,5659731,33319720,5.89,5154. The three numerical means match dividing occurrences by records with personal author information, not by all records. Publication bins and baseline edition are different dimensions. No NLM endorsement or current PubMed total claim.')
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
class Tables(HTMLParser):
    def __init__(self):super().__init__();self.tables=[];self.tab=None;self.row=None;self.cell=None;self.text=[]
    def handle_starttag(self,tag,attrs):
        if tag=='table':self.tab=[]
        elif tag=='tr' and self.tab is not None:self.row=[]
        elif tag in ('td','th') and self.row is not None:self.cell=[]
    def handle_data(self,d):
        self.text.append(d)
        if self.cell is not None:self.cell.append(d)
    def handle_endtag(self,tag):
        if tag in ('td','th') and self.cell is not None:self.row.append(' '.join(''.join(self.cell).split()));self.cell=None
        elif tag=='tr' and self.row is not None:self.tab.append(self.row);self.row=None
        elif tag=='table' and self.tab is not None:self.tables.append(self.tab);self.tab=None
def parse(b):
    h=Tables();h.feed(b.decode('utf-8'));return h
def verify_local(root=R.parent):
    meta=json.loads((root/META).read_bytes());pmeta=json.loads((root/POLICY_META).read_bytes())
    checks=[(SOURCE,SOURCE_SHA,39206,URL,meta['source']), (REDIRECT,REDIRECT_SHA,17164,'https://www.nlm.nih.gov/copyright.html',meta['policy']), (POLICY_FILE,POLICY_SHA,43526,POLICY,pmeta)]
    by={}
    for name,pin,size,url,m in checks:
        b=(root/name).read_bytes()
        req(len(b)==m['bytes']==size and sha(b)==m['sha256']==pin and m['requested_url']==m['final_url']==url and m['http_status']==200,'original pin '+name)
        by[name]=b
    req(b'web_policies.html#copyright' in by[REDIRECT],'observed policy redirect')
    p=' '.join(' '.join(parse(by[POLICY_FILE]).text).split())
    req(all(x in p for x in ('Attribution and Rights for Government Works','Source: National Library of Medicine','Copyright Protections for Non-Government Works')),'policy scope')
    h=parse(by[SOURCE]);m=' '.join(' '.join(h.text).split())
    req('2023 Statistical Reports' in m and 'end of the NLM 2022 production year' in m,'baseline version')
    tables=[t for t in h.tables if t and t[0]==HEADER];req(len(tables)==1,'unique personal author table')
    observed={}
    for label in ROWS:
        rows=[r for r in tables[0][1:] if r and r[0]==label];req(len(rows)==1 and len(rows[0])==6,'unique row '+label)
        q=rows[0];observed[label]=(int(q[1].replace(',','')),int(q[2].replace(',','')),int(q[3].replace(',','')),F(q[4]),int(q[5].replace(',','')))
    req(observed==ROWS,'exact cells')
    return dict(source=meta['source'],redirect=meta['policy'],policy=pmeta)
def arithmetic():
    out={}
    for label,(n,a,o,m,x) in ROWS.items():
        conditional=F(o,a);unconditional=F(o,n)
        req(round(conditional,2)==m and round(unconditional,2)!=m,'denominator match '+label)
        out[label]=dict(total_records=n,records_with_personal_author_information=a,personal_author_occurrences=o,displayed_average=str(m),maximum=x,without_personal_author_information=n-a,conditional_exact=str(conditional),all_records_exact=str(unconditional),conditional_rounded=str(round(conditional,2)),all_records_rounded=str(round(unconditional,2)))
    margin=F('6.385')-F(28972185,4537573)
    req(margin==F(43721,907514600)>0,'near rounding boundary')
    return dict(rows=out,conditional_denominator_matches_all_three=True,all_records_denominator_matches_none=True,near_6_385_midpoint_margin=str(margin),actual_mean_rounding_rule_identified=False,publication_bins_independent=False)
def candidate():
    return dict(root=ROOT,aliases=['NLM number of authors per MEDLINE PubMed citation 2023 baseline','NLM personal author aggregate statistics'],source_urls=[URL],source_text=SUMMARY,template_ids=['nlm_personal_author_denominator_dev126'],template_skeleton='personal author occurrences divided by records with author information or total records; baseline edition and publication bins distinct',lineage_reviewed=True,source_snapshot_sha256=SOURCE_SHA)
def build(local_root=R.parent):
    b=(R/PREREG).read_bytes();req(sha(b)==PREREG_PIN,'source prereg pin')
    pre=json.loads(b);files=verify_local(local_root);m=manifest()
    scope=freeze(ROOT,[URL],SOURCE_SHA,pre['version'],pre['locator'],[])
    s=assess(scope,digest(scope),{k:claim(scope,None) for k in REQUIRED},m)
    return dict(schema='v36_dev126_nlm_source_candidate_v1',candidate=candidate(),source_evidence=files,source_only_prereg_sha256=PREREG_PIN,rights_observation=pre['rights_observation'],related_series=pre['lineage'],local_factual_summary=SUMMARY,reference=arithmetic(),diagnostic_scope=scope,diagnostic_screen=s,full_historical_screen='pending',source_type='aggregate statistics HTML, no citation records, names, abstracts or bulk data',seen=True,exclude_future_calibration_holdout=True,independence_verified=False,legal_clearance=False,human_reference=False,scientific_admission=False,scientific_acceptance=False,model_training=False,model_dispatch=False,holdout_access=False,calibration_access=False)
if __name__=='__main__':print(json.dumps(build(),sort_keys=True,indent=2))
