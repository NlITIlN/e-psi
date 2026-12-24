"""Dev154 append-only reservations from Dev151-153; no independent admission."""
from b_runner_dev01 import BASE,sha,strict_json
from eval_exclusion_reference import evaluate,canonical_url,digest
from c_blind_packet_containment_dev56 import compose
import source_screen_dev135 as old
import seen_cache_batch_dev153 as actual
from aggregate_source_intake_dev152 import PINS
SCREEN=BASE/'evidence/v36_dev153_aggregate_actual_screen.json'
PIN='c25380246b0aafca4b72f22a787e9a16f88f61c41241b298008a726146049cd2'
SCOPE=BASE/'docs/v36_dev151_source_scope.md';SCOPE_PIN='12cfa13e52d3e36b408ce3dfd441bfbe7dfc0a825b49c99ea113111302b9000d'
NO=dict(admitted=False,direct_collisions=[],excluded=False,independence_verified=False,linked_collisions=[])
def require(ok,msg):
    if not ok:raise ValueError(msg)
def verify_screen():
    b=SCREEN.read_bytes();require(sha(b)==PIN,'screen pin');d=strict_json(b);w=d['worker'];require(sha(SCOPE.read_bytes())==SCOPE_PIN,'source scope pin')
    require(d['candidates']==actual.candidates() and d['candidate_receipt_sha256']==actual.PIN,'candidate binding')
    require(w['before']==w['after'] and len(w['before']['external'])==32,'fingerprint')
    require(w['before']['tracked']['head']=='09a4454c2c25877f3c1bcac3efe31502bf0695a8' and w['before']['tracked']['tracked_count']==1507,'actual pin')
    require(w['worker_sha256']==sha(actual.SELF.read_bytes()),'worker sha')
    require([r['name'] for r in w['results']]==['ncua_candidate','blm_candidate','ftc_known_control','fda_known_control','unknown_control'],'case order')
    z={r['name']:r['result'] for r in w['results']}
    require(z['ncua_candidate']==z['blm_candidate']==z['unknown_control']==NO,'no match not admission')
    for name,root in [('ftc_known_control',actual.ft.ROOT),('fda_known_control',actual.f.ROOT)]:require(z[name]==dict(admitted=False,direct_collisions=[root],excluded=True,independence_verified=False,linked_collisions=[]),'known control')
    require(len(w['stats'])==21 and all(x['computed']==1 for x in w['stats'].values()),'fresh verified validators')
    return d

def exposures():
    rows=[('ssa_monthly_statistical_snapshot_series',['SSA Monthly Statistical Snapshot','SSA Statistical Supplement'],['https://www.ssa.gov/policy/docs/quickfacts/stat_snapshot/2025-12.html','https://www.ssa.gov/policy/docs/quickfacts/stat_snapshot/2025-12.pdf','https://www.ssa.gov/policy/docs/quickfacts/stat_snapshot/2025-11.html','https://www.ssa.gov/policy/docs/quickfacts/stat_snapshot/flat-series.html','https://www.ssa.gov/policy/docs/statcomps/supplement/2026/5a.pdf','https://www.ssa.gov/policy/docs/statcomps/di_asr/2025/sect05.html','https://www.ssa.gov/policy/docs/statcomps/di_asr/2025/sect01d.html','https://www.ssa.gov/policy/docs/quickfacts/stat_snapshot/index.html']),('nifc_wildfire_annual_statistics_series',['NIFC Wildfires and Acres','NICC annual wildfire summary'],['https://www.nifc.gov/fire-information/statistics/wildfires','https://www.nifc.gov/fire-information/statistics','https://www.nifc.gov/sites/default/files/NICC/2-Predictive%20Services/Intelligence/Annual%20Reports/2025/annual_report_2025_1.pdf','https://www.nifc.gov/sites/default/files/NICC/2-Predictive%20Services/Intelligence/Annual%20Reports/2025/annual_report_2025.pdf','https://nifc.gov/sites/default/files/document-media/TotalFires.pdf','https://www.nifc.gov/fire-information/nfn','https://www.nifc.gov/fire-information/statistics/human-caused','https://www.nifc.gov/fire-information/statistics/prescribed-fire']),('sec_enforcement_annual_statistics_series',['SEC enforcement annual results','SEC 2025 agency financial report'],['https://www.sec.gov/newsroom/press-releases/2026-34','https://www.sec.gov/files/sec-2025-agency-financial-report.pdf']),('opm_federal_workforce_data_series',['OPM Federal Workforce Data','FedScope'],['https://data.opm.gov/','https://data.opm.gov/info-and-help/getting-started','https://www.opm.gov/policy-data-oversight/data-analysis-documentation/fedscope/'])]
    return [dict(root=root,group='discovery_only_unverified',aliases=aliases,urls=[canonical_url(u) for u in urls],normalized_content_sha256=[],templates=[]) for root,aliases,urls in rows]
def reservations():
    d=verify_screen();out=[]
    for c in d['candidates']:
        extra=['https://ncua.gov/files/publications/analysis/quarterly-data-summary-2025-Q3.pdf','https://ncua.gov/files/annual-reports/annual-report-2025.pdf','https://ncua.gov/analysis/credit-union-corporate-call-report-data/quarterly-data-summary-reports'] if c['root'].startswith('ncua') else ['https://edit.blm.gov/sites/default/files/docs/2026-08/BLM-Public-Land-Statistics-2025.pdf','https://test.blm.gov/sites/default/files/docs/2026-08/BLM-Public-Land-Statistics-2025.pdf']
        out.append(dict(root=c['root'],group='aggregate_source_only_seen',aliases=c['aliases'],urls=[canonical_url(u) for u in c['source_urls']+extra],normalized_content_sha256=[digest(c['source_text']),digest(c['template_skeleton'])],templates=c['template_ids']))
    return out

def apply_reservations(candidate,prior):
    d=verify_screen();c=d['candidates'];known=tuple((a['root']+':'+x,(a['root'],),a[x]) for a in c for x in ('source_text','template_skeleton'))
    z,_=compose(candidate,prior,known);direct=set(z['direct_collisions'])|set(evaluate(candidate,{'blocks':reservations()+exposures()})['collisions'])
    raw=candidate.get('source_snapshot_sha256','');require(type(raw) is str,'source hash')
    if raw.lower() in (PINS['ncua_q4_2025_release_candidate_20261224.html'],PINS['ncua_q4_2025_summary_candidate_20261224.pdf']):direct.add(c[0]['root'])
    if raw.lower()==PINS['blm_wild_horse_burro_candidate_20261224.html']:direct.add(c[1]['root'])
    linked=set(z['linked_collisions'])-direct;return dict(excluded=bool(direct or linked),direct_collisions=sorted(direct),linked_collisions=sorted(linked),admitted=False,independence_verified=False)
def screen(candidate):return apply_reservations(candidate,old.screen(candidate))
def policy_exposure(candidate):
    urls={canonical_url(u) for u in candidate['source_urls']};extra={canonical_url(u) for u in ('https://www.ssa.gov/websitepolicies.htm','https://ncua.gov/news/publication-search/information-resource-management/annual-information-resource-management-strategic-plan','https://edit.blm.gov/info/notices/drctp-policy','https://www.opm.gov/information-management/external-links-policy/')}
    return sorted(set(old.policy_exposure(candidate))|(urls&extra))
