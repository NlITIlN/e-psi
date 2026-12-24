"""Dev120 actual local source-only Treasury snapshot, no scientific admission."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json
from source_intake_dev105 import manifest,freeze,digest,claim,assess,REQUIRED
R=Path(__file__).resolve().parent
PREREG='evidence/v36_dev119_treasury_source_prereg.json'
PREREG_PIN='0d955c3e81054b107607d23717832761e87a2d9d20d2656d580e33f7a21732ab'
PDF='treasury_mts_nov2026_candidate_20261224.pdf'
META='treasury_mts_nov2026_candidate_20261224.meta.json'
PNG='treasury_mts_nov2026_candidate_table1_page.png'
PDF_SHA='e34431818c5a3ef8bde6269f517e9566bc3bbf8c32afb4ada524b08bda3b01a5'
PNG_SHA='65d43f6011226685253925cbb07e81d5e2f9a863aa1182c4a770d0e60ff0fca0'
ROOT='treasury_mts_nov2026_fy2027_series'
URL='https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_202611.pdf'
CATALOG='https://fiscaldata.treasury.gov/datasets/monthly-treasury-statement/'
ROWS={'FY2026_April':(837343,622319,-215024),'FY2027_October':(368940,773004,404064),'FY2027_November':(357099,539677,182578),'FY2027_YTD':(726040,1312681,586641)}
SUMMARY=('Own factual summary of US Treasury Bureau of the Fiscal Service November 2026 Monthly Treasury Statement, printed p.5 Table 1. Amounts displayed in millions of US dollars, receipts/outlays/deficit in that order; negative deficit denotes surplus. FY2026 April: 837343,622319,-215024. FY2027 October: 368940,773004,404064; November: 357099,539677,182578; FY2027 YTD: 726040,1312681,586641. The agency notes rounding may prevent exact sums of displayed subtotals. Monthly and fiscal YTD aggregates are related, not independent samples; actual unrounded figures are not supplied by these selected rows.')
def sha(b):return hashlib.sha256(b).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def verify_local(root=R.parent):
    raw=(root/PDF).read_bytes();p=(root/PNG).read_bytes();meta=json.loads((root/META).read_bytes())
    req(len(raw)==1125422 and sha(raw)==PDF_SHA and raw.startswith(b'%PDF-'),'PDF pin')
    req(sha(p)==PNG_SHA and p.startswith(b'\x89PNG'),'visual pin')
    req(meta['sha256']==PDF_SHA and meta['bytes']==len(raw) and meta['url']==meta['final_url']==URL and meta['http_status']==200,'retrieval pin')
    return meta
def candidate():
    return dict(root=ROOT,aliases=['U.S. Treasury Monthly Treasury Statement November 2026 FY2027','Treasury MTS receipts outlays and deficit Table 1 monthly series'],source_urls=[URL,CATALOG],source_text=SUMMARY,template_ids=['treasury_mts_displayed_fiscal_aggregation_dev120'],template_skeleton='monthly receipts outlays deficit, fiscal YTD display sums, rounding discrepancy and negative sign convention',lineage_reviewed=True,source_snapshot_sha256=PDF_SHA)
def arithmetic():
    req(all(o-r==d for r,o,d in ROWS.values()),'displayed signed deficit')
    a=ROWS['FY2027_October'];b=ROWS['FY2027_November'];y=ROWS['FY2027_YTD']
    sums=tuple(x+z for x,z in zip(a,b))
    req(sums==(726039,1312681,586642),'displayed monthly sums')
    # Hypothetical nearest-integer rounding worlds only; no source convention or unrounded value asserted.
    worlds=[]
    for f in (F('0.3'),F('0.4')):
        oa=(F(a[0])+f,F(a[1]),F(a[1])-F(a[0])-f)
        nb=(F(b[0])+f,F(b[1]),F(b[1])-F(b[0])-f)
        yt=tuple(x+z for x,z in zip(oa,nb))
        req(tuple(map(round,oa))==a and tuple(map(round,nb))==b and tuple(map(round,yt))==y,'rounding witness')
        worlds.append(dict(october=list(map(str,oa)),november=list(map(str,nb)),ytd=list(map(str,yt))))
    return dict(displayed_rows={k:list(v) for k,v in ROWS.items()},displayed_monthly_sum=list(sums),displayed_ytd_minus_monthly_sum=[y[i]-sums[i] for i in range(3)],hypothetical_rounding_worlds=worlds,actual_unrounded_values_identified=False,actual_rounding_rule_identified=False,each_displayed_outlays_minus_receipts_matches_deficit=True)
def build(local_root=R.parent):
    b=(R/PREREG).read_bytes();req(sha(b)==PREREG_PIN,'scope pin')
    pre=json.loads(b);meta=verify_local(local_root);m=manifest()
    req(not any(x['root']==ROOT for x in m['rows']),'prior exact root')
    scope=freeze(ROOT,[URL,CATALOG],PDF_SHA,pre['version'],pre['locator'],[])
    reviews={k:claim(scope,None) for k in REQUIRED}
    screen=assess(scope,digest(scope),reviews,m)
    return dict(schema='v36_dev120_treasury_source_candidate_v1',candidate=candidate(),source=meta,source_only_prereg_sha256=PREREG_PIN,visual_evidence=dict(printed_page=5,page_count=38,page_png_sha256=PNG_SHA,page_text_sha256='2dcd71456279e7a8b624e62f3d30f46bb6df1ac91c7d1b4a233d6fe860508330',normalized_page_text_sha256='379242267fc6fe492bad758b66b6304982e610b46ef1230ff1ba82bbe26460d5',extractor='PyMuPDF 2.3',control_characters=174,visual_read=True,warning='encoded header/YTD font and row ordering mean plain extraction unsafe',crosschecked_official_rendered_table=True),rights_observation=pre['rights_observation'],related_series=pre['lineage'],local_factual_summary=SUMMARY,reference=arithmetic(),diagnostic_scope=scope,diagnostic_screen=screen,full_historical_screen='pending',known_lineage_review_scope='declared series/URL metadata reviewed, not verified independent source families',seen=True,exclude_future_calibration_holdout=True,independence_verified=False,legal_clearance=False,human_reference=False,scientific_admission=False,scientific_acceptance=False,model_training=False,model_dispatch=False,holdout_access=False,calibration_access=False)
if __name__=='__main__':print(json.dumps(build(),sort_keys=True,indent=2))
