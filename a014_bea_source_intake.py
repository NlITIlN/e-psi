"""A014 source intake: dated official BEA release, not current macroeconomic data."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from eval_exclusion_reference import digest,canonical_url,evaluate
from a013_local_plan import screen_latest,seen_verify
from a013_bts_source_intake import verify as parent_verify
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_a014_bea_source_intake_2026-12-23.json'
ROOT='bea_nipa_gdp_2024q4_estimate_vintages'
URL='https://www.bea.gov/news/2025/gross-domestic-product-4th-quarter-and-year-2024-third-estimate-gdp-industry-and'
RAW_SHA='8afa822d673b994f710ba67ce0e6455d73d2f7b096df7932556b4dba8b4f1e7b'
RAW_LENGTH=51139
SUMMARY=('Source: U.S. Bureau of Economic Analysis, BEA 25-10, March 27 2025, third estimate for Q4 and year 2024. The agency labels this archived release superseded; these are dated, rounded displays, not current estimates. '
'Quarterly seasonally adjusted percent changes are annualized except when otherwise specified. Q4 real GDP: advance 2.3%, second 2.3%, third 2.4% annualized, also reported as 0.6% quarterly; Q3 real GDP 3.1% annualized. Real GDP for the full calendar year 2024 versus 2023 annual levels: 2.8%. '
'Q4 real GDI 4.5% and reported average of real GDP and GDI 3.5%; Q3 GDI 1.4%. In Q4 profits from current production, which include inventory valuation and capital consumption adjustments, increased $204.7 billion, following a $15.0 billion decrease in Q3. The displayed changes are not levels. '
'Q4 PCE price index 2.4%, PCE excluding food and energy 2.6%; full-year PCE price index 2.5%, excluding food and energy 2.8%. Q4 real gross output 1.7%; real value added rates for private goods-producing industries 2.3%, private services-producing 2.4%, government 2.7%; the supplied selected values do not include industry weights.')
TEMPLATE='bea_nipa_gdp_releases_historical_vintage'
def candidate():
    return dict(root=ROOT,aliases=['BEA quarterly GDP third estimate','NIPA real GDP and GDI','March 2025 GDP release BEA 25-10'],source_urls=[URL],source_text=SUMMARY,template_ids=[TEMPLATE,'a014_selected_facts_v1'],template_skeleton='BEA quarterly annualized real growth versus annual level change and estimate revisions',lineage_reviewed=True)
def build():
    c=candidate();old=screen_latest(c);p=parent_verify();seen_verify()
    if old['excluded']:raise ValueError('known root overlap')
    block=dict(root=ROOT,group='a014_public_source_seen',aliases=sorted(c['aliases']),urls=[canonical_url(URL)],normalized_content_sha256=sorted({digest(c['source_text']),digest(c['template_skeleton'])}),templates=sorted(c['template_ids']),core=False,scientific_admission=False,original_source_sha256=RAW_SHA)
    return dict(schema='methodology_a014_bea_source_intake_v1',scope='method-development/evaluation only; no model training',candidate=c,prior_seen_check=old,new_block=block,known_roots=p['known_roots']+1,known_components=p['known_components']+1,independence_claimed=False,scientific_acceptance=False,model_training=False,human_gold=False,exclude_future_calibration_holdout=True,source=dict(url=URL,release='BEA 25-10',published='2025-03-27',retrieved_utc_window=['2026-12-23T02:01:36Z','2026-12-23T02:02:24Z'],http_status=200,content_type='text/html; charset=utf-8',bytes=RAW_LENGTH,sha256=RAW_SHA,last_modified='2026-12-23T01:02:45Z',snapshot_location='exact local cloud original; full HTML not redistributed',selected_anchors_verified=True,revision_caveat='archived release marked superseded'),rights=dict(status='BEA public-domain default subject to exceptions; attributed public factual summary only',full_html_redistribution_cleared=False,third_party_material_not_reused=True,policy='https://www.bea.gov/help/faq/145',credit='U.S. Bureau of Economic Analysis, March 27 2025, BEA 25-10'))
def verify():
    d=strict_json(PATH.read_bytes())
    if d!=build():raise ValueError('source intake mismatch')
    return d
def screen(c):
    old=screen_latest(c);b=verify()['new_block'];hit=set(evaluate(c,{'blocks':[b]})['collisions'])
    if c.get('source_snapshot_sha256','').lower()==RAW_SHA:hit.add(ROOT)
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['known_roots'],d['known_components'])
