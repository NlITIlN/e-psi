"""Dev133 FTC source-only: exact discrepancy preservation, not authoritative correction."""
import csv,io,json,hashlib
from pathlib import Path
from decimal import Decimal
from fractions import Fraction as F
from nlm_authors_source_dev126 import parse
from source_intake_dev105 import manifest,freeze,digest,claim,assess,REQUIRED
R=Path(__file__).resolve().parent
PREREG='evidence/v36_dev129_source_batch_prereg.json'
PREREG_PIN='a3e1133d364171fbf9a4ac7009f993c33d62dc1bdfb27321910eeabee8780213'
ROOT='ftc_hsr_transactions_filings_second_requests_fy_series'
SOURCE='ftc_hsr_fy_candidate_20261224.csv'
DICT='ftc_hsr_fy_dictionary_20261224.csv'
POLICY_FILE='ftc_website_policy_20261224.html'
META='dev133_ftc_cloud_retrieval.json'
URL='https://www.ftc.gov/system/files/ftc_gov/data/HSR-Transactions-Filings-Second-Requests-by-FY.csv'
DICT_URL='https://www.ftc.gov/system/files/ftc_gov/data/HSR-Transactions-Filings-Second-Requests-by-FY-dictionary.csv'
POLICY='https://www.ftc.gov/policy-notices/website-policy'
SOURCE_SHA='2902c2fdc1b1c728f26ea8caa4bff57777fbbee9e18535f93d0dededc779272d'
DICT_SHA='5090f91c8fc25f72384c66c059e902204658242bf76445a49e4c0cd743788788'
POLICY_SHA='42c74c142bc7758567b61f5211c661d4d2a2d695ef7fb1c1810e08dfaf1f01f9'
R2001='https://www.ftc.gov/sites/default/files/documents/reports/annual-report-congress-regarding-operation-hart-scott-rodino-premerger-notification-program/hsrarfy2001.pdf'
R2006='https://www.ftc.gov/sites/default/files/documents/reports_annual/29th-report-fy-2006/p110014hsrreport_0.pdf'
FIELDS='FY TransactionsReported FilingsReceived AdjustedTransactions SecondRequestTotal SecondRequestFTC SecondRequestPercentFTC SecondRequestDOJ SecondRequestPercentDOJ EarlyTerminationTransactions EarlyTerminationTransactionsGranted EarlyTerminationTransactionsNotGranted'.split()
SUMMARY=('Source: United States Federal Trade Commission, FY1990-2025 HSR aggregate CSV and dictionary, November 2026 file revision. FY1993 early termination total 1689; granted 1201 and not granted 448 sum to 1649, gap 40. FY1999 second-request total 111, FTC 45 and DOJ 68 sum to 113, gap 2; FY2001 report Appendix A repeats those observations while FY2006 Appendix A displays 113 with the same components. Do not silently replace values or infer a cause. FY2025 reports 2006 transactions, 3851 filings, 1944 adjusted transactions, 41 total second requests, FTC 20 and DOJ 21, percentage fields .01 and .01. Dictionary describes shares of total second requests, inconsistent with data values; FY2001 and FY2006 reports describe rates over adjusted transactions. The CSV rounding and derivation convention is not identifiable from those fields. FY2023 zero grants is a numeric zero, not missing. Published aggregate administrative figures only, no legal advice or individual cases.')
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def read_csv(b):
    h=csv.DictReader(io.StringIO(b.decode('utf-8-sig'),newline=''))
    return h.fieldnames,list(h)
def verify_local(root=R.parent):
    meta=json.loads((root/META).read_bytes()); raw={}
    for name,pin,size,url in ((SOURCE,SOURCE_SHA,2234,URL),(DICT,DICT_SHA,1534,DICT_URL),(POLICY_FILE,POLICY_SHA,992081,POLICY)):
        d=meta[name];b=(root/name).read_bytes()
        req(len(b)==d['bytes']==size and sha(b)==d['sha256']==pin and d['requested_url']==d['final_url']==url and d['http_status']==200,'file pin '+name)
        raw[name]=b
    fields,rows=read_csv(raw[SOURCE]); df,d=read_csv(raw[DICT])
    req(fields==FIELDS and df==['FieldName','FieldType','FieldDescription'],'CSV schema')
    req([x['FY'] for x in rows]==list(map(str,range(1990,2026))) and all(set(x)==set(FIELDS) and all(v is not None and v!='' for v in x.values()) for x in rows),'FY rows or missing cells')
    req([x['FieldName'] for x in d]==FIELDS and all(x['FieldType']=='Numeric' for x in d),'dictionary schema')
    by={x['FieldName']:x['FieldDescription'] for x in d}
    req(all('relative to the total number of second requests issued' in by[k] for k in ('SecondRequestPercentFTC','SecondRequestPercentDOJ')),'dictionary denominator')
    s=' '.join(' '.join(parse(raw[POLICY_FILE]).text).split())
    req(all(x in s for x in ('Most material on the FTC','public domain','appropriate attribution','no FTC endorsement')),'policy scope')
    return meta,rows
