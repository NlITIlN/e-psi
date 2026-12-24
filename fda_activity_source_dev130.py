"""Dev130 FDA aggregate source-only interpretation; hierarchy, stocks and time metrics."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib
from nlm_authors_source_dev126 import Tables,parse
from source_intake_dev105 import manifest,freeze,digest,claim,assess,REQUIRED
R=Path(__file__).resolve().parent
PREREG='evidence/v36_dev129_source_batch_prereg.json'
PREREG_PIN='a3e1133d364171fbf9a4ac7009f993c33d62dc1bdfb27321910eeabee8780213'
ROOT='fda_gdufa_fy2025_monthly_activity_series'
URL='https://www.fda.gov/drugs/abbreviated-new-drug-application-anda/generic-drugs-program-activities-report-fy-2025-monthly-performance'
POLICY='https://www.fda.gov/about-fda/about-website/website-policies'
SOURCE='fda_fy2025_monthly_activity_candidate_20261224.html'
POLICY_FILE='fda_website_policy_20261224.html'
META='dev130_source_batch_retrieval_20261224.meta.json'
SOURCE_SHA='d1dcfe558706e4b2150eb7c4629d3514e97b25798d23b28e9266921f8b374406'
POLICY_SHA='9ae65b51fa772da449e1f22c62ab199cc048bcd4e854a1bb4c2f86e1fac5cfa4'
APP=[62,58,67,63,53,54,62,64,67,52,47,40]
STOCK=[1480,1440,1438,1384,1368,1371,1363,1289,1266,1238,1259,1327]
QMEAN=['42.40','39.33','37.07','35.59']
QMED=['26.22','25.26','22.60','25.26']
SUMMARY=('Source: US FDA FY2025 Generic Drugs Program monthly performance, Oct 2024 to Sep 2025, figures may be refreshed and are not for Congressional reporting. Annual approval actions 689, with indented first-time generics 92, first-cycle approvals 137 and imminent actions 85 included in that parent count; tentative approvals 250, with first-cycle tentative approvals 49 and another imminent-actions row 46 included in that separate parent. Pending applications awaiting FDA action are end-of-month status snapshots, 1480 in October and 1327 in September, annual total not supplied. Quarterly mean approval times 42.40,39.33,37.07,35.59 months; quarterly medians 26.22,25.26,22.60,25.26 months. Annual mean/median not reported in that table. Monthly approvals and quarterly time metrics use distinct definitions; equality of cohorts or exact denominators is not established by displayed aggregate counts. No medical or product advice.')
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
class Hierarchy(Tables):
    def __init__(self):super().__init__();self.hierarchy=[];self.in_row=False;self.label=None
    def handle_starttag(self,tag,attrs):
        if tag=='tr' and self.tab is not None:self.in_row=True;self.label=None
        if tag in ('td','th') and self.in_row and self.label is None:
            self.label='text-align-right' in dict(attrs).get('class','').split()
        super().handle_starttag(tag,attrs)
    def handle_endtag(self,tag):
        if tag=='tr' and self.in_row:
            self.hierarchy.append((self.row[0] if self.row else '',self.label));self.in_row=False
        super().handle_endtag(tag)
def verify_local(root=R.parent):
    m=json.loads((root/META).read_bytes()); raw={}
    for name,pin,size,url in ((SOURCE,SOURCE_SHA,77658,URL),(POLICY_FILE,POLICY_SHA,45464,POLICY)):
        d=m[name];b=(root/name).read_bytes()
        req(len(b)==d['bytes']==size and sha(b)==d['sha256']==pin and d['requested_url']==d['final_url']==url and d['http_status']==200,'file pin '+name)
        raw[name]=b
    s=' '.join(' '.join(parse(raw[POLICY_FILE]).text).split())
    req(all(x in s for x in ('Unless otherwise noted','not copyrighted','public domain','Credit to the U.S. Food and Drug Administration')),'policy scope')
    h=Hierarchy();h.feed(raw[SOURCE].decode('utf-8'))
    s=' '.join(' '.join(h.text).split())
    req(all(x in s for x in ('Indented metrics are included','represent a snapshot in time','30.4375','unit for each of these metrics is months','not intended for Congressional reporting purposes')),'definitions and caveats')
    req(len(h.tables)==3,'table count')
    a,sub,q=h.tables
    req(a[0][0]=='ACTIONS BY MONTH' and a[0][-1]=='FY-2025' and sub[0][0]=='SUBMISSIONS BY MONTH' and q[0][0]=='APPROVAL TIMES BY QUARTER ^','table identity')
    labels=['Approvals','First-Time Generics','First-Cycle Approvals','Imminent Actions','Tentative Approvals','First-Cycle Tentative Approvals','Imminent Actions']
    req([x[0] for x in a[1:8]]==labels,'ordered hierarchy')
    req(h.hierarchy[1:8]==list(zip(labels,[False,True,True,True,False,True,True],strict=True)),'HTML hierarchy')
    expected=[689,92,137,85,250,49,46]
    req([int(x[-1]) for x in a[1:8]]==expected,'annual cells')
    req(all(sum(map(int,x[1:-1]))==int(x[-1]) for x in a[1:8]),'sum flow rows')
    req(list(map(int,a[1][1:-1]))==APP,'monthly approval cells')
    stock=[r for r in a if r[0]=='Pending ANDAs Awaiting FDA Action +']
    req(len(stock)==1 and list(map(int,stock[0][1:-1]))==STOCK and stock[0][-1]=='--','stock and not supplied')
    req(q[1]==['Quarterly Mean Approval Times']+QMEAN and q[2]==['Quarterly Median Approval Times']+QMED,'quarter cells')
    return dict(source=m[SOURCE],policy=m[POLICY_FILE],hierarchy=[dict(row=l,parent_inclusion=i) for l,i in h.hierarchy[1:8]])
def arithmetic():
    weights=[sum(APP[i:i+3]) for i in range(0,12,3)]
    means=list(map(F,QMEAN))
    equal=sum(means)/4
    conditional=sum(w*m for w,m in zip(weights,means,strict=True))/sum(weights)
    req((sum(APP),weights,sum(STOCK),equal,conditional)==(689,[187,170,193,139],16223,F(15439,400),F(1335821,34450)),'exact reference')
    req(equal!=conditional,'different averaging estimands')
    return dict(annual_approvals=689,erroneous_parent_plus_children=1003,duplicated_amount=314,
        imminent_actions_two_distinct_parent_paths=[['Approvals',85],['Tentative Approvals',46]],
        monthly_pending_sum=16223,monthly_pending_arithmetic_mean=str(F(16223,12)),september_pending=1327,annual_unique_pending_identified=False,
        approval_action_quarter_counts=weights,unweighted_quarter_mean_of_displayed_means=str(equal),
        conditional_weighted_mean_if_cohort_counts_match=str(conditional),cohort_identity_established=False,
        annual_approval_time_mean_identified=False,annual_median_identified=False,
        quarterly_summary_is_not_annual_statistic=True)
def candidate():return dict(root=ROOT,aliases=['FDA GDUFA Generic Drugs Program Activities FY2025 Monthly Performance','FDA monthly ANDA activity statistics'],source_urls=[URL],source_text=SUMMARY,template_ids=['fda_nested_flow_stock_time_dev130'],template_skeleton='nested action categories and duplicate label parent paths; monthly stocks versus flow; quarterly mean and median versus annual statistics',lineage_reviewed=True,source_snapshot_sha256=SOURCE_SHA)
def build(local_root=R.parent):
    b=(R/PREREG).read_bytes();req(sha(b)==PREREG_PIN,'source prereg pin')
    pre=json.loads(b)['candidates'][0];files=verify_local(local_root);m=manifest();req(not any(x['root']==ROOT for x in m['rows']),'prior exact root')
    scope=freeze(ROOT,[URL],SOURCE_SHA,pre['version'],pre['locator'],[])
    s=assess(scope,digest(scope),{k:claim(scope,None) for k in REQUIRED},m)
    return dict(schema='v36_dev130_fda_source_candidate_v1',candidate=candidate(),source_evidence=files,source_only_prereg_sha256=PREREG_PIN,rights_observation=pre['rights_observation'],related_series=pre['lineage'],local_factual_summary=SUMMARY,reference=arithmetic(),diagnostic_scope=scope,diagnostic_screen=s,full_historical_screen='pending',seen=True,exclude_future_calibration_holdout=True,independence_verified=False,legal_clearance=False,human_reference=False,scientific_admission=False,scientific_acceptance=False,model_training=False,model_dispatch=False,holdout_access=False,calibration_access=False)
if __name__=='__main__':print(json.dumps(build(),sort_keys=True,indent=2))
