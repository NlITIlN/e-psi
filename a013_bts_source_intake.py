"""A013 source intake only, before case authoring or local inference."""
from pathlib import Path
from b_runner_dev01 import canonical,sha,strict_json
from eval_exclusion_reference import digest,canonical_url,evaluate
from cumulative_seen_dev17 import evaluate_latest
from a012_atomic_prereg import verify as parent_verify
BASE=Path(__file__).parent
PATH=BASE/'evidence/v36_a013_bts_source_intake_2026-12-23.json'
ROOT='bts_us_airline_traffic_monthly_series'
URL='https://www.bts.gov/newsroom/december-2024-us-airline-traffic-data-59-december-2023'
RAW_SHA='95ced5d474df4bbfbb77239715ba76b74f8d170f1145003119e385f33336b436'
RAW_LENGTH=116768
SUMMARY=('BTS release 14-25, March 14 2025, December 2024 U.S. airline traffic. '
'Unadjusted U.S. carrier scheduled civilian passenger enplanements, million: December 2023 78.7; November 2024 77.1; December 2024 83.3; December 2024 international 11.24. '
'Reported unadjusted December year-over-year change 5.9%. Seasonally adjusted December 2024: systemwide 83.3 million; international 11.29 million; reported change versus November +0.2%, versus December 2023 +2.3%. '
'Preliminary forecast including all carriers and unscheduled service 95.8 million; preliminary U.S. carrier scheduled-service forecast 84.5 million. BTS reports the narrower forecast was over 98% accurate but the selected facts do not specify an exact accuracy formula. '
'Data received from 77 U.S. carriers as of March 7. The displayed values have finite precision; the release is a dated snapshot rather than a guarantee against later revision.')
TEMPLATE='bts_monthly_scheduled_traffic_report'
def candidate():
    return dict(root=ROOT,aliases=['BTS air traffic','Bureau of Transportation Statistics US airline traffic','December 2024 US scheduled airline traffic'],source_urls=[URL],source_text=SUMMARY,template_ids=[TEMPLATE,'a013_selected_facts_v1'],template_skeleton='BTS reported monthly seasonal comparison and forecasts',lineage_reviewed=True)
def build():
    c=candidate();old=evaluate_latest(c);p=parent_verify()
    if old['excluded']:raise ValueError('known root overlap')
    block=dict(root=ROOT,group='a013_public_source_seen',aliases=sorted(c['aliases']),urls=[canonical_url(URL)],normalized_content_sha256=sorted({digest(c['source_text']),digest(c['template_skeleton'])}),templates=sorted(c['template_ids']),core=False,scientific_admission=False,original_source_sha256=RAW_SHA)
    return dict(schema='methodology_a013_bts_source_intake_v1',scope='method-development/evaluation only; no model training',candidate=c,prior_seen_check=old,new_block=block,known_roots=p['known_roots']+1,known_components=p['known_components']+1,independence_claimed=False,scientific_acceptance=False,model_training=False,human_gold=False,exclude_future_calibration_holdout=True,source=dict(url=URL,release='BTS 14-25',published='2025-03-14',retrieved_utc='2026-12-23T01:12:17Z',http_status=200,content_type='text/html; charset=utf-8',bytes=RAW_LENGTH,sha256=RAW_SHA,last_modified='2026-12-22T22:11:27Z',snapshot_location='exact local cloud original; full HTML not redistributed',selected_anchors_verified=True,revision_caveat=True),rights=dict(status='attributed public factual summary only; no legal clearance claimed',full_html_redistribution_cleared=False,third_party_material_not_reused=True,policy='https://www.transportation.gov/web-policies/dot-website-linking-policy',credit='U.S. DOT Bureau of Transportation Statistics, March 14 2025, BTS 14-25'))
def verify():
    d=strict_json(PATH.read_bytes())
    if d!=build():raise ValueError('source intake mismatch')
    return d
def screen(c):
    old=evaluate_latest(c);b=verify()['new_block'];hit=set(evaluate(c,{'blocks':[b]})['collisions'])
    if c.get('source_snapshot_sha256','').lower()==RAW_SHA:hit.add(ROOT)
    direct=set(old['direct_collisions'])|hit;linked=set(old['linked_collisions'])-direct
    return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),independence_verified=False,admitted=False)
if __name__=='__main__':
    d=build();PATH.open('xb').write(canonical(d));print(sha(PATH.read_bytes()),d['known_roots'],d['known_components'])