def arithmetic(rows):
    discrepancies=[]; matches=dict(dictionary_share=0,adjusted_transaction_rate=0,reported_transaction_rate=0)
    for r in rows:
        y=int(r['FY'])
        for label,total,left,right in [('second_request','SecondRequestTotal','SecondRequestFTC','SecondRequestDOJ'),('early_termination','EarlyTerminationTransactions','EarlyTerminationTransactionsGranted','EarlyTerminationTransactionsNotGranted')]:
            t,l,h=map(lambda k:int(r[k]),(total,left,right))
            if t!=l+h:discrepancies.append(dict(year=y,metric=label,reported_total=t,components=[l,h],component_sum=l+h,total_minus_sum=t-l-h))
        for agency in ('FTC','DOJ'):
            p=Decimal(r['SecondRequestPercent'+agency]);v=F(p)
            step=F(Decimal(1).scaleb(p.as_tuple().exponent));num=int(r['SecondRequest'+agency])
            for k,key in [('dictionary_share','SecondRequestTotal'),('adjusted_transaction_rate','AdjustedTransactions'),('reported_transaction_rate','TransactionsReported')]:
                if abs(F(num,int(r[key]))-v)<=step/2:matches[k]+=1
    req(discrepancies==[dict(year=1993,metric='early_termination',reported_total=1689,components=[1201,448],component_sum=1649,total_minus_sum=40),dict(year=1999,metric='second_request',reported_total=111,components=[45,68],component_sum=113,total_minus_sum=-2)],'unexpected sum discrepancy')
    req(matches==dict(dictionary_share=0,adjusted_transaction_rate=42,reported_transaction_rate=50),'literal precision diagnostic')
    by={int(r['FY']):r for r in rows};a=by[2025];b=by[2023]
    req((a['TransactionsReported'],a['FilingsReceived'],a['AdjustedTransactions'],a['SecondRequestTotal'],a['SecondRequestFTC'],a['SecondRequestDOJ'],a['SecondRequestPercentFTC'],a['SecondRequestPercentDOJ'])==('2006','3851','1944','41','20','21','0.01','0.01'),'FY2025 cells')
    req(b['EarlyTerminationTransactionsGranted']=='0','numeric zero')
    return dict(years=36,additivity_checks=72,sum_discrepancies=discrepancies,percentage_fields_checked=72,literal_precision_nearest_interval_matches=matches,
        rounding_convention_identified=False,derivation_denominator_identified_from_csv=False,
        FY2025=dict(reported_transactions=2006,filings=3851,adjusted_transactions=1944,second_requests=41,agency_counts=[20,21],displayed_fractions=['0.01','0.01'],dictionary_shares=[str(F(20,41)),str(F(21,41))],adjusted_rates=[str(F(20,1944)),str(F(21,1944))]),
        FY2023_grants=0,missing_cells=0,cause_of_discrepancies_identified=False,corrected_values_asserted=False)
def candidate():return dict(root=ROOT,aliases=['FTC HSR Transactions Filings and Second Requests by Fiscal Year','FTC annual Hart-Scott-Rodino administrative aggregate table'],source_urls=[URL,DICT_URL,R2001,R2006],source_text=SUMMARY,template_ids=['ftc_hsr_denominator_vintage_disagreement_dev133'],template_skeleton='same-source counts and dictionary denominator conflict; later official report vintages; preserve raw sum discrepancy and distinguish missing from zero',lineage_reviewed=True,source_snapshot_sha256=SOURCE_SHA)
def build(local_root=R.parent):
    b=(R/PREREG).read_bytes();req(sha(b)==PREREG_PIN,'source prereg pin')
    pre=json.loads(b)['candidates'][1];files,rows=verify_local(local_root);m=manifest()
    scope=freeze(ROOT,[URL,DICT_URL,R2001,R2006],SOURCE_SHA,pre['version'],pre['locator'],[])
    s=assess(scope,digest(scope),{k:claim(scope,None) for k in REQUIRED},m)
    return dict(schema='v36_dev133_ftc_source_candidate_v1',candidate=candidate(),source_evidence=files,source_only_prereg_sha256=PREREG_PIN,rights_observation=pre['rights_observation'],related_series=pre['lineage'],local_factual_summary=SUMMARY,reference=arithmetic(rows),diagnostic_scope=scope,diagnostic_screen=s,
       rendered_public_crosschecks=[dict(url=R2001,locator='Appendix A and footnotes 4-5',observations='1993 early termination 1689 / 1201 / 448 and 1999 second requests 111 / 45 / 68; adjusted transaction denominator',raw_pdf_captured=False),dict(url=R2006,locator='Appendix A and footnote 4',observations='1999 second requests 113 / 45 / 68; adjusted transaction denominator',raw_pdf_captured=False)],
       provenance='cloud HTTP 200 originals, exact hash verified after private transfer to MSI; previous MSI HTTP 404 preserved',discovery_root_already_reserved=True,full_historical_screen='pending',seen=True,exclude_future_calibration_holdout=True,independence_verified=False,legal_clearance=False,human_reference=False,scientific_admission=False,scientific_acceptance=False,model_training=False,model_dispatch=False,holdout_access=False,calibration_access=False)
if __name__=='__main__':print(json.dumps(build(),sort_keys=True,indent=2))
